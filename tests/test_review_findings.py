"""The review-findings ledger and its numbers (scripts/review_findings.py, scripts/review_stats.py). Run: python3 tests/test_review_findings.py
The report reader (the reviewer brief's format and the malformed ones), a small history with known answers, the seeded history against the
study it came from, a ledger file never changing, and the ways each command must refuse instead of saying all is well."""
import collections, contextlib, csv, datetime, io, json, pathlib, re, shutil, signal, subprocess, sys, tempfile
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import review_findings as rf, review_stats as rs      # noqa: E402

FAILS = []
SEED = rf.LEDGER + '/0_seed.csv'


def snap(d):
    """Every file of the ledger and its bytes."""
    return {p.name: p.read_bytes() for p in (d / rf.LEDGER).glob('*')}


def added(d):
    return [r for r in rf.read_rows(d) if r['change'] != 'zero']


def ok(cond, name):
    if not cond: FAILS.append(name); print('FAIL ' + name)


def box(t):
    """A scratch repository holding the two tools, the kinds, an empty ledger and an empty fix-rounds log."""
    d = pathlib.Path(tempfile.mkdtemp(dir=t))
    (d / 'scripts').mkdir(); (d / 'ops').mkdir()
    for f in ('scripts/review_findings.py', 'scripts/review_stats.py', 'scripts/clock.py', 'ops/finding_kinds.yaml'): shutil.copy(ROOT / f, d / f)
    (d / rf.LEDGER).mkdir()
    (d / SEED).write_text('# comment\n' + ','.join(rf.COLS) + '\n' + raw(report='seeded', change='zero'))
    (d / rs.FIX).write_text('date,area,event,real,findings,source,sha\n')
    return d


def report(d, name, verdict='Verdict: FAIL', real=1, rows=('| one | REAL | fail-open | `scripts/a.py:3` | it passes `a | b` |',), head='| id | label | kind | file:line | command and output |'):
    f = d / f'{name}.md'
    f.write_text('\n'.join(['Area: ship-checks', f'Report: {name}', verdict, f'REAL findings: {real}', '', head, '|' + '---|' * (head.count('|') - 1), *rows, '']))
    return f


def cli(d, tool, *a):
    return subprocess.run([sys.executable, str(d / 'scripts' / tool), *a], capture_output=True, text=True, timeout=60)


def refused(d, f, needle):
    before = snap(d)
    r = cli(d, 'review_findings.py', 'add', str(f), '--change', 'x')
    ok(r.returncode == 1 and needle in r.stderr and snap(d) == before, f'{f.name} refused with "{needle}" and nothing written: {r.returncode} {r.stderr[:200]}')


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
    for n, label in enumerate(('REAL BUG', 'fixed in abc123', 'minor')):
        refused(d, report(d, f'badlabel{n}', real=0, rows=(f'| one | {label} | logic | a | x |',)), 'is not REAL, cosmetic')
    got = rf.parse_report(report(d, 'confirm', 'Verdict: PASS', real=0, rows=('| one | CLOSED | logic | a | x |', '| two | **CLOSED** | logic | a | y |', '| three | safe-but-noted | logic | a | z |')), d)[1]
    ok([g['id'] for g in got] == ['three'], f'a CLOSED row is not a new finding: {got}')
    refused(d, report(d, 'notclosed', real=0, rows=('| one | NOT CLOSED | logic | a | x |',)), 'is not REAL, cosmetic')
    ok(rf.parse_report(report(d, 'suffix', rows=('| one | REAL, open, low | logic | a | x |',)), d)[1][0]['label'] == 'REAL', 'a REAL label with a comma note')


