"""What the three test files of the cloud gate share (test_guard_edits.py, test_cloud_job.py, test_cloud_gate.py). Not a test file."""
import atexit, contextlib, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline')); sys.path.insert(0, str(ROOT / 'scripts'))
import cloud_checks as cc

FAILS = []


def expect(c, m):
    if not c: FAILS.append(m)


def refused(fn, *a):
    try: fn(*a)
    except cc.NoVerdict as e: return str(e)
    return ''


def git(d, *a):
    return subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()


def tmp(prefix):
    d = pathlib.Path(tempfile.mkdtemp(prefix=prefix)); atexit.register(shutil.rmtree, d, True); return d


@contextlib.contextmanager
def patched(obj, **kv):
    old = {k: getattr(obj, k) for k in kv}
    for k, v in kv.items(): setattr(obj, k, v)
    try: yield
    finally:
        for k, v in old.items(): setattr(obj, k, v)


def main(tests, what):
    """run every test of a file in its order; one failing test is the answer, and the guard table runs these files once per edit (25 Dec 2026: the slowest job took 29.5 min)"""
    for n, f in list(tests.items()):
        if n.startswith('test_') and callable(f):
            before = len(FAILS)
            try: f()
            except (Exception, SystemExit) as e: FAILS.append(f'{n} broke: {type(e).__name__}: {str(e)[:300]}')
            FAILS[before:] = [f'{n}: {x}' for x in FAILS[before:]]
            if FAILS: break
    print('FAIL ' + '\nFAIL '.join(FAILS) if FAILS else f'ok: {what}')
    sys.exit(1 if FAILS else 0)
