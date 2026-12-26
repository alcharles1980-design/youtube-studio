"""The review-findings ledger and its numbers (scripts/review_findings.py, scripts/review_stats.py). Run: python3 tests/test_review_findings.py
The report reader (the reviewer brief's format and the malformed ones), a small history with known answers, the seeded history against the
study it came from, a ledger file never changing, and the ways each command must refuse instead of saying all is well."""
import collections, contextlib, csv, datetime, io, json, os, pathlib, re, shutil, signal, subprocess, sys, tempfile
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
import review_findings as rf, review_stats as rs      # noqa: E402

FAILS = []
SEED = rf.LEDGER + '/0_seed.csv'
SHAS, TEMPLATE = {}, []      # commit n of the scratch repository is dated n March 2026


def make_repo(t):
    r = pathlib.Path(tempfile.mkdtemp(dir=t))
    def git(*a, when=None):
        env = dict(os.environ, GIT_COMMITTER_DATE=when, GIT_AUTHOR_DATE=when) if when else None
        return subprocess.run(['git', '-C', str(r), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True, env=env).stdout.strip()
    git('init', '-q')
    for n in range(1, 10):
        git('commit', '-qm', f'c{n}', '--allow-empty', when=f'2026-03-0{n}T12:00:00 -0500'); SHAS[n] = git('rev-parse', 'HEAD')
    TEMPLATE.append(r)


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
    shutil.copytree(TEMPLATE[0] / '.git', d / '.git')
    (d / SEED).write_text('# comment\n' + ','.join(rf.COLS) + '\n' + raw(report='seeded', change='zero'))
    (d / rs.FIX).write_text('date,area,event,real,findings,source,sha\n')
    return d


def report(d, name, verdict='Verdict: FAIL', real=1, rows=None, head='| id | label | kind | file:line | command and output |', commit=''):
    """commit: '' = the commit of the number in the name (review2 -> commit 2), None = the report names none."""
    f = d / f'{name}.md'
    if rows is None: rows = (f'| one | REAL | fail-open | `scripts/a.py:3` | it passes `a | b` in {name} |',)      # a finding's words are its identity: each report has its own
    m = re.search(r'review(\d*)', name)
    if commit == '': commit = SHAS.get(int(m[1] or 1) if m else 1, SHAS[1])
    f.write_text('\n'.join(['Area: ship-checks', f'Report: {name}', verdict, f'REAL findings: {real}', *([f'Reviewed commit: {commit}'] if commit else []), '', head, '|' + '---|' * (head.count('|') - 1), *rows, '']))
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
    refused(d, report(d, 'notclosed', 'Verdict: PASS', real=0, rows=('| one | NOT CLOSED | logic | a | x |',)), 'not closed')
    ok(rf.parse_report(report(d, 'stillopen', real=0, rows=('| one | NOT CLOSED | logic | a | x |',)), d) == ('FAIL', []) and 'one' in rf.NOTES[0], 'under FAIL a still-open row is named, not recorded again')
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
    r = cli(d, 'review_findings.py', 'add', str(early), '--change', 'x', '--source', 'early attack'); ok(r.returncode == 1 and '--date' in r.stderr, f"no commit: the day is stated, never today's: {r.stderr}")
    r = cli(d, 'review_findings.py', 'add', str(early), '--change', 'x', '--source', 'early attack', '--date', '2026-03-02')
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
    r = dict(dict(record='review', date='2026-01-02', change='a', round='1', report='r', verdict='PASS', source='gated review', commit='abcdef1' + '0' * 33, commit_date='2026-01-02T00:00:00Z', date_from='git'), **kw)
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
                       ('gated with no commit', head + raw(commit='')), ('commit date from nowhere', head + raw(date_from='guess')), ('unknown source', head + raw(source='hearsay', round='', verdict='')), ('early attack with a verdict', head + raw(source='early attack', round='')), ('gated with no round', head + raw(round=''))):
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
            'rf.append_rows = lambda *a, **k: (time.sleep(0.3), real(*a, **k))\nrf.add(sys.argv[2], "p")\n')      # widen the gap between read and write
    ps = [subprocess.Popen([sys.executable, '-c', slow, str(d), str(report(d, f'p{n}_review1', commit=SHAS[n + 1]))]) for n in range(4)]
    ok([p.wait(timeout=60) for p in ps] == [0] * 4, 'parallel adds run')
    ok(sorted(x['round'] for x in rf.numbered(added(d)) if x['change'] == 'p' and x['record'] == 'review') == [1, 2, 3, 4], 'no add is lost, rounds differ')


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
    for n, state in enumerate(('PARTIALLY CLOSED', 'UNFIXED', 'REOPENED', 'open', 'NOT DONE', 'NO', 'FAILS', 'REGRESSED', 'half closed', 'CLOSED?', 'not yet', 'STILL REAL', 'REMAINS', 'not addressed')):
        try: rf.parse_report(report(d, f'o{n}', 'Verdict: PASS', real=0, rows=(f'| one | {state} | a.py | x |',), head=nolabel), d); ok(False, f'PASS over a state of {state}')
        except rf.Refused as e: ok(any(w in str(e) for w in ('not closed', 'tables hold', 'is not REAL')), f'{state}: {e}')
    ok(rf.parse_report(report(d, 'done', 'Verdict: PASS', real=0, rows=('| one | CLOSED (round 2) | a.py | partly no |',), head=nolabel), d) == ('PASS', []), 'only the state cell of the row is read, not words elsewhere')
    mix = report(d, 'brief', rows=('| one | CLOSED | logic | a | x |', '| two | NOT CLOSED | logic | a | y |', '| three | NOT CLOSED (REAL) | logic | a | z |'), head='| id | CLOSED / NOT CLOSED / REAL / cosmetic / safe-but-noted | kind | where | what |')
    ok([(g['id'], g['label']) for g in rf.parse_report(mix, d)[1]] == [('three', 'still-open')], "the brief's heading: closed and still-open rows are not new findings; a still-open row marked REAL is counted")
    now = report(d, 'now', 'Verdict: PASS', real=0, rows=('| one | REAL (money), now CLOSED | logic | a | y |',))
    ok([g['label'] for g in rf.parse_report(now, d)[1]] == ['fixed-REAL'], 'found and fixed: a finding, and not an open one')
    # a table row outside a table, whatever its label spells
    closed = '| one | CLOSED | a.py | x |'
    for n, rows in enumerate(((closed, '', '| two | NOT CLOSED | a.py | x |'), (closed, '', 'two | NOT CLOSED | a.py | x |'), (closed, '', '| two | REAL - open | a.py | x |'), (closed, '', '| two | REAL: money | a.py | x |'))):
        for source in ('gated review', 'early attack'):
            try: rf.parse_report(report(d, f'x{n}{source[0]}', 'Verdict: PASS', real=0, rows=rows, head=nolabel), d, source); ok(False, f'detached row accepted: {rows[-1]} ({source})')
            except rf.Refused as e: ok('in no table' in str(e), f'{rows[-1]}: {e}')
    f = report(d, 'closed', rows=(good, '| two | CLOSED | logic | a.py | x |', '| three | safe-but-noted | test gap | a.py | y |'), head='| id | label | kind | where | what |')
    out = rf.add(f, 'c', root=d, dry=True)
    ok('CLOSED rows' in out and 'two' in out and 'three "test gap"' in out, f'what is not recorded is named: {out}')
    two = report(d, 'two', rows=(good, '', '| id | how bad | what |', '|---|---|---|', '| z | BLOCKER | y |'))
    out = rf.add(two, 'n', root=d, dry=True); ok('no label in any row' in out and 'how bad' in out, f'a table that is not read is named: {out}')
    mixed = report(d, 'mixed', real=1, rows=('| one | REAL | logic | x |', '| two | whatever | logic | y |'), head='| id | state | kind | what |')
    ok([g['id'] for g in rf.parse_report(mixed, d)[1]] == ['one'] and 'two' in rf.NOTES[0], 'in a state table an unknown state is named as still open')
    try: rf.parse_report(report(d, 'mixed2', real=1, rows=('| one | REAL | logic | x |', '| two | REAL maybe | logic | y |'), head='| id | state | kind | what |'), d); ok(False, 'an unknown spelling of REAL in a state table')
    except rf.Refused as e: ok('is not REAL' in str(e), str(e))
    bare = report(d, 'some', real=1, rows=('| one | REAL | x |', '| two | whatever | y |'), head='| id | how | what |')
    try: rf.parse_report(bare, d); ok(False, 'a table where only some rows carry a label')
    except rf.Refused as e: ok('some rows' in str(e) or 'kind' in str(e), str(e))


def test_tables_that_are_not_findings(t):
    d = box(t)
    f = report(d, 'j', rows=('| one | REAL | logic | a.py | x |', '', '| item | judgement |', '|---|---|', '| stale words | note |', '| a thread | cosmetic |'))
    ok([g['id'] for g in rf.parse_report(f, d)[1]] == ['one'] and 'judgement' in rf.NOTES[0], 'a table with no id, label or kind column is named, not read')


def heads(d, change):
    """(report, round as counted) of a change's reviews."""
    return {r['report']: r['round'] for r in rf.numbered(rf.read_rows(d), d) if r['change'] == change and r['record'] == 'review' and r['source'] == 'gated review'}


def test_round_is_the_commit(t):
    """Main chat, 24 Dec: a round is the reviewed commit; rounds are ordered by its committer date (same date: sha); no file time or name decides."""
    add = lambda d, f, *a: cli(d, 'review_findings.py', 'add', str(f), '--change', 'w', *a)
    d = box(t)
    # the later round is added FIRST and its file is OLDER: neither changes anything
    second = report(d, 'w_review2', 'Verdict: PASS', 0, rows=()); os.utime(second, (1000, 1000))
    first = report(d, 'w_review1'); os.utime(first, (5000, 5000))
    r = add(d, second); ok(r.returncode == 0 and 'an earlier report may be missing' in r.stdout, f'added, and said: {r.stdout}{r.stderr}')
    r = add(d, first); ok(r.returncode == 0 and 'round 1, FAIL' in r.stdout, f'{r.stdout}{r.stderr}')
    ok(heads(d, 'w') == {'w_review1': 1, 'w_review2': 2}, f'ordered by the commits: {heads(d, "w")}')
    s = rs.stats(rf.read_rows(d), 30, datetime.date(2026, 3, 20))
    ok((s['changes'], s['first_pass']) == (1, 0), f'the failed first review is not hidden behind the pass: {s["first_pass"]} of {s["changes"]}')
    got = {r['report']: (r['commit'], r['commit_date'], r['date_from'], r['date']) for r in rf.read_rows(d) if r['record'] == 'review' and r['change'] == 'w'}
    ok(got['w_review1'] == (SHAS[1], '2026-03-01T17:00:00Z', 'git', '2026-03-01'), f'the date is read from git and stored; the day is the commit\'s: {got["w_review1"]}')
    r = add(d, report(d, 'w_review2_confirm_B', commit=SHAS[2][:9])); ok(r.returncode == 0 and 'round 2' in r.stdout, f'a part, by a short sha: {r.stdout}{r.stderr}')
    r = add(d, report(d, 'w_second_look', commit=SHAS[2])); ok(r.returncode == 0 and 'round 2' in r.stdout, f'whatever it is called: {r.stdout}{r.stderr}')
    # names that run against the commits: counted by the commits, one line said
    r = add(d, report(d, 'w_review9', commit=SHAS[3])); ok(r.returncode == 0 and 'round 3' in r.stdout, f'{r.stdout}{r.stderr}')
    r = add(d, report(d, 'w_review3', commit=SHAS[4])); ok(r.returncode == 0 and 'round 4' in r.stdout and 'w_review9 is round 3, w_review3 round 4' in r.stdout, f'the cross-check: {r.stdout}{r.stderr}')
    for tool, a in (('review_findings.py', ['check']), ('review_stats.py', [])):
        r = cli(d, tool, *a); ok(r.returncode == 0 and 'w_review9 is round 3' in r.stdout, f'{tool} prints it and passes: {r.stdout}{r.stderr}')
    # a commit git does not know
    r = add(d, report(d, 'w_review5', commit='0123456' + 'a' * 33)); ok(r.returncode == 1 and '--commit-date' in r.stderr, f'unknown commit, no date: {r.stderr}')
    r = add(d, report(d, 'w_review5', commit='0123456' + 'a' * 33), '--commit-date', 'soon'); ok(r.returncode == 1, 'a date that is none')
    r = add(d, report(d, 'w_review5', commit='0123456' + 'a' * 33), '--commit-date', '2026-03-02T13:00'); ok(r.returncode == 0 and 'STATED' in r.stdout and 'round 3' in r.stdout, f'stated, said, and ordered by it: {r.stdout}{r.stderr}')
    mine = next(r for r in rf.read_rows(d) if r['report'] == 'w_review5' and r['record'] == 'review'); ok((mine['date_from'], mine['commit_date']) == ('stated', '2026-03-02T18:00:00Z'), f'the row says stated, on Albert\'s clock: {mine}')
    r = add(d, report(d, 'w_review8', commit=SHAS[8]), '--commit-date', '2026-03-02'); ok(r.returncode == 1 and 'read from git' in r.stderr, f'git knows it: no stated date: {r.stderr}')
    r = add(d, report(d, 'w_x', commit=SHAS[2]), '--commit-date', '2026-03-09'); ok(r.returncode == 1 and 'held already' in r.stderr, f'{r.stderr}')
    # a report that names no commit
    none = report(d, 'w_review6', commit=None)
    r = add(d, none); ok(r.returncode == 1 and '--commit SHA' in r.stderr, f'its number decides nothing: {r.stderr}')
    r = add(d, none, '--round', '9'); ok(r.returncode == 1 and 'joins a round the ledger holds' in r.stderr, f'{r.stderr}')
    r = add(d, none, '--commit', 'xyz'); ok(r.returncode == 1, 'not a sha')
    r = add(d, report(d, 'w_y', commit=SHAS[2]), '--round', '1'); ok(r.returncode == 1 and 'no --round' in r.stderr, f'the commit decides: {r.stderr}')
    r = add(d, report(d, 'w_y', commit=SHAS[2]), '--commit', SHAS[3]); ok(r.returncode == 1 and 'names none' in r.stderr, f'{r.stderr}')
    r = add(d, none, '--round', '1'); ok(r.returncode == 0 and heads(d, 'w')['w_review6'] == 1, f'--round joins a held round: {r.stdout}{r.stderr}')
    r = add(d, report(d, 'w_review7', commit=None), '--commit', SHAS[7]); ok(r.returncode == 0 and heads(d, 'w')['w_review7'] == 6, f'--commit states it: {r.stdout}{r.stderr} {heads(d, "w")}')
    # the same date: by sha
    e = box(t)
    for name, sha in (('w_review1', 'bbbbbb2' + 'c' * 33), ('w_review2', 'aaaaaa1' + 'c' * 33)): ok(add(e, report(e, name, commit=sha), '--commit-date', '2026-03-02').returncode == 0, name)
    ok(heads(e, 'w') == {'w_review2': 1, 'w_review1': 2}, f'equal dates order by sha: {heads(e, "w")}')
    # two branches, each a part of one round; merged, one round that fails
    base = box(t); ok(add(base, report(base, 'w_review1')).returncode == 0, 'base')
    one, two = (pathlib.Path(tempfile.mkdtemp(dir=t)) / 'r' for _ in range(2))
    shutil.copytree(base, one); shutil.copytree(base, two)
    ok(add(one, report(one, 'w_review2', 'Verdict: PASS', 0, rows=())).returncode == 0 and add(two, report(two, 'w_review2b')).returncode == 0, 'two parts')
    shutil.copy(two / rf.LEDGER / 'w_review2b.csv', one / rf.LEDGER)
    ok(heads(one, 'w') == {'w_review1': 1, 'w_review2': 2, 'w_review2b': 2} and cli(one, 'review_findings.py', 'check').returncode == 0, f'one round 2: {heads(one, "w")}')
    ok(rs.stats(rf.read_rows(one), 30, datetime.date(2026, 3, 20))['failed_by_change']['w'] == 2, 'the round fails when any part fails')
    for line, want in (('Reviewed commit: 0123abcd', '0123abcd'), ('Commit reviewed: 72155d88 (x)', '72155d88'), ('Reviewed: fix diff 6f2f80eb..1de6c01e on ops/x', '1de6c01e'),
                       ('Reviewed: delta 85c97e70..6c74ad32 of x', '6c74ad32'), ('Reviewed in /home/claude/defaced against main', ''), ('no such line', '')):
        ok(rf.reviewed_commit(line) == want, f'{line!r}: {rf.reviewed_commit(line)!r}')


