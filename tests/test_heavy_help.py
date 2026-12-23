"""Help, usage and export_video's text-only index take no heavy lock: nothing is decoded (docs/QUALITY_SYSTEM.md Q12). Real scripts, lock held by another process.
Run: python3 tests/test_heavy_help.py"""
import os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = ('pipeline/qa/review_pack.py', 'pipeline/qa/motion_check.py', 'pipeline/qa/opening_check.py', 'pipeline/qa/pace_check.py', 'scripts/preview.py', 'scripts/export_video.py')


def test_help_and_usage_and_index_pass_a_held_lock():
    d = pathlib.Path(tempfile.mkdtemp()); env = {**{k: v for k, v in os.environ.items() if not k.startswith('YS_HEAVY')}, 'YS_HEAVY_LOCK': str(d / 'lock'), 'PYTHONDONTWRITEBYTECODE': '1'}
    p = subprocess.Popen([sys.executable, '-c', 'import sys, time; sys.path.insert(0, sys.argv[1]); import heavylock; heavylock.acquire("a render", min_gb=0); print("held", flush=True); time.sleep(120)', str(ROOT / 'pipeline/render/engine')], env=env, stdout=subprocess.PIPE, text=True)
    try:
        assert p.stdout.readline().strip() == 'held'
        for f in TOOLS:
            for args in ((), ('--help',)):
                r = subprocess.run([sys.executable, str(ROOT / f), *args], capture_output=True, text=True, env=env, timeout=60, cwd=d)
                assert 'HEAVY LOCK' not in r.stdout + r.stderr, f'{f} {args}: ' + (r.stdout + r.stderr)[-300:]
        # `index` writes content/INDEX.md: run it in a copy of the script's tree, never here
        for x in ('scripts', 'pipeline'): shutil.copytree(ROOT / x, d / x, ignore=shutil.ignore_patterns('__pycache__'))
        (d / 'content').mkdir()
        r = subprocess.run([sys.executable, str(d / 'scripts/export_video.py'), 'index'], capture_output=True, text=True, env=env, timeout=60, cwd=d)
        assert r.returncode == 0 and (d / 'content/INDEX.md').is_file(), 'export_video index: ' + (r.stdout + r.stderr)[-400:]
    finally: p.kill(); p.wait(); shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    try: test_help_and_usage_and_index_pass_a_held_lock()
    except AssertionError as e: print(f'test_help_and_usage_and_index_pass_a_held_lock: {e}'); sys.exit(1)
    print('heavy help test: all good')
