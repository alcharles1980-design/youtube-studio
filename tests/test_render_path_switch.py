"""render_video.py --path local|cloud (PILOT_LESSONS 209): the default is local, a bad value or cloud without --chunks refuses before anything is touched, and cloud never films locally by itself.
Run: python3 tests/test_render_path_switch.py"""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')      # a test never writes the real registry of work folders
import json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
RV = str(ROOT / 'pipeline/render/engine/render_video.py')

def run(*a, env=None): return subprocess.run([sys.executable, RV, *a], capture_output=True, text=True, cwd=ROOT, env=dict(_os.environ, YS_CLOUD_EXPERIMENTAL='1', **(env or {})))

def run_off(*a):
    e = {k: v for k, v in _os.environ.items() if k != 'YS_CLOUD_EXPERIMENTAL'}; return subprocess.run([sys.executable, RV, *a], capture_output=True, text=True, cwd=ROOT, env=e)

def test_default_path_is_local_in_engine_json():
    assert json.loads((ROOT / 'ops/engine.json').read_text())['default_path'] == 'local'

def test_bad_path_refused():
    r = run('content/x', '/tmp/ys-nowork', '--path', 'bogus'); assert r.returncode and 'local or cloud' in (r.stdout + r.stderr), r.stderr[-200:]

def test_cloud_needs_chunks_and_not_draft():
    r = run('content/x', '/tmp/ys-nowork2', '--path', 'cloud'); assert r.returncode and '--chunks' in (r.stdout + r.stderr), r.stderr[-200:]
    r = run('content/x', '/tmp/ys-nowork3', '--path', 'cloud', '--chunks', '--draft'); assert r.returncode and 'not with --draft' in (r.stdout + r.stderr)

def test_cloud_path_is_switched_off_without_the_env():          # step A, 21 Dec 2026
    r = run_off('content/x', '/tmp/ys-nowork4', '--path', 'cloud', '--chunks'); assert r.returncode and 'cloud path disabled until the minimal rewrite passes review' in (r.stdout + r.stderr), (r.stdout + r.stderr)[-300:]
    e = {k: v for k, v in _os.environ.items() if k != 'YS_CLOUD_EXPERIMENTAL'}
    for cmd in (['run', 'x', 'y'], ['status', '--run', 'x'], ['smoke']):
        r = subprocess.run([sys.executable, str(ROOT / 'pipeline/render/cloud_render.py'), *cmd], capture_output=True, text=True, cwd=ROOT, env=e)
        assert r.returncode and 'cloud path disabled' in (r.stdout + r.stderr), (cmd, (r.stdout + r.stderr)[-200:])

def test_cloud_failure_has_no_fallback_in_the_source():
    t = (ROOT / 'pipeline/render/engine/render_video.py').read_text(); i = t.index("if _path == 'cloud':\n        sys.path"); seg = t[i:i + 1600]
    assert 'sys.exit' in seg and 'YS_NO_LOCAL_FILM' in seg and seg.index('sys.exit') < seg.index("run(py, HERE / 'chunks.py'"), 'a failed cloud step must exit before the local chunks step'

def test_chunks_refuses_to_film_when_cloud_was_chosen():
    t = (ROOT / 'pipeline/render/engine/chunks.py').read_text(); assert "YS_NO_LOCAL_FILM" in t

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'render path switch test: all good'); sys.exit(1 if fails else 0)
