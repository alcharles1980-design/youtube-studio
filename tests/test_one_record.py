"""One record per rule (scripts/rules.py lint, channel/ONE_RECORD.md, 17 Dec 2026). Run: python3 tests/test_one_record.py
1. lint on a fixture: a line that copies a record is caught; a pointer passes; a pointer with a wrong check name is caught;
2. the real repo: no copying line outside channel/archive/one_record_baseline.txt, no stale baseline entry;
3. the archive keeps every replaced line word for word: each archived line equals that line of the page at the migration commit (git show)."""
import pathlib, sys, tempfile, subprocess, importlib.util, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('rules', ROOT / 'scripts/rules.py'); rules = importlib.util.module_from_spec(spec); spec.loader.exec_module(rules)
BASE = 'd6cd249'
fails = []


def ok(cond, msg):
    if not cond: print('FAIL:', msg); fails.append(msg)


FLAWS = ('# Flaws\n\n## D. Voice\n\n| ID | Flaw | Wrong | Right | Check |\n|---|---|---|---|---|\n'
         '| V14 | Dates are read as a bare number before the month and the viewer cannot tell the day from the year when it is said | "twenty two January" | "the twenty-second of January" | DATES check |\n')
LESSONS = '# Lessons\n\n## 3. Voice\n| # | What went wrong | Found by | Guard now | Kind |\n|---|---|---|---|---|\n| 76 | Every date was prepared as a bare number (V14) | Albert | DATES | Auto |\n'
COPY = ('- [ ] V14 Dates are read as a bare number before the month and the viewer cannot tell the day from the year when it is said, '
        'so say "the twenty-second of January" and never "twenty two January" in any line\n')
LONG = '- [ ] V14 is why every date in every voice line has to be spoken the long way round by the narrator and never in the short form we heard in the first cut, so check each one by ear before the render starts\n'
POINTER = '- [ ] **voice-producer** V14 -> every date reads "the Nth of Month" (test_x)\n'
BADCHK = '- [ ] **voice-producer** V14 -> every date reads "the Nth of Month" (no check)\n'


def fixture(d, check):
    d = pathlib.Path(d)
    for rel, t in (('channel/SCRIPT_FLAWS.md', FLAWS), ('channel/PILOT_LESSONS.md', LESSONS), ('channel/RULES.md', '# Rules\n'),
                   ('channel/CHECKLIST.md', '# Checklist\n\n## Voice\n' + check), ('tests/test_x.py', '# covers V14\n')):
        (d / rel).parent.mkdir(parents=True, exist_ok=True); (d / rel).write_text(t)


def run(check):
    with tempfile.TemporaryDirectory() as td:
        fixture(td, check)
        return rules.lint_scan(pathlib.Path(td)), rules.pointer_problems(pathlib.Path(td), rules.records(pathlib.Path(td)))


f, p = run(COPY); ok(len(f) == 1 and f[0][2] == 'V14', f'a copied record line is caught ({f})')
f, p = run(LONG); ok(len(f) == 1, 'a long line that cites the id (own words) is caught')
f, p = run(POINTER); ok(not f and not p, f'a pointer passes ({f} {p})')
f, p = run(BADCHK); ok(not f and len(p) == 1, 'a pointer naming "no check" for an id that has one is caught')

r = subprocess.run([sys.executable, str(ROOT / 'scripts/rules.py'), 'lint'], capture_output=True, text=True)
ok(r.returncode == 0, 'rules.py lint is clean (every copy is migrated or in the baseline):\n' + r.stdout[-1500:])
bl = ROOT / 'channel/archive/one_record_baseline.txt'
ok(bl.is_file(), 'the baseline file exists (it may be empty of entries)')

# the archive keeps the old words: byte for byte, at its old line number
arch = []
for _f in sorted((ROOT / 'channel/archive').glob('2026-12-17_consolidation*.md')): arch += _f.read_text().split('\n')
have = subprocess.run(['git', 'cat-file', '-e', BASE + '^{commit}'], cwd=ROOT, capture_output=True).returncode == 0
if not have: print(f'note: commit {BASE} not in this clone (shallow?): archive byte-check skipped')
else:
    page, n_checked = None, 0
    cache = {}
    for line in arch:
        if line.startswith('## '): page = line[3:].strip(); continue
        m = re.match(r'(\d+) \| (.*)$', line)
        if not m or page is None: continue
        if page not in cache: cache[page] = subprocess.run(['git', 'show', f'{BASE}:{page}'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n')
        n, txt = int(m.group(1)), m.group(2)
        ok(n <= len(cache[page]) and cache[page][n - 1] == txt, f'archived line {page}:{n} is not byte-identical to the page at {BASE}')
        n_checked += 1
    ok(n_checked >= 30, f'the archive holds the replaced lines ({n_checked} checked)')
# (17 Dec 2026) learn.py writes MEMORY lines that cannot break the lint: a long learning line that cites an id loses the id, keeps its lesson
_src = (ROOT / 'scripts/learn.py').read_text()
ok('mem_lines = _one_record_safe(mem_lines)' in _src, 'learn.py must pass automatic MEMORY lines through _one_record_safe before writing')
_rec = rules.records(ROOT); _cache = {k: rules._words(t) for k, t in _rec.items()}
_ln = '- 2026-12-17 · A long learning line that cites PL71 and keeps talking about render stills and stale thresholds and archive lines and more words to pass thirty words easily here now with a few more words added at the end'
ok(rules.copies_in(_ln, _rec, _cache), 'fixture: a long id-citing learning line is a lint hit')
_fixed = re.sub(r'\s*\(?\b(?:PILOT_LESSONS \d+|PL\d+|[A-Z]\d{1,3})\b\)?,?', '', _ln)
ok(not rules.copies_in(_fixed, _rec, _cache) and 'render stills' in _fixed, 'stripping the id keeps the lesson and clears the lint')
print('one record test: all good' if not fails else f'{len(fails)} failure(s)'); sys.exit(1 if fails else 0)
