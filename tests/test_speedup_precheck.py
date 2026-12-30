"""Speed-up item 2 (20 Dec 2026, PILOT_LESSONS 118): precheck.py gives one PASS / FAIL table, writes an UNTRACKED stamp only on a clean PASS; review.py launch refuses without a stamp that matches
the video as committed now; --skip-precheck needs a reason and is logged (launch record and gate_log row)."""
import json, os, pathlib, subprocess, sys, tempfile
T = pathlib.Path(__file__).resolve().parent; R = T.parent
sys.path.insert(0, str(R / 'scripts')); sys.path.insert(0, str(T))
import precheck

def git(cwd, *a): return subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=cwd, capture_output=True, text=True)

def test_stamp_matches_committed_content(monkeypatch=None):
    import pytest; mp = pytest.MonkeyPatch()
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); (d / 'content/v').mkdir(parents=True); v = d / 'content/v'
        (v / 'script.md').write_text('a\n'); (v / 'status.md').write_text('s\n'); git(d, 'init', '-q'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'x')
        mp.setattr(precheck, 'ROOT', d); mp.setenv('YS_PRECHECK_DIR', str(d / 'stamps'))
        ok, why = precheck.stamp_ok(v, 'cold'); assert not ok and 'precheck.py content/v --stage script' in why
        h = precheck.video_hash(v); f = precheck.stamp_path(v, 'script'); f.parent.mkdir(); f.write_text(json.dumps(dict(result='PASS', hash=h, head='abc', when='now')))
        assert precheck.stamp_ok(v, 'cold')[0] and precheck.stamp_ok(v, 'fact')[0] and precheck.stamp_ok(v, 'compliance')[0]
        assert not precheck.stamp_ok(v, 'pictures')[0]                      # a script stamp does not cover a pictures review
        (v / 'status.md').write_text('changed\n'); git(d, 'commit', '-qam', 'status'); assert precheck.stamp_ok(v, 'cold')[0]       # notes do not invalidate it
        (v / 'script.md').write_text('b\n'); git(d, 'commit', '-qam', 'script'); assert not precheck.stamp_ok(v, 'cold')[0]       # a script change does
        f.write_text(json.dumps(dict(result='FAIL', hash=precheck.video_hash(v)))); assert not precheck.stamp_ok(v, 'cold')[0]
        pf = precheck.stamp_path(v, 'pictures'); pf.write_text(json.dumps(dict(result='PASS', hash=precheck.video_hash(v)))); assert precheck.stamp_ok(v, 'cold')[0] and precheck.stamp_ok(v, 'opening')[0]
    mp.undo()

def test_ai_tells_rule():
    assert precheck.ai_tells_ok('KNOWN-WRONG WORDING BROUGHT BACK (x)\n') and precheck.ai_tells_ok('R10 FRAGMENTS (a)\n\nFILLER\n')
    assert not precheck.ai_tells_ok('R10 FRAGMENTS (a)\n   … 3.\n\nFILLER\n') and not precheck.ai_tells_ok('KNOWN-WRONG WORDING BROUGHT BACK (x)\n  [F9] bad: He said\n')

