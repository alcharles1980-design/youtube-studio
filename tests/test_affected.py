"""scripts/affected.py: which test files a change exercises. Run: python3 tests/test_affected.py
Every case is a scratch git repo holding a copy of the script, so the run reads a real commit. It errs towards more tests."""
import pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import affected

BASE = {
    'scripts/alpha.py': 'x = 1\n',
    'scripts/beta.py': 'import alpha\n',
    'scripts/gamma.sh': 'echo hi\n',
    'scripts/orphan.py': 'y = 1\n',
    'scripts/talk.py': '"""orphan.py is only mentioned in this text"""\n# and orphan.py here\n',
    'scripts/ship.sh': 'python3 scripts/orphan.py\n',
    'docs/GUIDE.md': 'guide\n',
    'docs/NOBODY.md': 'nobody\n',
    'requirements.txt': 'x\n',
    'tests/test_alpha.py': 'import sys\nimport alpha\n',
    'tests/test_beta.py': "RUN = 'scripts/beta.py'\n",
    'tests/test_gamma.py': "RUN = 'gamma.sh'\n",
    'tests/test_guide.py': "PAGE = 'docs/GUIDE.md'\n",
    'tests/test_talk.py': "RUN = 'talk.py'\n",
    'tests/test_old.py': 'pass\n',
    'tests/test_ship.py': "RUN = 'ship.sh'\n",
    'tests/test_delta.py': "RUN = 'delta.sh'\n",      # written ahead of the file it names
    'tests/test_rules_view.py': 'pass\n',      # one of the whole-tree tests
    'tests/test_pm.py': 'pass\n',              # one of the tests that read the outside world
}
FAILED = []
ALWAYS = ['test_pm.py', 'test_rules_view.py']


def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else f'  -> {detail}'))
    if not ok: FAILED.append(name)


def sh(d, *a):
    subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', '-c', 'core.hooksPath=/dev/null', *a], check=True, capture_output=True)


def put(d, files):
    for p, text in files.items():
        f = d / p
        if text is None:
            f.unlink(); continue
        f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)


def case(change=None, rename=None, args=('base',), files=BASE, dirty=None):
    """-> (exit, [test names picked], stderr) for one change on top of the base commit"""
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t)
        put(d, files)
        (d / 'scripts').mkdir(exist_ok=True)
        for s in ('affected.py', 'ci_shards.py'): shutil.copy(ROOT / 'scripts' / s, d / 'scripts' / s)
        (d / '.gitignore').write_text('__pycache__/\n')
        sh(d, 'init', '-q'); sh(d, 'add', '-A'); sh(d, 'commit', '-qm', 'base'); sh(d, 'branch', 'base')
        if rename: sh(d, 'mv', *rename)
        if change: put(d, change)
        if change or rename: sh(d, 'add', '-A'); sh(d, 'commit', '-qm', 'change')
        if dirty: put(d, dirty)
        r = subprocess.run([sys.executable, str(d / 'scripts/affected.py'), *args], capture_output=True, text=True, cwd=d)
        return r.returncode, [p.split('/')[-1] for p in r.stdout.split()], r.stderr


EVERY = sorted(p.split('/')[1] for p in BASE if p.startswith('tests/test_'))


def only(*names): return sorted([*names, *ALWAYS])


