"""Dependency guard (setup review, 14 Dec 2026): main went red because the tests used ffmpeg, numpy and soundfile that the CI runner did
not have. Every third-party import in tests/ and in the tools the tests run must be listed in requirements-tests.txt, and every
program they call (ffmpeg, ffprobe, jq ...) must be installed by the ci_setup line of .agent-team.yaml.
An import made INSIDE a function that no test reaches may be listed in tests/optional_imports.txt ("<module> <file> <one-line reason>"); a
top-level import, or an import a test reaches, must be in requirements-tests.txt. A top-level import may be listed ONLY for a file outside tests/,
scripts/ and pipeline/ (a skill script no test runs).
Run: python3 tests/test_machinery_deps.py   (tests/check_repo.py runs it with every other tests/test_*.py)"""
import ast, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PIP = {'yaml': 'pyyaml', 'PIL': 'pillow', 'cv2': 'opencv-python-headless', 'sklearn': 'scikit-learn', 'bs4': 'beautifulsoup4', 'dotenv': 'python-dotenv'}
# program -> the apt package that provides it (ubuntu runner)
PROGRAMS = {'ffmpeg': 'ffmpeg', 'ffprobe': 'ffmpeg', 'jq': 'jq', 'sox': 'sox', 'magick': 'imagemagick', 'convert': 'imagemagick',
            'tesseract': 'tesseract-ocr', 'pdftotext': 'poppler-utils', 'pdftoppm': 'poppler-utils', 'espeak-ng': 'espeak-ng', 'espeak': 'espeak'}
norm = lambda n: re.sub(r'[-_.]+', '-', n).lower()
rel = lambda f: str(f.relative_to(ROOT)) if ROOT in f.parents else str(f)


def _held():
    """The paths git holds (tracked, or new and not ignored), or None when ROOT is not a git work copy (a test fixture): then every file counts.
    A git-ignored local script (a trial under content/<video>/voice/, a scratch folder) is never judged (15 Dec 2026)."""
    import subprocess
    r = subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True)
    return {l for l in r.stdout.split('\n') if l} if r.returncode == 0 else None


def repo_py():
    held = _held()
    return [p for p in ROOT.rglob('*.py') if '.git' not in p.parts and (held is None or str(p.relative_to(ROOT)) in held)]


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
    """{import name: [(file, inside_a_function)]} for imports that are neither standard library nor this repo's, ignoring ones guarded by try/except ImportError."""
    std = set(sys.stdlib_module_names) | {'__future__'}
    found = {}
    for f in files:
        try: tree = ast.parse(f.read_text())
        except (OSError, SyntaxError): continue
        guarded, infunc = set(), set()
        for t in ast.walk(tree):
            if isinstance(t, ast.Try) and any(h.type is not None and re.search(r'ImportError|ModuleNotFoundError', ast.dump(h.type)) for h in t.handlers):
                guarded.update(id(n) for n in ast.walk(t))
            if isinstance(t, (ast.FunctionDef, ast.AsyncFunctionDef)): infunc.update(id(n) for n in ast.walk(t))
        for n in ast.walk(tree):
            if id(n) in guarded: continue
            for name in imported(n):
                if name not in std and name not in local: found.setdefault(name, []).append((rel(f), id(n) in infunc))
    return found


def optional_list(text):
    """-> ({(module, file): reason}, [problems with the list itself])"""
    out, bad = {}, []
    for l in text.splitlines():
        if not l.strip() or l.lstrip().startswith('#'): continue
        parts = l.split(None, 2)
        if len(parts) < 3 or not parts[2].strip(): bad.append(f'tests/optional_imports.txt: "{l.strip()[:80]}" needs: <module> <file> <one-line reason>'); continue
        out[(parts[0], parts[1])] = parts[2]
    return out, bad


def programs_called(files):
    found = {}
    for f in files:
        try: src = f.read_text()
        except OSError: continue
        for prog in PROGRAMS:
            if re.search(r"""\[\s*['"]%s['"]\s*,""" % re.escape(prog), src) or re.search(r"""['"]%s\s+-""" % re.escape(prog), src):
                found.setdefault(prog, []).append(rel(f))
    return found


def problems(files, req_text, ci_setup, local, optional_text=''):
    out = []
    opt, bad = optional_list(optional_text); out += bad
    listed = {norm(re.split(r'[<>=!~\[;# ]', l.strip(), maxsplit=1)[0]) for l in req_text.splitlines() if l.strip() and not l.strip().startswith(('#', '-'))}
    for name, where in sorted(third_party(files, local).items()):
        if norm(PIP.get(name, name)) in listed: continue
        for f, infunc in sorted(set(where)):
            if (name, f) in opt and (infunc or not f.startswith(('tests/', 'scripts/', 'pipeline/'))): continue      # a listed optional import
            why = ('it is listed in tests/optional_imports.txt but that is allowed only for an import inside a function, or a top-level import in a file outside tests/, scripts/ and pipeline/: move the import into the function, or add it to requirements-tests.txt'
                   if (name, f) in opt else f'add "{PIP.get(name, name)}" to requirements-tests.txt (CI installs only that file); or, if it is imported inside a function that no test reaches, list it in tests/optional_imports.txt as "{name} {f} <reason>"')
            out.append(f'third-party import "{name}" ({f}) is not in requirements-tests.txt: {why}')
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
    opt = (ROOT / 'tests/optional_imports.txt').read_text() if (ROOT / 'tests/optional_imports.txt').exists() else ''
    return problems(closure(seeds), req, ci, local, opt)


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
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t)
        f = d / 'pipeline_x.py'; f.write_text("def run():\n    import optlib2\n")          # (path is outside tests/scripts/pipeline by name: see the next lines for the folder rule)
        r = lambda f: str(f)
        global rel
        old_rel = rel; rel = lambda p: 'pipeline/x.py' if p == f else old_rel(p)
        try:
            if problems([f], '', '', set(), 'optlib2 pipeline/x.py needed only when the model runs\n'): bad.append('selftest: a listed function-level import in pipeline/ was refused')
            if not problems([f], '', '', set(), ''): bad.append('selftest: an unlisted function-level import was not caught')
            if not problems([f], '', '', set(), 'optlib2 pipeline/x.py\n'): bad.append('selftest: a list line with no reason was accepted')
            g = d / 'top.py'; g.write_text('import toplib\n')
            rel = lambda p: 'pipeline/top.py' if p == g else old_rel(p)
            if not problems([g], '', '', set(), 'toplib pipeline/top.py reason\n'): bad.append('selftest: a listed TOP-LEVEL import in pipeline/ was accepted')
            rel = lambda p: '.claude/skills/x/brand.py' if p == g else old_rel(p)
            if problems([g], '', '', set(), 'toplib .claude/skills/x/brand.py a skill script no test runs\n'): bad.append('selftest: a listed top-level import in a skill script was refused')
            if not problems([g], '', '', set(), ''): bad.append('selftest: an unlisted top-level import in a skill script was not caught')
        finally: rel = old_rel
    return bad


if __name__ == '__main__':
    fails = selftest() + real()
    print('\n'.join(fails) if fails else 'dependency guard: every third-party import and program the tests use is installed by CI')
    sys.exit(1 if fails else 0)