def test_counted_once(t):
    """L3-2 and L3-3: still open, or fixed inside the report, is one finding, where it was first reported REAL."""
    d = box(t)
    add = lambda f, *a: cli(d, 'review_findings.py', 'add', str(f), '--change', 'k', *a)
    R = lambda i, label: f'| {i} | {label} | logic | a.py | x |'
    ok(add(report(d, 'k_review1', real=1, rows=(R('A1', 'REAL'),))).returncode == 0, 'first')
    r = add(report(d, 'k_review2', real=2, rows=(R('A1', 'NOT CLOSED (REAL)'), R('B1', 'NOT CLOSED (REAL)')))); ok(r.returncode == 0, f'still open rows: {r.stderr}')
    got = [(x['report'], x['id'], x['label']) for x in rf.read_rows(d) if x['change'] == 'k' and x['record'] == 'finding']
    ok(got == [('k_review1', 'A1', 'REAL'), ('k_review2', 'A1', 'still-open'), ('k_review2', 'B1', 'still-open')], f'stored as still open, under the first row\'s id: {got}')
    found, m = rf.distinct(rf.numbered(rf.read_rows(d)))
    ok((sorted((x['id'], int(x['round'])) for x in found), m) == ([('A1', 1), ('B1', 2)], 3), f'A1 once in round 1; B1 was never REAL before, so it counts: {found} {m}')
    f = report(d, 'k_review3', 'Verdict: PASS', real=0, rows=(R('C1', 'REAL (money), now CLOSED'), R('A1', 'REAL, now CLOSED'), R('D1', 'safe-but-noted, now CLOSED')))
    r = add(f); ok(r.returncode == 0, f'found and fixed in one report: {r.stderr}')
    found, m = rf.distinct(rf.numbered(rf.read_rows(d)))
    ok((sorted((x['id'], int(x['round'])) for x in found), m) == ([('A1', 1), ('B1', 2), ('C1', 3)], 5), f'C1 counted, A1 not again: {found} {m}')
    s = rs.stats(rf.read_rows(d), 30, datetime.date(2026, 3, 20))
    ok((s['real'], s['failed_by_change']['k']) == (3, 3), f'a round that found and fixed a REAL finding failed: {s["real"]} {s["failed_by_change"]}')
    r = cli(d, 'review_stats.py'); ok('3 distinct real findings (5 rows)' in r.stdout, f'printed: {r.stdout}')
    for n, (label, verdict) in enumerate((('CLOSED - not', 'closed'), ('CLOSED, but its fix brings N1', 'closed'), ('CLOSED as cosmetic', 'closed'), ('CLOSED (not for the tail)', 'closed'), ('NOT CLOSED (REAL)', 'closed'))):
        for head in ('| id | state | file:line | what |', '| id | label | file:line | what |'):
            try: rf.parse_report(report(d, f'z{n}', 'Verdict: PASS', real=0, rows=(f'| one | {label} | a.py | x |',), head=head), d); ok(False, f'PASS over {label}')
            except rf.Refused: pass
    ok(rf.parse_report(report(d, 'zz', 'Verdict: PASS', real=0, rows=('| one | **CLOSED** (documented) | a.py | x |',), head='| id | state | file:line | what |'), d) == ('PASS', []), 'CLOSED with a note is closed')


def test_check_and_kinds(t):
    d = box(t); folder = d / 'reports'; folder.mkdir()
    f = report(folder, 'k_review1', rows=('| one | REAL | a.py | x |',), head='| id | label | where | what |')
    add = lambda *a: cli(d, 'review_findings.py', 'add', str(f), '--change', 'k', *a)
    over = lambda row_, kind, report_='k_review1', reason='from the row': (d / rf.OVERRIDES).write_text(f'- {{report: {report_}, row: "{row_}", kind: "{kind}", reason: "{reason}"}}\n')
    ok(add().returncode == 1, 'no kind column: refused')
    over('two', 'logic'); r = add(); ok(r.returncode == 1, f'an override of another row gives no kind: {r.stderr}')
    full = report(folder, 'kk_review1', rows=('| one | REAL | race | a.py | x |',)); over('two', 'logic', 'kk_review1')
    r = cli(d, 'review_findings.py', 'add', str(full), '--change', 'kk', '--dry-run'); ok(r.returncode == 1 and 'does not have: two' in r.stderr, f'an override of a row the report lacks: {r.stderr}'); full.unlink()
    for bad in (('one', 'nonsense'), ('one', 'logic', 'k_review1', '')):
        over(*bad); r = add(); ok(r.returncode == 2 and rf.OVERRIDES in r.stderr, f'a damaged override {bad}: {r.returncode} {r.stderr}')
    over('one', 'logic'); before = f.read_bytes()
    r = add(); ok(r.returncode == 0 and (d / rf.LEDGER / 'k_review1.csv').read_text().startswith('# kinds of one are stated in') and f.read_bytes() == before, f'stated on the file, the report not edited: {r.stderr}')
    named = report(folder, 'kk_review1', rows=('| one | REAL | race | a.py | x |',))
    over('one', 'logic', 'kk_review1'); r = cli(d, 'review_findings.py', 'add', str(named), '--change', 'kk', '--dry-run')
    ok(r.returncode == 1 and 'does not replace' in r.stderr, f"a reviewer's own kind is never replaced: {r.stdout}{r.stderr}")
    over('one', 'race', 'kk_review1'); r = cli(d, 'review_findings.py', 'add', str(named), '--change', 'kk', '--dry-run'); ok(r.returncode == 1 and 'restate' in r.stderr, f'nor restated: {r.stderr}')
    over('one', 'logic'); named.unlink()
    for tool in ('review_stats.py', 'review_findings.py'):
        r = cli(d, tool, *(['check'] if tool == 'review_findings.py' else [])); ok('1 kind(s) come from' in r.stdout, f'{tool} says how many: {r.stdout}{r.stderr}')
    r = cli(d, 'review_stats.py'); ok('[override] k_review1 one=logic' in r.stdout, f'the rows are printed: {r.stdout}')
    over('one', 'race'); ok(cli(d, 'review_findings.py', 'check').returncode == 1 and cli(d, 'review_stats.py').returncode == 2, 'an override the ledger does not agree with is a fault')
    over('one', 'logic')
    (d / SEED).write_text(','.join(rf.COLS) + '\n' + raw(report='seeded', change='zero'))
    check = lambda: cli(d, 'review_findings.py', 'check', str(folder))
    r = check(); ok(r.returncode == 0 and '0 fault' in r.stdout, f'clean: {r.stdout}{r.stderr}')
    report(folder, 'late_review1'); (folder / 'late_early_attack2.md').write_text('EARLY ATTACK\n'); (folder / 'notes.md').write_text('x')
    (folder / 'lock_probe.md').write_text('# probe\n\n| id | label | what |\n|---|---|---|\n| a | **REAL** | x |\n')
    r = check(); ok('lock_probe.md is neither' in r.stdout, f'a table with a REAL row under any name: {r.stdout}'); (folder / 'lock_probe.md').unlink()
    for name, line in (('x_second_look', 'Verdict: PASS'), ('x_audit', 'Area: status'), ('x_recheck', 'REAL findings: 0'), ('x_more', 'REAL open: 2')): (folder / f'{name}.md').write_text(f'title\n{line}\n')
    r = check(); ok(r.returncode == 1 and all(f'{n}.md is neither' in r.stdout for n in ('late_review1', 'late_early_attack2', 'x_second_look', 'x_audit', 'x_recheck', 'x_more')) and 'notes' not in r.stdout and '1 other .md' in r.stdout, f'left-out reports are named: {r.stdout}')
    (d / rf.NOT_COUNTED).write_text('not read: [late_review1, late_early_attack2, k_review1, x_second_look, x_audit, x_recheck, x_more]\nnot a review report: [zz]\n')
    ok(check().returncode == 0, 'listed reports are not faults')
    s = cli(d, 'review_stats.py'); ok('6 reports, 1 pages that are not reports' in s.stdout and 'not a review report: zz' in s.stdout and 'late_review1' in s.stdout, f'the numbers say what they leave out, and drop what is in: {s.stdout}')
    shutil.copy(d / rf.LEDGER / 'k_review1.csv', d / rf.LEDGER / 'k_review2.txt'); r = cli(d, 'review_stats.py'); ok(r.returncode == 2 and 'k_review2.txt' in r.stderr, f'a file in the ledger folder that would not be read: {r.stderr}'); (d / rf.LEDGER / 'k_review2.txt').unlink()
    (d / rf.NOT_COUNTED).write_text('not read: late_review1\n'); ok(cli(d, 'review_stats.py').returncode == 2, 'a name without its brackets is not read letter by letter')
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
    r = dict(record=record, change=change, round=rnd, date=date, report=kw.pop('report', f'{change}_{rnd}'), source='gated review')
    sha = lambda n: f'{change}{n}'.encode().hex()[:12].ljust(40, '0')
    if record == 'review': r.update(sha=rf.hashlib.sha256(r['report'].encode()).hexdigest())      # a row `add` writes always holds the report's sha256, its own
    if rnd != '': r.update(commit=sha(rnd), commit_date=f'2026-01-{int(rnd):02d}T00:00:00Z', date_from='git', ancestors=' '.join(sha(n) for n in range(1, int(rnd))))
    return dict(r, **kw)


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


def stat(d):
    return rs.stats(rf.read_rows(d), 30, datetime.date(2026, 3, 20), d)


def put(d, name, change, *a, **kw):
    r = cli(d, 'review_findings.py', 'add', str(report(d, name, **kw)), '--change', change, *a)
    ok(r.returncode == 0, f'{name}: {r.stdout}{r.stderr}')
    return r


PASS = dict(verdict='Verdict: PASS', real=0, rows=())


def test_finding_L4_1(t):
    """Review 4: a second-review PASS is not a first pass when the first review is not in the ledger."""
    d = box(t); put(d, 'h_review2', 'h', **PASS)
    s = stat(d); ok((s['changes'], s['first_pass'], s['no_first_review']) == (0, 0, ['h']), f'withheld and named: {s["first_pass"]} of {s["changes"]}, {s.get("no_first_review")}')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-20'); ok('NOT COUNTED as changes' in r.stdout and ': h' in r.stdout, f'printed: {r.stdout}{r.stderr}')
    put(d, 'h_review1', 'h')
    s = stat(d); ok((s['changes'], s['first_pass'], s['no_first_review']) == (1, 0, []), f'counted once its first review is in: {s["first_pass"]} of {s["changes"]}')


def commit(d, msg, parent, day):
    """A commit in the box's repository, hung on `parent`, committed on `day` March 2026."""
    env = dict(os.environ, GIT_COMMITTER_DATE=f'2026-03-{day:02d}T12:00:00 -0500', GIT_AUTHOR_DATE=f'2026-03-{day:02d}T12:00:00 -0500')
    return subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit-tree', f'{parent}^{{tree}}', '-p', parent, '-m', msg], check=True, capture_output=True, text=True, env=env).stdout.strip()


