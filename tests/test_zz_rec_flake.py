"""THROWAWAY (never merged): run tests/test_cloud_checks.py 20 times in one job, printing each failed run's full output. The job's first process does not reap
orphans, so this one adopts and reaps them (as init does on a real machine) and counts them."""
import ctypes, os, pathlib, subprocess, sys, time
ctypes.CDLL(None).prctl(36, 1, 0, 0, 0)      # PR_SET_CHILD_SUBREAPER
T = pathlib.Path(__file__).resolve().parent
src = (T / 'test_cloud_checks.py').read_text()
old = "    return subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=d, capture_output=True, text=True, check=True).stdout.strip()\n"
assert src.count(old) == 1
src = src.replace(old, "    p = subprocess.run(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd=d, capture_output=True, text=True)\n    if p.returncode: print('GIT FAILED', a, p.stderr, flush=True); p.check_returncode()\n    return p.stdout.strip()\n")
run = T / 'zz_cc_patched.py'; run.write_text(src)
print('pids.max', pathlib.Path('/sys/fs/cgroup/pids.max').read_text().strip() if pathlib.Path('/sys/fs/cgroup/pids.max').exists() else '?', flush=True)
fails = []; total = 0
for i in range(1, 21):
    t0 = time.time()
    with open(T / 'zz_run.txt', 'w') as f: rc = subprocess.run([sys.executable, str(run)], stdout=f, stderr=subprocess.STDOUT, timeout=600).returncode
    time.sleep(2); n = 0
    try:
        while os.waitpid(-1, os.WNOHANG)[0]: n += 1
    except ChildProcessError: pass
    total += n; out = (T / 'zz_run.txt').read_text(errors='replace')
    print(f'===== RUN {i} rc={rc} {time.time() - t0:.0f} s, orphans reaped {n} =====', flush=True)
    if rc: fails.append(i); print('----- FULL OUTPUT -----\n' + out, flush=True)
    else: print(out.strip().splitlines()[-1])
print(f'FLAKE SUMMARY: {20 - len(fails)} of 20 passed; failed runs: {fails}; orphans reaped {total}')
sys.exit(1 if fails else 0)