def test_add(t):
    d = box(t); a = report(d, 'x_review1')
    r = cli(d, 'review_findings.py', 'add', str(a), '--change', 'x', '--lines', '50', '--dry-run')
    ok(r.returncode == 0 and len(added(d)) == 0, 'dry run writes nothing: ' + r.stderr)
    r = cli(d, 'review_findings.py', 'add', str(a), '--change', 'x', '--lines', '50')
    rows = added(d)
    ok(r.returncode == 0 and [(x['record'], x['change'], x['round']) for x in rows] == [('review', 'x', '1'), ('finding', 'x', '1')] and rows[0]['lines'] == '50', f'added: {r.stderr} {rows}')
    before = snap(d)
    r = cli(d, 'review_findings.py', 'add', str(a), '--change', 'x')
    ok(r.returncode == 0 and 'already' in r.stdout and snap(d) == before, 'run again: nothing added twice')
    ok(sorted(before) == ['0_seed.csv', 'x_review1.csv'], f'one file per report: {sorted(before)}')
    try: rf.append_rows([dict(record='review', report='x_review1')], d); ok(False, 'a file is written once')
    except rf.Refused: ok(snap(d) == before, 'a refused second write leaves the file as it was')
    for n in ('0_seed', 'prevention-logic-1'): refused(d, report(d, n), 'not a name a report may have')
    other = d / 'other'; other.mkdir(); refused(d, report(other, 'x_review1', rows=('| one | REAL | logic | a.py | y |',)), 'another report called')
    for n in ('x_review2a', 'x_review2b'): ok(cli(d, 'review_findings.py', 'add', str(report(d, n)), '--change', 'x').returncode == 0, n)
    ok(cli(d, 'review_findings.py', 'add', str(report(d, 'x_review3')), '--change', 'x').returncode == 0, 'third')
    ok([x['round'] for x in added(d) if x['record'] == 'review'] == ['1', '2', '2', '3'], 'parts 2a and 2b are one round')
    ok(all(snap(d)[k] == v for k, v in before.items()), 'earlier files are never rewritten')
    for bad in ('main', 'ops/x', '', 'a b'):
        ok(cli(d, 'review_findings.py', 'add', str(report(d, 'm_review1')), '--change', bad).returncode == 1, f'the change is stated, not "{bad}"')
    early = d / 'x_early.md'; early.write_text('EARLY ATTACK (unlogged)\n\n| id | label | kind | where | what |\n|---|---|---|---|---|\n| one | REAL, open | logic | a.py | y |\n')
    ok(cli(d, 'review_findings.py', 'add', str(early), '--change', 'x').returncode == 1, 'without --source an early attack has no verdict line: refused')
    ok(cli(d, 'review_findings.py', 'add', str(early), '--change', 'x', '--source', 'early attack', '--round', '2').returncode == 1, 'an early attack takes no round')
    r = cli(d, 'review_findings.py', 'add', str(early), '--change', 'x', '--source', 'early attack')
    got = [(x['record'], x['source'], x['round'], x['verdict']) for x in added(d) if x['report'] == 'x_early']
    ok(r.returncode == 0 and got == [('review', 'early attack', '', ''), ('finding', 'early attack', '', '')], f'early attack recorded: {r.stderr} {got}')
    ok(cli(d, 'review_findings.py', 'add', str(report(d, 'x_review4')), '--change', 'x').returncode == 0 and [r['round'] for r in added(d) if r['report'] == 'x_review4' and r['record'] == 'review'] == ['4'], 'an early attack does not use up a round number')
    empty = d / 'e_early.md'; empty.write_text('nothing here\n')
    for a in (['--source', 'early attack'], ['--source', 'a friend']):
        ok(cli(d, 'review_findings.py', 'add', str(empty), '--change', 'e', *a).returncode == 1, f'{a}: nothing to record or unknown source')
    for bad in (['--round', 'two'], ['--date', 'yesterday'], ['--lines'], ['--frob', '1']):
        ok(cli(d, 'review_findings.py', 'add', str(report(d, 'o_review1')), '--change', 'o', *bad).returncode == 1, f'bad option {bad} refused')
    ok(cli(d, 'review_findings.py', 'add', str(d / 'absent.md'), '--change', 'o').returncode == 1, 'a missing report is refused')