# one test for each REAL finding of the four reviews: each goes red when the guard for its finding is taken out

def test_finding_R1(t):
    """Review 1: 21 findings were missing from the ledger in silence."""
    d = box(t); folder = d / 'reports'; folder.mkdir(); report(folder, 'm_review1')
    (d / SEED).write_text(','.join(rf.COLS) + '\n' + raw(report='seeded', change='zero'))
    r = cli(d, 'review_findings.py', 'check', str(folder)); ok(r.returncode == 1 and 'm_review1.md is neither' in r.stdout, f'a report left out is a fault: {r.stdout}')
    (d / rf.NOT_COUNTED).write_text('not read yet: [m_review1]\n')
    r = cli(d, 'review_stats.py'); ok('1 reports, 0 pages' in r.stdout and 'm_review1' in r.stdout, f'and one listed is named beside the numbers: {r.stdout}')


def test_finding_R2(t):
    """Review 1: later rounds filed under a second change id were counted as another change that passed."""
    d = box(t); put(d, 'cc_review3', 'cc-part-2', **PASS); put(d, 'cc_review4', 'cc-part-2', **PASS)
    s = stat(d); ok((s['changes'], s['first_pass'], s['no_first_review']) == (0, 0, ['cc-part-2']), f'no first pass is claimed for it: {s["first_pass"]} of {s["changes"]}')


def test_finding_R3(t):
    """Review 1: finding rows were skipped, or cut, in silence. Each case's count line agrees with what a silent reader would keep, so only the
    guard for that row refuses it."""
    d = box(t); one = '| one | REAL | logic | a.py | x |'
    for n, (needle, real, rows) in enumerate((('in no table', 1, (one, '', '| two | REAL | logic | b.py | y |')), ('cells', 2, (one, '| two | REAL | logic |')),
                                              ('cells', 2, (one, '| two | REAL | logic | b.py | a | b |')), ('label', 1, (one, '| two |  | logic | b.py | y |')))):
        try: rf.parse_report(report(d, f'r{n}_review1', real=real, rows=rows), d); ok(False, f'accepted: {rows[1:]}')
        except rf.Refused as e: ok(needle in str(e), f'{rows[1:]}: {e}')
    for source in ('gated review', 'early attack'):
        try: rf.parse_report(report(d, f'n{source[0]}_review1', real=1, rows=(one, 'two | REAL | logic | b.py | y |')), d, source); ok(False, f'no leading bar accepted ({source})')
        except rf.Refused as e: ok('in no table' in str(e), f'no leading bar ({source}): {e}')
    try: rf.parse_report(report(d, 'p_review1', 'Verdict: PASS', real=0, rows=('| one | NOT CLOSED | a.py | x |',), head='| id | state | file:line | what |'), d); ok(False, 'PASS over a row NOT CLOSED')
    except rf.Refused as e: ok('not closed' in str(e), f'PASS over a row NOT CLOSED: {e}')


def test_finding_R4(t):
    """Review 1: two branches each stored "round 2" for two different reviews."""
    base = box(t); put(base, 'w_review1', 'w')
    one, two = (pathlib.Path(tempfile.mkdtemp(dir=t)) / 'r' for _ in range(2))
    shutil.copytree(base, one); shutil.copytree(base, two)
    put(one, 'w_review2', 'w'); put(two, 'w_other', 'w', commit=SHAS[3])
    shutil.copy(two / rf.LEDGER / 'w_other.csv', one / rf.LEDGER)
    ok(heads(one, 'w') == {'w_review1': 1, 'w_review2': 2, 'w_other': 3}, f'two different reviews are two rounds: {heads(one, "w")}')


def test_finding_L2_1(t):
    """Review 2: a confirmation beside the fresh review of one round became a permanent fault."""
    d = box(t); put(d, 'w_review1', 'w'); put(d, 'w_review2', 'w', **PASS); put(d, 'w_review2_confirm', 'w', commit=SHAS[2], **PASS)
    r = cli(d, 'review_findings.py', 'check'); ok(r.returncode == 0 and heads(d, 'w') == {'w_review1': 1, 'w_review2': 2, 'w_review2_confirm': 2}, f'one round 2: {heads(d, "w")} {r.stdout}')


def test_finding_L2_5(t):
    """Review 2: `check` chose reports by their names and passed over real ones."""
    d = box(t); folder = d / 'reports'; folder.mkdir(); (folder / 'x_second_look.md').write_text('title\nVerdict: PASS\n')
    r = cli(d, 'review_findings.py', 'check', str(folder)); ok(r.returncode == 1 and 'x_second_look.md is neither' in r.stdout, f'by what it holds: {r.stdout}{r.stderr}')


def test_finding_L3_1(t):
    """Review 3: the order of rounds was the report file's time."""
    d = box(t)
    later = report(d, 'q_review2', **PASS); os.utime(later, (1000, 1000)); first = report(d, 'q_review1'); os.utime(first, (5000, 5000))
    for f in (later, first): ok(cli(d, 'review_findings.py', 'add', str(f), '--change', 'q').returncode == 0, f.name)
    ok(heads(d, 'q') == {'q_review1': 1, 'q_review2': 2} and stat(d)['first_pass'] == 0, f'the commits order them: {heads(d, "q")}')


def test_finding_L4_2(t):
    """Review 4: two commits of one date were ordered by sha, a coin toss that read as a pass."""
    d = box(t)
    parent = commit(d, 'parent', SHAS[9], 10)
    child = next(c for c in (commit(d, f'child {n}', parent, 10) for n in range(64)) if c < parent)      # the sha order runs the wrong way
    put(d, 's_review2', 's', commit=child, **PASS); put(d, 's_review1', 's', commit=parent)
    ok(heads(d, 's') == {'s_review1': 1, 's_review2': 2} and stat(d)['first_pass'] == 0 and stat(d)['unordered'] == [], f'the ancestor is the earlier round: {heads(d, "s")}')
    old = commit(d, 'dated early', child, 2); put(d, 's_review3', 's', commit=old)
    ok(heads(d, 's')['s_review3'] == 3, f'ancestry beats the date: {heads(d, "s")}')
    # two branches: no ancestry, so date then sha, and no first-pass claim
    e = box(t); a = commit(e, 'a', SHAS[1], 5); b = commit(e, 'b', SHAS[1], 6)
    put(e, 'u_review1', 'u', commit=a, **PASS); put(e, 'u_review2', 'u', commit=b)
    s = stat(e); ok((s['changes'], s['first_pass'], s['unordered']) == (0, 0, ['u']), f'withheld and named: {s["first_pass"]} of {s["changes"]} {s["unordered"]}')
    r = cli(e, 'review_stats.py', '--as-of', '2026-03-20'); ok('neither commit is an ancestor' in r.stdout, f'said: {r.stdout}{r.stderr}')
    ok(all('in all, at least' in l for l in r.stdout.splitlines() if 'Failed rounds per change' in l), f'attack 4, part B: with a change left out the failed-round total says "at least": {[l for l in r.stdout.splitlines() if "Failed rounds" in l]}')
    # a pair no row recorded (two branches of the ledger): git is asked
    base = box(t); one, two = (pathlib.Path(tempfile.mkdtemp(dir=t)) / 'r' for _ in range(2))
    shutil.copytree(base, one); shutil.copytree(base, two)
    put(one, 'v_review1', 'v', **PASS); put(two, 'v_review2', 'v'); shutil.copy(two / rf.LEDGER / 'v_review2.csv', one / rf.LEDGER)
    ok(stat(one)['unordered'] == [] and heads(one, 'v') == {'v_review1': 1, 'v_review2': 2}, f'{stat(one)["unordered"]} {heads(one, "v")}')


def test_finding_L4_3(t):
    """Review 4: nothing printed said a date was stated."""
    d = box(t); put(d, 'g_review1', 'g', '--commit-date', '2026-03-02', commit='1234abcdef' + 'b' * 30)
    for tool, a in (('review_stats.py', ['--as-of', '2026-03-20']), ('review_findings.py', ['check'])):
        r = cli(d, tool, *a); ok('1 of 2 counted reviews carry a STATED commit date' in r.stdout and 'g_review1' in r.stdout, f'{tool}: {r.stdout}{r.stderr}')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-20'); ok('a STATED commit date in: g' in r.stdout, f'named beside the first-pass figure: {r.stdout}')


def test_finding_L5_2(t):
    """Review 5: the two cases that cannot be detected were not written where the numbers are read."""
    page = (ROOT / 'docs/REVIEW_LEDGER.md').read_text()
    ok('Not detectable' in page and 'no number in its name' in page and 'LATEST review' in page, 'the page states what cannot be detected')


def test_finding_L5_3(t):
    """Review 5: an overrides file cut to zero bytes read as "none stated"."""
    d = box(t); put(d, 'h_review1', 'h')
    for text, want in (('', 'UNKNOWN'), ('# only a comment\n', 'UNKNOWN'), ('[]\n', '0 kind(s)')):
        (d / rf.OVERRIDES).write_text(text)
        for tool, a in (('review_stats.py', ['--as-of', '2026-03-20']), ('review_findings.py', ['check'])):
            r = cli(d, tool, *a); ok(want in r.stdout and ('UNKNOWN' in r.stdout) == (want == 'UNKNOWN'), f'{text!r} {tool}: {r.stdout}{r.stderr}')


def test_finding_L5_4(t):
    """Review 5 (cosmetic): an empty list of reports not counted printed no line at all."""
    d = box(t); put(d, 'h_review1', 'h'); (d / rf.NOT_COUNTED).write_text('{}\n')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-20'); ok('NOT COUNTED: nothing is listed' in r.stdout, f'said: {r.stdout}')


def test_finding_LF_1(t):
    """A report's number was read after the FIRST "review" in its name: review-learning_review3 counted as review 1."""
    for name, want in (('review-learning_review3', 3), ('prereview_x_review2', 2), ('w_review2_confirm', 2), ('film_review3_scanlines', 3), ('quality_phase1_review', 1), ('ledger_early_attack', None)):
        ok(rf.report_number(name) == want, f'{name}: {rf.report_number(name)}')
    d = box(t); put(d, 'review-learning_review3', 'rl', **PASS)
    s = stat(d); ok((s['changes'], s['no_first_review']) == (0, ['rl']), f'its first review is not held: {s["first_pass"]} of {s["changes"]}')


def test_finding_LF_2(t):
    """A Reviewed line naming two commits ("A to B") was filed under A, not the newest."""
    A, B, C = '3698462750', 'd60bfbef', '9c129491'
    for line, want in ((f'Reviewed: {A} to {B}', B), (f'Reviewed: commit `{A}` to `{B}`, round 5', B), (f'Reviewed commits: {A}, {B}, {C} on branch x', C), (f'Reviewed: {A} and {B}', B),
                       (f'Reviewed: {A} -> {B}', B), (f'Reviewed: {A} (round 3), {B} (round 4)', B), (f'Reviewed: {B} against {A}', B), (f'Reviewed: {B} (pushed code {A}) against main {C}', B),
                       (f'Reviewed: {B}, 2 files', B)):
        ok(rf.reviewed_commit(line) == want, f'{line!r}: {rf.reviewed_commit(line)!r}')
    d = box(t); f = report(d, 'h_review1', commit=f'{SHAS[1]} to {SHAS[2]}')
    ok(cli(d, 'review_findings.py', 'add', str(f), '--change', 'h').returncode == 0 and [r['commit'] for r in added(d) if r['record'] == 'review'] == [SHAS[2]], f'filed under the newest: {added(d)}')


def test_finding_LF_3(t):
    """A typed row with no sha256 made `add` of a FAIL report of that name answer "already in the ledger" with exit 0."""
    d = box(t); folder = d / 'reports'; folder.mkdir(); f = report(folder, 'h_review1')
    typed = ','.join(rf.COLS) + '\n' + raw(report='h_review1', change='h', sha='')
    (d / rf.LEDGER / 'h_review1.csv').write_text(typed)
    for tool, a in (('review_findings.py', ['add', str(f), '--change', 'h']), ('review_findings.py', ['check', str(folder)]), ('review_stats.py', [])):
        r = cli(d, tool, *a); ok(r.returncode == 2 and 'no sha256' in r.stderr and 'already' not in r.stdout, f'{a[:1] or tool}: a typed row is refused: {r.returncode} {r.stdout}{r.stderr}')
    (d / rf.LEDGER / 'h_review1.csv').unlink()
    (d / SEED).write_text(typed)      # the seeded history holds reports with no sha256: nothing can be compared, and that is said
    r = cli(d, 'review_findings.py', 'add', str(f), '--change', 'h'); ok(r.returncode == 1 and 'cannot be told' in r.stderr, f'not "already there": {r.returncode} {r.stdout}{r.stderr}')
    r = cli(d, 'review_findings.py', 'check', str(folder)); ok('0 report(s) compared' in r.stdout and '1 with no sha256' in r.stdout, f'and check does not call it compared: {r.stdout}{r.stderr}')


def bar(*cells):
    """A table row from its cells (so that no test line of these four reads as a table row itself)."""
    return chr(124) + ' ' + f' {chr(124)} '.join(cells) + ' ' + chr(124)


