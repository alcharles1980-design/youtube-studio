"""THROWAWAY (never merged): run tests/test_cloud_checks.py N times in one job, printing each run's full output; adds the two fixture lines first."""
import pathlib, subprocess, sys, time
T = pathlib.Path(__file__).resolve().parent
src = (T / 'test_cloud_checks.py').read_text()
mark = "        (r / '.gitignore').write_text('WORK/\\n__pycache__/\\n'); self.engine()\n"
if "shutil.copytree(ROOT / '.githooks'" not in src:
    assert src.count(mark) == 1
    src = src.replace(mark, mark + "        shutil.copytree(ROOT / '.githooks', r / '.githooks', ignore=skip); (r / 'sessions/costs.csv').write_text('utc,branch,project,service,what,est_usd,actual_usd,approved_by\\n')\n")
run = T / 'zz_cc_patched.py'; run.write_text(src)
fails = []
for i in range(1, 21):
    t0 = time.time(); p = subprocess.run([sys.executable, str(run)], capture_output=True, text=True, timeout=600)
    print(f'===== RUN {i} rc={p.returncode} {time.time() - t0:.0f} s =====', flush=True)
    if p.returncode: fails.append(i); print('----- FULL OUTPUT -----\n' + p.stdout + '\n----- STDERR -----\n' + p.stderr, flush=True)
    else: print(p.stdout.strip().splitlines()[-1])
print(f'FLAKE SUMMARY: {20 - len(fails)} of 20 passed; failed runs: {fails}')
sys.exit(1 if fails else 0)