c, got, err = case({'scripts/alpha.py': 'x = 2\n'})
check('a changed script picks the test that imports it, and the test of the script that imports it', c == 0 and got == only('test_alpha.py', 'test_beta.py'), (c, got, err))
c, got, err = case({'scripts/gamma.sh': 'echo bye\n'})
check('a changed shell script picks the test that names it', 'test_gamma.py' in got and 'test_alpha.py' not in got, got)
c, got, err = case({'tests/test_old.py': 'x = 1\n'})
check('a changed test picks itself', got == only('test_old.py'), got)
check('tests that read the outside world are picked on any change and named as such', 'test_pm.py' in got and 'may not be yours' in err and 'tests/test_pm.py' in err, (got, err))
c, got, err = case({'scripts/orphan.py': 'y = 2\n'})
check('a script that only prose and the ship script name gives every test file', got == EVERY, got)
check('... and the warning names it', 'no test is mapped to scripts/orphan.py' in err, err)
c, got, err = case({'weird.bin': 'z'})
check('a file of an unknown kind gives every test file, with a warning', got == EVERY and 'weird.bin' in err, (got, err))
c, got, err = case({'requirements.txt': 'y\n'})
check('the requirements file gives every test file', got == EVERY, got)
c, got, err = case({'scripts/alpha.py': None})
check('a deleted script still picks the tests that name it', c == 0 and {'test_alpha.py', 'test_beta.py'} <= set(got), got)
c, got, err = case({'tests/test_old.py': None})
check('a deleted test is not listed (it cannot run) and is named', 'test_old.py' not in got and 'test_old.py is deleted' in err, (got, err))
c, got, err = case(rename=('scripts/gamma.sh', 'scripts/delta.sh'))
check('a renamed file is looked up under both names', got == only('test_delta.py', 'test_gamma.py'), (got, err))
c, got, err = case(rename=('scripts/gamma.sh', 'scripts/zeta.sh'))
check('a new name nothing maps gives every test, with a warning', got == EVERY and 'scripts/zeta.sh' in err, (got, err))
c, got, err = case(rename=('tests/test_old.py', 'tests/test_new.py'))
check('a renamed test is listed under its new name only', 'test_new.py' in got and 'test_old.py' not in got, got)
c, got, err = case({'docs/GUIDE.md': 'more\n'})
check('a docs-only change picks the tests of that page and the whole-tree tests', got == only('test_guide.py'), got)
c, got, err = case({'docs/NOBODY.md': 'more\n'})
check('a page no test names gives the whole-tree tests, with a warning', got == ALWAYS and 'no test names docs/NOBODY.md' in err, (got, err))
c, got, err = case()
check('no change: empty list, exit 0', c == 0 and got == [] and 'no change' in err, (c, got, err))
c, got, err = case({'scripts/alpha.py': 'x = 2\n'}, args=('nosuchref',))
check('a base that does not exist: exit 2, nothing on stdout, says to run the suite', c == 2 and got == [] and 'CANNOT TELL' in err and 'suite' in err, (c, got, err))
c, got, err = case({'docs/GUIDE.md': 'more\n'}, args=('base', 'nosuchref'))
check('a head that does not exist: exit 2, nothing on stdout', c == 2 and got == [], (c, got))
c, got, err = case({'docs/GUIDE.md': 'more\n'}, args=())
check('no argument: exit 2 with the usage', c == 2 and got == [] and 'affected.py' in err, (c, got))
c, got, err = case({'scripts/alpha.py': 'x = 2\n'}, files={p: t for p, t in BASE.items() if not p.startswith('tests/test_')})
check('a commit with no test file: exit 2, never an empty list that looks fine', c == 2 and got == [], (c, got))
c, got, err = case({'docs/GUIDE.md': 'more\n'}, dirty={'scripts/alpha.py': 'x = 9\n'})
check('uncommitted changes are not counted, and it says so', 'uncommitted' in err and 'test_alpha.py' not in got, (got, err))
slow = {'tests/test_c9_clean_tree.py': 'pass\n', 'docs/GUIDE.md': 'more\n'}
c, got, err = case(slow, args=('--first', 'base'))
check('--first leaves out a slow file and names it', 'test_c9_clean_tree.py' not in got and 'test_guide.py' in got and 'test_c9_clean_tree.py' in err and 'NOT the list' in err, (got, err))
c, got, err = case(slow)
check('without --first the slow file is listed', 'test_c9_clean_tree.py' in got, got)

c, got, err = case({**slow, 'tests/ci_durations.json': '{not json'}, args=('--first', 'base'))
check('damaged recorded durations: --first leaves nothing out', c == 0 and 'test_c9_clean_tree.py' in got, (c, got, err))

# in this repo: every test file the script names by hand must exist, or a rename would silently drop it from every list
named = set(affected.WHOLE_TREE) | set(affected.OUTSIDE) | {t for _, tests, _ in affected.HAND for t in tests}
gone = sorted(t for t in named if not (ROOT / 'tests' / t).is_file())
check('every test named in the three hand lists exists', not gone, gone)
# a test that LISTS a folder of this repo judges files it never names: it must be in a list, or excused here with the reason (29 Dec 2026: nine such scans were in no list)
SCANS = re.compile(r"""\b(?:ROOT|REPO|HERE|R)\b[^\n;]{0,60}\.(?:r?glob|iterdir)\(|glob\.i?glob\((?:os\.path\.join\()?(?:str\()?(?:ROOT|root|REPO)\b|'ls-files'""")
EXCUSED = {'test_chief.py': 'its own copy of the repo', 'test_affected.py': 'this file', 'test_cloud_checks.py': 'its own scratch repo', 'test_machinery_ship.py': 'its own scratch repo',
           'test_money_messages.py': 'only the names of the top folders', 'test_push_fast.py': 'the words of a program it breaks on purpose', 'test_stall.py': 'its own scratch repo', 'test_topic_yes.py': 'its own scratch repo', 'test_picture_versions.py': 'its own scratch repo'}
scans = {f.name for f in (ROOT / 'tests').glob('test_*.py') if SCANS.search(f.read_text())}
loose = sorted(scans - named - set(EXCUSED))
check('every test that lists a folder of the repo is in a hand list or excused by name', not loose, loose)
check('the scan finds the known ones, and no excuse is out of date', {'test_clock_use.py', 'test_machinery_deps.py', 'test_no_external_fonts.py', 'test_docs_quotes.py'} <= scans and not set(EXCUSED) - scans, (sorted(set(EXCUSED) - scans), sorted(scans)))
gone = sorted(h for h in affected.HUBS if h != 'scripts/affected.py' and not (ROOT / h).is_file())
check('every hub named exists', not gone, gone)

print('test_affected: ' + ('FAIL ' + str(len(FAILED)) if FAILED else 'all good'))
sys.exit(1 if FAILED else 0)
