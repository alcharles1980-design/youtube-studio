"""prefilm.py films chunks in parallel, each shoot taking the heavy lock: the pre-film holds it first, so its own shoots pass (docs/QUALITY_SYSTEM.md Q12).
The real film() runs; only the chunk plan and the shoot are stand-ins. Run: python3 tests/test_heavy_prefilm.py"""
import os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
ENGINE = ROOT / 'pipeline/render/engine'
CODE = """
import subprocess, sys
engine, work, copy = sys.argv[1:]
sys.path.insert(0, engine)
import chunks, prefilm
shoot = ('import sys, time; sys.path.insert(0, sys.argv[1]); import heavylock; heavylock.acquire("shoot", min_gb=0); time.sleep(1.5); open(sys.argv[2], "w").close()')
chunks.chunk_plan = lambda page: [dict(i=i, key=f'k{i}') for i in range(2)]
chunks.film_workers = lambda: 2
chunks.film_chunk = lambda page, cache, c: subprocess.run([sys.executable, '-c', shoot, engine, str(cache / f"{c['key']}.mp4")], check=True)
prefilm.film(copy, work)
"""


def test_the_parallel_shoots_of_a_prefilm_do_not_refuse_each_other():
    d = pathlib.Path(tempfile.mkdtemp())
    try:
        (d / 'copy').mkdir(); (d / 'work').mkdir()
        env = {**{k: v for k, v in os.environ.items() if not k.startswith('YS_HEAVY')}, 'YS_HEAVY_LOCK': str(d / 'lock')}
        r = subprocess.run([sys.executable, '-c', CODE, str(ENGINE), str(d / 'work'), str(d / 'copy')], env=env, capture_output=True, text=True, timeout=90)
        out = r.stdout + r.stderr
        assert r.returncode == 0 and 'PREFILM DONE' in out and len(list((d / 'work/chunks').glob('*.mp4'))) == 2, out[-600:]
        assert not (d / 'lock').exists(), 'the lock is released at the end'
    finally: shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    try: test_the_parallel_shoots_of_a_prefilm_do_not_refuse_each_other()
    except AssertionError as e: print(f'test_the_parallel_shoots_of_a_prefilm_do_not_refuse_each_other: {e}'); sys.exit(1)
    print('heavy prefilm test: all good')
