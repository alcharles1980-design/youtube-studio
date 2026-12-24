"""The review-findings ledger and its numbers (scripts/review_findings.py, scripts/review_stats.py). Run: python3 tests/test_review_findings.py
The report reader (the reviewer brief's format and the malformed ones), a small history with known answers, the seeded history against the
study it came from, the ledger being append-only, and the ways each command must refuse instead of saying all is well."""
import collections, contextlib, csv, datetime, io, json, pathlib, re, shutil, signal, subprocess, sys, tempfile
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'tests'))
import review_findings as rf, review_stats as rs, test_append_only      # noqa: E402

FAILS = []


def ok(cond, name):
    if not cond: FAILS.append(name); print('FAIL ' + name)


def box(t):
    """A scratch repository holding the two tools, the kinds, an empty ledger and an empty fix-rounds log."""
    d = pathlib.Path(tempfile.mkdtemp(dir=t))
    (d / 'scripts').mkdir(); (d / 'ops').mkdir()
    for f in ('scripts/review_findings.py', 'scripts/review_stats.py', 'scripts/clock.py', 'ops/finding_kinds.yaml'): shutil.copy(ROOT / f, d / f)
    (d / rf.LEDGER).write_text('# comment\n' + ','.join(rf.COLS) + '\n')
    (d / rs.FIX).write_text('date,area,event,real,findings,source,sha\n')
    return d


def report(d, name, verdict='Verdict: FAIL', real=1, rows=('| one | REAL | fail-open | `scripts/a.py:3` | it passes `a | b` |',), head='| id | label | kind | file:line | command and output |'):
    f = d / f'{name}.md'
    f.write_text('\n'.join(['Area: ship-checks', verdict, f'REAL findings: {real}', '', head, '|' + '---|' * (head.count('|') - 1), *rows, '']))
    return f


def cli(d, tool, *a):
    return subprocess.run([sys.executable, str(d / 'scripts' / tool), *a], capture_output=True, text=True, timeout=60)


def refused(d, f, needle):
    before = (d / rf.LEDGER).read_bytes()
    r = cli(d, 'review_findings.py', 'add', str(f), '--change', 'ops/x')
    ok(r.returncode == 1 and needle in r.stderr and (d / rf.LEDGER).read_bytes() == before, f'{f.name} refused with "{needle}" and nothing written: {r.returncode} {r.stderr[:200]}')


def test_parser(t):
    d = box(t)
    v, got = rf.parse_report(report(d, 'good', real=2, rows=(
        '| one | **REAL** (high) | **A guard dodged or self-approved** | `scripts/a.py:3`, .githooks/pre-push:9 | `x || y` passes |',
        '| two | REAL | call site (two more like it) | tests/b.py | missed |',
        '| three | safe-but-noted | | docs | fine |')), d)
    ok(v == 'FAIL' and [(g['id'], g['label'], g['kind']) for g in got] == [('one', 'REAL', 'bypass'), ('two', 'REAL', 'call-site'), ('three', 'safe-but-noted', '')], f'the brief format is read: {got}')
    ok(got[0]['files'] == 'scripts/a.py;.githooks/pre-push' and got[0]['description'] == '`x || y` passes' and got[0]['caught_by'] == 'not said', f'files and text: {got[0]}')
    for word, kind in (('Two parts disagree, or a stale view shown as live', 'mismatch'), ('A failure path', 'failure-path'), ('Fails open', 'fail-open'), ('An owner decision not built', 'decision'),
                       ('logic', 'logic'), ('race', 'race'), ('record', 'record'), ('merge artefact', 'merge'), ('call site', 'call-site'), ('tests that cannot fail', 'test-claim')):
        ok(rf.parse_report(report(d, 'w', rows=(f'| one | REAL | {word} | a.py | x |',)), d)[1][0]['kind'] == kind, f'the brief word "{word}" is {kind}')
    ok(rf.parse_report(report(d, 'clean', 'Verdict: PASS', 0, rows=()), d) == ('PASS', []), 'a clean PASS with an empty table')
    col = report(d, 'col', head='| id | label | kind | where | what | caught by |', rows=('| one | REAL | logic | a.py | x | tests/test_a.py |',))
    ok(rf.parse_report(col, d)[1][0]['caught_by'] == 'tests/test_a.py', 'an optional "caught by" column is kept')
    refused(d, report(d, 'nokind', head='| id | label | file:line | what |', rows=('| one | REAL | a.py | x |',)), 'needs a kind')
    refused(d, report(d, 'emptykind', rows=('| one | REAL | | a.py | x |',)), 'failure-path')
    refused(d, report(d, 'ruleid', rows=('| one | REAL | ' + 'PL' + '208 | a.py | x |',)), 'is not one')      # a bare rule id is not a kind
    refused(d, report(d, 'twoverdicts', 'Verdict: FAIL\nVerdict: PASS'), 'exactly one verdict line')
    refused(d, report(d, 'capitals', 'VERDICT: FAIL'), 'exactly one verdict line')
    refused(d, report(d, 'noverdict', 'no verdict'), 'exactly one verdict line')
    refused(d, report(d, 'count', real=2), 'the tables hold 1')
    refused(d, report(d, 'nocount', real='some'), 'REAL findings: N')
    refused(d, report(d, 'passreal', 'Verdict: PASS'), 'with REAL findings')
    refused(d, report(d, 'dupid', real=2, rows=('| one | REAL | logic | a | x |', '| one | REAL | logic | a | y |')), 'no id of its own')
    refused(d, report(d, 'badlabel', real=0, rows=('| one | REAL BUG | logic | a | x |',)), 'is not REAL, cosmetic')


