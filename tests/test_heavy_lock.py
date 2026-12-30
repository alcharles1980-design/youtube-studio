"""One heavy job at a time, a disk floor, per-test temp caps (rule Q12, PILOT_LESSONS 223): runs the real heavylock.py and tempcap.py in scratch folders and the real entry points against a held lock.
Mutation checks on copies of both guards. Run: python3 tests/test_heavy_lock.py"""
import json, os, pathlib, re, shutil, signal, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
ENGINE = ROOT / 'pipeline/render/engine'
LOCK_SRC = (ENGINE / 'heavylock.py').read_text(); CAP_SRC = (ROOT / 'scripts/tempcap.py').read_text()


def pstate(pid):
    """the process's state letter, or 'gone' (it may end between the look and the read: cloud, 29 Dec 2026)"""
    try: return pathlib.Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()[0]
    except OSError: return 'gone'


def clean_env(**kw): return {**{k: v for k, v in os.environ.items() if not k.startswith('YS_HEAVY')}, **kw}


def scratch(src):
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'heavylock.py').write_text(src); shutil.copy(ENGINE / 'diskcheck.py', d / 'diskcheck.py'); return d


def job(d, code, **env):
    e = clean_env(YS_HEAVY_LOCK=str(d / 'lock'), PYTHONPATH=str(d), PYTHONDONTWRITEBYTECODE='1', **env)
    return subprocess.run([sys.executable, '-c', 'import heavylock, os, sys, subprocess, time, json\n' + code], capture_output=True, text=True, env=e, timeout=60)


