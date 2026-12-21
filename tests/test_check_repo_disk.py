"""check_repo.py refuses to start when the disk is short (21 Dec 2026: a full run filled the disk), and says so before running any test."""
import os, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent

def test_refuses_under_the_free_disk_limit():
    r = subprocess.run([sys.executable, str(ROOT / 'tests/check_repo.py')], capture_output=True, text=True, env=dict(os.environ, CHECK_REPO_MIN_FREE_GB='100000000'), timeout=60)
    assert r.returncode != 0 and 'not started' in (r.stdout + r.stderr) and 'GB free' in (r.stdout + r.stderr), (r.stdout + r.stderr)[-300:]

def test_the_limit_is_six_gb():
    sys.path.insert(0, str(ROOT / 'pipeline/render/engine')); import diskcheck; assert diskcheck.MIN_FREE_GB == 6.0
    assert "diskcheck.MIN_FREE_GB" in (ROOT / 'tests/check_repo.py').read_text()

if __name__ == '__main__':
    fails = []
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try: fn()
            except AssertionError as e: fails.append(f'{name}: {e or "assertion failed"}')
    print('\n'.join(fails) if fails else 'check_repo disk test: all good'); sys.exit(1 if fails else 0)