def test_add(t):
    d = box(t); a = report(d, 'x_review1')
    r = cli(d, 'review_findings.py', 'add', str(a), '--change', 'ops/x', '--lines', '50', '--dry-run')
    ok(r.returncode == 0 and len(rf.read_rows(d)) == 0, 'dry run writes nothing: ' + r.stderr)
    r = cli(d, 'review_findings.py', 'add', str(a), '--change', 'ops/x', '--lines', '50')
    rows = rf.read_rows(d)
    ok(r.returncode == 0 and [(x['record'], x['change'], x['round']) for x in rows] == [('review', 'x', '1'), ('finding', 'x', '1')] and rows[0]['lines'] == '50', f'added: {r.stderr} {rows}')
    before = (d / rf.LEDGER).read_bytes()
    r = cli(d, 'review_findings.py', 'add', str(a), '--change', 'ops/x')
    ok(r.returncode == 0 and 'already' in r.stdout and (d / rf.LEDGER).read_bytes() == before, 'run again: nothing added twice')
    other = d / 'other'; other.mkdir(); refused(d, report(other, 'x_review1', rows=('| one | REAL | logic | a.py | y |',)), 'another report called')
    for n in ('x_review2a', 'x_review2b'): ok(cli(d, 'review_findings.py', 'add', str(report(d, n)), '--change', 'ops/x').returncode == 0, n)
    ok(cli(d, 'review_findings.py', 'add', str(report(d, 'x_review3')), '--change', 'x').returncode == 0, 'third')
    ok([x['round'] for x in rf.read_rows(d) if x['record'] == 'review'] == ['1', '2', '2', '3'], 'parts 2a and 2b are one round')
    ok((d / rf.LEDGER).read_bytes().startswith(before), 'earlier bytes are never rewritten')
    refused_main = cli(d, 'review_findings.py', 'add', str(report(d, 'm_review1')), '--change', 'main')
    ok(refused_main.returncode == 1, 'main is not a change')
    for bad in (['--round', 'two'], ['--date', 'yesterday'], ['--lines'], ['--frob', '1']):
        ok(cli(d, 'review_findings.py', 'add', str(report(d, 'o_review1')), '--change', 'o', *bad).returncode == 1, f'bad option {bad} refused')
    ok(cli(d, 'review_findings.py', 'add', str(d / 'absent.md'), '--change', 'o').returncode == 1, 'a missing report is refused')


def test_cannot_run(t):
    """The ledger or the kinds missing or damaged: exit 2, never a number and never a write."""
    def both(d, name):
        led = d / rf.LEDGER; before = led.read_bytes() if led.exists() else None
        for r in (cli(d, 'review_findings.py', 'add', str(report(d, 'y_review1')), '--change', 'y'), cli(d, 'review_stats.py')):
            ok(r.returncode == 2 and 'CANNOT RUN' in r.stderr and 'Traceback' not in r.stderr, f'{name}: exit {r.returncode} {r.stderr[:200]}')
        ok((led.read_bytes() if led.exists() else None) == before, f'{name}: ledger untouched')
    head = ','.join(rf.COLS) + '\n'
    for name, text in (('cut off row', head + 'review,2026-01-02,a'), ('short row', head + 'review,2026-01-02,a\n'), ('open quote', head + '"review,2026-01-02\n'), ('wrong header', 'a,b\n'), ('empty', ''),
                       ('REAL with no kind', head + 'finding,2026-01-02,a,1,r,one,REAL,,,,,,,,\n'), ('bad verdict', head + 'review,2026-01-02,a,1,r,,,,MAYBE,,,,,,\n'), ('bad date', head + 'review,soon,a,1,r,,,,PASS,,,,,,\n')):
        d = box(t); (d / rf.LEDGER).write_text(text); both(d, name)
    d = box(t); (d / rf.LEDGER).unlink(); both(d, 'no ledger')
    d = box(t); (d / rf.KINDS).unlink(); both(d, 'no kinds file')
    d = box(t); (d / rf.KINDS).write_text('{}\n'); both(d, 'no kinds in it')
    for name, text in (('missing', None), ('wrong header', 'a,b\n'), ('bad count', 'date,area,event,real,findings,source,sha\n2026-01-01,a,review,many,,x.md,0\n')):
        d = box(t); (d / rs.FIX).unlink()
        if text: (d / rs.FIX).write_text(text)
        r = cli(d, 'review_stats.py'); ok(r.returncode == 2 and rs.FIX in r.stderr, f'fix_rounds {name}: {r.returncode} {r.stderr[:200]}')


