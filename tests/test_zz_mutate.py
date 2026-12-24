"""throw-away mutation run for tests/test_stall.py (never merged): every mutant must make it fail"""
import concurrent.futures, pathlib, re, shutil, subprocess, sys, tempfile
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
        compile(text, f, 'exec')
        (d / f).write_text(text)
        r = subprocess.run([sys.executable, 'tests/test_stall.py'], cwd=d, capture_output=True, timeout=150)
        return None if r.returncode else f'{f}:{n + 1} [{name}] {changed[:110]}'
    except (SyntaxError, subprocess.TimeoutExpired): return None
    finally: shutil.rmtree(d, ignore_errors=True)


if __name__ == '__main__':
    todo = list(mutants())
    assert one(('scripts/stall.py', 0, 'none', (ROOT / 'scripts/stall.py').read_text(), 'unchanged')), 'the unchanged file must pass in the copy'
    with concurrent.futures.ThreadPoolExecutor(8) as pool: left = [x for x in pool.map(one, todo) if x]
    print(f'MUTANTS {len(todo)} SURVIVED {len(left)}'); print('\n'.join(left)); sys.exit(1 if left else 0)
