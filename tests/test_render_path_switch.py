"""render_video.py --path local|cloud (PILOT_LESSONS 209): the full render's default is cloud, a bad value or cloud without --chunks refuses before anything is touched, and cloud never films locally by itself.
Run: python3 tests/test_render_path_switch.py"""
import os as _os, tempfile as _tf; _os.environ.setdefault('YS_WORK_REGISTRY', _tf.mkdtemp() + '/reg.txt')      # a test never writes the real registry of work folders
import json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
RV = str(ROOT / 'pipeline/render/engine/render_video.py')

def run(*a, env=None):      # paid jobs are OFF in every call here: nothing in this file can ever launch a job
    return subprocess.run([sys.executable, RV, *a], capture_output=True, text=True, cwd=ROOT, env=dict(_os.environ, YS_PAID_JOBS='off', **(env or {})))

def test_default_path_is_cloud_in_engine_json():
    assert json.loads((ROOT / 'ops/engine.json').read_text())['default_path'] == 'cloud'

def test_bad_path_refused():
    for a in (['--path', 'bogus'], ['--path'], ['--chunks', '--path=local']):
        r = run('content/x', '/tmp/ys-nowork', *a); assert r.returncode and ('local or cloud' in (r.stdout + r.stderr) or 'two words' in r.stderr), (a, r.stderr[-200:])

def test_path_given_twice_refused():      # cloud review 2, D1: the first --path won, so a retry that appended --path cloud to a --path local command filmed locally
    for a in (['--path', 'cloud', '--path', 'local'], ['--path', 'local', '--path', 'cloud']):
        r = run('content/x', '/tmp/ys-path-twice', *a)
        assert r.returncode != 0 and 'more than once' in (r.stdout + r.stderr), (a, r.stdout + r.stderr)
        assert not pathlib.Path('/tmp/ys-path-twice').exists(), 'nothing is written'


def test_cloud_is_for_the_full_render_only():
    for a in ('--stills', '--opening'):
        r = run('content/x', '/tmp/ys-nowork2', '--path', 'cloud', a); assert r.returncode and 'body chunks of a full render' in (r.stdout + r.stderr), r.stderr[-200:]
    r = run('content/x', '/tmp/ys-nowork3', '--path', 'cloud', '--chunks', '--draft'); assert r.returncode and 'not with --draft' in (r.stdout + r.stderr)

def test_cloud_failure_has_no_fallback_in_the_source():
    t = (ROOT / 'pipeline/render/engine/render_video.py').read_text(); i = t.index("sys.path.insert(0, str(HERE.parent)); import cloud_render"); seg = t[i:t.index("elif CHUNKED:", i)]
    assert 'cloud_render.render_step(' in seg and 'try' not in seg and "'chunks.py'" not in seg and 'shoot.py' not in seg, 'a failed cloud step exits; the cloud branch joins and films nothing here'
    after = t[t.index("if _path == 'cloud':\n    # The tail"):]; cloud = after[:after.index('\nelse:')]
    assert 'cloud_tail.render_step(' in cloud and 'render_tail.finish' not in cloud and 'media_safe' not in cloud, 'the cloud path encodes and checks nothing here'

def test_chunks_refuses_to_film_when_cloud_was_chosen():
    t = (ROOT / 'pipeline/render/engine/chunks.py').read_text(); assert "YS_NO_LOCAL_FILM" in t

if __name__ == '__main__':
    fails = []
    for n, f in sorted(globals().items()):
        if n.startswith('test_') and callable(f):
            try: f()
            except AssertionError as e: fails.append(f'{n}: {e}')
    print('\n'.join(fails) if fails else 'render path switch test: all good'); sys.exit(1 if fails else 0)
