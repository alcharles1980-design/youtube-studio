"""One heavy job at a time, a disk floor, per-test temp caps (rule Q12, PILOT_LESSONS 218): runs the real heavylock.py and tempcap.py in scratch folders and the real entry points against a held lock.
Mutation checks on copies of both guards. Run: python3 tests/test_heavy_lock.py"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
ENGINE = ROOT / 'pipeline/render/engine'
LOCK_SRC = (ENGINE / 'heavylock.py').read_text(); CAP_SRC = (ROOT / 'scripts/tempcap.py').read_text()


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


MUTATIONS = [
    (lock_scenario, LOCK_SRC, 'second job allowed', 'return (True, None) if ours(rec) else (False, rec)', 'return (True, None)'),
    (lock_scenario, LOCK_SRC, 'stale never cleared', "return rec['boot'] != boot_id() or", "return False and"),
    (lock_scenario, LOCK_SRC, 'boot id ignored', "return rec['boot'] != boot_id() or s is None", "return s is None"),
    (lock_scenario, LOCK_SRC, 'disk floor removed', 'if g < min_gb:', 'if False:'),
    (lock_scenario, LOCK_SRC, 'child not recognised', 'def ours(rec):\n', 'def ours(rec):\n    return False\n'),
    (cap_scenario, CAP_SRC, 'cap removed', 'if peak > cap_mb:', 'if False:'),
    (cap_scenario, CAP_SRC, 'temp kept', 'finally: shutil.rmtree(tmp, ignore_errors=True)', 'finally: pass'),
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
        work = d / 'w'; video = ROOT / 'content/2026-12-12-buffett-real-engine'
        # a holder that is NOT this test's ancestor, and no inherited token
        env = clean_env(YS_HEAVY_LOCK=str(d / 'lock'))
        for name, cmd in (('render_video', [ROOT / 'pipeline/render/engine/render_video.py', video, work, '--stills']), ('check_repo', [ROOT / 'tests/check_repo.py']),
                          ('test_cloud_states full', [ROOT / 'tests/test_cloud_states.py'])):
            r = subprocess.run([sys.executable, *map(str, cmd)], capture_output=True, text=True, env=env, timeout=90)
            assert r.returncode != 0 and 'another heavy job is running' in r.stdout + r.stderr, f'{name} did not refuse: ' + (r.stdout + r.stderr)[-400:]
        assert not work.exists(), 'nothing was written before the refusal'
    finally: p.kill(); p.wait(); shutil.rmtree(d, ignore_errors=True)


def test_hf_launch_refuses_while_another_job_holds_the_lock():
    d = scratch(LOCK_SRC); p = holder(d)
    try:
        code = ('import sys; sys.path.insert(0, sys.argv[1]); import _hfjob as hj\n'
                'class Fake:\n    def __getattr__(s, n): raise SystemExit("REACHED THE HUB: " + n)\n'
                'hj.api = Fake(); hj.launch("t", {}, "cpu-upgrade", 60)')
        r = subprocess.run([sys.executable, '-c', code, str(ROOT / 'pipeline/imagery')], capture_output=True, text=True, env=clean_env(YS_HEAVY_LOCK=str(d / 'lock')), timeout=90)
        out = r.stdout + r.stderr; assert r.returncode != 0 and 'another heavy job is running' in out and 'REACHED' not in out, out[-400:]
    finally: p.kill(); p.wait(); shutil.rmtree(d, ignore_errors=True)


def test_every_heavy_entry_point_takes_the_lock():
    launchers = [f for f in (ROOT / 'pipeline').rglob('*.py') if re.search(r'\bapi\.run_job\(', f.read_text(errors='replace'))]
    assert len(launchers) >= 4, launchers
    for f in launchers + [ENGINE / 'render_video.py', ROOT / 'pipeline/qa/pictures_pack.py', ROOT / 'tests/check_repo.py', ROOT / 'tests/test_cloud_states.py']:
        assert re.search(r'heavylock\.(acquire|held)\(', f.read_text()), f'{f.relative_to(ROOT)} starts heavy work without the heavy lock'
    assert 'tempcap.run(' in (ROOT / 'tests/check_repo.py').read_text(), 'check_repo runs every test under the temp cap'


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'heavy lock test: all good'); sys.exit(1 if fails else 0)
