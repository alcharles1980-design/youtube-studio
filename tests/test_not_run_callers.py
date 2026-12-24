"""A check the holder starts passes the disk floor, and a refused check is 'not run' at every caller, never a FAIL (docs/QUALITY_SYSTEM.md Q12; review 4 N1).
Real code with the tool it calls stubbed to answer 3. Run: python3 tests/test_not_run_callers.py"""
import importlib.util, io, contextlib, os, pathlib, shutil, subprocess, sys, tempfile, types
import textwrap
ROOT = pathlib.Path(__file__).resolve().parent.parent
ENGINE = ROOT / 'pipeline/render/engine'
for x in ('pipeline/qa', 'pipeline/render/engine', 'pipeline/voice', 'scripts'): sys.path.insert(0, str(ROOT / x))
REFUSED = 'PACE: not run. HEAVY LOCK: pace_check: not started: 3.0 GB free on the disk of /tmp, under 6 GB; free disk first'
answer3 = lambda *a, **k: types.SimpleNamespace(returncode=3, stdout='', stderr=REFUSED)


def load(path, name):
    sp = importlib.util.spec_from_file_location(name, ROOT / path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m


def test_the_holders_own_checks_pass_the_disk_floor():
    d = pathlib.Path(tempfile.mkdtemp()); env = {**{k: v for k, v in os.environ.items() if not k.startswith('YS_HEAVY')}, 'YS_HEAVY_LOCK': str(d / 'lock')}
    low = f'import sys; sys.path.insert(0, {str(ENGINE)!r}); import heavylock; heavylock.acquire("a check", min_gb=1e9); print("ran")'      # a floor no disk meets
    try:
        holder = f'import sys, subprocess; sys.path.insert(0, {str(ENGINE)!r}); import heavylock; heavylock.acquire("a render", min_gb=0); sys.exit(subprocess.run([sys.executable, "-c", {low!r}]).returncode)'
        r = subprocess.run([sys.executable, '-c', holder], env=env, capture_output=True, text=True, timeout=60); assert r.returncode == 0 and 'ran' in r.stdout, r.stdout + r.stderr
        r = subprocess.run([sys.executable, '-c', low], env=env, capture_output=True, text=True, timeout=60); assert r.returncode != 0 and 'GB free' in r.stderr, 'a job of its own still meets the floor: ' + r.stdout + r.stderr
    finally: shutil.rmtree(d, ignore_errors=True)


def test_the_holders_children_still_stop_on_a_nearly_full_disk():
    d = pathlib.Path(tempfile.mkdtemp()); env = {**{k: v for k, v in os.environ.items() if not k.startswith('YS_HEAVY')}, 'YS_HEAVY_LOCK': str(d / 'lock')}
    try:
        for free, want in ((1.0, 3), (2.0, 0)):
            low = f'import sys; sys.path.insert(0, {str(ENGINE)!r}); import heavylock; heavylock.diskcheck.free_gb = lambda p: {free}; heavylock.acquire("shoot"); print("ran")'
            holder = f'import sys, subprocess; sys.path.insert(0, {str(ENGINE)!r}); import heavylock; heavylock.acquire("a render", min_gb=0); sys.exit(subprocess.run([sys.executable, "-c", {low!r}]).returncode)'
            r = subprocess.run([sys.executable, '-c', holder], env=env, capture_output=True, text=True, timeout=60)
            assert r.returncode == want, f'{free} GB free: exit {r.returncode}: {r.stdout}{r.stderr}'
            assert ('disk nearly full mid-job' in r.stderr and 'ran' not in r.stdout) if want else 'ran' in r.stdout, r.stdout + r.stderr
    finally: shutil.rmtree(d, ignore_errors=True)


def test_a_reused_pid_is_not_the_holder():
    import heavylock
    keep = os.environ.pop('YS_HEAVY_HELD', None)
    try:
        for pid in (os.getpid(), os.getppid()):
            start = heavylock.stat_of(pid)[2]; rec = dict(pid=pid, start=start, boot=heavylock.boot_id(), name='x')
            assert heavylock.ours(rec) and not heavylock.ours(dict(rec, start=start - 1)), f'pid {pid} with another start time passed as the holder'
        assert 'never set it by hand' in heavylock.__doc__
    finally:
        if keep is not None: os.environ['YS_HEAVY_HELD'] = keep


def test_pictures_pack_and_the_render_gate_say_not_run():
    import pictures_pack as pp, pace_probe, contract_check as cc
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'work').mkdir(); (d / 'out').mkdir(); (d / 'work/probe_5fps.mp4').write_bytes(b'x'); (d / 'out/map.md').write_text('# map\n')
    keep = pp.subprocess
    try:
        pp.subprocess = types.SimpleNamespace(run=answer3)
        with contextlib.redirect_stdout(io.StringIO()): res = pp.pace_into_map(d / 'work', d / 'out')
        line = (d / 'out/map.md').read_text().split('\n')[1]
        assert res['fail'] is None and line.startswith('PACE NOT RUN') and 'FAIL' not in line and 'art-director' not in line, line
        got = []; keep_new, keep_17 = cc.newest_pack, cc.r17_video
        cc.newest_pack, cc.r17_video = (lambda v: d / 'out'), (lambda v: True)
        try: cc.check_pace_overlap(d / 'no-video', lambda lv, msg: got.append((lv, msg)))
        finally: cc.newest_pack, cc.r17_video = keep_new, keep_17
        assert ('FAIL', got[0][1]) == got[0] and got[0][1].startswith('PACE: not run'), got      # the gate still blocks: nothing was measured
    finally: pp.subprocess = keep; shutil.rmtree(d, ignore_errors=True)