def holder(d, extra=''):
    e = clean_env(YS_HEAVY_LOCK=str(d / 'lock'), PYTHONPATH=str(d), PYTHONDONTWRITEBYTECODE='1')
    p = subprocess.Popen([sys.executable, '-c', 'import heavylock, time, sys\nheavylock.acquire("first", min_gb=0); print("held", flush=True)\n' + extra + 'time.sleep(60)'], env=e, stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline().strip() == 'held'; return p


def lock_scenario(src):
    d = scratch(src); p = None
    try:
        p = holder(d)
        r = job(d, 'heavylock.acquire("second", min_gb=0); print("ran")'); assert r.returncode != 0 and 'ran' not in r.stdout and 'another heavy job' in r.stderr, 'a second heavy job is refused: ' + r.stdout + r.stderr
        t = time.time(); r = job(d, 'heavylock.acquire("second", min_gb=0)', YS_HEAVY_WAIT='3'); assert r.returncode != 0 and time.time() - t >= 3, 'YS_HEAVY_WAIT waits first'
        p.kill(); p.wait(); p = None
        r = job(d, 'heavylock.acquire("second", min_gb=0); print("ran")'); assert 'ran' in r.stdout and 'stale' in r.stdout, 'a dead holder is stale: ' + r.stdout + r.stderr
        assert not (d / 'lock').exists(), 'released at exit'
        r = job(d, 'heavylock.acquire("parent", min_gb=0)\nprint(subprocess.run([sys.executable, "-c", "import heavylock; heavylock.acquire(\'child\', min_gb=0); print(\'child ran\')"], capture_output=True, text=True).stdout)\nprint("kept", os.path.exists(os.environ["YS_HEAVY_LOCK"]))')
        assert 'child ran' in r.stdout and 'kept True' in r.stdout, 'the holder\'s child passes and does not release the lock: ' + r.stdout + r.stderr
        me = int(pathlib.Path(f'/proc/{os.getpid()}/stat').read_text().rsplit(')', 1)[1].split()[19]); boot = pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip()
        for name, rec in (('another boot', dict(pid=os.getpid(), start=me, boot='old', name='x')), ('a reused pid', dict(pid=os.getpid(), start=me - 1, boot=boot, name='x'))):
            # the scratch job is a child of this test, so make sure "ours by ancestry" cannot explain the pass: a stale record is cleared and REPLACED
            (d / 'lock').write_text(json.dumps(rec)); r = job(d, 'print(heavylock.acquire("second", min_gb=0) is not None)'); assert 'True' in r.stdout, f'{name} is stale: ' + r.stdout + r.stderr
        r = job(d, 'heavylock.acquire("a", min_gb=0); os.environ["YS_HEAVY_LOCK"] = os.environ["YS_HEAVY_LOCK"] + ".elsewhere"'); assert not (d / 'lock').exists(), 'the file that was taken is released, even if the variable changed'
        (d / 'lock').write_text('garbage'); r = job(d, 'heavylock.acquire("s", min_gb=0); print("ran")'); assert r.returncode != 0 and 'ran' not in r.stdout, 'an unreadable record refuses'
        (d / 'lock').unlink()
        r = job(d, 'heavylock.acquire("s", min_gb=10**9); print("ran")'); assert r.returncode != 0 and 'GB free' in r.stderr and 'ran' not in r.stdout, 'the disk floor refuses: ' + r.stderr
    finally:
        if p: p.kill(); p.wait()
        shutil.rmtree(d, ignore_errors=True)


def cap_scenario(src):
    m = {}; exec(compile(src, 'tempcap', 'exec'), m)
    hold = tempfile.mkdtemp(); was = tempfile.tempdir; tempfile.tempdir = hold      # a mutated copy that keeps its folder leaves it here, removed below
    try: cap_checks(m)
    finally: tempfile.tempdir = was; shutil.rmtree(hold, ignore_errors=True)


def cap_checks(m):
    big = 'import tempfile,time,os\nd=tempfile.mkdtemp(); open(d+"/f","wb").write(os.urandom(8_000_000)); print(d, flush=True); time.sleep(4)'
    t = time.time(); rc, out, peak = m['run']([sys.executable, '-c', big], 30, 2, poll=0.2); assert rc == 'cap' and peak > 2 and time.time() - t < 4, f'over the cap is stopped: {rc} {peak}'
    rc, out, peak = m['run']([sys.executable, '-c', 'import tempfile; d=tempfile.mkdtemp(); open(d+"/f","w").write("x"); print(d)'], 30, 50, poll=0.2)
    assert rc == 0 and not pathlib.Path(out.strip()).exists(), 'its temp folder is removed afterwards'
    rc, out, peak = m['run']([sys.executable, '-c', 'import time; time.sleep(20)'], 1, 50, poll=0.2); assert rc is None, 'a hang is cut off'
    for how in ('', ', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL'):      # a leftover child, holding the output or not
        code = f'import subprocess,sys; p = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"]{how}); print(p.pid, flush=True)'
        rc, out, peak = m['run']([sys.executable, '-c', code], 20, 50, poll=0.2, grace=1.0); pid = int(out.split()[0])
        time.sleep(0.3); state = pstate(pid)
        if state not in ('gone', 'Z'): os.kill(pid, signal.SIGKILL)
        assert rc == 'left' and state in ('gone', 'Z'), f'a leftover process is caught and stopped: rc={rc} {state}'


MUTATIONS = [
    (lock_scenario, LOCK_SRC, 'second job allowed', 'return (True, None) if ours(rec) else (False, rec)', 'return (True, None)'),
    (lock_scenario, LOCK_SRC, 'stale never cleared', "return (s is None or s[0] == 'Z' or s[2] != rec['start']) and", "return False and"),
    (lock_scenario, LOCK_SRC, 'boot id ignored', "if rec['boot'] != boot_id(): return True", "pass"),
    (lock_scenario, LOCK_SRC, 'disk floor removed', 'if g < min_gb:', 'if False:'),
    (lock_scenario, LOCK_SRC, 'child not recognised', 'def ours(rec):\n', 'def ours(rec):\n    return False\n'),
    (cap_scenario, CAP_SRC, 'cap removed', 'if peak > cap_mb:', 'if False:'),
    (cap_scenario, CAP_SRC, 'leftovers ignored', 'if not reader.is_alive() and not alive_in_group(pr.pid) and not carrying(tag):', 'if True:'),
    (lock_scenario, LOCK_SRC, 'release reads the variable', "taken = pathlib.Path(mine['lock'])", 'taken = path()'),
    (cap_scenario, CAP_SRC, 'temp kept', '        shutil.rmtree(tmp, ignore_errors=True)', '        pass'),
]


def test_lock(): lock_scenario(LOCK_SRC)
def test_temp_cap(): cap_scenario(CAP_SRC)


def test_mutations_are_caught():
    for scen, src, name, old, new in MUTATIONS:
        assert src.count(old) == 1, f'mutation "{name}" no longer matches'
        try: scen(src.replace(old, new))
        except AssertionError: continue
        raise AssertionError(f'guard removed ({name}) and the scenario still passed')


def test_real_entry_points_refuse_while_another_job_holds_the_lock():
    d = scratch(LOCK_SRC); p = holder(d)
    try:
        work = d / 'w'; video = ROOT / 'content/2026-12-12-buffett-real-engine'; env = clean_env(YS_HEAVY_LOCK=str(d / 'lock'))      # the holder is not an ancestor and no token is inherited
        textfit = f'import sys; sys.path.insert(0, {str(ROOT / "pipeline/qa")!r}); import text_fit; text_fit.measure("v", "p.html", "o.json")'
        cases = (('render_video', [ROOT / 'pipeline/render/engine/render_video.py', video, work, '--stills']), ('test_cloud_states full', [ROOT / 'tests/test_cloud_states.py']),
                 ('shoot', [ROOT / 'pipeline/render/engine/shoot.py', d / 'p.html', d / 'o.mp4']), ('buffett shoot', [ROOT / 'pipeline/render/buffett_hook/shoot.py']),
                 ('assemble', [ROOT / 'pipeline/voice/assemble.py', d / 'l.json', d, d / 'out']), ('assemble_joined', [ROOT / 'pipeline/voice/assemble_joined.py', 'body', d / 'l.json', d]),
                 ('final_check', [ROOT / 'pipeline/qa/final_check.py', d / 'x.mp4']), ('text_fit', ['-c', textfit]))
        for name, cmd in cases:
            r = subprocess.run([sys.executable, *map(str, cmd)], capture_output=True, text=True, env=env, timeout=90, cwd=d)
            assert r.returncode != 0 and 'another heavy job is running' in r.stdout + r.stderr, f'{name} did not refuse: ' + (r.stdout + r.stderr)[-400:]
        assert not work.exists() and not (d / 'out').exists() and not (d / 'o.mp4').exists(), 'nothing was written before the refusal'
    finally: p.kill(); p.wait(); shutil.rmtree(d, ignore_errors=True)


def test_the_repo_check_goes_on_while_a_render_holds_the_lock():
    """the pre-push hook and ship run check_repo: it must never be refused for the heavy lock. It is started for real and watched for 8 s (the refusal came within 1 s), then stopped."""
    d = scratch(LOCK_SRC); p = holder(d)
    try:
        with open(d / 'log', 'w') as log:
            c = subprocess.Popen([sys.executable, str(ROOT / 'tests/check_repo.py'), '--fast'], stdout=log, stderr=subprocess.STDOUT, env=clean_env(YS_HEAVY_LOCK=str(d / 'lock')), start_new_session=True, cwd=ROOT)
            try: c.wait(timeout=8)
            except subprocess.TimeoutExpired: pass
            running = c.poll() is None
            try: os.killpg(c.pid, signal.SIGKILL)
            except ProcessLookupError: pass
            c.wait()
        out = (d / 'log').read_text(); assert 'another heavy job' not in out and (running or c.returncode == 0), 'the repo check was refused: ' + out[-400:]
    finally: p.kill(); p.wait(); shutil.rmtree(d, ignore_errors=True)


def test_full_cloud_states_runs_the_quick_set_under_the_repo_check_when_the_lock_is_held():
    d = scratch(LOCK_SRC); p = holder(d)
    try:
        r = subprocess.run([sys.executable, str(ROOT / 'tests/test_cloud_states.py')], capture_output=True, text=True, env=clean_env(YS_HEAVY_LOCK=str(d / 'lock'), YS_HEAVY_FALLBACK='quick'), timeout=300)
        n = re.search(r'all good \((\d+) scenarios', r.stdout)      # the quick set is a few hundred at most; the full set has over 1,300 three-job combinations alone
        assert r.returncode == 0 and 'HEAVY TEST SKIPPED' in r.stdout and n and int(n[1]) < 400, (r.stdout + r.stderr)[-400:]
    finally: p.kill(); p.wait(); shutil.rmtree(d, ignore_errors=True)


def test_hf_launch_refuses_while_another_job_holds_the_lock():
    d = scratch(LOCK_SRC); p = holder(d)
    try:
        code = ('import sys; sys.path.insert(0, sys.argv[1]); import _hfjob as hj\n'
                'class Fake:\n    def __getattr__(s, n): raise SystemExit("REACHED THE HUB: " + n)\n'
                'hj.api = Fake()\nwith hj.launch_lock("t"): hj.create("t", {}, "cpu-upgrade", 60)')
        r = subprocess.run([sys.executable, '-c', code, str(ROOT / 'pipeline/imagery')], capture_output=True, text=True, env=clean_env(YS_HEAVY_LOCK=str(d / 'lock')), timeout=90)
        out = r.stdout + r.stderr; assert r.returncode != 0 and 'another heavy job is running' in out and 'REACHED' not in out, out[-400:]
    finally: p.kill(); p.wait(); shutil.rmtree(d, ignore_errors=True)


# Paid-job launchers that take no heavy lock, with the reason. It excuses run_job only: local heavy work in such a file still needs the lock.
NO_LOCK_LAUNCHERS = {'pipeline/cloud_checks.py': 'sends text to a cloud CPU job and fetches the result; it must run while a render holds this machine'}
LOCAL_HEAVY = r'''chromium\.launch\(|['"](?:ffmpeg|ffprobe|tesseract)['"]\s*[,\]]'''


def excused(name, text): return name in NO_LOCK_LAUNCHERS and not re.search(LOCAL_HEAVY, text)


def test_every_heavy_entry_point_takes_the_lock():
    py = [f for f in list((ROOT / 'pipeline').rglob('*.py')) + list((ROOT / 'scripts').rglob('*.py'))]
    launchers = [f for f in py if re.search(r'\bapi\.run_job\(|chromium\.launch\(', f.read_text(errors='replace'))]      # a new file that starts a paid job or a browser is caught here
    assert len(launchers) >= 7, launchers
    names = {str(f.relative_to(ROOT)) for f in launchers}
    assert not set(NO_LOCK_LAUNCHERS) - names, f'NO_LOCK_LAUNCHERS names a file that launches nothing: {set(NO_LOCK_LAUNCHERS) - names}'
    for name in NO_LOCK_LAUNCHERS:
        text = (ROOT / name).read_text()
        assert excused(name, text), f'{name} starts local heavy work: take the heavy lock there and drop it from NO_LOCK_LAUNCHERS'
        assert not excused(name, text + "\nb = p.chromium.launch()") and not excused(name, text + "\nsubprocess.run(['ffmpeg', '-i', x])"), 'the excuse covers the cloud launch only'
    launchers = [f for f in launchers if str(f.relative_to(ROOT)) not in NO_LOCK_LAUNCHERS]
    for f in launchers + [ENGINE / 'render_video.py', ENGINE / 'chunks.py', ROOT / 'pipeline/qa/pictures_pack.py', ROOT / 'pipeline/qa/final_check.py', ROOT / 'pipeline/voice/assemble.py',
                          ROOT / 'pipeline/voice/assemble_joined.py', ROOT / 'tests/test_cloud_states.py', ROOT / 'scripts/failfirst.py']:
        assert re.search(r'heavylock\.(acquire|held)\(', f.read_text()), f'{f.relative_to(ROOT)} starts heavy work without the heavy lock'
    for n in ('gpu_images.py', 'depth_motion.py'):      # they launch through _hfjob.create: the lock is taken around paidjob.start
        t = (ROOT / 'pipeline/imagery' / n).read_text()
        assert t.count('paidjob.start(') == t.count('with hj.launch_lock(') >= 1, f'pipeline/imagery/{n} launches a paid job without the heavy lock'
    assert "'heavylock.py', 'diskcheck.py'" in (ROOT / 'pipeline/render/cloud_render.py').read_text(), 'the cloud bundle carries what shoot.py imports'
    assert 'tempcap.run(' in (ROOT / 'tests/check_repo.py').read_text(), 'check_repo runs every test under the temp cap'
    assert 'heavylock.acquire' not in (ROOT / 'tests/check_repo.py').read_text(), 'the repo check takes no heavy lock'


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'heavy lock test: all good'); sys.exit(1 if fails else 0)