def test_finding_K2B_1(t):
    """A diff line that starts with a bar, inside a fenced code block, made a whole report unreadable (fastmerge_review4b, 1 REAL left out)."""
    d = box(t); one = bar('one', 'REAL', 'fail-open', 'a.py', 'x')
    code = ('', '```diff', '-    grep x ' + chr(124) + ' scan', '       ' + chr(124) * 2 + ' { echo "could not run"; exit 1; }', bar('not', 'a', 'row'), '```')
    try: v, got = rf.parse_report(report(d, 'f_review1', rows=(one, *code)), d); ok(v == 'FAIL' and [g['id'] for g in got] == ['one'], f'code in a fence is not a table: {got}')
    except rf.Refused as e: ok(False, f'code in a fence made the report unreadable: {e}')
    for name, rows, needle in (('a finding row in a fence', (one, '', '~~~', bar('two', 'REAL', 'logic', 'b.py', 'y'), '~~~'), 'inside a fenced code block'),
                               ('a fence never closed', (one, '', '```sh', 'x=1', '~~~'), 'never closed')):
        for source in ('gated review', 'early attack'):
            try: rf.parse_report(report(d, 'g_review1', real=1, rows=rows), d, source); ok(False, f'{name} accepted ({source})')
            except rf.Refused as e: ok(needle in str(e), f'{name} ({source}): {e}')


def test_finding_K2B_3(t):
    """Review 1, N2 and the rows of a table with no label column: two guards of a count that no test held (the same report bytes under a second
    name were added again, every REAL row twice; a row whose label cell is not one of the three words was passed over in silence)."""
    d = box(t); a = report(d, 'x_review1'); put(d, 'x_review1', 'x')
    b = d / 'x_second_look.md'; b.write_bytes(a.read_bytes()); before = snap(d)
    r = cli(d, 'review_findings.py', 'add', str(b), '--change', 'x'); ok(r.returncode == 1 and 'count twice' in r.stderr and snap(d) == before, f'the same bytes under another name: {r.returncode} {r.stdout}{r.stderr}')
    r = cli(d, 'review_findings.py', 'add', str(a), '--change', 'y'); ok(r.returncode == 1 and 'under the change x' in r.stderr and snap(d) == before, f'the same report under another change: {r.returncode} {r.stdout}{r.stderr}')
    ok('1 distinct real findings (1 rows)' in cli(d, 'review_stats.py', '--as-of', '2026-03-20').stdout, 'counted once')
    e = d / 'x_early.md'; e.write_text('\n'.join(['EARLY ATTACK', '', bar('id', 'how', 'kind', 'what'), bar('---', '---', '---', '---'), bar('one', 'REAL', 'logic', 'x'), bar('two', 'REAL (new) guard dodged', 'bypass', 'y'), '']))
    try: got = rf.parse_report(e, d, 'early attack')[1]; ok(False, f'a REAL row left out in silence: {[g["id"] for g in got]}')
    except rf.Refused as x: ok('some rows of this table' in str(x), f'a row with an unreadable label beside labelled ones: {x}')


def test_finding_K2B_4(t):
    """A held report whose Reviewed line the reader now takes another way (a list is read as its last id since 24 Dec) is named, not left in silence."""
    d = box(t); folder = d / 'reports'; folder.mkdir()
    f = report(folder, 'h_review1', commit=f'{SHAS[1]} (part one), {SHAS[2]} (part two)')
    ok(cli(d, 'review_findings.py', 'add', str(f), '--change', 'h').returncode == 0, 'added')
    led = d / rf.LEDGER / 'h_review1.csv'; led.write_text(led.read_text().replace(SHAS[2], SHAS[1]))      # as the reader before 24 Dec filed it
    r = cli(d, 'review_findings.py', 'check', str(folder)); ok(f'h_review1 (held under {SHAS[1][:8]}, its line gives {SHAS[2][:8]})' in r.stdout, f'named: {r.stdout}{r.stderr}')


def test_finding_K2B_5(t):
    """Review 5's L5-3 again, by half: one line of the overrides lost (a merge, a cut write at a line end) read as one kind fewer, exit 0."""
    d = box(t); folder = d / 'reports'; folder.mkdir(); two = '- {report: k_review1, row: "two", kind: race, reason: "from the row"}\n'
    f = report(folder, 'k_review1', real=2, rows=(bar('one', 'REAL', 'a.py', 'x'), bar('two', 'REAL', 'b.py', 'y')), head=bar('id', 'label', 'where', 'what'))
    (d / rf.OVERRIDES).write_text('- {report: k_review1, row: "one", kind: logic, reason: "from the row"}\n' + two)
    ok(cli(d, 'review_findings.py', 'add', str(f), '--change', 'k').returncode == 0 and '2 kind(s) come from' in cli(d, 'review_findings.py', 'check').stdout, 'two kinds stated')
    (d / rf.OVERRIDES).write_text(two)
    r = cli(d, 'review_findings.py', 'check'); ok(r.returncode == 1 and 'no longer states the kind of k_review1 one' in r.stdout, f'a lost line is a fault: {r.returncode} {r.stdout}{r.stderr}')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-20'); ok(r.returncode == 2 and 'no longer states' in r.stderr, f'and no number is printed over it: {r.returncode} {r.stdout[:200]}{r.stderr}')


def test_finding_K2B_newline(t):
    """A ledger file cut off inside its last line must not be read: the last row would count short, or with a cut value."""
    d = box(t); put(d, 'n_review1', 'n'); led = d / rf.LEDGER / 'n_review1.csv'; led.write_bytes(led.read_bytes()[:-1])
    r = cli(d, 'review_findings.py', 'check'); ok(r.returncode == 2 and 'does not end with a newline' in r.stderr, f'a cut file is not read: {r.returncode} {r.stdout}{r.stderr}')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-20'); ok(r.returncode == 2 and 'does not end with a newline' in r.stderr, f'and no number is printed over it: {r.returncode} {r.stdout[:200]}{r.stderr}')


def test_finding_K2B_2(t):
    """The printed remedy (add the report on the branch) costs the branch its fresh review until fast-merge is on main: the message says so."""
    d = box(t); folder = d / 'reports'; folder.mkdir(); report(folder, 'm_review1')
    r = cli(d, 'review_findings.py', 'check', str(folder)); ok('--no-review-check' in r.stdout and 'At ship time' in r.stdout, f'the message names the ship flag: {r.stdout}{r.stderr}')
    ok('## At ship time' in (ROOT / 'docs/REVIEW_LEDGER.md').read_text(), 'and the page it points to holds the section')


def test_finding_K2B_sweep_reader(t):
    """Rule 40, a guard of a count with no test: each way a damaged ledger row could still be read, one line at a time."""
    head = ','.join(rf.COLS) + '\n'; good = raw()
    for name, text, needle in (('a column renamed', head.replace('descendants', 'other') + good, 'wrong header'), ('one cell too many', head + good.replace('\n', ',extra\n'), 'wrong number of columns'),
                               ('the last cells cut', head + good.rstrip('\n').rstrip(',') + '\n', 'wrong number of columns'), ('a size that is no number', head + raw(sha='0' * 64, lines='many'), 'is not a whole number'),
                               ('a prevention with no text', head + good + raw(record='prevention', kind='logic'), 'needs a kind and what prevents it'), ('a record misspelt', head + good + raw(record='finidng'), 'is not review, finding or prevention')):
        d = box(t); (d / SEED).write_text(text.replace(good, raw(sha='0' * 64)) if needle != 'is not a whole number' else text)
        r = cli(d, 'review_findings.py', 'check'); ok(r.returncode == 2 and needle in r.stderr, f'{name}: {r.returncode} {r.stdout[:200]}{r.stderr[:200]}')
    d = box(t); rf.append_rows([row('review', 'w', 1, '2026-03-10', verdict='FAIL'), row('finding', 'w', 1, '2026-03-10', id='one', label='REAL', kind='logic', description='two\nlines')], d)
    ok('two lines' in (d / rf.LEDGER / 'w_1.csv').read_text(), 'a cell is written as one line')


def test_finding_K2B_sweep_report(t):
    d = box(t)
    v, got = rf.parse_report(report(d, 'q_review1', rows=('| one | REAL | logic | a.py | a quoted bar "|" in a cell |',)), d); ok([g['id'] for g in got] == ['one'], f'a quoted bar is text: {got}')
    f = report(d, 'n_review1', head='| id | state | kind | where | what |', rows=('| one | was cosmetic, NEW LABEL: **REAL** | logic | a.py | x |',))
    ok([g['label'] for g in rf.parse_report(f, d)[1]] == ['REAL'], 'NEW LABEL: REAL is REAL')
    e = d / 'n_early.md'; e.write_text('EARLY ATTACK\n\nnothing in a table\n')
    try: rf.parse_report(e, d, 'early attack'); ok(False, 'an early attack with no finding row accepted')
    except rf.Refused as x: ok('nothing to record' in str(x), str(x))
    put(d, 's_review1', 's', commit=SHAS[1][:12])
    r = cli(d, 'review_findings.py', 'add', str(report(d, 's_review1b', commit=SHAS[1][:12])), '--change', 's', '--commit', SHAS[1]); ok(r.returncode == 0, f'a short id and the full one are the same commit: {r.stderr}')
    (d / rf.OVERRIDES).write_text('- {report: not_yet_added, row: "one", kind: race, reason: "from the row"}\n')
    r = cli(d, 'review_findings.py', 'check'); ok(r.returncode == 0 and '0 kind(s) come from' in r.stdout, f'an override for a report not yet added is no fault: {r.stdout}{r.stderr}')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-20'); ok(r.returncode == 0 and '[override]' not in r.stdout, f'and is not listed as in the numbers: {r.stdout}{r.stderr}')


def test_finding_K2B_sweep_numbers(t):
    d = box(t); today = datetime.date(2026, 3, 20)
    rf.append_rows([
        row('review', 'p', 1, '2026-03-18', verdict='FAIL', report='p_1a', lines=50), row('review', 'p', 1, '2026-03-10', verdict='PASS', report='p_1b', lines=20),
        row('finding', 'p', 1, '2026-03-18', report='p_1a', id='one', label='REAL', kind='logic'),
        row('review', 'p', 2, '2026-03-19', verdict='FAIL'),      # a FAIL with no REAL row is still a failed round
        row('finding', 'p', 2, '2026-03-19', id='two', label='REAL', kind='logic'), row('review', 'p', 3, '2026-03-19', verdict='FAIL'),
        row('review', 'p', '', '2026-03-19', report='p_early', source='early attack', verdict=''),
        row('finding', 'p', '', '2026-03-19', report='p_early', source='early attack', id='three', label='REAL', kind='race')], d)
    s = rs.stats(rf.read_rows(d), 12, today)
    ok(s['failed_rounds'] == 3, f'a FAIL verdict fails its round: {s["failed_rounds"]}')
    ok(s['sized_lines'] == 50, f'a round of two parts has the larger size: {s["sized_lines"]}')
    ok(s['repeat_share'] == 50, f'repeats are a share of the gated findings only: {s["repeat_share"]} of {s["real"]} + {s["early_real"]}')
    ok(rs.stats(rf.read_rows(d), 5, today)['changes'] == 0, 'a change is dated by its earliest first review')
    with open(d / rs.FIX, 'a') as fh: fh.write('2026-03-12,x,review,0,,docs/reviews/area.review.md,0\n2026-03-12,x,review,0,,docs/reviews/plain.md,0\n')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-20'); ok('1 saved redesign approval(s)' in r.stdout, f'approvals counted: {r.stdout}{r.stderr}')


def test_finding_K2B_reread(t):
    """A ledger file new on a branch that lost a row read as one finding fewer, exit 0 (history covers only files main holds). The seed is
    hand-made and records less than its reports say, so it is skipped on purpose."""
    d = box(t); folder = d / 'reports'; folder.mkdir()
    f = report(folder, 'r_review1', real=2, rows=(bar('one', 'REAL', 'logic', 'a.py', 'x'), bar('two', 'REAL', 'race', 'b.py', 'y')))
    ok(cli(d, 'review_findings.py', 'add', str(f), '--change', 'r').returncode == 0, 'added')
    def check(): return cli(d, 'review_findings.py', 'check', str(folder))
    r = check(); ok(r.returncode == 0 and '1 ledger file(s) compared row by row' in r.stdout and '0_seed.csv is not' in r.stdout, f'whole: {r.stdout}{r.stderr}')
    led = d / rf.LEDGER / 'r_review1.csv'; whole = led.read_text(); lines = whole.splitlines(keepends=True)
    for name, text, needle in (('the last row lost', ''.join(lines[:-1]), "has no row, the report ('two'"), ('a row in the middle lost', ''.join(lines[:-2] + lines[-1:]), "the file has ('two', 'REAL', 'race'), the report ('one'"),
                               ('a kind altered', whole.replace(',race,', ',logic,'), "the report ('two', 'REAL', 'race')")):
        led.write_text(text); r = check(); ok(r.returncode == 1 and 'r_review1.csv does not hold' in r.stdout and needle in r.stdout, f'{name}: {r.returncode} {r.stdout}{r.stderr}')
    led.write_text(whole)
    old = report(folder, 'seeded', rows=(bar('one', 'REAL', 'logic', 'a.py', 'x'),))
    (d / SEED).write_text('# comment\n' + ','.join(rf.COLS) + '\n' + raw(report='seeded', change='zero', sha=rf.hashlib.sha256(old.read_bytes()).hexdigest()))
    r = check(); ok(r.returncode == 0 and '1 ledger file(s) compared row by row' in r.stdout, f'a seed row that differs from its report is no fault: {r.returncode} {r.stdout}{r.stderr}')


def test_finding_K2A_4_ledger(t):
    """A key written twice in a YAML page the ledger reads kept the last one in silence: a second block of names not counted dropped the first."""
    for page, text in ((rf.NOT_COUNTED, 'why:\n- a\nwhy:\n- b\n'), (rf.OVERRIDES, '- {report: r, row: "one", kind: race, kind: logic, reason: x}\n'), (rf.KINDS, None)):
        d = box(t); (d / page).write_text(text if text is not None else (d / page).read_text() + 'logic:\n  title: zebra\n')
        r = cli(d, 'review_stats.py', '--as-of', '2026-03-20'); ok(r.returncode == 2 and 'stands twice' in r.stderr, f'{page}: {r.returncode} {r.stdout[:200]}{r.stderr[:300]}')