def test_opening_check_says_not_run():
    d = pathlib.Path(tempfile.mkdtemp()); env = {**{k: v for k, v in os.environ.items() if not k.startswith('YS_HEAVY')}, 'YS_HEAVY_LOCK': str(d / 'lock')}
    p = subprocess.Popen([sys.executable, '-c', 'import sys, time; sys.path.insert(0, sys.argv[1]); import heavylock; heavylock.acquire("a render", min_gb=0); print("held", flush=True); time.sleep(60)', str(ENGINE)], env=env, stdout=subprocess.PIPE, text=True)
    try:
        assert p.stdout.readline().strip() == 'held'
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/opening_check.py'), str(d / 'v.mp4'), '--holds-only', '--video-dir', str(d)], env=env, capture_output=True, text=True, timeout=60)
        assert r.returncode == 3 and 'OPENING CHECK: not run' in r.stderr, f'{r.returncode}: {r.stderr[-300:]}'
    finally: p.kill(); p.wait(); shutil.rmtree(d, ignore_errors=True)
    oc = load('pipeline/qa/opening_check.py', 'oc_t'); oc.subprocess = types.SimpleNamespace(run=answer3); oc.loudness = lambda v: oc.TARGET; oc.contact_sheet = lambda *a: None
    with contextlib.redirect_stdout(io.StringIO()) as out: rc = oc.main('v.mp4', 'sheet.jpg')
    assert rc == 3 and 'OPENING CHECK: not run' in out.getvalue() and 'OPENING CHECK: FAIL' not in out.getvalue(), (rc, out.getvalue())


def test_review_launch_shows_the_whole_reason():
    rv = load('scripts/review.py', 'rv_t'); rv.run = answer3; said = []
    def die(msg, code=2): said.append(msg); raise SystemExit(code)
    rv.die = die; rv.audits = lambda folder: pathlib.Path('/tmp')
    try: rv.run_tool('pace_opening', ROOT, 'x', '2026-12-22', {'cut': '/tmp/none.mp4'})
    except SystemExit: pass
    assert said and 'did not run' in said[0] and REFUSED in said[0] and 'could not read' not in said[0], said


def test_render_video_says_not_run_for_the_holds():
    src = (ENGINE / 'render_tail.py').read_text(); a = src.rfind('\n', 0, src.index('rc_holds = subprocess.run(')) + 1; b = src.index("    if 'c' in parts:\n        # PILOT_LESSONS 163", a)
    g = dict(subprocess=types.SimpleNamespace(run=answer3), py='p', QA=ENGINE.parents[1] / 'qa', work=pathlib.Path('/w'), video='v', rc=0, made=lambda *a: None)
    sys.path.insert(0, str(ENGINE)); import render_tail
    with contextlib.redirect_stdout(io.StringIO()) as out: exec(textwrap.dedent(src[a:b]), g); print(render_tail.verdict_line(g['rc']))
    assert 'print(render_tail.verdict_line(rc)' in (ENGINE / 'render_video.py').read_text()
    assert g['rc'] == 3 and 'NUMBER HOLDS NOT RUN' in out.getvalue() and 'CHECK DID NOT RUN' in out.getvalue() and 'CHECK FAILED' not in out.getvalue(), out.getvalue()


def test_prefilm_start_names_the_lock():
    src = (ENGINE / 'prefilm.py').read_text(); a = src.index('    if r.returncode:\n        shutil.rmtree(copy'); b = src.index("    log = open(work / 'prefilm.log'", a)
    d = pathlib.Path(tempfile.mkdtemp()); (d / 'prefilm_stills.log').write_text('HEAVY LOCK: render_video: not started: another heavy job is running (a render, pid 7)\n')
    try:
        exec('if 1:\n' + src[a:b], dict(r=types.SimpleNamespace(returncode=1), shutil=shutil, copy=d / 'none', work=d, sys=sys))
        raise AssertionError('did not stop')
    except SystemExit as e: assert 'a render, pid 7' in str(e) and 'building the pages failed' not in str(e), str(e)
    finally: shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'not-run callers test: all good'); sys.exit(1 if fails else 0)
