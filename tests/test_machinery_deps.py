"""Dependency guard (setup review, 14 Dec 2026): main went red because the tests used ffmpeg, numpy and soundfile that the CI runner did
not have. Every third-party import in tests/ and in the tools the tests run must be listed in requirements-tests.txt, and every
program they call (ffmpeg, ffprobe, jq ...) must be installed by the ci_setup line of .agent-team.yaml.
Run: python3 tests/test_machinery_deps.py   (tests/check_repo.py runs it with every other tests/test_*.py)"""
import ast, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PIP = {'yaml': 'pyyaml', 'PIL': 'pillow', 'cv2': 'opencv-python', 'sklearn': 'scikit-learn', 'bs4': 'beautifulsoup4', 'dotenv': 'python-dotenv'}
# program -> the apt package that provides it (ubuntu runner)
PROGRAMS = {'ffmpeg': 'ffmpeg', 'ffprobe': 'ffmpeg', 'jq': 'jq', 'sox': 'sox', 'magick': 'imagemagick', 'convert': 'imagemagick',
            'tesseract': 'tesseract-ocr', 'pdftotext': 'poppler-utils', 'pdftoppm': 'poppler-utils', 'espeak-ng': 'espeak-ng', 'espeak': 'espeak'}
norm = lambda n: re.sub(r'[-_.]+', '-', n).lower()
rel = lambda f: str(f.relative_to(ROOT)) if ROOT in f.parents else str(f)


def repo_py():
    return [p for p in ROOT.rglob('*.py') if '.git' not in p.parts]


def closure(seeds):
    """Every repo .py file a seed imports or names in a string (subprocess calls name the tool they run). Files outside the repo are ignored."""
    mods = {}
    for p in repo_py(): mods.setdefault(p.stem, []).append(p.resolve())
    seen, todo = set(), [s.resolve() for s in seeds]
    while todo:
        f = todo.pop()
        if f in seen or not f.is_file(): continue
        seen.add(f)
        try: src = f.read_text()
        except OSError: continue
        # Names in strings count only in the tests themselves (they run tools by name); tools name other files in prose and
        # lists they only read, so inside a tool only imports count. In check_repo.py only the lines that run something count.
        if f.parent.name == 'tests':
            text = '\n'.join(l for l in src.splitlines() if f.name != 'check_repo.py' or re.search(r'subprocess|runpy|for tool in|for t_ in', l))
            for m in re.finditer(r"""['"]([\w./\-]+\.py)['"]""", text):
                for cand in (ROOT / m.group(1), f.parent / m.group(1)):
                    if cand.is_file() and ROOT in cand.resolve().parents: todo.append(cand.resolve())
        try: tree = ast.parse(src)
        except SyntaxError: continue
        for n in ast.walk(tree):
            for name in imported(n): todo.extend(mods.get(name, []))
    return seen


def imported(n):
    if isinstance(n, ast.Import): return [a.name.split('.')[0] for a in n.names]
    if isinstance(n, ast.ImportFrom) and n.module and not n.level: return [n.module.split('.')[0]]
    return []


def third_party(files, local):
    """{import name: [files]} for imports that are neither standard library nor this repo's, ignoring ones guarded by try/except ImportError."""
    std = set(sys.stdlib_module_names) | {'__future__'}
    found = {}
    for f in files:
        try: tree = ast.parse(f.read_text())
        except (OSError, SyntaxError): continue
        guarded = set()
        for t in ast.walk(tree):
            if isinstance(t, ast.Try) and any(h.type is not None and re.search(r'ImportError|ModuleNotFoundError', ast.dump(h.type)) for h in t.handlers):
                guarded.update(id(n) for n in ast.walk(t))
        for n in ast.walk(tree):
            if id(n) in guarded: continue
            for name in imported(n):
                if name not in std and name not in local: found.setdefault(name, []).append(rel(f))
    return found


def programs_called(files):
    found = {}
    for f in files:
        try: src = f.read_text()
        except OSError: continue
        for prog in PROGRAMS:
            if re.search(r"""\[\s*['"]%s['"]\s*,""" % re.escape(prog), src) or re.search(r"""['"]%s\s+-""" % re.escape(prog), src):
                found.setdefault(prog, []).append(rel(f))
    return found


def problems(files, req_text, ci_setup, local):
    out = []
    listed = {norm(re.split(r'[<>=!~\[;# ]', l.strip(), maxsplit=1)[0]) for l in req_text.splitlines() if l.strip() and not l.strip().startswith(('#', '-'))}
    for name, where in sorted(third_party(files, local).items()):
        if norm(PIP.get(name, name)) not in listed:
            out.append(f'third-party import "{name}" ({where[0]}) is not in requirements-tests.txt: add "{PIP.get(name, name)}" (CI installs only that file)')
    for prog, where in sorted(programs_called(files).items()):
        if not re.search(r'(?<![\w-])%s(?![\w-])' % re.escape(PROGRAMS[prog]), ci_setup):
            out.append(f'program "{prog}" is called by {where[0]} but ci_setup in .agent-team.yaml does not install {PROGRAMS[prog]}: add it to the apt-get line')
    return out


def real():
    import yaml
    seeds = sorted((ROOT / 'tests').glob('*.py'))
    ci = (yaml.safe_load((ROOT / '.agent-team.yaml').read_text()) or {}).get('ci_setup', '') or ''
    req = (ROOT / 'requirements-tests.txt').read_text()
    for m in re.finditer(r'^-r\s+(\S+)', req, re.M): req += '\n' + (ROOT / m.group(1)).read_text()     # "-r other.txt" pulls its lines in
    local = {p.stem for p in repo_py()} | {p.parent.name for p in repo_py() if p.name == '__init__.py'}
    return problems(closure(seeds), req, ci, local)


def selftest():
    """The guard itself: a fake tool with an unlisted import and an uninstalled program must be caught; listed / guarded ones must pass."""
    import tempfile
    bad = []
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / 'x.py'
        f.write_text("import os, fancylib, yaml\nimport subprocess\nsubprocess.run(['ffmpeg', '-i', 'a'])\ntry:\n    import optlib\nexcept ImportError:\n    pass\n")
        got = problems([f], 'pyyaml>=6\n', 'sudo apt-get install -y jq', set())
        if not any('"fancylib"' in g for g in got): bad.append('selftest: an unlisted import was not caught')
        if not any('"ffmpeg"' in g for g in got): bad.append('selftest: an uninstalled program was not caught')
        if any('optlib' in g or '"yaml"' in g or '"os"' in g for g in got): bad.append(f'selftest: false positive {got}')
        if problems([f], 'pyyaml\nFancyLib>=1\n', 'apt-get install -y -qq ffmpeg', set()): bad.append('selftest: a fully listed tool still failed')
    return bad


if __name__ == '__main__':
    fails = selftest() + real()
    print('\n'.join(fails) if fails else 'dependency guard: every third-party import and program the tests use is installed by CI')
    sys.exit(1 if fails else 0)