def test_finding_K2B_remedy(t):
    d = box(t); folder = d / 'reports'; folder.mkdir(); f = report(folder, 'r_review1')
    ok(cli(d, 'review_findings.py', 'add', str(f), '--change', 'r').returncode == 0, 'added')
    led = d / rf.LEDGER / 'r_review1.csv'; led.write_text(led.read_text().replace(',fail-open,', ',logic,'))
    r = cli(d, 'review_findings.py', 'check', str(folder)); ok('restore it from git' in r.stdout and 'keep saved reports reading as they did' in r.stdout, f'the fault says what to do: {r.stdout}')


def test_finding_K2B_6(t):
    """Attack 2, part B: ids written newest first on the Reviewed line ("B and A", "B, A") were filed under the older commit, and the report
    joined the earlier round with no line said. Where git knows every id the newest is taken, wherever it stands; otherwise the last, said."""
    d = box(t); old, mid, new = SHAS[1], SHAS[2], SHAS[3]
    side, other = commit(d, 'one branch', old, 5), commit(d, 'another branch', old, 6)
    for line, want, said in ((f'{new} and {old}', new, 'not written oldest first'), (f'{new}, {old}', new, 'not written oldest first'), (f'{mid}, {new} and {old}', new, 'not written oldest first'),
                             (f'{new} (the fix), {old} (the base)', new, 'not written oldest first'), (f'{new}..{old}', new, 'not written oldest first'),
                             (f'{old} and {new}', new, ''), (f'{old}, {mid} and {new}', new, ''), (f'{old} to {new}', new, ''), (f'{new} against {old}', new, ''), (new, new, ''),
                             (f'{new}, 0123abcd', '0123abcd', 'git does not know 0123abcd'), (f'{other}, {side}', side, 'none that all the others are ancestors of')):
        got = []; pick = rf.reviewed_commit(f'Reviewed: {line}', d, got)
        ok(pick == want and len(got) == bool(said) and said in ''.join(got), f'{line!r}: took {pick!r}, said {got}')
    ok(rf.reviewed_commit(f'Reviewed: {new} and {old}') == old, 'with no repository named git is not asked: the last')
    folder = d / 'reports'; folder.mkdir(); add = lambda f, *a: cli(d, 'review_findings.py', 'add', str(f), '--change', 'h', *a)
    ok(add(report(folder, 'h_review1')).returncode == 0, 'round 1 is the older commit')
    late = report(folder, 'h_review2', commit=f'{mid} and {old}')
    for a in (['--dry-run'], []):
        r = add(late, *a); ok(r.returncode == 0 and 'h round 2, FAIL' in r.stdout and f'every other is an ancestor of {mid}' in r.stdout, f'newest first {a}: its own round, and one line says the order was worked out: {r.stdout}{r.stderr}')
    ok({x['report']: x['commit'] for x in added(d) if x['record'] == 'review'} == {'h_review1': old, 'h_review2': mid} and heads(d, 'h') == {'h_review1': 1, 'h_review2': 2}, f'filed under the newer commit: {heads(d, "h")}')
    r = add(report(folder, 'h_review3', commit=f'{mid} and {new}')); ok(r.returncode == 0 and 'h round 3, FAIL' in r.stdout and 'Reviewed line joins' not in r.stdout, f'oldest first: as before, and no line: {r.stdout}{r.stderr}')
    r = cli(d, 'review_findings.py', 'check', str(folder)); ok(r.returncode == 0 and 'gives today (a file is written once; a cross-check, nothing is changed by it): none' in r.stdout, f'check reads the line the same way: {r.stdout}{r.stderr}')
    subprocess.run(['git', '-C', str(d), 'update-ref', 'refs/remotes/origin/main', old], check=True)
    ok(rf.count_lines(late, d) == '0', f'and so does the size: counted from the newer commit, which is not on main: {rf.count_lines(late, d)!r}')


def test_finding_K2B_9(t):
    """Attack 2, part B: a reviewed commit that is already on main counted 0 changed lines against main, where the truth is "not known" (six
    rows hold such a 0). The size is left empty and said, and the numbers read an empty size as no size."""
    d = box(t)
    def git(*a): return subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', *a], check=True, capture_output=True, text=True).stdout.strip()
    git('add', '-A'); git('commit', '-qm', 'base'); git('update-ref', 'refs/remotes/origin/main', 'HEAD')
    (d / 'memory').mkdir(); (d / 'memory/M.md').write_text('x\n'); git('add', '-A'); git('commit', '-qm', 'a page only'); page = git('rev-parse', 'HEAD')
    (d / 'scripts/new.py').write_text('x\n' * 3); git('add', '-A'); git('commit', '-qm', 'work'); work = git('rev-parse', 'HEAD')
    a, b = report(d, 'm_review1', commit=work), report(d, 'm_page', commit=page)
    ok((rf.count_lines(a, d), rf.count_lines(b, d)) == ('3', '0'), f'ahead of main: counted, and a change of pages only is a true 0: {rf.count_lines(a, d)!r} {rf.count_lines(b, d)!r}')
    git('update-ref', 'refs/remotes/origin/main', work)
    ok((rf.count_lines(a, d), rf.count_lines(b, d)) == ('', ''), f'on main: no size, not 0: {rf.count_lines(a, d)!r} {rf.count_lines(b, d)!r}')
    (d / 'scripts/more.py').write_text('x\n'); git('add', '-A'); git('commit', '-qm', 'main moves on'); git('update-ref', 'refs/remotes/origin/main', 'HEAD')
    ok(rf.count_lines(a, d) == '', f'and behind main: {rf.count_lines(a, d)!r}')
    r = cli(d, 'review_findings.py', 'add', str(a), '--change', 'm', '--date', '2026-03-10')
    ok(r.returncode == 0 and 'changed lines NOT counted' in r.stdout and [x['lines'] for x in added(d) if x['record'] == 'review'] == [''], f'add stores no size and says so: {r.stdout}{r.stderr}')
    s = stat(d); ok((s['no_size'], s['sized_changes'], s['sized_lines'], s['real_per_100_lines']) == (['m'], 0, 0, None), f'the numbers read it as no size: {s["no_size"]} {s["sized_changes"]} {s["real_per_100_lines"]}')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-20'); ok('(0 of 1 changes have a size; 0 lines); no size, left out: m' in r.stdout, f'and name the change: {r.stdout}{r.stderr}')
    page = (ROOT / 'docs/REVIEW_LEDGER.md').read_text()
    ok('already on main' in page and 'read it as "not known"' in page and all(n in page for n in ('film_review1', 'ladder_review3', 'ladder_review4', 'ledger_review5', 'pmcap_review1')), 'the page names the rows that hold 0 and says what their 0 means')


def test_finding_not_text(t):
    """Bytes that are not text in the list of kinds or in the list of reports not counted ended in a traceback (from review_stats.py: "REFUSED",
    exit 1), where every other page that cannot be read is a refusal that names it, exit 2. Each page the two tools read, as such bytes and
    with a folder in its place, against each command that reads it; then a row of the old round log cut short."""
    reads = {rf.KINDS: ('kinds', 'check', 'folder', 'add', 'stats'), rf.NOT_COUNTED: ('folder', 'stats'), rf.OVERRIDES: ('check', 'folder', 'add', 'stats'), rs.FIX: ('stats',), SEED: ('check', 'folder', 'add', 'stats')}
    for page, cmds in reads.items():
        for how in ('bytes that are not text', 'a folder', *(['gone'] if page == rf.KINDS else [])):
            d = box(t); folder = d / 'reports'; folder.mkdir(); f = d / page; f.unlink(missing_ok=True)
            if how == 'a folder': f.mkdir()
            elif how != 'gone': f.write_bytes(b'\xff\xfe\x00not text\x80')
            run = dict(kinds=('review_findings.py', 'kinds'), check=('review_findings.py', 'check'), folder=('review_findings.py', 'check', str(folder)),
                       add=('review_findings.py', 'add', str(report(d, 'y_review1')), '--change', 'y'), stats=('review_stats.py', '--as-of', '2026-03-20'))
            for c in cmds:
                r = cli(d, *run[c]); ok(r.returncode == 2 and f'CANNOT RUN: {page} cannot be read' in r.stderr and 'Traceback' not in r.stderr, f'{page} as {how}, {c}: exit {r.returncode} {r.stderr[-200:]}')
    # a value of the wrong type: a word where a list belongs was read letter by letter (five one-letter aliases), a mapping by its keys, a list as its printed form
    kinds_page, alias = (ROOT / rf.KINDS).read_text(), re.compile(r'aliases: \[[^\]]*\]')
    for page, name, text in ((rf.KINDS, 'aliases as one word', alias.sub('aliases: zebra', kinds_page, count=1)), (rf.KINDS, 'aliases as a mapping', alias.sub('aliases: {a: b}', kinds_page, count=1)), (rf.KINDS, 'an alias that is a list', alias.sub('aliases: [[x, y]]', kinds_page, count=1)),
                             (rf.OVERRIDES, 'a row that is a list', '- {report: x, row: [a, b], kind: logic, reason: r}\n'), (rf.OVERRIDES, 'a kind that is a list', '- {report: x, row: one, kind: [logic], reason: r}\n'),
                             *[(rf.OVERRIDES, f'{f} typed {v or "empty"}', '- {' + ', '.join(f'{k}: {v if k == f else w}' for k, w in dict(report='x', row='one', kind='logic', reason='r').items()) + '}\n') for f in ('report', 'row', 'kind', 'reason') for v in ('true', 'null', '', '[[x, y]]', '7') if (f, v) != ('row', '7')],
                             *[(rf.NOT_COUNTED, f'a reason typed {v}', f'{v}: [a_review1]\n') for v in ('true', 'null', '7')], *[(rf.NOT_COUNTED, f'a name typed {v}', f'why: [{v}]\n') for v in ('true', 'null', '7')],
                             *[(rf.KINDS, f'{f} typed {v}', (alias.sub(f'aliases: {v}', kinds_page, count=1) if f == 'aliases' else alias.sub(f'aliases: [{v}]', kinds_page, count=1) if f == 'an alias' else re.sub(r'title: [^,}}\n]*', f'title: {v}', kinds_page, count=1))) for f in ('aliases', 'an alias', 'title') for v in ('true', 'null', '7')],
                             (rf.NOT_COUNTED, 'a name that is a list', 'why: [[a, b]]\n'), (rf.NOT_COUNTED, 'a name that is a mapping', 'why: [{a: b}]\n'), (rf.NOT_COUNTED, 'names as one word', 'why: zebra\n')):
        d = box(t); (d / page).write_text(text); r = cli(d, 'review_stats.py', '--as-of', '2026-03-20')
        ok(text != kinds_page and r.returncode == 2 and f'CANNOT RUN: {page} cannot be read' in r.stderr and 'Traceback' not in r.stderr, f'{page}, {name}: exit {r.returncode} {r.stderr[-200:]}')
    d = box(t); (d / rf.KINDS).write_text(alias.sub('aliases: zebra', kinds_page, count=1)); r = cli(d, 'review_findings.py', 'kinds'); ok(r.returncode == 2 and 'the kind "' in r.stderr and 'aliases as a list of words' in r.stderr, f'the refusal names the kind: {r.stderr}')
    d = box(t); (d / rf.KINDS).write_text(alias.sub(lambda m: m[0] + ', means: a word nobody reads', kinds_page, count=1)); r = cli(d, 'review_findings.py', 'kinds')          # the builder's sweep before attack 4
    ok(r.returncode == 2 and 'a key the reader does not know: "means"' in r.stderr, f'a key of a kind that nothing reads is named, not dropped: {r.returncode} {r.stderr[-200:]}')
    d = box(t); (d / rf.OVERRIDES).write_text('- {report: x, row: y, kind: logic, reason: r, note: words nobody reads}\n'); r = cli(d, 'review_stats.py', '--as-of', '2026-03-20')
    ok(r.returncode == 2 and f'CANNOT RUN: {rf.OVERRIDES} cannot be read' in r.stderr and 'a key the reader does not know: "note"' in r.stderr, f'a key of an override that nothing reads is named, not dropped: {r.returncode} {r.stderr[-200:]}')
    d = box(t); (d / rf.NOT_COUNTED).write_text('one why:\n- zebra_review1\nanother why:\n- zebra_review1\n'); r = cli(d, 'review_stats.py', '--as-of', '2026-03-20')
    ok(r.returncode == 2 and f'CANNOT RUN: {rf.NOT_COUNTED} cannot be read' in r.stderr and 'zebra_review1' in r.stderr and 'twice' in r.stderr, f'a report listed under two reasons is named (the last reason won in silence): {r.returncode} {r.stderr[-200:]}')
    d = box(t); (d / rf.OVERRIDES).write_text('- {report: x, row: 7, kind: logic, reason: r}\n'); ok(rf.overrides(d) == {('x', '7'): ('logic', 'r')}, 'a row written as a number is that row')
    d = box(t); (d / rs.FIX).write_text('date,area,event,real,findings,source,sha\n2026-01-01,a,review\n')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-20'); ok(r.returncode == 2 and f'CANNOT RUN: {rs.FIX} cannot be read' in r.stderr and 'Traceback' not in r.stderr, f'a row of {rs.FIX} cut short: exit {r.returncode} {r.stderr[-200:]}')
    # whatever read meets such bytes (a file swapped between two reads of one run): the same exit from both tools, never a traceback, never "REFUSED"
    def boom(*a, **k): raise UnicodeDecodeError('utf-8', b'\xff', 0, 1, 'invalid start byte')
    keep = rf.read_rows
    for name, run in (('review_findings.py', lambda: rf.main(['check'])), ('review_stats.py', lambda: rs.main(['--as-of', '2026-03-20'], d))):
        rf.read_rows, err = boom, io.StringIO()
        try:
            with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()): code = run()
        except UnicodeError: code = 'a traceback'
        finally: rf.read_rows = keep
        ok(code == 2 and 'CANNOT RUN' in err.getvalue(), f'{name}, such bytes from any read: {code} {err.getvalue()}')


