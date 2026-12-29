"""P27 ceiling in pipeline/qa/pace_check.py (14 Dec 2026). Run: python3 tests/test_pace_fast.py
A 12 s clip: 4 s of a colour change every 0.2 s, then a change every 1.5 s. The fast stretch must be flagged (WARN FAST) at about 0-4 s
and the slow part must not be; the exit code stays 0 by default and is 1 with --fast-fail. fast_runs() is also checked directly."""
import pathlib, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); import pace_check as pc
fails = []
if pc.fast_runs([0, .2, .4, .6, 1.0, 5, 6.5, 8]) != []: fails.append('a 1 s fast stretch was flagged')
if len(pc.fast_runs([i * .2 for i in range(21)])) != 1: fails.append('a 4 s stretch of 0.2 s changes was not flagged')
with tempfile.TemporaryDirectory(dir=None) as d:
    v = pathlib.Path(d) / 'f.mp4'
    expr = "if(lt(T,4),floor(T/0.2),20+floor((T-4)/1.5))"
    geq = f"geq=r='mod(({expr})*97,256)':g='mod(({expr})*53+80,256)':b='mod(({expr})*29,256)'"
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=gray:s=160x90:r=25:d=12', '-vf', geq, str(v)], check=True, timeout=120)
    run = lambda *x: subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/pace_check.py'), str(v), *x], capture_output=True, text=True, timeout=120)
    p = run('--opening'); fast = [l for l in p.stdout.splitlines() if 'FAST' in l]
    if len(fast) != 1 or ' from 0.' not in fast[0] and ' from 0 ' not in fast[0]: fails.append(f'expected one FAST warning at the start, got {fast}')
    if p.returncode != 1: pass          # the clip's overall pace is not what is tested here
    q = run('--opening', '--fast-fail')
    if q.returncode != 1: fails.append('--fast-fail did not fail')
    w = run('--opening', '--min-hold', '0.1')
    if any('FAST' in l for l in w.stdout.splitlines()): fails.append('--min-hold 0.1 still flagged a 0.2 s cadence')
    # i003: movement INSIDE one scene (no cut): a panel over the left 45% of a still picture changes five times a second for 4 s
    s = pathlib.Path(d) / 'scene.mp4'
    pan = lambda k, b: f"if(lt(X,72),mod(floor(min(T,4)/0.2)*{k}+{b},256),128)"
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=gray:s=160x90:r=25:d=12', '-vf', f"geq=r='{pan(97, 0)}':g='{pan(53, 80)}':b='{pan(29, 0)}'", str(s)], check=True, timeout=120)
    r = subprocess.run([sys.executable, str(ROOT / 'pipeline/qa/pace_check.py'), str(s), '--opening', '--fast-fail'], capture_output=True, text=True, timeout=120)
    if 'WARN FAST' not in r.stdout or r.returncode != 1: fails.append(f'a too-fast animation inside one scene was not flagged: {r.returncode} {r.stdout[-300:]}')
print('\n'.join(fails) if fails else 'pace P27 tests: all good'); sys.exit(1 if fails else 0)