def test_killed_and_parallel(t):
    d = box(t); a = report(d, 'k_review1'); before = (d / rf.LEDGER).read_bytes()
    code = ('import os, signal, sys\nsys.path.insert(0, sys.argv[1] + "/scripts")\nimport review_findings as rf\n'
            'os.replace = lambda *a: os.kill(os.getpid(), signal.SIGKILL)\nrf.add(sys.argv[2], "k")\n')
    r = subprocess.run([sys.executable, '-c', code, str(d), str(a)], capture_output=True, timeout=60)
    ok(r.returncode == -signal.SIGKILL and (d / rf.LEDGER).read_bytes() == before, f'killed before the rename: the old ledger stays whole ({r.returncode})')
    ok(cli(d, 'review_findings.py', 'add', str(a), '--change', 'k').returncode == 0 and len(rf.read_rows(d)) == 2, 'run again after the kill adds it once')
    slow = ('import sys, time\nsys.path.insert(0, sys.argv[1] + "/scripts")\nimport review_findings as rf\nreal = rf.append_rows\n'
            'rf.append_rows = lambda *a: (time.sleep(0.3), real(*a))\nrf.add(sys.argv[2], "p")\n')      # widen the gap between read and write
    ps = [subprocess.Popen([sys.executable, '-c', slow, str(d), str(report(d, f'p{n}_review1'))]) for n in range(4)]
    ok([p.wait(timeout=60) for p in ps] == [0] * 4, 'parallel adds run')
    ok(sum(x['change'] == 'p' and x['record'] == 'review' for x in rf.read_rows(d)) == 4 and sorted(x['round'] for x in rf.read_rows(d) if x['change'] == 'p' and x['record'] == 'review') == list('1234'), 'no add is lost, rounds differ')


def test_lines(t):
    d = box(t)
    def git(*a): return subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True).stdout.strip()
    git('init', '-q'); git('add', '-A'); git('commit', '-qm', 'base'); git('update-ref', 'refs/remotes/origin/main', 'HEAD')
    for f, n in (('scripts/new.py', 3), ('tests/t.py', 2), ('memory/M.md', 9), ('evals/x.yaml', 9), ('notes.md', 9)):
        (d / f).parent.mkdir(exist_ok=True); (d / f).write_text('x\n' * n)
    git('add', '-A'); git('commit', '-qm', 'work')
    a = report(d, 'l_review1'); a.write_text(f'Reviewed commit: {git("rev-parse", "HEAD")}\n' + a.read_text())
    ok(rf.count_lines(a, d) == '5', f'code and test lines only: {rf.count_lines(a, d)!r}')
    a.write_text('Reviewed commit: 0123456789\n'); ok(rf.count_lines(a, d) == '', 'an unknown commit gives no size, not 0')


def row(record, change, rnd, date, **kw):
    return dict(record=record, change=change, round=rnd, date=date, report=kw.pop('report', f'{change}_{rnd}'), **kw)