def test_finding_K3B_1(t):
    """Attack 3, part B: an attack report that carries a Verdict line was filed as a failed review ROUND when added as `check` printed it."""
    d = box(t); folder = d / 'reports'; folder.mkdir(); put(d, 'w_review1', 'w')
    named = report(folder, 'w_attack6a', commit=SHAS[2]); said = report(folder, 'w_pass_b', commit=SHAS[2]); said.write_text(said.read_text().replace('Reviewed commit', 'Attack pass B (not counted)\n\nReviewed commit'))
    late = report(folder, 'w_look', commit=SHAS[2]); late.write_text(late.read_text() + '\n' * 12 + 'An attack pass is planned next.\n'); plain = report(folder, 'w_review2', commit=SHAS[2])
    r = cli(d, 'review_findings.py', 'check', str(folder))
    ok(all(f'add {f} --change <change id> --source "early attack"`' in r.stdout for f in (named, said)) and all(f'add {f} --change <change id>`' in r.stdout for f in (late, plain)), f'check prints the option for an attack, and only for one: {r.stdout}')
    for f in (named, said):
        for a in ([], ['--dry-run'], ['--round', '1']):
            before = snap(d); r = cli(d, 'review_findings.py', 'add', str(f), '--change', 'w', *a)
            ok(r.returncode == 1 and '--source "early attack"' in r.stderr and snap(d) == before, f'{f.name} {a}: not a round by default: {r.returncode} {r.stdout}{r.stderr}')
        try: rf.add(f, 'w', root=d, dry=True); ok(False, f'{f.name}: the function called with no source')
        except rf.Refused: pass
    r = cli(d, 'review_findings.py', 'add', str(named), '--change', 'w', '--source', 'early attack'); ok(r.returncode == 0 and 'w early attack' in r.stdout, f'with the option: an early attack: {r.stdout}{r.stderr}')
    r = cli(d, 'review_findings.py', 'add', str(said), '--change', 'w', '--source', 'gated review'); ok(r.returncode == 0 and 'w round 2, FAIL' in r.stdout, f'stated as a counted review it is one: {r.stdout}{r.stderr}')
    for f in (late, plain): r = cli(d, 'review_findings.py', 'add', str(f), '--change', 'w'); ok(r.returncode == 0 and 'w round 2, FAIL' in r.stdout, f'{f.name}: a review that only mentions an attack further down is a round: {r.stdout}{r.stderr}')
    ok(heads(d, 'w') == {'w_review1': 1, 'w_pass_b': 2, 'w_look': 2, 'w_review2': 2} and stat(d)['failed_rounds'] == 2 and stat(d)['early_real'] == 1, f'the attack added no round: {heads(d, "w")} {stat(d)["failed_rounds"]}')
    page = (ROOT / 'docs/REVIEW_LEDGER.md').read_text(); ok('An attack report is never a round' in page and '--source "early attack"' in page, 'the page names the option')


def test_finding_K3B_2(t):
    """Attack 3, part B: one report filed under two names by two branches was counted twice, and check said 0 faults: the guard stood only in add."""
    base = box(t); one, two = (pathlib.Path(tempfile.mkdtemp(dir=t)) / 'r' for _ in range(2)); shutil.copytree(base, one); shutil.copytree(base, two)
    a = report(one, 'q_review1', real=2, rows=(bar('one', 'REAL', 'logic', 'a.py', 'x'), bar('two', 'REAL', 'race', 'b.py', 'y'))); b = two / 'q_first_review.md'; b.write_bytes(a.read_bytes())
    ok(cli(one, 'review_findings.py', 'add', str(a), '--change', 'q').returncode == 0 and cli(two, 'review_findings.py', 'add', str(b), '--change', 'q').returncode == 0, 'each branch adds it once')
    ok('2 distinct real findings (2 rows) in 2 reports' in cli(one, 'review_stats.py', '--as-of', '2026-03-20').stdout, 'one branch alone counts it once')
    whole = snap(one); shutil.copy(two / rf.LEDGER / 'q_first_review.csv', one / rf.LEDGER)      # the merge: two file names, no conflict
    def refused(name, needle):
        for tool, args in (('review_findings.py', ['check']), ('review_stats.py', ['--as-of', '2026-03-20']), ('review_findings.py', ['add', str(report(one, 'z_review1')), '--change', 'z'])):
            r = cli(one, tool, *args); ok(r.returncode == 2 and 'CANNOT RUN' in r.stderr and needle in r.stderr and 'counted twice' in r.stderr and 'distinct real findings' not in r.stdout, f'{name}, {args[0]}: {r.returncode} {r.stdout[:150]}{r.stderr[:300]}')
    refused('one report under two names', 'q_first_review.csv holds already')
    def put_back(): [f.unlink() for f in (one / rf.LEDGER).glob('*')]; [(one / rf.LEDGER / n).write_bytes(v) for n, v in whole.items()]
    put_back(); led = one / rf.LEDGER / 'q_review1.csv'; lines = led.read_text().splitlines(keepends=True)
    led.write_text(''.join(lines + lines[1:2])); refused('a review row written twice in one file', 'the sha256 of q_review1')
    led.write_text(''.join(lines + lines[-1:])); refused('a finding row written twice in one file', 'the finding of q_review1 two')
    put_back(); (one / rf.LEDGER / 'copy.csv').write_bytes(led.read_bytes()); refused('a file copied under a second name', 'q_review1')
    put_back(); other = (one / rf.LEDGER / 'q_other.csv'); other.write_text(led.read_text().replace(lines[1].split(',')[14], 'f' * 64)); refused('one name in two files, other bytes', 'the report of q_review1')
    put_back(); ok(cli(one, 'review_findings.py', 'check').returncode == 0, 'put back: reads again')
    faults, said = rf.check(None); ok(not faults, f'the real ledger holds no report and no finding row twice: {faults}')


def test_finding_K3B_3(t):
    """Attack 3, part B: `review_stats.py --days 740000` ended in an OverflowError traceback. Every number an argument or a report can give."""
    d = box(t); f = report(d, 'n_review1'); huge = '9' * 5000
    for v in ('740000', '999999', '36501', '0', '-5', '3.5', 'many', '', huge):
        r = cli(d, 'review_stats.py', '--days', v); ok(r.returncode == 1 and 'REFUSED: --days is a whole number from 1 to 36500' in r.stderr and 'Traceback' not in r.stderr, f'--days {v[:12]!r}: {r.returncode} {r.stderr[-160:]}')
    r = cli(d, 'review_stats.py', '--days', '36500', '--as-of', '2026-03-20'); ok(r.returncode == 0 and 'Last 36500 days' in r.stdout, f'the most days allowed: {r.returncode} {r.stderr[-160:]}')
    r = cli(d, 'review_stats.py', '--days', '3', '--as-of', '0001-01-01'); ok(r.returncode == 1 and 'REFUSED' in r.stderr and 'Traceback' not in r.stderr, f'a period that starts before the year 1: {r.returncode} {r.stderr[-160:]}')
    for opt in ('--round', '--lines'):
        for v in (huge, '-1', '2.5', 'x', ''):
            r = cli(d, 'review_findings.py', 'add', str(f), '--change', 'n', opt, v, '--dry-run'); ok(r.returncode == 1 and 'REFUSED' in r.stderr and 'Traceback' not in r.stderr, f'{opt} {v[:12]!r}: {r.returncode} {r.stderr[-160:]}')
    f.write_text(f.read_text().replace('REAL findings: 1', 'REAL findings: ' + huge)); r = cli(d, 'review_findings.py', 'add', str(f), '--change', 'n', '--dry-run')
    ok(r.returncode == 1 and 'REFUSED' in r.stderr and 'Traceback' not in r.stderr, f'a count line of 5000 digits: {r.returncode} {r.stderr[-160:]}')


def test_finding_typed_values(t):
    """Attack 4, part B (first REAL row): `add --date 20261224`, a year typed one too high and an early attack's --date were stored as typed,
    and the review then stood in no period figure while `check` said 0 faults. ONE validator (rf.fault) holds every value a person types and
    every cell a ledger file holds. Generated: every option of `add` x wrong values = a named refusal and nothing written; every ruled
    column x wrong values in a stored row = `check` names the file. No traceback anywhere, also from odd arguments and a lost output."""
    d = box(t); n = 0; far = (rf.clock.today() + datetime.timedelta(days=1)).isoformat(); year = str(rf.clock.today().year + 1) + '-01-15'
    DAYS = ['20260305', '2026-W10-4', far, year, '2025-12-24', '2026-13-01', '2026-02-30', '2026/03/05', '05-03-2026', '2026-3-5', ' 2026-03-05', '2026-03-05 ', '2026-03-05T10:00', '', '\u00b2026-03-05', '\u0662\u0660\u0662\u0666-\u0660\u0663-\u0660\u0665', 'today']
    NUMBERS = ['\u00b2', '\u0663', '-1', '1.5', '1e3', '12345678', '', ' 3', 'three']
    named, none = report(d, 'v_review1'), report(d, 'v_look', commit=None)
    ARGS = {'--date': (named, [], DAYS), '--change': (named, [], ['main', 'master', 'HEAD', 'a b', '', '../x', 'caf\u00e9', 'a/b']), '--source': (named, [], ['attack', 'Gated Review', '', 'early  attack']),
            '--round': (none, [], NUMBERS + ['0']), '--lines': (named, [], NUMBERS),
            '--commit': (none, ['--commit-date', '2026-03-02'], ['xyz', 'abc', 'g' * 40, '1234567', 'a' * 41, '', '\u00b2' * 7, 'a' * 39]),
            '--commit-date': (none, ['--commit', 'a' * 40], ['0001-01-01', '9999-12-31T23:59', 'soon', '2026-13-01', '20260302', far, year, '2025-12-31', '2026-03-02T25:00', '2026-03-02 13:00', ''])}
    ok(set(ARGS) == {'--change', '--round', '--lines', '--date', '--source', '--commit', '--commit-date'}, 'every option of add that takes a value has its row of wrong values')
    for opt, (f, more, wrong) in ARGS.items():
        for v in wrong:
            n += 1; before = snap(d); a = ['--change', 'v'] if opt != '--change' else []; dry = ['--dry-run'] if n % 2 else []
            r = cli(d, 'review_findings.py', 'add', str(f), *a, *more, opt, v, *dry)
            ok(r.returncode == 1 and 'REFUSED' in r.stderr and 'Traceback' not in r.stderr and snap(d) == before, f'add {opt} {v!r} {dry}: a named refusal, nothing written: {r.returncode} {r.stdout[:80]}{r.stderr[-200:]}')
    for opt in ARGS:      # an option twice is refused, not the last one taken
        n += 1; r = cli(d, 'review_findings.py', 'add', str(named), '--change', 'v', opt, 'x', opt, 'y', '--dry-run'); ok(r.returncode == 1 and 'REFUSED' in r.stderr and 'Traceback' not in r.stderr, f'{opt} twice: {r.returncode} {r.stderr[-150:]}')
    for a in ([str(named)], [str(named), '--date', '2026-03-05'], [str(named), str(none), '--change', 'v'], ['--change', 'v']):
        n += 1; r = cli(d, 'review_findings.py', 'add', *a, '--dry-run'); ok(r.returncode == 1 and 'REFUSED: usage:' in r.stderr, f'add {a[1:]} without its report or its change: the usage line: {r.returncode} {r.stderr[-120:]}')
    for v in ('20260320', '2026-3-20', 'today', '', '\u00b2026-03-20', '2026-02-30'):
        n += 1; r = cli(d, 'review_stats.py', '--as-of', v); ok(r.returncode == 1 and 'REFUSED' in r.stderr and 'Traceback' not in r.stderr, f'review_stats --as-of {v!r}: {r.returncode} {r.stderr[-150:]}')
    for kw in (dict(lines=-1), dict(lines='12'), dict(lines=10 ** 7), dict(rnd=0), dict(rnd='1'), dict(source=''), dict(source='attack'), dict(date=20260305)):      # the function itself, called by another tool
        n += 1
        try: rf.add(named, 'v', root=d, dry=True, **kw); ok(False, f'add({kw}) is taken')
        except rf.Refused: pass
        except Exception as x: ok(False, f'add({kw}): {type(x).__name__}')
    keep = rf.parse_report
    try:
        rf.parse_report = lambda *a, **k: ('FAIL', [dict(id='one', label='MAJOR', kind='logic', files='', description='x', caught_by='', prevention='')]); before = snap(d)
        try: rf.add(named, 'v', root=d); ok(False, 'a row the reader would refuse is written')
        except rf.Refused as x: ok('label "MAJOR"' in str(x) and snap(d) == before, f'what add is about to write goes through the same rules before the file exists: {x}')
    finally: rf.parse_report = keep
    r = cli(d, 'review_findings.py', 'add', str(named), '--change', 'v', '--date', '2026-03-05'); ok(r.returncode == 0, f'a good day is taken: {r.stdout}{r.stderr}')
    e = cli(d, 'review_findings.py', 'add', str(report(d, 'v_attack1', commit=None)), '--change', 'v', '--source', 'early attack', '--date', '20260305')
    ok(e.returncode == 1 and '--date' in e.stderr, f"an early attack's required --date is held by the same rule: {e.returncode} {e.stderr}")
    # ---- every ruled column of a stored row
    f = d / rf.LEDGER / 'v_review1.csv'; whole = f.read_text(); rows = list(csv.reader(io.StringIO(whole))); col = rf.COLS.index
    ok(len(rows) == 3 and rows[1][0] == 'review' and rows[2][0] == 'finding', f'the file add wrote: {rows}')
    WRONG = {'record': (1, ['finidng', 'Review', '']), 'date': (1, [x for x in DAYS if x.strip() == x] ), 'change': (1, ['main', 'a b', '../x', '']), 'round': (1, ['\u00b2', '0', '-1', '1.5', '\u0663', '12345678', '']),
             'report': (1, ['a/b', '.x', 'a b', '']), 'id': (2, ['']), 'label': (2, ['MAJOR', 'real', '']), 'kind': (2, ['zz', 'Logic', '']), 'verdict': (1, ['pass', 'MAYBE', '']), 'lines': (1, ['many', '\u00b2', '-1', '1e3', '\u0663']),
             'sha': (1, ['abc', 'G' * 64, 'A' * 64, '']), 'source': (1, ['hearsay', 'Gated review', '']), 'commit': (1, ['abcdef1', 'g' * 40, 'A' * 40, '']),
             'commit_date': (1, ['2026-03-01', '20260301T120000Z', '2026-13-01T00:00:00Z', year + 'T00:00:00Z', '2026-03-01T12:00:00+00:00', '2026-03-01T12:00:00', '2026-03-01T25:00:00Z', '2026-03-01T12:61:00Z', '']), 'date_from': (1, ['guess', 'GIT', '']),
             'ancestors': (1, ['abc', 'x y', 'a' * 39]), 'descendants': (1, ['abc', 'x y', 'a' * 39])}
    ok(set(WRONG) == set(rf.FIELD), f'every column the validator rules has its row of wrong values: {sorted(set(WRONG) ^ set(rf.FIELD))}')
    for c, (which, wrong) in WRONG.items():
        for v in wrong:
            for row in ((which,) if c in ('id', 'label', 'kind', 'verdict', 'sha', 'lines') else (1, 2)):
                n += 1; new = [list(x) for x in rows]; new[row][col(c)] = v; buf = io.StringIO(); csv.writer(buf, lineterminator='\n').writerows(new); f.write_text(buf.getvalue())
                try: rf.read_rows(d); ok(False, f'stored {c} = {v!r} in the {new[row][0]} row is read')
                except rf.Unreadable as x: ok('v_review1' in str(x), f'stored {c} = {v!r} in the {new[row][0]} row: the reader names the file: {x}')
                except Exception as x: ok(False, f'stored {c} = {v!r} in the {new[row][0]} row: a traceback ({type(x).__name__}: {x})')
        for tool, a in (('review_findings.py', ['check']), ('review_stats.py', ['--as-of', '2026-03-20'])):      # the last wrong value of the column, through both commands
            r = cli(d, tool, *a); ok(r.returncode == 2 and 'CANNOT RUN' in r.stderr and 'v_review1' in r.stderr and 'Traceback' not in r.stderr, f'stored {c} wrong: {tool} names the file: {r.returncode} {r.stdout[:60]}{r.stderr[-160:]}')
    f.write_text(whole); ok(cli(d, 'review_findings.py', 'check').returncode == 0, 'the file put back reads clean')
    for field, good in (('date', '2026-03-05'), ('commit', 'a' * 40), ('commit', ''), ('round', '12'), ('lines', '0'), ('commit_date', '2026-03-05T17:00:00Z'), ('change', 'ops-kb.2')): ok(rf.fault(field, good) == '', f'{field} {good!r} is taken: {rf.fault(field, good)}')
    ok(rf.fault('description', 7) and rf.fault('description', 'a\nb') and rf.fault('files', 'a\0b') and not rf.fault('description', 'any words, also 2026-99-99'), 'free words are free, but text on one line')
    # ---- a lost output is one named line or silence, never a traceback
    for tool in ('review_findings.py check', 'review_findings.py kinds', 'review_stats.py --as-of 2026-03-20'):
        for how in ('>&-', '> /dev/full', '>&- 2>&-'):
            n += 1; r = subprocess.run(f'{sys.executable} {d}/scripts/{tool} {how}', shell=True, capture_output=True, text=True, timeout=60)
            ok('Traceback' not in r.stderr and 'Exception ignored' not in r.stderr and r.returncode in (0, 2) and (how != '> /dev/full' or (r.returncode == 2 and 'CANNOT' in r.stderr and 'No space left' in r.stderr)), f'{tool} {how}: {r.returncode} {r.stderr[-200:]}')
    keep = rf.read_rows
    try:
        rf.read_rows = lambda *a, **k: [][1]; err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()): codes = (rf.main(['check']), rs.main(['--as-of', '2026-03-20'], d))
        ok(codes == (2, 2) and err.getvalue().count('an error nobody foresaw (IndexError') == 2, f'an error nobody foresaw is one named line in both tools: {codes} {err.getvalue()}')
    except IndexError: ok(False, 'an error nobody foresaw is a traceback')
    finally: rf.read_rows = keep
    ok(n >= 200, f'typed values: {n} cases'); print(f'typed values: {n} cases')