def test_table_runs_and_writes_no_tracked_file():
    from review_fixture import Scratch
    S = Scratch(); c = S.c
    try:
        r = subprocess.run([sys.executable, 'scripts/precheck.py', 'content/x', '--stage', 'script'], cwd=S.S, capture_output=True, text=True, env=dict(os.environ, YS_PRECHECK_DIR=str(S.tmp / 'stamps')))
        assert 'PRECHECK x, stage script' in r.stdout and 'ai_tells' in r.stdout and 'contract script' in r.stdout, r.stdout + r.stderr
        assert [l for l in git(S.S, 'status', '--porcelain').stdout.splitlines() if '__pycache__' not in l] == [], 'precheck wrote a tracked or unignored file'
        verdict = [l for l in r.stdout.splitlines() if l.startswith(('PASS', 'FAIL'))][-1]
        assert (r.returncode == 0) == verdict.startswith('PASS')
        # review.py launch: refused without a stamp, goes with an escape that is logged
        r = S.rv('launch', 'cold', 'content/x', '--draft', '1', precheck=True); assert r.returncode == 2 and 'precheck' in r.stderr.lower(), r.stderr[-300:]
        r = S.rv('launch', 'cold', 'content/x', '--draft', '1', '--skip-precheck', 'short', precheck=True); assert r.returncode == 2 and '15+' in r.stderr
        r = S.rv('launch', 'cold', 'content/x', '--draft', '1', '--skip-precheck', 'scratch test: no checks wanted here', precheck=True)
        assert r.returncode == 0 and 'SKIPPED by --skip-precheck' in r.stdout, r.stderr[-300:]
        assert 'precheck: SKIPPED' in (S.S / 'evals/gate_log.csv').read_text() and 'SKIPPED' in S.rec('cold')['precheck']
        # a stamp for the committed video (written the way precheck.py writes it) lets the next launch through without the flag
        code = "import sys, json; sys.path.insert(0, 'scripts'); import precheck, pathlib; v = pathlib.Path('content/x').resolve(); f = precheck.stamp_path(v, 'script'); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(dict(result='PASS', hash=precheck.video_hash(v), head='x', when='t')))"
        env = dict(os.environ, YS_PRECHECK_DIR=str(S.tmp / 'stamps')); env.pop('YS_TEST_NO_PRECHECK', None)
        assert subprocess.run([sys.executable, '-c', code], cwd=S.S, env=env).returncode == 0
        r = subprocess.run([sys.executable, 'scripts/review.py', 'launch', 'cold', 'content/x', '--draft', '2', '--relaunch'], cwd=S.S, capture_output=True, text=True, env=env)
        assert r.returncode == 0 and 'PRECHECK: precheck script PASS' in r.stdout, (r.stdout + r.stderr)[-400:]
    finally:
        import shutil; shutil.rmtree(S.tmp, ignore_errors=True)

def test_skip_reason_is_held_to_the_real_result():
    """P118: the last precheck's real result is stored beside a skip reason, and a reason claiming a pass is refused when that result is not a PASS."""
    from review_fixture import Scratch
    S = Scratch()
    try:
        env = dict(os.environ, YS_PRECHECK_DIR=str(S.tmp / 'stamps')); env.pop('YS_TEST_NO_PRECHECK', None)
        def run(script, *a): return subprocess.run([sys.executable, f'scripts/{script}', *a], cwd=S.S, capture_output=True, text=True, env=env)
        def skip(reason, *more): return run('review.py', 'launch', 'cold', 'content/x', '--draft', '1', '--skip-precheck', reason, *more)
        claims = ('the precheck just ran 0 FAIL today', 'precheck passed, going ahead', 'the precheck is a PASS here', 'all clean, checked by hand', 'the checks are green now')
        for c in claims:
            r = skip(c); assert r.returncode == 2 and 'no precheck of this version on record' in r.stderr, (c, r.stdout[-300:] + r.stderr[-300:])
        assert not (S.S / 'evals/gate_log.csv').read_text().count('LAUNCHED')
        r = run('precheck.py', 'content/x', '--stage', 'script'); assert r.returncode == 1, r.stdout + r.stderr      # the scratch video fails some checks
        r = skip(claims[0]); assert r.returncode == 2 and 'script FAIL' in r.stderr and 'FAIL of' in r.stderr, r.stderr[-300:]
        r = skip('the precheck did not pass; the reviewer is wanted anyway'); assert r.returncode == 0, r.stderr[-400:]
        row = (S.S / 'evals/gate_log.csv').read_text().strip().splitlines()[-1]; rec = S.rec('cold')['precheck']
        head = subprocess.run(['git', 'log', '--format=%h', '--abbrev=8', '-2'], cwd=S.S, capture_output=True, text=True).stdout.split()[1]
        for text in (row, rec): assert 'last precheck: script FAIL' in text and head in text and 'wanted anyway' in text, text
        # a PASS on record for this exact version lets a reason say so
        code = "import sys, json; sys.path.insert(0, 'scripts'); import precheck, pathlib; v = pathlib.Path('content/x').resolve(); precheck.last_path(v, 'script').write_text(json.dumps(dict(stage='script', result='PASS', fails=0, total=6, hash=precheck.video_hash(v), head='abc', when='t', ts=9e9)))"
        assert subprocess.run([sys.executable, '-c', code], cwd=S.S, env=env).returncode == 0
        r = skip(claims[0], '--relaunch'); assert r.returncode == 0 and 'script PASS, 0 FAIL of 6' in r.stdout, r.stderr[-400:]
    finally:
        import shutil; shutil.rmtree(S.tmp, ignore_errors=True)

if __name__ == '__main__':
    import pytest; sys.exit(pytest.main([__file__, '-q']))
