"""throw-away mutation run for tests/test_stall.py (never merged): every mutant must make it fail"""
import concurrent.futures, pathlib, re, shutil, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parents[1]
FILES = ['scripts/stall.py', 'scripts/step_beat.py']
RULES = [('gt', r' > ', ' < '), ('lt', r' < ', ' > '), ('and', r' and ', ' or '), ('or', r' or ', ' and '), ('not', r'\bnot (?!in\b)', ''),
         ('report', r'out\.append\(', '(lambda *a: None)('), ('if', r'^(\s*(?:el)?if )(.+?)(:(?:\s|$))', r'\1False\3')]


def mutants():
    for f in FILES:
        lines = (ROOT / f).read_text().split('\n'); doc = False
        for n, line in enumerate(lines):
            quotes = line.count('"' * 3)
            if doc or quotes or not line.strip() or line.strip().startswith('#') or line.startswith('if __name__'):
                doc ^= bool(quotes % 2); continue
            for name, pat, new in RULES:
                changed = re.sub(pat, new, line, count=1)
                if changed != line: yield f, n, name, '\n'.join(lines[:n] + [changed] + lines[n + 1:]), changed.strip()


def one(m):
    f, n, name, text, changed = m
    d = pathlib.Path(tempfile.mkdtemp(prefix='mut_'))
    try:
        for part in ('scripts', 'pipeline', 'tests', 'ops', 'docs', '.github'): shutil.copytree(ROOT / part, d / part, ignore=shutil.ignore_patterns('*.mp4', '*.wav', '__pycache__'))
        for g in (['init', '-q'], ['remote', 'add', 'origin', 'https://github.com/o/r']): subprocess.run(['git', *g], cwd=d, check=True)
        compile(text, f, 'exec')
        (d / f).write_text(text)
        t = d / 'tests/test_stall.py'; src = t.read_text(); old = 'except Exception as e: fails.append('
        assert src.count(old) == 1; t.write_text(src.replace(old, 'except Exception as e: sys.exit(1); fails.append('))      # first failure kills the mutant
        r = subprocess.run([sys.executable, 'tests/test_stall.py'], cwd=d, capture_output=True, timeout=60)
        if name == 'none' and r.returncode: print(r.stdout.decode(errors='replace')[-2000:])
        return None if r.returncode else f'{f}:{n + 1} [{name}] {changed[:110]}'
    except (SyntaxError, subprocess.TimeoutExpired): return None
    finally: shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    part = int(pathlib.Path(__file__).stem[-1]); todo = list(mutants())[part::3]; t0 = time.time(); left = []
    assert one(('scripts/stall.py', 0, 'none', (ROOT / 'scripts/stall.py').read_text(), 'unchanged')), 'the unchanged file must pass in the copy'
    def judged(m): return 'NOT RUN ' + f'{m[0]}:{m[1] + 1} [{m[2]}] {m[4][:110]}' if time.time() - t0 > 850 else one(m)
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        for n, x in enumerate(pool.map(judged, todo)):
            if x: left.append(x); print(x, flush=True)
            if not n % 20: print(f'... {n}/{len(todo)} at {time.time() - t0:.0f} s', flush=True)
    print(f'PART {part}: MUTANTS {len(todo)} SURVIVED {len(left)}'); sys.exit(1 if left else 0)