def test_finding_same_report_twice(t):
    """Attack 4, part B (second REAL row): the same report under a second name with one byte changed (an empty line added, a trailing space) was
    added again and counted twice, and `check` said 0 faults: identity was the bytes and the name. A finding's identity is its content: the
    change, the reviewed commit, and the row's id, label and words. Also: one report split in two files, and a copy with more rows."""
    two = ('| A1 | REAL | logic | `scripts/a.py:3` | the first thing is wrong |', '| A2 | REAL | bypass | `scripts/a.py:9` | the second thing is wrong |')
    base = lambda d, name, rows=two: report(d, name, real=len(rows), rows=rows, commit=SHAS[1]).read_text()
    CHANGES = {'an empty line at the end': lambda s: s + '\n', 'a trailing space on every line': lambda s: s.replace('\n', ' \n'), 'Windows line ends': lambda s: s.replace('\n', '\r\n'),
               'two spaces between the words': lambda s: s.replace('thing is', 'thing  is'), 'the words in capitals': lambda s: s.replace('the first thing', 'The First Thing'), 'the id in small letters': lambda s: s.replace('| A1 |', '| a1 |'),
               'a note line added above the table': lambda s: s.replace('\n\n|', '\n\nSaved again after the meeting.\n\n|', 1), 'only the name differs, and the Report line': lambda s: s}
    n = 0
    for what, change in CHANGES.items():
        d = box(t); put(d, 'nn_review1', 'nn', real=2, rows=two, commit=SHAS[1]); again = d / 'nn_final_review.md'; again.write_bytes(change(base(d, 'nn_final_review')).encode()); before = snap(d); n += 1
        r = cli(d, 'review_findings.py', 'add', str(again), '--change', 'nn'); ok(r.returncode == 1 and 'holds already under another name' in r.stderr and 'nn_review1' in r.stderr and snap(d) == before, f'the same report again, {what}: refused by name: {r.returncode} {r.stdout}{r.stderr[-200:]}')
        ok(stat(d)['real'] == 2, f'{what}: counted once: {stat(d)["real"]}')
    for what, rows in (('one report split: its second row alone', two[1:]), ('a copy with one row more', two + ('| A3 | REAL | logic | `scripts/b.py:1` | a third thing |',))):
        d = box(t); put(d, 'nn_review1', 'nn', real=2, rows=two, commit=SHAS[1]); before = snap(d); n += 1
        r = cli(d, 'review_findings.py', 'add', str(report(d, 'nn_part', real=len(rows), rows=rows, commit=SHAS[1])), '--change', 'nn'); ok(r.returncode == 1 and 'holds already under another name' in r.stderr and snap(d) == before, f'{what}: refused: {r.returncode} {r.stdout}{r.stderr[-200:]}')
    # what is NOT the same report: other words under the same id (two reviewers), the same words at another commit (still open a round later), another change
    d = box(t); put(d, 'nn_review1', 'nn', real=2, rows=two, commit=SHAS[1])
    put(d, 'nn_review1_b', 'nn', real=1, rows=('| A1 | REAL | logic | `scripts/c.py:3` | another reviewer, another thing |',), commit=SHAS[1]); put(d, 'nn_review2', 'nn', real=2, rows=two, commit=SHAS[2]); put(d, 'mm_review1', 'mm', real=2, rows=two, commit=SHAS[1])
    ok(cli(d, 'review_findings.py', 'check').returncode == 0, 'other words, another commit, another change: each its own report')
    # already in the ledger (two branches, a clean merge): `check`, the numbers and the reader name both files
    for what, change in (('an empty line', lambda rows: rows), ('other spaces and capitals in the words', lambda rows: [[c.upper().replace(' ', '  ') if k == rf.COLS.index('description') and r[0] == 'finding' else c for k, c in enumerate(r)] for r in rows])):
        d = box(t); put(d, 'nn_review1', 'nn', real=2, rows=two, commit=SHAS[1]); f = d / rf.LEDGER / 'nn_review1.csv'; rows = list(csv.reader(io.StringIO(f.read_text()))); n += 1
        new = [[('nn_final_review' if k == rf.COLS.index('report') else 'f' * 64 if k == rf.COLS.index('sha') and c else c) for k, c in enumerate(r)] for r in change(rows[1:])]
        buf = io.StringIO(); csv.writer(buf, lineterminator='\n').writerows([rows[0]] + new); (d / rf.LEDGER / 'nn_final_review.csv').write_text(buf.getvalue())
        for tool, a in (('review_findings.py', ['check']), ('review_stats.py', ['--as-of', '2026-03-20'])):
            r = cli(d, tool, *a); ok(r.returncode == 2 and 'the same finding row twice' in r.stderr and 'nn_review1' in r.stderr and 'nn_final_review' in r.stderr, f'two ledger files holding one report ({what}): {tool} names both: {r.returncode} {r.stdout[:80]}{r.stderr[-250:]}')
    # the lesser rows of the same attack
    d = box(t); f = report(d, 'tr_review1', commit=SHAS[1]); f.write_text(f.read_text() + f'\nReviewed: {SHAS[2]}\n'); before = snap(d)
    r = cli(d, 'review_findings.py', 'add', str(f), '--change', 'tr'); ok(r.returncode == 1 and 'two Reviewed lines' in r.stderr and SHAS[1][:12] in r.stderr and SHAS[2][:12] in r.stderr and snap(d) == before, f'two Reviewed lines that differ: refused by name: {r.returncode} {r.stdout}{r.stderr}')
    f = report(d, 'tr_review1', commit=SHAS[1]); f.write_text(f.read_text() + f'\nReviewed: {SHAS[1][:10]} (the same, short)\n'); ok(cli(d, 'review_findings.py', 'add', str(f), '--change', 'tr').returncode == 0, 'two Reviewed lines of one commit are one')
    d = box(t); put(d, 'id_review1', 'id'); (d / rf.LEDGER / 'notes.txt').write_text('a note\n'); r = cli(d, 'review_findings.py', 'check'); ok(r.returncode == 2 and 'not .csv' in r.stderr, f'a file in the ledger folder that is not .csv: {r.returncode} {r.stderr}')
    (d / rf.LEDGER / 'notes.txt').unlink(); f = d / rf.LEDGER / 'id_review1.csv'; rows = list(csv.reader(io.StringIO(f.read_text()))); rows[2][rf.COLS.index('id')] = ''; buf = io.StringIO(); csv.writer(buf, lineterminator='\n').writerows(rows); f.write_text(buf.getvalue())
    r = cli(d, 'review_findings.py', 'check'); ok(r.returncode == 2 and 'a finding row needs an id' in r.stderr, f'a finding row with no id: {r.returncode} {r.stderr}')
    # the guards the table of 25 Dec found held by no test, each by its own words
    d = box(t); f = report(d, 'pp_review1', **PASS); r = cli(d, 'review_findings.py', 'add', str(f), '--change', 'pp'); ok(r.returncode == 0, f'a PASS report with no row: {r.stdout}{r.stderr}')
    shutil.copy(f, d / 'pp_copy.md'); r = cli(d, 'review_findings.py', 'add', str(d / 'pp_copy.md'), '--change', 'pp'); ok(r.returncode == 1 and 'these are the bytes of pp_review1' in r.stderr, f'the same bytes under another name, with no finding row to compare: {r.returncode} {r.stderr}')
    for name in ('.hidden', '0_seed', 'prevention-logic'):
        g = d / f'{name}.md'; shutil.copy(report(d, 'nm_review1'), g); r = cli(d, 'review_findings.py', 'add', str(g), '--change', 'nm'); ok(r.returncode == 1 and 'is not a name a report may have' in r.stderr, f'a report called {name}: {r.returncode} {r.stderr}')
    none = report(d, 'cd_look', commit=None)
    r = cli(d, 'review_findings.py', 'add', str(none), '--change', 'cd', '--source', 'early attack', '--date', '2026-03-05', '--commit-date', '2026-03-02'); ok(r.returncode == 1 and '--commit-date goes with --commit' in r.stderr, f'a commit date with no commit: {r.returncode} {r.stderr}')
    r = cli(d, 'review_findings.py', 'add', str(none), '--change', 'cd', '--commit', 'xyz'); ok(r.returncode == 1 and 'is not a sha of 7 to 40 characters' in r.stderr, f'--commit that is no id: {r.returncode} {r.stderr}')
    try: rf.add(none, 'cd', rnd=0, root=d, dry=True); ok(False, 'round 0 is taken')
    except rf.Refused as x: ok('--round is a whole number from 1' in str(x), f'the function refuses round 0 by its own rule: {x}')
    r = cli(d, 'review_findings.py', 'check', str(d / 'no-such-folder')); ok(r.returncode == 2 and 'is not a folder' in r.stderr, f'check with a folder that is none: {r.returncode} {r.stderr}')
    (d / SEED).write_text((d / SEED).read_text() + '"a quote never closed\n'); r = cli(d, 'review_findings.py', 'check'); ok(r.returncode == 2 and 'cannot be parsed' in r.stderr, f'a ledger file csv cannot parse: {r.returncode} {r.stderr}')
    d = box(t); (d / SEED).write_text((d / SEED).read_text() + raw(report='s2', change='zero', source='', round='', verdict='', commit='', commit_date='', date_from='')); r = cli(d, 'review_findings.py', 'check'); ok(r.returncode == 2 and 'unknown source' in r.stderr, f'a review row with no source: {r.returncode} {r.stderr}')
    print(f'same report twice: {n} cases')