def raw(**kw):
    r = dict(dict(record='review', date='2026-01-02', change='a', round='1', report='r', verdict='PASS', source='gated review'), **kw)
    if r['record'] == 'finding': r.update(verdict='', id='one')
    return ','.join(r.get(c, '') for c in rf.COLS) + '\n'


def test_cannot_run(t):
    """The ledger or the kinds missing or damaged: exit 2, never a number and never a write."""
    def both(d, name):
        before = snap(d)
        for r in (cli(d, 'review_findings.py', 'add', str(report(d, 'y_review1')), '--change', 'y'), cli(d, 'review_stats.py')):
            ok(r.returncode == 2 and 'CANNOT RUN' in r.stderr and 'Traceback' not in r.stderr, f'{name}: exit {r.returncode} {r.stderr[:200]}')
        ok(snap(d) == before, f'{name}: ledger untouched')
    head = ','.join(rf.COLS) + '\n'
    d = box(t); (d / SEED).write_text(head + raw()); ok(len(rf.read_rows(d)) == 1, 'the sample row itself is readable, so each damaged one differs in one way')
    for name, text in (('cut off row', head + 'review,2026-01-02,a'), ('short row', head + 'review,2026-01-02,a\n'), ('open quote', head + '"review,2026-01-02\n'), ('wrong header', 'a,b\n'), ('empty', ''), ('header only', head),
                       ('REAL with no kind', head + raw(record='finding', label='REAL')), ('bad verdict', head + raw(verdict='MAYBE')), ('bad date', head + raw(date='soon')),
                       ('unknown source', head + raw(source='hearsay', round='', verdict='')), ('early attack with a verdict', head + raw(source='early attack', round='')), ('gated with no round', head + raw(round=''))):
        d = box(t); (d / SEED).write_text(text); both(d, name)
        d = box(t); (d / rf.LEDGER / 'z_review1.csv').write_text(text); both(d, name + ', in one file beside a good one')
    d = box(t); (d / SEED).unlink(); both(d, 'no ledger file')
    d = box(t); (d / SEED).unlink(); (d / rf.LEDGER).rmdir(); both(d, 'no ledger folder')
    d = box(t); (d / rf.KINDS).unlink(); both(d, 'no kinds file')
    d = box(t); (d / rf.KINDS).write_text('{}\n'); both(d, 'no kinds in it')
    for name, text in (('missing', None), ('wrong header', 'a,b\n'), ('bad count', 'date,area,event,real,findings,source,sha\n2026-01-01,a,review,many,,x.md,0\n')):
        d = box(t); (d / rs.FIX).unlink()
        if text: (d / rs.FIX).write_text(text)
        r = cli(d, 'review_stats.py'); ok(r.returncode == 2 and rs.FIX in r.stderr, f'fix_rounds {name}: {r.returncode} {r.stderr[:200]}')


def test_killed_and_parallel(t):
    d = box(t); a = report(d, 'k_review1'); before = snap(d)
    code = ('import os, signal, sys\nsys.path.insert(0, sys.argv[1] + "/scripts")\nimport review_findings as rf\n'
            'os.link = lambda *a: os.kill(os.getpid(), signal.SIGKILL)\nrf.add(sys.argv[2], "k")\n')
    r = subprocess.run([sys.executable, '-c', code, str(d), str(a)], capture_output=True, timeout=60)
    ok(r.returncode == -signal.SIGKILL and {k: v for k, v in snap(d).items() if k.endswith('.csv')} == before, f'killed before the file is linked in: no half file ({r.returncode})')
    ok(cli(d, 'review_findings.py', 'add', str(a), '--change', 'k').returncode == 0 and len(added(d)) == 2, 'run again after the kill adds it once')
    slow = ('import sys, time\nsys.path.insert(0, sys.argv[1] + "/scripts")\nimport review_findings as rf\nreal = rf.append_rows\n'
            'rf.append_rows = lambda *a, **k: (time.sleep(0.3), real(*a, **k))\nrf.add(sys.argv[2], "p", int(sys.argv[3]))\n')      # widen the gap between read and write
    ps = [subprocess.Popen([sys.executable, '-c', slow, str(d), str(report(d, f'p{n}_review1')), str(n + 1)]) for n in range(4)]
    ok([p.wait(timeout=60) for p in ps] == [0] * 4, 'parallel adds run')
    ok(sorted(x['round'] for x in added(d) if x['change'] == 'p' and x['record'] == 'review') == list('1234'), 'no add is lost, rounds differ')