def test_numbers(t):
    d = box(t)
    F = lambda c, n, date, i, kind, **kw: row('finding', c, n, date, id=i, label='REAL', kind=kind, **kw)
    rf.append_rows([
        row('review', 'a', 1, '2026-03-10', verdict='FAIL', lines=200), F('a', 1, '2026-03-10', 'one', 'logic'), F('a', 1, '2026-03-10', 'two', 'logic'),
        row('review', 'a', 2, '2026-03-11', verdict='FAIL'), F('a', 2, '2026-03-11', 'three', 'logic'), F('a', 2, '2026-03-11', 'four', 'race'),
        row('review', 'a', 3, '2026-03-12', verdict='PASS'),
        row('review', 'b', 1, '2026-03-12', verdict='PASS', lines=100), row('finding', 'b', 1, '2026-03-12', id='five', label='cosmetic', kind='merge'),
        row('review', 'c', 1, '2026-03-12', verdict='FAIL', report='c_1a'), row('review', 'c', 1, '2026-03-12', verdict='PASS', report='c_1b'), F('c', 1, '2026-03-12', 'six', 'merge', report='c_1a'),
        row('review', 'old', 1, '2026-02-01', verdict='FAIL', lines=10), F('old', 1, '2026-02-01', 'seven', 'decision'),
        row('review', 'later', 1, '2026-03-20', verdict='FAIL', lines=10),
    ], d)
    today = datetime.date(2026, 3, 12)
    s = rs.stats(rf.read_rows(d), 7, today)
    want = dict(changes=3, first_pass=1, first_pass_rate=33, passed=2, rounds_to_pass=2.0, failed_rounds=3, failed_per_change=1.0, real=5, sized_changes=2, sized_lines=300, real_per_100_lines=1.33, repeats=1, repeat_share=20, gaps=['logic'])
    ok({k: s[k] for k in want} == want, f'known answers: { {k: (s[k], v) for k, v in want.items() if s[k] != v} }')
    ok([(k['kind'], k['real'], k['repeats']) for k in s['kinds']] == [('logic', 3, 1), ('merge', 1, 0), ('race', 1, 0)], f'kinds ranked: {s["kinds"]}')
    ok(rs.stats(rf.read_rows(d), 60, today)['changes'] == 4 and rs.stats(rf.read_rows(d), 1, today)['changes'] == 2, 'the period bounds')
    empty = rs.stats([], 7, today)
    ok(empty['first_pass_rate'] is None and 'no data' in rs.text(empty, {'missing': [], 'differs': []}), 'no history reads as no data, not 0%')
    rf.append_rows([dict(record='prevention', date='2026-03-12', kind='logic', prevention='test:tests/test_x.py')], d)
    s = rs.stats(rf.read_rows(d), 7, today)
    ok(s['gaps'] == [] and s['kinds'][0]['prevention'] == ['test:tests/test_x.py'], 'a prevention row takes the kind off the to-do list')
    with open(d / rs.FIX, 'a') as fh: fh.write('2026-03-12,x,review,2,,docs/reviews/c_1a.md,0\n2026-03-12,x,review,0,,docs/reviews/unseen.md,0\n2026-01-01,x,review,0,,docs/reviews/ancient.md,0\n')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-12', '--days', '7', '--json')
    got = json.loads(r.stdout)[0] if r.returncode == 0 else {}
    ok(got.get('missing') == ['unseen'] and got.get('differs') == ['c_1a: fix_rounds 2, ledger 1'], f'cross-check with fix_rounds: {r.stderr} {got.get("missing")} {got.get("differs")}')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-12')
    ok(r.returncode == 0 and 'Last 7 days' in r.stdout and 'Last 30 days' in r.stdout and 'INCOMPLETE' in r.stdout, 'the default prints 7 and 30 days and says it is incomplete')
    for bad in (['--days', '0'], ['--days'], ['--as-of', 'x'], ['--nope']):
        ok(cli(d, 'review_stats.py', *bad).returncode == 1, f'{bad} refused')


def test_seed():
    """The first 138 rows are the seed (63 report rows for 61 rounds, 75 findings; append-only): they give the study's own figures."""
    seed = rf.read_rows()[:138]
    rv = [r for r in seed if r['record'] == 'review']; fd = [r for r in seed if r['record'] == 'finding']
    ok(len({(r['change'], r['round']) for r in rv}) == 61 and len({(r['change'], r['round']) for r in rv if r['verdict'] == 'FAIL'}) == 31, '61 rounds, 31 failed')
    ok(collections.Counter(r['kind'] for r in fd) == {'mismatch': 16, 'bypass': 14, 'failure-path': 9, 'fail-open': 8, 'decision': 7, 'record': 5, 'test-claim': 4, 'merge': 4, 'call-site': 3, 'race': 3, 'logic': 2}, 'the 75 findings by kind, as the study counted them')
    s = rs.stats(seed, 30, datetime.date(2026, 12, 23))
    ok((s['first_pass'], s['changes'], s['real'], s['failed_rounds']) == (2, 14, 75, 31), f'2 of 14 first reviews passed: {s["first_pass"]} of {s["changes"]}')


def test_history(t):
    ok(test_append_only.check(ROOT, {rf.LEDGER: ('all', None)}) == [], 'the ledger keeps every line that is on origin/main')
    d = box(t)
    def git(*a): subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True)
    rf.append_rows([row('review', 'a', 1, '2026-03-10', verdict='FAIL')], d)
    git('init', '-q'); git('add', '-A'); git('commit', '-qm', 'b'); git('update-ref', 'refs/remotes/origin/main', 'HEAD')
    led = d / rf.LEDGER; led.write_text(led.read_text().replace(',FAIL,', ',PASS,'))
    ok(test_append_only.check(d, {rf.LEDGER: ('all', None)}) != [], 'an edited verdict is caught')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as t:
        for f in (test_parser, test_add, test_cannot_run, test_killed_and_parallel, test_lines, test_numbers, test_history): f(t)
        test_seed()
    print('FAILED: %d' % len(FAILS) if FAILS else 'review findings: ok')
    sys.exit(1 if FAILS else 0)