def test_finding_pipe_closed(t):
    """The builder's sweep before attack 4: `review_stats.py | head` ended in a raw BrokenPipeError traceback when the reader of the pipe
    closed it first. A closed pipe ends the command in silence, as in kb.py. Here the pipe is closed before the command starts."""
    for cmd in ('scripts/review_stats.py', 'scripts/review_stats.py --json', 'scripts/review_findings.py kinds', 'scripts/review_findings.py check docs/reviews', 'scripts/kb.py stats', 'scripts/kb.py index'):
        r, w = os.pipe(); os.close(r)
        try: p = subprocess.run([sys.executable, *cmd.split()], cwd=ROOT, stdout=w, stderr=subprocess.PIPE, text=True, timeout=120)
        finally: os.close(w)
        ok('Traceback' not in p.stderr and 'BrokenPipe' not in p.stderr and 'Broken pipe' not in p.stderr and p.returncode == 0, f'{cmd} with its pipe closed: no traceback and no "cannot run": {p.returncode} {p.stderr[-200:]}')


def test_finding_real_tree(t):
    """Main was green while three saved reports were in neither the ledger nor the list: the check ran on no real tree."""
    faults, said = rf.check(ROOT / 'docs/reviews')
    ok(not faults, 'the ledger is out of step with docs/reviews:\n  ' + '\n  '.join(faults))


def test_missing_data_is_said(t):
    """Rule 40: a figure that needs something missing is withheld and named."""
    d = box(t); put(d, 'h_review1', 'h'); put(d, 'h_review3', 'h', **PASS)
    s = stat(d); ok((s['holes'], s['passed'], s['rounds_to_pass']) == (['h'], 0, None), f'a review numbered 2 is not held: no rounds-to-pass: {s["holes"]} {s["rounds_to_pass"]}')
    ok(s['no_size'] == ['h'], f'no size is named: {s["no_size"]}')
    r = cli(d, 'review_stats.py', '--as-of', '2026-03-20')
    ok(all(w in r.stdout for w in ('is not held: h', 'at least', 'no size, left out: h', 'UNKNOWN: ops/review_overrides.yaml', 'REPORTS NOT COUNTED: unknown')), f'printed: {r.stdout}')


def test_finding_guard_table_values(t):
    """The guard table of daf7ca10: rows of the validator and the readers no test held."""
    for v, why in (('20260310', 'is not YYYY-MM-DD'), ('2026-02-30', 'is not a day of the calendar')):
        ok(rf.day_fault(v) == why, f'day {v}: {rf.day_fault(v)!r}')
    for v, why in (('2026-03-10T12:00:00+00:00', 'is not YYYY-MM-DDTHH:MM:SSZ'), ('2026-03-10T25:00:00Z', 'is not a moment of the calendar'), ('2026-03-10T12:00:00Z', '')):
        try: got = rf.moment_fault(v)
        except ValueError as e: got = f'raised {e}'
        ok(got == why, f'moment {v}: {got!r}')
    ok(all(str(rf.moment_fault(v) or '').startswith('is not a day from') for v in ('2999-01-01T00:00:00Z', '2025-12-30T00:00:00Z')), 'a moment outside the years of the repo')
    ok('space at its edge' in rf.fault('id', ' a') and rf.fault('description', 'a\rb') == 'holds a line end or a NUL byte', 'an id with a space, a carriage return')
    for text, good in (('a: &x {k: 1}\nb:\n  <<: *x\n', True), ('? [a]\n: 1\n', False)):
        try: rf.read_yaml(text); got = True
        except rf.yaml.YAMLError: got = False
        except Exception as e: got = repr(e)
        ok(got == good, f'yaml {text!r}: {got}')
    d = box(t); (d / rf.KINDS).write_text('k1:\n  title: A kind\n')
    try: got = rf.kinds(d)[0]
    except rf.Unreadable as e: got = str(e)
    ok(got == ['k1'], f'a kind needs no aliases: {got}')
    d = box(t); (d / SEED).write_text('# c\n' + ','.join(rf.COLS) + '\n' + raw(report='s1', change='zero', sha='') + raw(report='s2', change='zero', sha=''))
    try: n = len(rf.read_rows(d))
    except rf.Unreadable as e: n = str(e)
    ok(n == 2, f'two reports of the history with no sha256 are two reports: {n}')
    one = dict(record='finding', change='c', id='A', label='REAL', description='the words', commit='1', report='r1')
    two = lambda **kw: rf.twins([one, dict(one, report='r2', **kw)])
    ok(two(id='a', description='THE  words') and two(), 'case and spacing do not make another finding')
    for kind in ('review', 'prevention'):
        ok(not rf.twins([dict(one, record=kind), dict(one, record=kind, report='r2')]), f'{kind} rows are no finding twice')
    for words in ('', '  '):
        ok(not rf.twins([dict(one, description=words), dict(one, description=words, report='r2')]), f'rows with no words ({words!r}) are not the same finding')
    ok(not rf.twins([one, dict(one, id='a')]), 'two rows of ONE report are its own two findings')
    row_ = '| two | REAL | logic | b.py | x |'
    try: rf.tables('```\n```python\n' + row_ + '\n```\n'); got = 'accepted'
    except rf.Refused as e: got = str(e)
    ok('inside a fenced code block' in got, f'a fence is closed only by its own marker: {got}')
    try: got = rf.tables('```\nREAL\n```\n')
    except rf.Refused as e: got = str(e)
    ok(got == [], f'a bare word in a code block is no row: {got}')


def test_finding_guard_table_git(t):
    """Which commit a Reviewed line means, and the size and date of what `add` stores."""
    def no_git(*a): raise AssertionError('git was asked')
    real = rf.git_commit; rf.git_commit = no_git
    try:
        try: got = rf.latest(['aaaaaaa1', 'bbbbbbb2'], None)
        except AssertionError as e: got = str(e)
    finally: rf.git_commit = real
    ok(got == 'bbbbbbb2', f'with no repository the last written is meant: {got}')
    d = box(t); words = []
    ok(rf.latest(['deadbeef1'], d, words) == 'deadbeef1' and words == [], f'one id is not ordered: {words}')
    subprocess.run(['git', '-C', str(d), 'update-ref', 'refs/remotes/origin/main', SHAS[1]], check=True)
    ok(rf.count_lines(report(d, 'n_review1', commit=None), d) == '', 'a report that names no commit has no size')
    try: rf.add(report(d, 'u_review2', commit=None), 'u', root=d, commit=SHAS[2].upper()); got = [r['commit'] for r in added(d) if r['record'] == 'review']
    except rf.Refused as e: got = str(e)
    ok(got == [SHAS[2]], f'--commit in capitals is the same commit: {got}')


def test_finding_guard_table_check(t):
    """What `check` compares again, and what it says."""
    d = box(t); (d / 'reports').mkdir()
    f = report(d / 'reports', 'h_review1', real=2, rows=('| one | REAL | logic | a.py | first words |', '| two | REAL | logic | b.py | other words |'))
    rf.add(f, 'h', root=d)
    led = d / rf.LEDGER / 'h_review1.csv'
    ok(rf.reread(d / 'reports', d) == (1, []), f'one report, compared once: {rf.reread(d / "reports", d)}')
    said_ = lambda: rf.reread(d / 'reports', d)
    kept = f.read_bytes(); f.write_bytes(kept + b'\nmore\n'); ok(said_() == (0, []), 'a changed report is not compared here'); f.unlink()
    try: got = said_()
    except OSError as e: got = repr(e)
    ok(got == (0, []), f'a report that is gone is not compared: {got}'); f.write_bytes(kept)
    real = rf.parse_report
    def refuse(*a, **kw): raise rf.Refused('no')
    rf.parse_report = refuse
    try:
        try: got = said_()[1]
        except rf.Refused as e: got = [f'raised {e}']
    finally: rf.parse_report = real
    ok(len(got) == 1 and 'is refused when read again' in got[0], f'a report refused today is named: {got}')
    whole = led.read_text(); led.write_text(''.join(l for l in whole.splitlines(True) if ',two,' not in l))
    got = said_()[1]; ok(len(got) == 1 and 'the file has no row' in got[0], f'a row lost from the file: {got}')
    led.write_text(whole + next(l for l in whole.splitlines(True) if ',one,' in l).replace(',one,', ',extra,').replace('first words', 'more words'))
    got = said_()[1]; ok(len(got) == 1 and 'extra' in got[0] and 'the report no row' in got[0], f'a row the report has not: {got}')
    (d / rf.OVERRIDES).write_text('- {report: h_review1, row: zz, kind: logic, reason: r}\n')
    got = rf.override_line(rf.read_rows(d), d)[1]; ok(len(got) == 1 and 'no such row' in got[0], f'an override of a row the ledger has not: {got}')
    d = box(t); (d / 'reports').mkdir(); report(d / 'reports', 'e_review1')
    rf.append_rows([row('review', 'e', '', '2026-03-10', source='early attack', commit='', commit_date='', date_from='', verdict='', report='e_review1')], d)
    got = rf.check(d / 'reports', d)[1]; ok(got.endswith('): none'), f'a row with no commit is held under no other commit: {got}')


def test_finding_guard_table_exits(t):
    """A closed pipe and an answer that cannot be written."""
    class Closed:
        def write(self, *a): raise BrokenPipeError()
        def flush(self): pass
    with contextlib.redirect_stdout(Closed()), contextlib.redirect_stderr(io.StringIO()):
        try: got = rf.main(['kinds'])
        except BrokenPipeError: got = 'raised'
    ok(got == 'raised', f'a closed pipe is not "cannot run": {got}')
    head = ('import sys\nsys.path.insert(0, sys.argv[1])\nimport review_findings as rf\n'
            'class Bad:\n    def write(self, *a): raise ValueError("no")\n    def flush(self): pass\n'
            'def odd(a): raise ValueError("odd")\ndef full(a): raise OSError(28, "No space")\n')
    for body, want in (('rf.finish(odd, "x")', 'nobody foresaw'), ('sys.stderr = Bad(); rf.finish(odd, "x")', ''), ('rf.finish(full, "x")', 'CANNOT WRITE'), ('sys.stderr = Bad(); rf.finish(full, "x")', '')):
        r = subprocess.run([sys.executable, '-c', head + body, str(ROOT / 'scripts')], capture_output=True, text=True, timeout=60)
        ok(r.returncode == 2 and want in r.stderr, f'{body}: exit {r.returncode} {r.stderr[-200:]}')


def test_finding_guard_table_stats(t):
    d = box(t); put(d, 'h_review1', 'h')
    s = stat(d)
    x = dict(missing=[], differs=[])
    line = lambda **kw: next(l for l in rs.text(dict(dict(s, holes=[], unordered=[], no_first_review=[]), **kw), x).split('\n') if 'Failed rounds per change' in l)
    ok('at least' not in line() and all('at least' in line(**{k: ['z']}) for k in ('holes', 'unordered', 'no_first_review')), f'"at least" with anything left out: {line()}')
    got = line(failed_rounds=2, failed_by_change={'a': 2, 'b': 0}); ok('worst: a 2)' not in got and got.endswith('worst: a 2'), f'the worst, only those that failed: {got}')
    ok('worst' not in line(failed_rounds=0, failed_by_change={'a': 0}), 'no worst when nothing failed')
    for args in (('--bogus', '2026-03-01'), ('--as-of',)):
        r = cli(d, 'review_stats.py', *args); ok(r.returncode == 1 and 'Traceback' not in r.stderr and 'REFUSED' not in r.stderr and 'CANNOT' not in r.stderr, f'{args} shows the usage: {r.returncode} {r.stderr[-200:]}')
    d = box(t); put(d, 'h_review1', 'h'); rf.append_rows([row('review', 'h', '', '2026-03-09', source='early attack', commit='', commit_date='', date_from='', verdict='', report='h_review9')], d)
    s = stat(d); ok((s['holes'], s['no_first_review']) == ([], []), f'an early attack\'s number is no review number: {s["holes"]} {s["no_first_review"]}')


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
    only = sys.argv[1:]      # test names: run these alone
    with tempfile.TemporaryDirectory() as t:
        make_repo(t)
        if only:
            for n in only: globals()[n](t)
            print('FAILED: %d' % len(FAILS) if FAILS else 'review findings: ok'); sys.exit(1 if FAILS else 0)
        for f in (test_parser, test_add, test_nothing_left_out_in_silence, test_tables_that_are_not_findings, test_round_is_the_commit, test_counted_once, test_check_and_kinds, test_cannot_run, test_killed_and_parallel, test_lines, test_numbers, test_history, test_finding_L4_1,
                  *[v for k, v in sorted(globals().items()) if k.startswith('test_finding_') and k != 'test_finding_L4_1'], test_missing_data_is_said): f(t)
        test_seed()
    print('FAILED: %d' % len(FAILS) if FAILS else 'review findings: ok')
    sys.exit(1 if FAILS else 0)