def test_nothing_left_out_in_silence(t):
    """First ledger review, R3 and N4: a row that looks like a finding is read or the report is refused, by every spelling tried."""
    d = box(t)
    row2 = '| two | REAL | logic | b.py | second |'
    good = '| one | REAL | logic | a.py | first |'
    for n, (name, rows, needle) in enumerate((('blank line before a row', (good, '', row2), 'in no table'), ('no leading bar', (good, row2[2:]), 'in no table'),
                               ('a row apart, further down', (good, '', 'text', '', row2), 'in no table'), ('empty label', (good, '| two |  | logic | b.py | second |'), 'label'),
                               ('too few cells', (good, '| two | REAL | logic |'), 'cells'), ('a bare bar in the text', (good, '| two | REAL | logic | b.py | run a | b |'), 'cells'))):
        for source in ('gated review', 'early attack'):
            try: rf.parse_report(report(d, f'r{n}{source[0]}', real=2, rows=rows), d, source); ok(False, f'{name} ({source}) accepted')
            except rf.Refused as e: ok(needle in str(e), f'{name} ({source}): {e}')
    nolabel = '| id | state | file:line | what |'
    for n, state in enumerate(('NOT CLOSED', '**PARTLY** (rest open)', 'OPEN', 'CHANGED', 'Not closed', 'still open', 'NOT FIXED', 'partly')):
        f = report(d, f's{n}', 'Verdict: PASS', real=0, rows=(f'| one | {state} | a.py | x |',), head=nolabel)
        try: rf.parse_report(f, d); ok(False, f'PASS over a row {state}')
        except rf.Refused as e: ok('not closed' in str(e), f'{state}: {e}')
    rf.parse_report(report(d, 'part', rows=(good, '| two | PARTLY | logic | b.py | rest |'), head='| id | label | kind | where | what |') if False else report(d, 'part', rows=('| one | REAL | logic | a.py | x |',)), d)
    f = report(d, 'closed', rows=(good, '| two | CLOSED | logic | a.py | x |', '| three | safe-but-noted | test gap | a.py | y |'), head='| id | label | kind | where | what |')
    out = rf.add(f, 'c', 1, root=d, dry=True)
    ok('CLOSED rows' in out and 'two' in out and 'three "test gap"' in out, f'what is not recorded is named: {out}')
    two = report(d, 'two', rows=(good, '', '| id | how bad | what |', '|---|---|---|', '| z | BLOCKER | y |'))
    out = rf.add(two, 'n', 1, root=d, dry=True); ok('no label in any row' in out and 'how bad' in out, f'a table that is not read is named: {out}')
    mixed = report(d, 'mixed', real=1, rows=('| one | REAL | logic | x |', '| two | whatever | logic | y |'), head='| id | state | kind | what |')
    try: rf.parse_report(mixed, d); ok(False, 'a table where only some rows carry a label')
    except rf.Refused as e: ok('some rows' in str(e), str(e))


def test_round_is_stated(t):
    """R4 and N2: the round comes from the report's name or --round, never from what happens to be in the files; one report counts once."""
    d = box(t)
    add = lambda f, c, *a: cli(d, 'review_findings.py', 'add', str(f), '--change', c, *a)
    r = add(report(d, 'z_review2'), 'z'); ok(r.returncode == 1 and 'add the missing report first' in r.stderr, f'review 2 before review 1: {r.stderr}')
    r = add(report(d, 'z_review2a'), 'z'); ok(r.returncode == 1 and 'missing' in r.stderr, f'part 2a before review 1: {r.stderr}')
    r = add(report(d, 'z_confirm'), 'z'); ok(r.returncode == 1 and '--round' in r.stderr, f'a name with no number: {r.stderr}')
    one = report(d, 'z_review1'); ok(add(one, 'z').returncode == 0, 'review 1')
    r = add(report(d, 'y_review1'), 'z'); ok(r.returncode == 1 and 'names review 1' in r.stderr, f'a second review 1 of one change: {r.stderr}')
    copy = d / 'z_copy_review2.md'; copy.write_bytes(one.read_bytes())
    r = add(copy, 'z'); ok(r.returncode == 1 and 'count twice' in r.stderr, f'the same bytes under another name: {r.stderr}')
    r = add(one, 'other'); ok(r.returncode == 1 and 'under the change z' in r.stderr, f'the same report for another change: {r.stderr}')
    r = add(report(d, 'z_review3'), 'z', '--round', '3'); ok(r.returncode == 0, f'--round states it: {r.stderr}')
    ok(rs.stats(rf.read_rows(d), 7, datetime.date.today() + datetime.timedelta(days=1))['double_claims'] == [], 'no conflict so far')
    R = lambda rnd, name, **kw: row('review', 'q', rnd, '2026-03-12', report=name, verdict='FAIL', **kw)
    rf.append_rows([R(2, 'q_review2')], d); rf.append_rows([R(2, 'q_other_review9')], d); rf.append_rows([R(2, 'n_review2', sha='')] if False else [row('review', 'n', 2, '2026-03-12', verdict='PASS', report='n_review2')], d)
    s = rs.stats(rf.read_rows(d), 7, datetime.date(2026, 3, 12))
    ok(s['no_first_review'] == ['n', 'q'] and s['changes'] == 0 and s['first_pass'] == 0, f'a change whose first review is not held is not a pass at first try: {s["no_first_review"]} {s["changes"]}')
    ok(s['double_claims'] and 'round 2 of q' in s['double_claims'][0], f'two reports claiming one round are named: {s["double_claims"]}')
    r = cli(d, 'review_findings.py', 'check'); ok(r.returncode == 1 and 'round 2 of q' in r.stdout, f'and check fails: {r.stdout}')


def test_check_and_kinds(t):
    d = box(t); folder = d / 'reports'; folder.mkdir()
    f = report(folder, 'k_review1', rows=('| one | REAL | a.py | x |',), head='| id | label | where | what |')
    add = lambda *a: cli(d, 'review_findings.py', 'add', str(f), '--change', 'k', *a)
    ok(add().returncode == 1, 'no kind column: refused')
    ok(add('--kind', 'one=logic', '--kind', 'two=logic').returncode == 1 and add('--kind', 'one=nonsense').returncode == 1 and add('--kind', 'one').returncode == 1, 'a --kind that names nothing, or no kind, is refused')
    r = add('--kind', 'one=logic'); ok(r.returncode == 0 and (d / rf.LEDGER / 'k_review1.csv').read_text().startswith('# kinds of one were given'), f'stated on the file: {r.stderr}')
    (d / SEED).write_text(','.join(rf.COLS) + '\n' + raw(report='seeded', change='zero'))
    check = lambda: cli(d, 'review_findings.py', 'check', str(folder))
    r = check(); ok(r.returncode == 0 and '0 fault' in r.stdout, f'clean: {r.stdout}{r.stderr}')
    report(folder, 'late_review1'); report(folder, 'late_early_attack2'); (folder / 'notes.md').write_text('x')
    r = check(); ok(r.returncode == 1 and 'late_review1.md is neither' in r.stdout and 'late_early_attack2.md' in r.stdout and 'notes' not in r.stdout, f'left-out reports are named: {r.stdout}')
    (d / rf.NOT_COUNTED).write_text('not read: [late_review1, late_early_attack2, k_review1]\n')
    ok(check().returncode == 0, 'listed reports are not faults')
    s = cli(d, 'review_stats.py'); ok('REPORTS NOT COUNTED (2' in s.stdout and 'late_review1' in s.stdout, f'the numbers say what they leave out, and drop what is in: {s.stdout}')
    (d / rf.NOT_COUNTED).write_text('[\n'); ok(cli(d, 'review_stats.py').returncode == 2, 'a damaged list is not an empty one')
    (d / rf.NOT_COUNTED).unlink(); ok('unknown' in cli(d, 'review_stats.py').stdout, 'no list reads as unknown, not none')
    f.write_text(f.read_text() + 'edited\n'); r = check(); ok(r.returncode == 1 and 'was changed' in r.stdout, f'an edited report: {r.stdout}')
    ok(cli(d, 'review_findings.py', 'check', str(d / 'nowhere')).returncode == 2, 'no such folder')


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
    return dict(dict(record=record, change=change, round=rnd, date=date, report=kw.pop('report', f'{change}_{rnd}'), source='gated review'), **kw)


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
    E = lambda i, kind, **kw: row('finding', 'a', '', '2026-03-12', report='a_early', source='early attack', id=i, label='REAL', kind=kind, **kw)
    rf.append_rows([row('review', 'a', '', '2026-03-12', report='a_early', source='early attack', verdict=''), E('one', 'logic', prevention='planned: a lint'), E('two', 'race', prevention='reviewer only: judgement')], d)
    s2 = rs.stats(rf.read_rows(d), 7, today)
    same = ('changes', 'first_pass', 'rounds_to_pass', 'failed_rounds', 'real', 'repeats', 'real_per_100_lines')
    ok(all(s2[k] == s[k] for k in same) and s2['early_real'] == 2, 'an early attack is no round and changes none of the review numbers')
    ok([(k['kind'], k['real'], k['early'], k['planned'], k['reviewer_only']) for k in s2['kinds'] if k['kind'] in ('logic', 'race')] == [('logic', 4, 1, 1, 0), ('race', 2, 1, 0, 1)], f'but its findings count in the kinds: {s2["kinds"]}')
    ok(s2['gaps'] == ['logic', 'race'], f'a planned or reviewer-only note on one finding does not close the kind: {s2["gaps"]}')
    rf.append_rows([dict(record='prevention', date='2026-03-12', kind='logic', prevention='test:tests/test_x.py')], d)
    s = rs.stats(rf.read_rows(d), 7, today)
    ok(s['gaps'] == ['race'] and s['kinds'][0]['prevention'] == ['test:tests/test_x.py'], 'a prevention row takes the kind off the to-do list')
    with open(d / rs.FIX, 'a') as fh: fh.write('2026-03-12,x,review,2,,docs/reviews/c_1a.md,0\n2026-03-12,x,review,0,,docs/reviews/unseen.md,0\n2026-01-01,x,review,0,,docs/reviews/ancient.md,0\n2026-03-12,x,review,0,,docs/reviews/some-area.review.md,0\n')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-12', '--days', '7', '--json')
    got = json.loads(r.stdout)[0] if r.returncode == 0 else {}
    ok(got.get('missing') == ['unseen'] and got.get('differs') == ['c_1a: fix_rounds 2, ledger 1'], f'cross-check with fix_rounds: {r.stderr} {got.get("missing")} {got.get("differs")}')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-12')
    ok(r.returncode == 0 and 'Last 7 days' in r.stdout and 'Last 30 days' in r.stdout and 'INCOMPLETE' in r.stdout, 'the default prints 7 and 30 days and says it is incomplete')
    for bad in (['--days', '0'], ['--days'], ['--as-of', 'x'], ['--nope']):
        ok(cli(d, 'review_stats.py', *bad).returncode == 1, f'{bad} refused')


def test_seed():
    """The first 138 rows are the seed (63 report rows for 61 rounds, 75 findings; append-only): they give the study's own figures."""
    seed = rf.read_file(ROOT / SEED, rf.kinds()[0])[:138]
    rv = [r for r in seed if r['record'] == 'review']; fd = [r for r in seed if r['record'] == 'finding']
    ok(len({(r['change'], r['round']) for r in rv}) == 61 and len({(r['change'], r['round']) for r in rv if r['verdict'] == 'FAIL'}) == 31, '61 rounds, 31 failed')
    ok(collections.Counter(r['kind'] for r in fd) == {'mismatch': 16, 'bypass': 14, 'failure-path': 9, 'fail-open': 8, 'decision': 7, 'record': 5, 'test-claim': 4, 'merge': 4, 'call-site': 3, 'race': 3, 'logic': 2}, 'the 75 findings by kind, as the study counted them')
    s = rs.stats(seed, 30, datetime.date(2026, 12, 23))
    ok((s['first_pass'], s['changes'], s['real'], s['failed_rounds']) == (1, 13, 75, 31), f'1 of 13 first reviews passed (cloud-checks is one change, five rounds): {s["first_pass"]} of {s["changes"]}')
    notes = collections.Counter(r['prevention'].split(':')[0] for r in fd if r['prevention'])
    ok(notes == {'planned': 13, 'test': 5, 'reviewer only': 7} and s['gaps'] == [k['kind'] for k in s['kinds']], f'notes per finding, and no kind is closed by them: {notes}')
    ok(all((ROOT / r['prevention'][5:].split()[0]).is_file() for r in fd if r['prevention'].startswith('test:')), 'every test named as a prevention exists')


def changed_history(root):
    """Ledger files this branch started from that it no longer holds byte for byte (a file is written once). Against the MERGE BASE: a branch that is
    only behind main has changed nothing."""
    def git(*a): return subprocess.run(['git', '-C', str(root), *a], capture_output=True, check=True).stdout
    try: base = git('merge-base', 'origin/main', 'HEAD').decode().strip()
    except subprocess.CalledProcessError: return ['no merge base with origin/main (fetch it): the history cannot be compared']
    names = git('ls-tree', '-r', '--name-only', base, '--', rf.LEDGER).decode().split()
    return [n for n in names if not (root / n).is_file() or (root / n).read_bytes() != git('show', f'{base}:{n}')]


def test_history(t):
    ok(changed_history(ROOT) == [], f'the ledger keeps every file that is on origin/main: {changed_history(ROOT)}')
    d = box(t)
    def git(*a): subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True)
    rf.append_rows([row('review', 'a', 1, '2026-03-10', verdict='FAIL')], d)
    git('init', '-q'); git('add', '-A'); git('commit', '-qm', 'b'); git('update-ref', 'refs/remotes/origin/main', 'HEAD')
    ok(changed_history(d) == [], 'unchanged history passes')
    led = d / rf.LEDGER / 'a_1.csv'; led.write_text(led.read_text().replace(',FAIL,', ',PASS,'))
    ok(changed_history(d) == [f'{rf.LEDGER}/a_1.csv'], 'an edited verdict is caught')
    led.unlink(); ok(changed_history(d) == [f'{rf.LEDGER}/a_1.csv'], 'a deleted file is caught')
    git('checkout', '-q', '--', '.'); git('checkout', '-qb', 'side'); git('checkout', '-qb', 'ahead')
    rf.append_rows([row('review', 'b', 1, '2026-03-10', verdict='FAIL')], d); git('add', '-A'); git('commit', '-qm', 'main moves'); git('update-ref', 'refs/remotes/origin/main', 'HEAD'); git('checkout', '-q', 'side')
    ok(changed_history(d) == [], f'a branch that is only behind main is not at fault: {changed_history(d)}')
    git('update-ref', '-d', 'refs/remotes/origin/main'); ok('no merge base' in changed_history(d)[0], 'no origin/main is said, not crashed')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as t:
        for f in (test_parser, test_add, test_nothing_left_out_in_silence, test_round_is_stated, test_check_and_kinds, test_cannot_run, test_killed_and_parallel, test_lines, test_numbers, test_history): f(t)
        test_seed()
    print('FAILED: %d' % len(FAILS) if FAILS else 'review findings: ok')
    sys.exit(1 if FAILS else 0)
