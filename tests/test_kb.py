#!/usr/bin/env python3
"""scripts/kb.py on a small fixed repo (stated results), then on the real one. No network. Run as a script."""
import contextlib, io, json, os, pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import kb

FAILS = []


def ok(cond, what):
    if not cond: FAILS.append(what); print('FAIL', what)


FILES = {
    'ops/fix_areas.yaml': 'money: [pipeline/spend_guard.py, pipeline/hf_wan_launch.py]\n',
    'ops/finding_kinds.yaml': (ROOT / 'ops/finding_kinds.yaml').read_text(),
    'ops/review_findings/a_review1.csv': ','.join(kb.ledger.COLS) + '\n' + ','.join(dict(record='finding', date='2026-12-20', change='money-guard', round='1', report='a_review1', id='R\x31',
        label='REAL', kind='bypass', files='pipeline/spend_guard.py', description='the cost row is trusted as typed', caught_by='not said', source='gated review').get(c, '') for c in kb.ledger.COLS) + '\n',
    'learning/PROBLEMS.md': '| id | first seen | problem (cost) | cause; how it recurs | fix so far | status | times |\n|---|---|---|---|---|---|---|\n'
        '| P\x31 | 23 Dec | a merge was refused | a lease | exemption | RULE | 7+ |\n',
    'memory/CORRECTIONS.md': "## Albert's exact words\n- 2026-12-14 · \"do not repeat rows\"\n## What Albert said, in our words\n- 2026-12-13 · robotic narration\n## Not from Albert\n",
    'evals/INBOX.md': '| id | date | source | agent | suggestion | flaw ID | seen | status/decision | due |\n|---|---|---|---|---|---|---|---|---|\n'
        '| i001 | 2026-12-14 | x | builder | check the cost row twice | N\x31 | seen | open | 2026-12-21 |\n\n'
        '| i002 | 2026-12-14 | x | coach | a blank line above must not turn this row into a header | N\x32 | seen | check: test:t.py | 2026-12-21 |\n',
    'channel/PILOT_LESSONS.md': '| # | What went wrong | Found by | Guard now |\n|---|---|---|---|\n| 1 | robotic opening | Albert | ai_tells.py |\n| 2 | a row with a later column | him | a rule | Auto |\n',
    'channel/SCRIPT_FLAWS.md': '| ID | Flaw | Right | Check |\n|---|---|---|---|\n| F\x31 | headline fragment | a sentence | [auto] |\n',
    'memory/MEMORY.md': '- 2026-12-10 · a cost row can be lost in a merge _(main, m)_\n- 2026-12-11 · robotic openings again (PL\x31) _(main, m)_\n- an odd bullet with no date\n',
    '.claude/skills/check/LEARNINGS.md': '- 2026-12-10 · check each file in a loop\n',
    'learning/retros/b.jsonl': json.dumps(dict(id='abc', task='t', utc='2026-12-15T00:00:00', gotchas=['pipes hide exit codes'])) + '\n',
    'memory/ARCHIVE.md': '- 2026-12-09 · an archived lesson about zebra ledgers\n',
    'learning/agent_failures.yaml': 'failures:\n  - {id: S\x31, agent: showrunner, date: "2026-12-14", failure: launched without its inputs, prevented_by: scripts/review.py launch}\n',
    'evals/LESSONS_INDEX.md': '| # | Lesson | Held by |\n|---|---|---|\n| 1 | robotic opening | tool named: ai_tells.py |\n',
    'ops/kb_synonyms.yaml': (ROOT / 'ops/kb_synonyms.yaml').read_text(),
    'ops/design_rules.yaml': 'rules:\n  - id: DR01\n    text: Refuse a hand-typed cost row.\n    findings: ["rf:a_review1:R\x31"]\n',
}

# the fixture's one loosely read row is pilot row 2 (the real pages name their own)
SRC = (ROOT / 'ops/kb_sources.yaml').read_text().replace('loose: ["50", "184"]', 'loose: ["2"]').replace('P\x327]', 'P\x327, F\x32]')


def repo(d, **changes):
    d = pathlib.Path(d)
    files = {**FILES, 'ops/kb_sources.yaml': SRC, **changes}
    for f, text in files.items():
        if text is None: continue
        (d / f).parent.mkdir(parents=True, exist_ok=True); (d / f).write_text(text)
    subprocess.run(['git', 'init', '-q', str(d)], check=True)
    return d


def run(d, *argv):
    o, e = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
        try: rc = kb.main(list(argv), d)
        except SystemExit as x: rc = x.code
    kb.signal.alarm(0)
    return rc, o.getvalue(), e.getvalue()


def test_good(d):
    records, rep = kb.load(d)
    ids = [r['id'] for r in records]
    ok(not rep['problems'] and not rep['uncovered'], f'the fixture reads whole: {rep}')
    for want in ('rf:a_review1:R\x31', 'pb:P\x31', 'in:i001', 'in:i002', 'pl:PL\x31', 'pl:PL\x32', 'sf:F\x31', 'dr:DR01', 'rt:abc:0'):
        ok(want in ids, f'the source\'s own id {want}: {ids}')
    ok(sum(i.startswith('ow:h:') for i in ids) == 1 and sum(i.startswith('oc:h:') for i in ids) == 1, f'words and ours are told apart, unstable ids marked: {ids}')
    by = {r['id']: r for r in records}
    ok(by['pl:PL\x31']['also'] and 'robotic openings again' in by['pl:PL\x31']['also'][0] and not any('openings again' in r['what'] for r in records),
       'a bullet naming PL\x31 is a second source line of PL\x31, not a second item')
    ok(by['pb:P\x31']['seen'] == 7 and by['pb:P\x31']['held'] == 'rule', f'register: {by["pb:P\x31"]}')
    ok(by['in:i002']['held'] == 'check' and by['in:i001']['held'] == 'nothing', 'inbox held by its status')
    ok(rep['loose'] == {'channel/PILOT_LESSONS.md': 1}, f'the row with a later column is counted: {rep["loose"]}')
    for cmd in (('search', 'cost'), ('check',), ('for', 'pipeline/spend_guard.py'), ('index', '--top')):
        ok('1 rows read loosely' in run(d, *cmd)[1], f'{cmd[0]} names the loosely read rows')
    ok(by['pl:PL\x32']['what'] == 'a row with a later column' and not by['pl:PL\x32']['fix'] and not by['pl:PL\x32']['cause'], f'no field of a loose row is guessed: {by["pl:PL\x32"]}')
    got = [r['id'].split(':h:')[0] for _, r in kb.search(records, 'cost row', 4)]
    ok(got == ['dr:DR01', 'in:i001', 'rf:a_review1:R\x31', 'mem'], f'stated ranking: {got}')
    a, b = run(d, 'export'), run(d, 'export')
    ok(a[0] == 0 and a[1] == b[1] and len(a[1].splitlines()) == len(records) and all(list(json.loads(l)) == sorted(kb.FIELDS) for l in a[1].splitlines()), 'two exports are the same bytes, every field on every line')
    rc, o, _ = run(d, 'show', next(i for i in ids if i.startswith('mem:h:')))
    ok(rc == 0 and 'unstable id' in o, f'show says an h: id is unstable: {o}')
    rc, o, _ = run(d, 'for', 'pipeline/spend_guard.py')
    ok(rc == 0 and 'rf:a_review1:R\x31' in o, f'for, by file: {o}')
    rc, o, _ = run(d, 'for', 'pipeline/hf_wan_launch.py')
    ok(rc == 0 and 'rf:a_review1:R\x31' in o and 'money' in o, f'for, by the area of another file: {o}')
    rc, o, _ = run(d, 'for', 'docs/nothing.md')
    ok(rc == 0 and 'no item is filed under it' in o and 'bypass 1' in o and 'traps' in o, f'for never answers with nothing: {o}')
    rc, o, _ = run(d, 'search', 'zzzz')
    ok(rc == 0 and 'no item holds these words' in o, o)
    rc, o, _ = run(d, 'check'); ok(rc == 0 and 'check: ok' in o, f'check: {o}')
    rc, o, _ = run(d, 'index'); ok(rc == 0 and all(r['id'] in o for r in records), 'the index holds every item')
    ok(run(d, 'search', 'x', '--n', 'many')[0] == 2 and run(d, 'search', 'x', '--nope')[0] == 2 and run(d, 'search', 'x', '--since', 'today')[0] == 2, 'bad options are refused')


def test_faults(tmp):
    cases = (('a source that cannot be parsed', {'ops/design_rules.yaml': 'rules: ['}, 'ops/design_rules.yaml'),
             ('a required source that is missing', {'learning/PROBLEMS.md': None}, 'not yet ingested'),
             ('a damaged ledger file', {'ops/review_findings/bad.csv': 'nonsense\n'}, 'ops/review_findings/bad.csv'),
             ('a row under no header', {'evals/INBOX.md': FILES['evals/INBOX.md'] + '\n## more\n| i003 | x |\n'}, 'no header'),
             ('an inbox row with another number of cells', {'evals/INBOX.md': FILES['evals/INBOX.md'] + '| i003 | x |\n'}, 'cells where'),
             ('a retro line that is not JSON', {'learning/retros/c.jsonl': 'oops\n'}, 'not a retro'),
             ('a design rule naming a finding that is not there', {'ops/design_rules.yaml': 'rules:\n  - {id: DR01, text: x, findings: ["rf:no:1"]}\n'}, 'not in the ledger'),
             ('one id, two sets of words', {'channel/SCRIPT_FLAWS.md': FILES['channel/SCRIPT_FLAWS.md'] + '| F\x31 | something else | y | z |\n'}, 'used twice'))
    for n, (what, change, word) in enumerate(cases):
        d = repo(tmp / f'f{n}', **change)
        rc, o, _ = run(d, 'search', 'cost row')
        ok(rc == 0 and 'NOT READ' in o.splitlines()[0] and word in o.splitlines()[0] and 'cost row' in o, f'{what}: search still answers and names it: {rc} {o[:300]}')
        for cmd in ('check', 'stats'):
            rc, o, _ = run(d, cmd)
            ok(rc == 2 and word in o, f'{what}: {cmd} fails: {rc} {o[:300]}')
    d = repo(tmp / 'u', **{'docs/render_lessons.md': '- x\n'})
    rc, o, _ = run(d, 'check')
    ok(rc == 2 and 'WARNING not covered' in o and 'docs/render_lessons.md' in o and 'check: FAIL' in o, f'a lessons file no source covers is named and fails `check`: {rc} {o}')
    d = repo(tmp / 's', **{'.claude/skills/new-one/LEARNINGS.md': '- a brand new skill lesson\n'})
    ok('brand new skill lesson' in run(d, 'search', 'brand new')[1], 'a new skill file is read by its pattern, with no list to edit')
    d = repo(tmp / 'none', **{'ops/kb_sources.yaml': None})
    rc, _, e = run(d, 'search', 'x'); ok(rc == 2 and 'nothing could be read' in e, f'nothing readable is exit 2: {rc} {e}')


def test_nothing_dropped(tmp):
    """K\x31, K\x32, K\x34, K\x35, K\x313 and siblings: words that are in a source are held and searched, or the loss is named."""
    two = json.dumps(dict(id='abc', gotchas=['pipes hide exit codes'])) + '\n' + json.dumps(dict(id='def', gotchas='a single gotcha string')) + '\n'
    d = repo(tmp / 'n', **{'learning/retros/b.jsonl': two,
        '.claude/skills/v/LEARNINGS.md': '- 2026-12-13: thumbnails of faceless channels\n',
        'memory/MEMORY.md': FILES['memory/MEMORY.md'] + '- a bullet that names PL\x31 and i001 in passing (see PL\x31)\n- same words here _(a, m)_\n- same words here _(b, m)_\n- 2026-12-12: dated with a colon\n',
        'channel/SCRIPT_FLAWS.md': '| ID | Flaw | Wrong (real example) | Right | Check |\n|---|---|---|---|---|\n| F\x31 | headline fragment | cheaper than lending | a sentence | [auto] |\n| F\x32 | another | x |\n',
        'channel/PILOT_LESSONS.md': '| # | What went wrong | Found by | Guard now |\n|---|---|---|---|\n| 1 | robotic opening | Albert | scripts/ai_tells.py |\n',
        'memory/again.md': ''})
    records, rep = kb.load(d)
    by = {r['id']: r for r in records}
    ok(not rep['problems'], f'reads whole: {rep["problems"]}')
    ok('rt:def:0' in by and by['rt:def:0']['what'] == 'a single gotcha string', 'every retro line is read, and a string is not cut into letters')
    sl = [r for r in records if r['id'].startswith('sl:') and 'thumbnails' in r['what']]
    ok(sl and sl[0]['date'] == '2026-12-13', f'a "- date: text" bullet keeps its words and date: {sl}')
    ok(any('in passing' in r['what'] for r in records), 'a bullet that names two items stays its own item')
    ok(by['pl:PL\x31']['files'] == 'scripts/ai_tells.py' and 'pl:PL\x31' in run(d, 'for', 'scripts/ai_tells.py')[1], 'the file a guard names is found by `for`')
    ok([x['id'] for _, x in kb.search(records, 'cheaper than lending', 1)] == ['sf:F\x31'], 'the wrong example of a flaw is searched')
    ok(by['sf:F\x32']['held'] == 'unknown', 'a flaw whose check cell was not read is not called held by a rule')
    ok([x['id'] for _, x in kb.search(records, 'robotic openings again', 1)] == ['pl:PL\x31'], 'the attached words are searched')
    rc, o, _ = run(d, 'search', 'same words here')
    ok('and 1 like it' in o and o.count('same words here') == 1, f'near-copies are folded: {o}')


def test_named_losses(tmp):
    base = FILES['memory/MEMORY.md']
    cases = (('ARCHIVE gone', {'memory/ARCHIVE.md': None}, 'memory/ARCHIVE.md'), ('an empty required source', {'memory/ARCHIVE.md': ''}, 'no item found'),
             ('failures gone', {'learning/agent_failures.yaml': None}, 'agent_failures'), ('star bullets', {'memory/MEMORY.md': base + '* a star bullet\n'}, 'outside any'),
             ('numbered bullets first', {'.claude/skills/n/LEARNINGS.md': '1. first\n- second\n'}, 'outside any'), ('a wrapped line not indented', {'memory/MEMORY.md': base + 'wrapped words\n'}, 'outside any'),
             ('a renamed column', {'evals/INBOX.md': FILES['evals/INBOX.md'].replace('suggestion', 'idea')}, 'no "suggestion" column'),
             ('a renamed flaw column', {'channel/SCRIPT_FLAWS.md': FILES['channel/SCRIPT_FLAWS.md'].replace('Flaw', 'Problem')}, 'no "flaw" column'),
             ('a renamed register column', {'learning/PROBLEMS.md': FILES['learning/PROBLEMS.md'].replace('problem (cost)', 'what')}, 'no "problem" column'),
             ('a row without its first bar', {'evals/INBOX.md': FILES['evals/INBOX.md'] + 'i003 | 2026-12-14 | x | a | lost | N | s | open | d |\n'}, 'first bar'),
             ('the pilot index gone', {'evals/LESSONS_INDEX.md': None}, 'LESSONS_INDEX'))
    for n, (what, change, word) in enumerate(cases):
        d = repo(tmp / f'l{n}', **change)
        rc, o, _ = run(d, 'check')
        ok(rc == 2 and word in o, f'{what} is named: {rc} {o[:400]}')
    for n, conf in enumerate(('', 'x: 1\n')):
        d = repo(tmp / f'c{n}', **{'ops/kb_sources.yaml': conf}); rc, o, e = run(d, 'search', 'x')
        ok(rc == 2 and 'no list of sources' in o + e, f'an empty sources file is a named refusal: {rc} {e}')
    d = repo(tmp / 'u', **{'learning/new_lessons.md': '- x\n', 'memory/new_findings.md': '- x\n', 'channel/new_flaws.md': '- x\n'})
    o = run(d, 'check')[1]
    ok(all(f in o for f in ('learning/new_lessons.md', 'memory/new_findings.md', 'channel/new_flaws.md')), f'uncovered files in every folder: {o}')
    d = repo(tmp / 'bad', **{'ops/kb_synonyms.yaml': 'groups:\n  - [a, yes]\n'})
    ok(run(d, 'check')[0] == 2 and 'kb_synonyms' in run(d, 'search', 'cost')[1], 'an unreadable synonym list is named')


def test_answers(tmp):
    reg = FILES['learning/PROBLEMS.md'] + '| P\x32 | 24 Dec | many waits | c | f | OPEN | several |\n'
    inbox = FILES['evals/INBOX.md'] + '| i003 | 2026-12-16 | x | coach | cost row idea that was dropped | N\x33 | seen | dropped: no | 2026-12-21 |\n| i004 | 2026-12-31 | x | money | a newer note filed under the area only | N\x34 | seen | open | 2027-01-07 |\n'
    d = repo(tmp / 'a', **{'learning/PROBLEMS.md': reg, 'evals/INBOX.md': inbox, 'ops/fix_areas.yaml': FILES['ops/fix_areas.yaml'] + 'empty:\n'})
    records, _ = kb.load(d)
    by = {r['id']: r for r in records}
    ok(by['pb:P\x32']['seen'] == 2 and by['pb:P\x32']['recur'] == 'times: several', 'no number of times is made up')
    ok('DROPPED' in run(d, 'search', 'idea')[1], 'a dropped row says so')
    ok(all(r['seen'] > 1 for r in kb.top(records, 30)), 'the top traps hold only items seen more than once')
    for t in ('money', './pipeline/spend_guard.py', str(d / 'pipeline/spend_guard.py'), 'empty'):
        rc, o, _ = run(d, 'for', t); ok(rc == 0 and ('rf:a_review1:R\x31' in o) == (t != 'empty'), f'for {t}: {o[:300]}')
    got = [x['id'] for x in kb.about(records, 'pipeline/spend_guard.py', kb.areas(d))[0]]
    ok(got[:1] == ['rf:a_review1:R\x31'] and 'in:i004' in got, f'for ranks a hit by file before a newer hit by area: {got}')
    rc, o, _ = run(d, 'search', 'cost row', '--kind', 'design-rule'); ok('dr:DR01' in o and 'in:i001' not in o, f'--kind: {o}')
    rc, o, _ = run(d, 'search', 'cost row', '--since', '2026-12-16'); ok('in:i003' in o and 'in:i001' not in o, f'--since: {o}')
    rc, _, e = run(d, 'search', 'x', '--kind', 'lessons'); ok(rc == 2 and 'design-rule' in e, f'a wrong kind is refused with the list: {e}')
    rc, _, e = run(d, 'search', 'x', '--area', 'nowhere'); ok(rc == 2 and 'area' in e, e)
    o = run(d, 'show', 'PL\x31', 'in:i001')[1]; ok('did you mean pl:PL\x31' in o and 'id: in:i001' in o, f'show answers for each id and suggests: {o}')
    o = run(d, 'search', 'cost zebraless')[1]; ok('no item holds the word(s): zebraless' in o, o)
    log = (d / kb.QUERY_LOG).read_text().splitlines()
    ok(json.loads(log[-1])['query'] == 'cost zebraless' and json.loads(log[-1])['top'], f'the query is logged with its top hit: {log[-1:]}')
    ok(kb.line(dict(by['in:i002']), 10).endswith('...'), 'a cut line says it is cut')
    ok(kb.words('cloning cloned clone') == ['clon'] * 3 and kb.words('billing bill') == ['bill'] * 2 and kb.words('merging merge') == ['merg'] * 2, 'word endings')
    ids = lambda q: [x['id'] for _, x in kb.search(records, q, 9, kb.synonyms(d))]
    ok('in:i001' in ids('duplicate') and not kb.search(records, 'duplicate', 9), 'a word nothing holds is found through the synonym list')
    s = kb.concepts(kb.words('double charge'), kb.synonyms(d))
    ok(kb.stem('twice') in s[0] and kb.stem('pay') in s[1] and s[0][kb.stem('double')] == 1.0 and s[0][kb.stem('twice')] < 1, f'synonyms count less than the word asked: {s}')
    mk = lambda i, t: dict(dict.fromkeys(kb.FIELDS, ''), id=i, what=t, also=[], seen=1, kind='lesson')
    R = [mk('a', 'common common rare'), mk('b', 'common'), mk('c', 'common ' + 'pad ' * 60 + 'rare'), mk('e', 'common other')]
    ok([x['id'] for _, x in kb.search(R, 'common rare')] == ['a', 'c', 'b', 'e'], f'a rare word weighs more, a long item less: {[x["id"] for _, x in kb.search(R, "common rare")]}')


def test_processes(tmp):
    d = repo(tmp / 'p')
    env = lambda seed: {**__import__('os').environ, 'PYTHONHASHSEED': seed}
    code = 'import sys; sys.path.insert(0, sys.argv[1]); import kb; kb.main(sys.argv[3:], sys.argv[2])'
    go = lambda seed, *a: subprocess.run([sys.executable, '-c', code, str(ROOT / 'scripts'), str(d), *a], capture_output=True, text=True, timeout=60, env=env(seed)).stdout
    for cmd in (('export',), ('index',), ('search', 'cost row merge')):
        ok(go('1', *cmd) == go('2', *cmd) == go('3', *cmd) != '', f'{cmd}: the same bytes under other hash seeds')
    slow = 'import sys, time; sys.path.insert(0, sys.argv[1]); import kb; kb.LIMIT = 1; kb.load = lambda *a: time.sleep(5); kb.main(["for", "x"], sys.argv[2])'
    r = subprocess.run([sys.executable, '-c', slow, str(ROOT / 'scripts'), str(d)], capture_output=True, text=True, timeout=30)
    ok(r.returncode == 0 and 'no answer within 1 s' in r.stdout, f'the time limit says so through a pipe: {r.returncode} {r.stdout!r}')
    real_load, real_files = kb.load, kb.repo_files
    try:
        k = []
        kb.load = lambda root: (k.append(1), (lambda r: (r[0][1:], r[1]) if len(k) == 2 else r)(real_load(root)))[1]
        rc, o, _ = run(d, 'check'); ok(rc == 2, f'two builds that differ fail the check: {rc} {o}')
        kb.load = real_load; kb.repo_files = lambda root: None
        rc, o, _ = run(d, 'search', 'cost'); ok('git cannot list' in o and 'cost' in o, f'no git is said: {o[:200]}')
    finally: kb.load, kb.repo_files = real_load, real_files
    by = {r['id']: r for r in kb.load(repo(tmp / 'q', **{'memory/ARCHIVE.md': FILES['memory/MEMORY.md']}))[0]}
    ok(any('memory/ARCHIVE.md' in r['also'] for r in by.values()), 'the second source of the same words is recorded')


def test_finding_K6():
    """An external bundle never writes or names the uncleaned export, and holds no private term."""
    import state
    out = ROOT / 'WORK/kb/kb.jsonl'
    before = out.stat().st_mtime_ns if out.is_file() else None
    for full in (False, True):
        title, text, src = state.learned_for_bundle(full, external=True)
        parts, _ = state.externalise([(title, text, src)])
        clean = parts[0][1]
        for term in state.private_terms(): clean = clean.replace(term, '[x]')          # the pass bundle() makes over its whole text
        ok('send it too' not in clean and 'JSON lines of every item' not in clean and 'No JSON-lines copy' in clean, f'full={full}: no export is named, and it says so')
    ok((out.stat().st_mtime_ns if out.is_file() else None) == before, 'no export is written for an external bundle')
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / 'b.md'
        r = subprocess.run([sys.executable, str(ROOT / 'scripts/state.py'), 'bundle', '--full', '--external', '--out', str(f)], cwd=ROOT, capture_output=True, text=True, timeout=200)
        ok(r.returncode == 0, f'the external bundle builds: {r.stderr[-300:]}')
        body = f.read_text() if f.is_file() else ''
        sec = body.split('. WHAT WE HAVE LEARNED')[-1].split('\n---\n')[0]
        left = [t for t in state.private_terms() if t in sec]
        ok('WHAT WE HAVE LEARNED' in body and 'send it too' not in body and not left, f'external: the section holds none of the private terms ({len(left)} left) and no export')


QUESTIONS = [('merging lease', 'in:i479'), ('explain numbers', '~always summarize when explaining financial numbers'), ('paid job launched twice', 'pl:PL\x3214'), ('git clone shallow', 'in:i264'), ('machine rebooted', 'pl:PL\x3200'),
             ('forged approval', 'dr:DR02'), ('time out', 'dr:DR10'), ('flat delivery', 'sf:V\x313'), ('double charge', 'pl:PL\x3214'), ('monotonous voice', 'pl:PL\x323'), ('robot voice', 'pl:PL\x31'),
             ('rate limited', 'rf:film_review1:F\x36'), ('timing out', 'dr:DR10'), ('worker restarted', 'pl:PL\x341'), ('cloned shallow repo', '~Shallow clones don\'t track other branches'), ('clone copies the whole history disk', 'in:i264'),
             ('retyped review report', 'af:S\x35'), ('test hangs forever', 'rf:pcache_review3:S\x31'), ('time limit test hung', '~re-runs the whole suite inside itself'), ('out of disk space', 'pl:PL\x386')]


# Other entries that answer the same question, read and judged by hand on 24 Dec (the single id above was chosen before the register was a source).
ALSO = {'merging lease': {'pb:P\x31'}, 'paid job launched twice': {'dr:DR06', 'rf:cloudon_review4:N\x31'}, 'git clone shallow': {'pb:P\x315', '~Shallow clones don\'t track other branches'},
        'time out': {'rt:d64dca78caa5:0', '~CI job limit equal to ship.sh'}, 'timing out': {'rt:d64dca78caa5:0', '~CI job limit equal to ship.sh'}, 'flat delivery': {'sf:F\x312', 'sf:F\x314', 'pl:PL\x375', 'pl:PL\x323'},
        'double charge': {'dr:DR06', 'in:i315'}, 'monotonous voice': {'~headline fragments and bullet-point narration', '~narration sounded robotic'}, 'robot voice': {'~headline fragments and bullet-point narration', '~narration sounded robotic'},
        'rate limited': {'pb:P\x310', 'rf:tail_early_attack:N\x32', 'rf:tail_review1a:TA4'}, 'cloned shallow repo': {'pb:P\x315'}, 'clone copies the whole history disk': {'pb:P\x315'},
        'test hangs forever': {'pb:P\x322', 'dr:DR10'}, 'time limit test hung': {'pb:P\x322', 'pb:P\x37'}}
# Fifteen more, written before the ranking was changed: a check that the changes were not fitted to the twenty alone.
HELD = [('fake key trips secret scan', {'pb:P\x321', 'pb:P\x331', 'in:i490'}), ('typed times ahead of the clock', {'pb:P\x33'}), ('leases block the merge', {'pb:P\x31', 'in:i479'}),
        ('new agent refused too many running', {'pb:P\x316'}), ('suite proof voided by cost rows', {'pb:P\x317'}), ('deny list guard', {'pb:P\x320', 'dr:DR05'}), ('hugging face commit limit error emails', {'pb:P\x310'}),
        ('permission prompt while owner away', {'pb:P\x332'}), ('ship merge conflict stale answer from github', {'pb:P\x339'}), ('headline sentence with no verb', {'sf:F\x31'}),
        ('two branches edit the same record file', {'dr:DR13'}), ('missing file read as clean', {'dr:DR04'}), ('paid result lost after kill', {'dr:DR06'}), ('retro missing stops the ship', {'pb:P\x328'}), ('lessons file appended twice after merge', {'pb:P\x333'})]


def measure():
    """-> {name: (in the top 10, answered first)} over the real sources: the twenty by their one id, the twenty by any answering entry, the fifteen."""
    records, _ = kb.load(ROOT)
    g = kb.synonyms(ROOT)
    def ids(w):          # "~words" = the items that hold them: an h: id changes with any rewording, and MEMORY is condensed by rule
        return {r['id'] for r in records if w[1:] in r['what']} if w.startswith('~') else {w}
    out = {}
    for name, qs in (('one id', [(q, ids(w)) for q, w in QUESTIONS]), ('any answer', [(q, set().union(*map(ids, {w} | ALSO.get(q, set())))) for q, w in QUESTIONS]), ('held out', HELD)):
        hit = first = 0
        for q, want in qs:
            got = [{r['id'], *r.get('like', [])} for r in kb.once([r for _, r in kb.search(records, q, 60, g)])[:10]]
            hit += any(want & i for i in got); first += bool(got and want & got[0])
        out[name] = (hit, first, len(qs))
    return out


def test_twenty():
    """Floors, as sources grow. On 24 Dec (2131 items): one id 16 of 20 in the top 10; any answering entry 20 of 20, 18 first; held out 15 of 15, 12 first."""
    m = measure()
    ok(m['one id'][0] >= 14, f'the one wanted id in the top 10: {m["one id"]}')
    ok(m['any answer'][0] >= 17 and m['any answer'][1] >= 17, f'an answering entry in the top 10 and first: {m["any answer"]}')
    ok(m['held out'][0] >= 13, f'the fifteen held-out questions: {m["held out"]}')


def names(d, *argv):
    rc, o, e = run(d, *argv); return rc, o + e


def test_finding_K1(t):
    """A "- date: text" bullet was held with an empty text."""
    r = [r for r in kb.load(repo(t / 'k1', **{'.claude/skills/v/LEARNINGS.md': '- 2026-12-13: Built. Photo thumbnails.\n'}))[0] if r['id'].startswith('sl:') and r['area'] == 'v']
    ok([(x['what'], x['date']) for x in r] == [('Built. Photo thumbnails.', '2026-12-13')], f'K\x31: {r}')


def test_finding_K2(t):
    """A source that lost its words was still "read": gone, empty, another bullet mark, a renamed column, conflict markers in any page."""
    base = FILES['memory/MEMORY.md']; marks = '<<<<<<< HEAD\n=======\n>>>>>>> main\n'
    cases = (({'memory/ARCHIVE.md': None}, 'ARCHIVE'), ({'memory/ARCHIVE.md': ''}, 'no item found'), ({'learning/agent_failures.yaml': None}, 'agent_failures'),
             ({'memory/MEMORY.md': base + '* star\n'}, 'outside any'), ({'evals/INBOX.md': FILES['evals/INBOX.md'].replace('suggestion', 'idea')}, 'suggestion'),
             ({'evals/INBOX.md': FILES['evals/INBOX.md'] + marks}, 'conflict marker'), ({'channel/SCRIPT_FLAWS.md': FILES['channel/SCRIPT_FLAWS.md'] + marks}, 'conflict marker'),
             ({'learning/retros/b.jsonl': FILES['learning/retros/b.jsonl'] + marks}, 'conflict marker'))
    for n, (change, word) in enumerate(cases):
        rc, o = names(repo(t / f'k2{n}', **change), 'check'); ok(rc == 2 and word in o, f'K\x32 {list(change)[0]} ({word}): {rc} {o[:300]}')


def test_finding_K3(t):
    """`for` with an area word said "nothing names it"; a guard naming a bare file was not in its area."""
    d = repo(t / 'k3', **{'channel/PILOT_LESSONS.md': '| # | What went wrong | Found by | Guard now |\n|---|---|---|---|\n| 1 | two sums counted twice | x | spend_guard.py |\n', 'pipeline/spend_guard.py': ''})
    o = run(d, 'for', 'money')[1]
    ok('rf:a_review1:R\x31' in o and 'pl:PL\x31' in o, f'K\x33: an area holds its findings and the lessons that name its files by bare name: {o}')


def test_finding_K4(t):
    """Files named by the guard column, ./ and absolute spellings."""
    d = repo(t / 'k4', **{'channel/PILOT_LESSONS.md': '| # | What went wrong | Found by | Guard now |\n|---|---|---|---|\n| 1 | robotic opening | x | scripts/ai_tells.py |\n'})
    for spell in ('scripts/ai_tells.py', './scripts/ai_tells.py', str(d / 'scripts/ai_tells.py')):
        o = run(d, 'for', spell)[1]; ok('pl:PL\x31' in o, f'K\x34 {spell}: {o[:300]}')
    for spell in ('./pipeline/hf_wan_launch.py', str(d / 'pipeline/hf_wan_launch.py')):      # named by no item: found by its area only
        o = run(d, 'for', spell)[1]; ok('rf:a_review1:R\x31' in o, f'K\x34 area of {spell}: {o[:300]}')


def test_finding_K5(t):
    """A lesson that only mentions an item's number stays its own item."""
    records = kb.load(repo(t / 'k5', **{'memory/MEMORY.md': '- the save rejects a review when its worktree changes, see i001 for the brief file\n- another line about PL\x31 and its 9.4 s hold\n'}))[0]
    own = [r['what'][:12] for r in records if r['id'].startswith('mem:') and ('rejects' in r['what'] or '9.4 s' in r['what'])]
    ok(len(own) == 2, f'K\x35: {own}')


def test_finding_K8(t):
    """The top traps were padded with items seen once."""
    records = kb.load(repo(t / 'k8'))[0]
    ok(kb.top(records, 30) and all(r['seen'] > 1 for r in kb.top(records, 30)), f'K\x38: {[(r["id"], r["seen"]) for r in kb.top(records, 30)]}')


def test_finding_K9(t):
    """A dropped or duplicate row was printed as a plain lesson."""
    d = repo(t / 'k9', **{'evals/INBOX.md': FILES['evals/INBOX.md'] + '| i003 | 2026-12-16 | x | coach | zebra idea | N\x33 | seen | dropped: no | d |\n| i004 | 2026-12-16 | x | coach | zebra twin | N\x34 | seen | duplicate of i001 | d |\n'})
    o = run(d, 'search', 'zebra idea twin')[1]; ok('DROPPED' in o and 'DUPLICATE' in o, f'K\x39: {o}')


def test_finding_K10(t):
    """The time-limit sentence was lost through a pipe."""
    d = repo(t / 'k10')
    slow = 'import sys, time; sys.path.insert(0, sys.argv[1]); import kb; kb.LIMIT = 1; kb.load = lambda *a: time.sleep(5); kb.main(["for", "x"], sys.argv[2])'
    r = subprocess.run([sys.executable, '-c', slow, str(ROOT / 'scripts'), str(d)], capture_output=True, text=True, timeout=30, env={k: v for k, v in __import__('os').environ.items() if k != 'PYTHONUNBUFFERED'})
    ok(r.returncode == 0 and 'no answer within 1 s' in r.stdout, f'K\x310: {r.returncode} {r.stdout!r}')


def test_finding_K11(t):
    """A damaged list of sources or of areas is a named refusal, never a traceback."""
    for n, conf in enumerate(('', 'x: 1\n', 'sources: []\n', 'sources:\n  - words\n', 'sources:\n  - {type: ledger}\n', 'sources:\n  - {glob: "x.md"}\n',
                              'sources:\n  - {type: nope, glob: "memory/*.md"}\n', 'sources:\n  - {type: ledger, glob: 3}\n', 'sources:\n  - {type: ledger, glob: "a"}\nnot_a_source: 3\n')):
        try: rc, o = names(repo(t / f'k11{n}', **{'ops/kb_sources.yaml': conf}), 'search', 'x')
        except Exception as x: ok(False, f'K\x311 {conf!r}: {type(x).__name__}'); continue
        ok(rc == 2 and 'kb_sources.yaml' in o, f'K\x311 {conf!r}: {rc} {o[:200]}')
    for n, areas in enumerate(('empty:\n', 'bad: 3\n', 'bad: [3]\n', '- a list\n', '{}\n')):     # an empty map names no area: said, as an unreadable one is
        try: rc, o = names(repo(t / f'k11a{n}', **{'ops/fix_areas.yaml': areas}), 'for', 'pipeline/spend_guard.py')
        except Exception as x: ok(False, f'K\x311 areas {areas!r}: {type(x).__name__}'); continue
        ok(rc == 0 and 'rf:a_review1:R\x31' in o and (n == 0 or 'fix_areas.yaml cannot be read' in o), f'K\x311 areas {areas!r}: {rc} {o[:200]}')


def test_finding_K12(t):
    """Breaks the first tests let through: --since and --kind, the file rank of `for`, the second source of the same words, a bullet's date."""
    d = repo(t / 'k12', **{'memory/ARCHIVE.md': FILES['memory/MEMORY.md'], 'evals/INBOX.md': FILES['evals/INBOX.md'] + '| i003 | 2026-12-31 | x | money | a later cost row note | N\x33 | 3 | open | d |\n'})
    records = kb.load(d)[0]
    o = run(d, 'search', 'cost row', '--since', '2026-12-16')[1]; ok('in:i003' in o and 'in:i001' not in o, f'K\x312 --since: {o}')
    o = run(d, 'search', 'cost row', '--kind', 'design-rule')[1]; ok('dr:DR01' in o and 'in:i001' not in o, f'K\x312 --kind: {o}')
    got = [r['id'] for r in kb.about(records, 'pipeline/spend_guard.py', kb.areas(d))[0]]; ok(got.index('rf:a_review1:R\x31') < got.index('in:i003'), f'K\x312 rank: {got}')
    ok(any('memory/ARCHIVE.md' in r['also'] for r in records) and any(r['date'] == '2026-12-10' for r in records if r['id'].startswith('mem:')), 'K\x312: second source and bullet date')


def test_ranking_weights(t):
    """A rare word weighs more; a long item less; a saying of the query ("double charge") found as another ("pay twice") ranks first."""
    mk = lambda i, w: dict(dict.fromkeys(kb.FIELDS, ''), id=i, what=w, also=[], seen=1, kind='lesson')
    order = lambda R, q, g=None: [x['id'] for _, x in kb.search(R, q, 9, g)]
    got = order([mk('a', 'common pad'), mk('z', 'rare pad'), *[mk(f'm{n}', 'common other') for n in range(6)]], 'common rare')
    ok(got[0] == 'z', f'the rare word weighs more: {got}')
    got = order([mk('a', 'rare ' + 'pad ' * 60), mk('b', 'rare pad')], 'rare')
    ok(got == ['b', 'a'], f'a long item weighs less: {got}')
    groups = [[kb.words(p) for p in ('double charge', 'pay twice')]]
    got = order([mk('a', 'pay here and twice there'), mk('z', 'could pay twice here now')], 'double charge', groups)
    ok(got == ['z', 'a'], f'the saying ranks first: {got}')


def test_every_file_read_every_way(t):
    """Each file kb.py reads: gone, empty, half merged, not text, junk. `check` fails, and nothing crashes."""
    files = ['ops/review_findings/a_review1.csv', 'learning/PROBLEMS.md', 'memory/CORRECTIONS.md', 'evals/INBOX.md', 'channel/PILOT_LESSONS.md', 'channel/SCRIPT_FLAWS.md', 'memory/MEMORY.md',
             'memory/ARCHIVE.md', 'learning/agent_failures.yaml', 'ops/design_rules.yaml', 'evals/LESSONS_INDEX.md', 'ops/kb_synonyms.yaml', 'ops/fix_areas.yaml', 'ops/kb_sources.yaml']
    for n, f in enumerate(files):
        whole = FILES.get(f) or (ROOT / f).read_text()
        for m, v in enumerate((None, '', whole + '<<<<<<< HEAD\n=======\n>>>>>>> x\n', b'\xff\xfe\x00bad', '{{{ junk : [\n')):
            d = repo(t / f'e{n}_{m}')
            if v is None: (d / f).unlink()
            elif isinstance(v, bytes): (d / f).write_bytes(v)
            else: (d / f).write_text(v)
            try: rc = run(d, 'check')[0]; run(d, 'search', 'cost'); run(d, 'for', 'money')
            except Exception as x: ok(False, f'{f} damaged {m}: {type(x).__name__}'); continue
            # fix_areas half merged or junk is still YAML or not: what matters is that it is said when it cannot be used
            ok(rc == 2 or (f == 'ops/fix_areas.yaml' and kb.areas(d)), f'{f} damaged {m}: check ends {rc}')


def test_finding_K13(t):
    """The wrong example of a flaw was dropped."""
    records = kb.load(repo(t / 'k13', **{'channel/SCRIPT_FLAWS.md': '| ID | Flaw | Wrong (real example) | Right | Check |\n|---|---|---|---|---|\n| F\x31 | headline fragment | cheaper than lending | a sentence | [auto] |\n'}))[0]
    ok([x['id'] for _, x in kb.search(records, 'cheaper than lending', 1)] == ['sf:F\x31'], 'K\x313')


def test_finding_K7(t):
    """A new chat was never told the tool exists."""
    text = (ROOT / 'AGENTS.md').read_text()
    ok('python3 scripts/kb.py for' in text and 'python3 scripts/kb.py search' in text, 'K\x37: AGENTS.md names the commands')
    ok(len(text.splitlines()) + len((ROOT / '.claude/CLAUDE.md').read_text().splitlines()) < 200, 'AGENTS.md plus .claude/CLAUDE.md stay under 200 lines')


def test_register_dates(t):
    """The register writes "23 Dec, evening": --since compared that text with a date and let every row through."""
    reg = FILES['learning/PROBLEMS.md'] + '| P\x32 | 22 Dec | zebra early | c | f | OPEN | 1 |\n| P\x33 | by 24 Dec 04:44 | zebra late | c | f | OPEN | 1 |\n| P\x34 | 3 Jan | zebra undated | c | f | OPEN | 1 |\n'
    d = repo(t / 'rd', **{'learning/PROBLEMS.md': reg})
    by = {r['id']: r['date'] for r in kb.load(d)[0]}
    ok((by['pb:P\x32'], by['pb:P\x33'], by['pb:P\x34']) == ('2026-12-22', '2026-12-24', '2027-01-03'), f'dates, and a month that goes back is the next year: {by}')
    more = repo(t / 'rd2', **{'learning/PROBLEMS.md': reg + '| P\x35 | around noon | zebra | c | f | OPEN | 1 |\n| P\x36 | 9 Feb | zebra | c | f | OPEN | 1 |\n| P\x37 | 2 Jan 09:00 | zebra | c | f | OPEN | 1 |\n'})
    by = {r['id']: r['date'] for r in kb.load(more)[0]}; ok((by['pb:P\x35'], by['pb:P\x36'], by['pb:P\x37']) == ('', '2027-02-09', '2028-01-02'), f'no date stays none; the year follows the rows: {by}')
    o = run(d, 'search', 'zebra', '--since', '2026-12-23')[1]; ok('pb:P\x33' in o and 'pb:P\x32' not in o, f'--since: {o}')


def test_broken_kb_stops_nothing(t):
    """A missing or broken kb.py: the bundle still builds and says so in one line; `state.py check` does not depend on it."""
    import state
    real = state.ROOT
    d = repo(t / 'bk'); (d / 'scripts').mkdir(exist_ok=True)
    try:
        state.ROOT = d
        for body in (None, 'def (:\n', 'raise SystemExit(2)\n'):
            if body is not None: (d / 'scripts/kb.py').write_text(body)
            title, text, _ = state.learned_for_bundle(False)
            said = [l for l in text.splitlines() if l.strip()]
            ok(said[0].startswith('NOT AVAILABLE:') and len(said) <= 2, f'broken kb.py {body!r}: one line: {said}')
    finally: state.ROOT = real
    (d / 'scripts/kb.py').write_text((ROOT / 'scripts/kb.py').read_text())          # its helpers are missing beside it
    r = subprocess.run([sys.executable, str(d / 'scripts/kb.py'), 'for', 'x'], capture_output=True, text=True, timeout=30)
    said = (r.stdout + r.stderr).strip().splitlines()
    ok(r.returncode == 2 and len(said) == 1 and said[0].startswith('kb: NOT AVAILABLE'), f'a missing helper or package is one line: {r.returncode} {said[-3:]}')
    import ast
    tree = ast.parse((ROOT / 'scripts/state.py').read_text())
    check = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'check')
    ok('kb' not in ast.dump(check).replace('learned_for_bundle', 'kb'), 'state.py check does not ask the knowledge base')


def test_guards_attack2(t):
    """Guards against silent loss that no test turned red (attack 2, part A), and the losses it found: each must fail `check` and be named."""
    reg, inbox, flaws, pilot, mem = (FILES[f] for f in ('learning/PROBLEMS.md', 'evals/INBOX.md', 'channel/SCRIPT_FLAWS.md', 'channel/PILOT_LESSONS.md', 'memory/MEMORY.md'))
    src = SRC
    cases = (('a register id that is not P and a number', {'learning/PROBLEMS.md': reg + '| p2 | 24 Dec | zebra | c | f | OPEN | 1 |\n'}, 'no P-number'),
             ('an inbox id that is not i and a number', {'evals/INBOX.md': inbox + '| 003 | 2026-12-16 | x | coach | zebra | N | 1 | open | d |\n'}, 'no i-number'),
             ('a flaw id in small letters', {'channel/SCRIPT_FLAWS.md': flaws + '| f2 | zebra | y | z |\n'}, 'no flaw id'),
             ('a pilot row whose number is not a number', {'channel/PILOT_LESSONS.md': pilot + '| PL\x33 | zebra | him | a rule |\n'}, 'no number'),
             ('a register row with an empty problem', {'learning/PROBLEMS.md': reg + '| P\x32 | 24 Dec |  | c | f | OPEN | 1 |\n'}, 'with no text'),
             ('an empty bullet', {'memory/MEMORY.md': mem + '- \n'}, 'with no text'),
             ('a bullet above the three parts', {'memory/CORRECTIONS.md': '- 2026-12-14 · zebra\n' + FILES['memory/CORRECTIONS.md']}, 'outside the three parts'),
             ('a retro file that is not text', {'learning/retros/b.jsonl': b'\xff\xfe\x00bad'}, 'learning/retros/b.jsonl'),
             ('a skill lessons file that is not text', {'.claude/skills/check/LEARNINGS.md': b'\xff\xfe\x00bad'}, 'LEARNINGS.md'),
             ('one damaged entry among good failures', {'learning/agent_failures.yaml': FILES['learning/agent_failures.yaml'] + '  - {id: S\x32, agent: x}\n'}, 'not a list of failures'),
             ('one damaged entry among good rules', {'ops/design_rules.yaml': FILES['ops/design_rules.yaml'] + '  - {id: DR02, text: zebra}\n'}, 'not a list of rules'),
             # the losses the attack found
             ('a register row with neither outer bar', {'learning/PROBLEMS.md': reg + 'P\x32 | 24 Dec | zebra | c | f | OPEN | 1\n'}, 'first bar'),
             ('a row without its first bar after a blank line', {'learning/PROBLEMS.md': reg + '\nP\x32 | 24 Dec | zebra | c | f | OPEN | 1 |\n'}, 'first bar'),
             ('one more loosely read row than the known ones', {'ops/kb_sources.yaml': src.replace('loose: ["2"]', 'loose: []'), 'channel/PILOT_LESSONS.md': pilot + '| 3 | zebra cut | here | him | a rule |\n'}, 'not in the known list'),
             ('an empty retro file', {'learning/retros/b.jsonl': ''}, 'no retro line'),
             ('every retro gone', {'learning/retros/b.jsonl': None}, 'learning/retros'),
             ('every skill lessons file gone', {'.claude/skills/check/LEARNINGS.md': None}, 'LEARNINGS.md'),
             ('a second "rules:" block', {'ops/design_rules.yaml': FILES['ops/design_rules.yaml'] + 'rules:\n  - {id: DR02, text: zebra, findings: []}\n'}, 'ops/design_rules.yaml'),
             ('a second "sources:" block', {'ops/kb_sources.yaml': src + 'sources:\n  - {type: bullets, glob: "memory/MEMORY.md"}\n'}, 'kb_sources.yaml'),
             ('the inbox status column renamed', {'evals/INBOX.md': inbox.replace('status/decision', 'state')}, 'no "status" column'),
             ('the flaw fix column renamed', {'channel/SCRIPT_FLAWS.md': flaws.replace('| Right |', '| Better |')}, 'does not know: "better"'),
             ('the register date column renamed', {'learning/PROBLEMS.md': reg.replace('first seen', 'when')}, 'does not know: "when"'))
    for n, (what, change, word) in enumerate(cases):
        d = repo(t / f'g{n}', **{f: v for f, v in change.items() if not isinstance(v, bytes)})
        for f, v in change.items():
            if isinstance(v, bytes): (d / f).write_bytes(v)
        rc, o = names(d, 'check'); ok(rc == 2 and word in o, f'attack 2, {what} ({word}): {rc} {o[:300]}')
        rc, o = names(d, 'search', 'cost row'); ok('NOT READ' in o.splitlines()[0] or 'nothing could be read' in o, f'attack 2, {what}: search says so: {o[:200]}')
    d = repo(t / 'gs', **{'ops/kb_synonyms.yaml': FILES['ops/kb_synonyms.yaml'] + 'groups:\n  - [zebra, horse]\n'})
    ok(run(d, 'check')[0] == 2 and 'kb_synonyms' in run(d, 'search', 'cost')[1], 'attack 2: a second "groups:" block is named')
    d = repo(t / 'gi', **{'evals/INBOX.md': inbox.replace('status/decision', 'status') + '| i003 | 2026-12-16 | x | coach | zebra idea | N | 1 | dropped: no | d |\n'})
    ok('DROPPED' in run(d, 'search', 'zebra idea')[1], 'attack 2: a status column under a shorter name still marks a dropped row')
    d = repo(t / 'gb', **{'channel/PILOT_LESSONS.md': pilot + '\n## What it taught\n- **Zebra watchers are not reviewers.** A bullet under the tables.\n',
                          'channel/SCRIPT_FLAWS.md': flaws + '\n- F\x31 (zebra note): the check now runs before filming.\n'})
    o = run(d, 'search', 'zebra watchers reviewers')[1]; ok('pl:h:' in o, f'attack 2: a bullet under the pilot tables is an item: {o}')
    o = run(d, 'search', 'zebra note filming')[1]; ok('sf:h:' in o, f'attack 2: a bullet under the flaw tables is an item: {o}')
    d = repo(t / 'gt'); o = run(d, 'for', 'tests/t.py')[1] + run(d, 'search', 'test:t.py')[1]
    ok(o.count('in:i002') == 2, f'attack 2: the file an inbox row names as its check is found by `for` and by search: {o[:300]}')
    o = run(repo(t / 'gn'), 'for', 'spend_guard.py')[1]; ok('rf:a_review1:R\x31' in o, f'attack 2: `for` with a bare file name finds the items that name the file: {o[:300]}')


def test_guards_attack2_more(t):
    """The rest of attack 2 and the damages its grid did not hold."""
    reg, inbox, pilot = (FILES[f] for f in ('learning/PROBLEMS.md', 'evals/INBOX.md', 'channel/PILOT_LESSONS.md'))
    src = SRC
    known = src.replace('loose: ["2"]', 'loose: ["2", "7"]')
    d = repo(t / 'ma', **{'ops/kb_sources.yaml': known, 'channel/PILOT_LESSONS.md': pilot + '| 7 | zebra cut | here | him | a rule |\n'})
    ok(run(d, 'check')[0] == 0, f'the known loose row passes: {run(d, "check")[1]}')
    cases = (('the known loose row repaired and another damaged', {'ops/kb_sources.yaml': known, 'channel/PILOT_LESSONS.md': pilot + '| 8 | zebra cut | here | him | a rule |\n'}, 'not in the known list'),
             ('rules under another top key', {'ops/design_rules.yaml': FILES['ops/design_rules.yaml'] + 'more_rules:\n  - {id: DR02, text: zebra}\n'}, 'top key the reader does not know'),
             ('failures under another top key', {'learning/agent_failures.yaml': FILES['learning/agent_failures.yaml'] + 'more:\n  - {id: S9}\n'}, 'top key the reader does not know'),
             ('sources under another top key', {'ops/kb_sources.yaml': src + 'more_sources:\n  - {type: bullets, glob: "x.md"}\n'}, 'top key the reader does not know'),
             ('one key twice inside one rule', {'ops/design_rules.yaml': FILES['ops/design_rules.yaml'] + '  - {id: DR02, text: a, text: zebra, findings: []}\n'}, 'not a list of rules'),
             ('a register row written again with a new fix', {'learning/PROBLEMS.md': reg + reg.strip().splitlines()[-1].replace('| 7+ |', '| 9 |') + '\n'}, 'different words or fields'),
             ('a lessons page under a name the owner used', {'memory/GOTCHAS.md': '- zebra\n'}, 'not covered by any source'),
             ('an errors page', {'docs/errors.md': '- zebra\n'}, 'not covered by any source'), ('a bugs page', {'docs/BUGS.md': '- zebra\n'}, 'not covered by any source'),
             ('a mistakes page', {'channel/MISTAKES.md': '- zebra\n'}, 'not covered by any source'))
    for n, (what, change, word) in enumerate(cases):
        d = repo(t / f'm{n}', **change); rc, o = names(d, 'check')
        ok(rc == 2 and word in o, f'attack 2, {what} ({word}): {rc} {o[:300]}')
    bad = kb.conf_fault({'sources': [{'type': 'flaws', 'glob': 'x', 'loose': 2}]})
    ok('has a source that is not' in bad, f'a known list that is a number is refused: {bad!r}')
    if bad:          # without the refusal the run below would end in a crash, not a named fault
        rc, o = names(repo(t / 'mn', **{'ops/kb_sources.yaml': src.replace('loose: ["2"]', 'loose: 2')}), 'check'); ok(rc == 2 and 'has a source that is not' in o, f'attack 2, a known list that is a number: {rc} {o[:300]}')
    d = repo(t / 'mg', **{'ops/kb_synonyms.yaml': FILES['ops/kb_synonyms.yaml'] + 'more:\n  - [zebra, horse]\n'})
    ok(run(d, 'check')[0] == 2, 'synonyms under another top key fail `check`')
    d = repo(t / 'md', **{'learning/retros/b.jsonl': '{"id": "m1", "gotchas": {"one": "zebra words in a mapping"}}\n'})
    ok('rt:m1:0' in run(d, 'search', 'zebra mapping')[1], 'the values of a gotchas mapping are read')
    d = repo(t / 'mm')
    for cmd in (('search', 'cost'), ('for', 'spend_guard.py')):
        o = run(d, *cmd)[1]; ok(o.rstrip().endswith('full text and fix: kb.py show <id>'), f'{cmd[0]} says where the full text is: {o[-200:]}')
    d = repo(t / 'mt', **{'.claude/skills/a/LEARNINGS.md': '- the same zebra line in two skills\n', '.claude/skills/b/LEARNINGS.md': '- the same zebra line in two skills\n'})
    ok(run(d, 'check')[0] == 0, f'one line in two skills is one item, no fault: {run(d, "check")[1]}')


def test_finding_export_cannot_write(t):
    """`export --out` given a folder, or a path under a file, ended in a traceback; the tool's own rule is one line. Now a refusal naming the path."""
    d = repo(t / 'out'); (d / 'afolder').mkdir()
    for name, target, why in (('a folder', d / 'afolder', 'IsADirectoryError'), ('a path under a file', d / 'ops/fix_areas.yaml/x.jsonl', 'Error')):
        try: rc, o, e = run(d, 'export', '--out', str(target))
        except OSError as x: ok(False, f'export --out {name}: a traceback ({type(x).__name__})'); continue
        ok(rc == 2 and f'kb: cannot write {target} (' in e and why in e and 'the export was not written' in e and 'wrote' not in e, f'export --out {name}: {rc} {e}')
    rc, o, e = run(d, 'export', '--out', str(d / 'new/deep/x.jsonl')); ok(rc == 0 and (d / 'new/deep/x.jsonl').read_text().count('\n') == len(kb.load(d)[0]), f'a path that can be written still is: {rc} {e}')


def test_finding_wrong_type(t):
    """A word where a list belongs was read letter by letter: a synonym group of single letters, a design rule seen once per letter."""
    for n, (name, text) in enumerate((('groups as one word', 'groups: zebra\n'), ('a group as one word', 'groups:\n  - double charge\n  - [pay twice, bill twice]\n'), ('a phrase that is a list', 'groups:\n  - [[a, b], pay twice]\n'))):
        d = repo(t / f'w{n}', **{'ops/kb_synonyms.yaml': text}); rc, o, e = run(d, 'check')
        ok(kb.synonyms(d) is None and rc == 2 and 'ops/kb_synonyms.yaml cannot be read' in o, f'synonyms, {name}: {rc} {kb.synonyms(d)}')
    d = repo(t / 'wd', **{'ops/design_rules.yaml': 'rules:\n  - id: DR01\n    text: Refuse a hand-typed cost row.\n    findings: "rf:a_review1:x"\n'}); records, rep = kb.load(d)
    ok(not [r for r in records if r['kind'] == 'design-rule'] and any('ops/design_rules.yaml' in p and 'not a list of rules' in p for p in rep['problems']) and run(d, 'check')[0] == 2, f'findings as one word: {rep["problems"]}')


def test_finding_wrong_type_more(t):
    """A list inside a design rule's findings stopped every command with a traceback; an id or a text typed true, empty or as a number was read as the words True, None, 7."""
    rule = lambda **kw: 'rules:\n  - ' + '\n    '.join(f'{k}: {v}' for k, v in dict(dict(id='DR01', text='Refuse a typed row.', findings='[]'), **kw).items()) + '\n'
    fail = lambda **kw: 'failures:\n  - {' + ', '.join(f'{k}: {v}' for k, v in dict(dict(id='S9', agent='a', failure='words here'), **kw).items()) + '}\n'
    cases = [('ops/design_rules.yaml', f'{k} typed {v}', rule(**{k: v})) for k in ('id', 'text') for v in ('true', 'null', '7', '[[x, y]]')] + [('ops/design_rules.yaml', f'a finding typed {v}', rule(findings=f'[{v}]')) for v in ('true', 'null', '7', '[x, y]')]
    cases += [('learning/agent_failures.yaml', f'{k} typed {v}', fail(**{k: v})) for k in ('id', 'failure') for v in ('true', 'null', '7', '[[x, y]]')]
    for n, (page, name, text) in enumerate(cases):
        d = repo(t / f'm{n}', **{page: text})
        try: rcs = [run(d, *a)[0] for a in (['check'], ['search', 'cost'], ['for', 'money'], ['index', '--top'])]; records, rep = kb.load(d)
        except Exception as x: ok(False, f'{page}, {name}: a traceback ({type(x).__name__})'); continue
        ok(rcs == [2, 0, 0, 0] and any(page in p and 'not a list of' in p for p in rep['problems']) and not [r for r in records if r['source'] == page], f'{page}, {name}: {rcs} {rep["problems"]}')


def test_finding_number_argument(t):
    """--n given a number of thousands of digits ended in a traceback; every other odd number was already one line."""
    d = repo(t / 'num')
    for v in ('9' * 5000, '-3', '2.5', 'many'):
        try: rc, o, e = run(d, 'search', 'cost', '--n', v)
        except ValueError as x: ok(False, f'--n {v[:10]}: a traceback ({type(x).__name__})'); continue
        ok(rc == 2 and '--n takes a whole number' in e, f'--n {v[:10]}: {rc} {e[-120:]}')
    ok(run(d, 'search', 'cost', '--n', '0')[0] == 0 and run(d, 'search', 'cost', '--n', '999999')[0] == 0, 'zero and a large number are answered')


# ---- the grid: every declared column and key of every source, damaged every way; derived from the layer's own declarations (kb.SCHEMA)
SAMPLE = {
    'inbox': {'id': 'i001', 'date': '2026-12-14', 'source': 'a retro line', 'agent': 'builder', 'suggestion': 'check the cost row twice', 'flaw id': 'none', 'seen': '2', 'status': 'open', 'due': '2026-12-21'},
    'pilot': {'#': '1', 'what': 'robotic opening', 'found by': 'Albert', 'guard': 'a rule on the page', 'kind': 'voice', 'how': 'by ear'},
    'flaws': {'id': 'F\x37', 'flaw': 'headline fragment', 'wrong': 'cheaper than lending', 'right': 'a whole sentence', 'check': '[auto]'},
    'problems': {'id': 'P\x37', 'first seen': '23 Dec', 'problem': 'a merge was refused', 'cause': 'a lease', 'fix': 'an exemption', 'status': 'RULE', 'times': '3'},
    'index': {'#': '1', 'lesson': 'robotic opening', 'held by': 'tool named: ai_tells.py'},
    'failures': {'id': 'S\x37', 'agent': 'showrunner', 'date': '2026-12-14', 'failure': 'launched without its inputs', 'prevented_by': 'scripts/review.py launch'},
    'design': {'id': 'DR07', 'text': 'Refuse a hand-typed cost row.', 'findings': ['rf:a_review1:R\x31']},
    'retros': {'id': 'abc7', 'utc': '2026-12-15T00:00:00', 'day': '2026-12-15', 'branch': 'main', 'task': 'a task', 'gotchas': ['pipes hide exit codes'], 'gotcha': ['one more gotcha'], 'time_lost_on': 'waiting for a slot', 'time_lost': 'ten minutes'},
}
GRID_PAGE = {'inbox': 'evals/INBOX.md', 'pilot': 'channel/PILOT_LESSONS.md', 'flaws': 'channel/SCRIPT_FLAWS.md', 'problems': 'learning/PROBLEMS.md', 'index': 'evals/LESSONS_INDEX.md',
             'failures': 'learning/agent_failures.yaml', 'design': 'ops/design_rules.yaml', 'retros': 'learning/retros/b.jsonl'}


def grid_page(kind, head, rows, extra=''):
    """The page of one source kind from header names (or keys) and rows (or entries)."""
    spec = kb.SCHEMA[kind]
    if spec['kind'] == 'table':
        line = lambda cs: chr(124) + ' ' + f' {chr(124)} '.join(cs) + ' ' + chr(124) + '\n'
        return line(head) + line(['---'] * len(head)) + ''.join(line(r) for r in rows) + extra
    if spec['kind'] == 'yaml': return kb.yaml.safe_dump({spec['top']: [dict(zip(head, r)) for r in rows]}, sort_keys=False) + extra
    return ''.join(json.dumps(dict(zip(head, r))) + '\n' for r in rows) + extra


def grid_cases(kind):
    """-> (name, page text, what must happen): 'equal' = read whole, every field as before; 'named' = check fails and names the page; 'runs' = no
    fault is required (the content went with its column), but nothing may crash."""
    spec = kb.SCHEMA[kind]; table = spec['kind'] == 'table'
    decl = spec['cols'] if table else {k: v[0] for k, v in spec['keys'].items()}
    cols = list(decl); head = [spec.get('names', {}).get(c, (c,))[0] for c in cols] if table else cols; row = [SAMPLE[kind][c] for c in cols]; out = []          # a column is written by its first name
    for n, c in enumerate(cols):
        swap = lambda name: head[:n] + [name] + head[n + 1:]
        cut = lambda xs: xs[:n] + xs[n + 1:]
        put = lambda v: row[:n] + [v] + row[n + 1:]
        need = decl[c] == kb.NEEDED
        out.append((f'{c}: renamed to a name that is not known', grid_page(kind, swap('zz ' + c if table else 'zz_' + c), [row]), 'named'))
        out.append((f'{c}: dropped', grid_page(kind, cut(head), [cut(row)]), 'named' if need else 'runs'))
        if table:
            for alt in spec.get('names', {}).get(c, (c,)): out.append((f'{c}: written "{alt} (a note)"', grid_page(kind, swap(alt + ' (a note)'), [row]), 'equal'))
            out.append((f'{c}: written with more letters', grid_page(kind, swap(head[n] + 'x'), [row]), 'named'))
            out.append((f'{c}: its cell left blank', grid_page(kind, head, [put('')]), 'runs'))
            out.append((f'{c}: the column twice', grid_page(kind, head + [head[n]], [row + [row[n]]]), 'named'))
        else:
            types = spec['keys'][c][1]
            for v in (None, 7, 2.5, True, 'one word', ['a', 'b'], [['x', 'y']], [7], {'a': 'b'}, ''):
                fits = any(kb.is_a(v, t) for t in types) and not (need and v == '')
                out.append((f'{c}: given {json.dumps(v)}', grid_page(kind, head, [put(v)]), 'runs' if fits else 'named'))
    if table:
        out.append(('a column the reader does not know, added', grid_page(kind, head + ['mood'], [row + ['calm']]), 'named'))
        out.append(('a second table of another shape, added', grid_page(kind, head, [row], '\n' + chr(124) + ' when ' + chr(124) + ' what happened again ' + chr(124) + '\n' + chr(124) + '---' + chr(124) + '---' + chr(124) + '\n' + chr(124) + ' 25 Dec ' + chr(124) + ' zebra again ' + chr(124) + '\n'), 'named'))
        out.append(('a second table of the same shape under a heading, added', grid_page(kind, head, [row], '\n## More\n\n' + grid_page(kind, head, [[x if k else x[:-1] + '9' for k, x in enumerate(row)]])), 'runs'))
    else:
        out.append(('a key the reader does not know, added', grid_page(kind, head + ['mood'], [row + ['calm']]), 'named'))
        out.append(('an entry that is a word', grid_page(kind, head, [row], '- zebra\n' if spec['kind'] == 'yaml' else '"zebra"\n'), 'named'))
        if spec['kind'] == 'yaml': out.append(('a damaged entry, then a good one', grid_page(kind, head, [cut_first(row), [x + 'b' if k == 0 else x for k, x in enumerate(row)]]), 'named-and-read'))
    return out


def cut_first(row): return [None] + row[1:]


def use(records):
    """Every way a command touches the fields of the items, without the cost of loading them again for each command."""
    amap, full = kb.areas(kb.ROOT_OF[0]), {}
    for target in ('scripts/ship.sh', 'money', 'video'): kb.once(kb.about(records, target, amap, full)[0])
    keep = [r for r in records if 'video' in r['area'].lower() and r['date'][:10] >= '2026-12-01']
    kb.search(records, 'cost zebra', 10, []); kb.nowhere(keep, 'cost'); kb.top(records, 30); kb.stats.__name__
    sorted(records, key=lambda r: (r['kind'], r['area'], r['id'])); [kb.line(r) for r in records]; [json.dumps(r, sort_keys=True) for r in records]
    with contextlib.redirect_stdout(io.StringIO()): kb.also_by_word('money', records, [], [], 5)


def test_finding_grid(t):
    """Attack 3, part A, and the two passes before it: a source changed its shape and items were lost or commands crashed while `check` said ok.
    Every declared column and key x renamed, dropped, blanked, of another type, doubled, an unknown one added, a second table added: each case is
    read whole (every field equal) or named by `check`, and no command crashes. A source kind or a column with no row here fails the test."""
    kinds = {k for k, s in kb.SCHEMA.items() if s['kind'] in ('table', 'yaml', 'jsonl')}
    ok(set(kb.READERS) <= set(kb.SCHEMA) and kinds == set(SAMPLE) == set(GRID_PAGE), f'every source kind is declared and has a row in the grid: readers {sorted(set(kb.READERS) - set(kb.SCHEMA))}, grid {sorted(kinds ^ set(SAMPLE))}')
    for k in sorted(kinds):
        s = kb.SCHEMA[k]; ok(list(SAMPLE[k]) == list(s['cols'] if s['kind'] == 'table' else s['keys']), f'{k}: the grid row holds exactly the declared columns: {sorted(set(SAMPLE[k]) ^ set(s.get("cols") or s["keys"]))}')
    d = repo(t / 'grid'); keep, n = kb.repo_files, 0
    kb.repo_files = lambda root: sorted(str(p.relative_to(root)) for p in pathlib.Path(root).rglob('*') if p.is_file() and '.git' not in p.parts)          # no git call per case
    try:
        for k in sorted(kinds):
            page = d / GRID_PAGE[k]; whole = page.read_text(); cols = list(SAMPLE[k]); s = kb.SCHEMA[k]
            page.write_text(grid_page(k, [s.get('names', {}).get(c, (c,))[0] for c in cols] if s['kind'] == 'table' else cols, [[SAMPLE[k][c] for c in cols]])); base, rep = kb.load(d)
            ok(run(d, 'check')[0] == 0 and not rep['problems'], f'{k}: the grid page itself reads clean: {rep["problems"]}')
            damaged = ''
            for name, text, want in grid_cases(k):
                n += 1; page.write_text(text); damaged = text if want == 'named' else damaged
                try:
                    got, rep = kb.load(d); rc = 2 if rep['problems'] or rep['uncovered'] else 0          # what `check` answers (held once a kind by the real command, below)
                    use(got)          # what the commands do with the items: sort, filter, match, print
                except Exception as x: ok(False, f'{k}, {name}: a traceback ({type(x).__name__}: {str(x)[:80]})'); continue
                named = rc == 2 and any(GRID_PAGE[k] in p for p in rep['problems'])
                if want == 'equal': ok(rc == 0 and got == base, f'{k}, {name}: must read whole, as before: check {rc}, {rep["problems"]}')
                elif want == 'named': ok(named, f'{k}, {name}: must be named by check: check {rc}, {len(got)} items against {len(base)}, {rep["problems"]}')
                elif want == 'named-and-read': ok(named and len([r for r in got if r['source'] == GRID_PAGE[k]]) == 1, f'{k}, {name}: the damaged entry is named and the one after it is read: {rep["problems"]}')
                else: ok(rc == 0 or named, f'{k}, {name}: runs clean or is named: check {rc}, {rep["problems"]}')
            page.write_text(damaged); ok(run(d, 'check')[0] == 2, f'{k}: the real check command fails on a damaged page'); page.write_text(whole)
        led = d / 'ops/review_findings/a_review1.csv'; whole = led.read_text(); cols = kb.ledger.COLS
        for c in cols:
            for name, text in ((f'{c} renamed', whole.replace(','.join(cols), ','.join('zz' if x == c else x for x in cols), 1)), (f'{c} dropped', '\n'.join(','.join(v for x, v in zip(cols, l.split(',')) if x != c) for l in whole.splitlines()) + '\n')):
                n += 1; led.write_text(text); rep = kb.load(d)[1]; ok(run(d, 'check')[0] == 2 and any('a_review1.csv' in p for p in rep['problems']), f'ledger, {name}: must be named: {rep["problems"]}')
        led.write_text(whole)
    finally: kb.repo_files = keep
    ok(n >= 300, f'the grid ran {n} cases'); print(f'grid: {n} cases')


def test_finding_learning_loop(t):
    """Attack 3, part A: the ordinary loop (a retro with a failed lesson for a skill that has no SKILL.md here, then learn.py) wrote a page under
    learning/external-skills/ that no source read: check went FAIL and the lesson could not be found. The real loop, in a copy of the tracked tree."""
    d = t / 'loop'; names = subprocess.run(['git', '-C', str(ROOT), 'ls-files', '-z'], capture_output=True, text=True, check=True).stdout.split('\0')
    for f in names:
        if f and (ROOT / f).is_file() and not f.startswith(('content/', 'research/', 'docs/reviews/', 'pipeline/render/', 'brand/')): (d / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(ROOT / f, d / f)
    subprocess.run(['git', 'init', '-q', str(d)], check=True)
    env = {k: v for k, v in __import__('os').environ.items() if k != 'AGENT_ID'}
    r = subprocess.run([sys.executable, str(d / 'scripts/retro.py'), '--task', 'a kb loop probe', '--outcome', 'success', '--gotcha', 'zebraquagga one: a gotcha about scripts/ship.sh',
                        '--skill', 'no-such-skill-here:fail:zebraquagga two, the lesson of a skill from outside:fix it'], cwd=d, capture_output=True, text=True, timeout=120, env=env)
    ok(r.returncode == 0, f'retro.py ran: {r.returncode} {r.stdout[-200:]}{r.stderr[-300:]}')
    r = subprocess.run([sys.executable, str(d / 'scripts/learn.py')], cwd=d, capture_output=True, text=True, timeout=300, env=env)
    ok(r.returncode == 0 and (d / 'learning/external-skills/no-such-skill-here.md').is_file(), f'learn.py ran and wrote the page: {r.returncode} {r.stdout[-200:]}{r.stderr[-300:]}')
    rc, o, e = run(d, 'check'); ok(rc == 0, f'check after the loop: {rc} {(o + e)[-400:]}')
    for word in ('one', 'two'):
        rc, o, e = run(d, 'search', f'zebraquagga {word}'); ok(f'zebraquagga {word}' in o, f'the lesson "{word}" is found: {o[-300:]}')
    (d / 'learning/NEW_PAGE.md').write_text('- 2026-12-25 · a page nobody declared\n'); (d / 'memory/NOTES.md').write_text('- a note\n')
    rc, o, e = run(d, 'check'); ok(rc == 2 and 'learning/NEW_PAGE.md' in o and 'memory/NOTES.md' in o, f'a new page under learning/ or memory/ is a source or a named non-source: {rc} {o[-300:]}')


def test_finding_guards_no_test_held(t):
    """Every guard of kb.py taken out once (24 Dec 2026): these were the ones no test turned red for. Each is held here by what it says."""
    d = repo(t / 'g1', **{'ops/design_rules.yaml': 'rules: zebra\n'}); p = kb.load(d)[1]['problems']; ok(any('ops/design_rules.yaml' in x and 'holds no "rules:" list' in x for x in p), f'a page whose list is a word says so: {p}')
    d = repo(t / 'g2', **{'ops/review_findings/bad.csv': 'nonsense\n'}); p = kb.load(d)[1]['problems']; ok(any('ops/review_findings/bad.csv' in x and 'wrong header' in x for x in p), f"a damaged ledger file is named with the ledger reader's own reason: {p}")
    d = repo(t / 'g3'); keep = kb.READERS['inbox']
    try:
        kb.READERS['inbox'] = lambda path, text, bad: [][1]; p = kb.load(d)[1]['problems']; ok(any('evals/INBOX.md' in x and 'the reader failed (IndexError' in x for x in p), f'a reader that fails is named, not a traceback: {p}')
        kb.READERS['inbox'] = lambda path, text, bad: [kb.rec('in:i9', 'lesson', 'zebra', path) | {'area': None}, kb.rec('in:i8', 'lesson', 'zebra', path) | {'seen': '2'}, kb.rec('in:i7', 'lesson', 'quagga', path)]
        got, rep = kb.load(d); ok([r['id'] for r in got if r['id'].startswith('in:')] == ['in:i7'] and any('2 item(s) with a value that is not text' in x for x in rep['problems']), f'an item whose value is not text is named and not used: {rep["problems"]}')
    finally: kb.READERS['inbox'] = keep
    keep = kb.repo_files
    try: kb.repo_files = lambda root: None; got, rep = kb.load(d); ok(len(got) > 10 and any('git cannot list the files' in x for x in rep['problems']) and run(d, 'check')[0] == 2, f'without git the folders are searched and that is said: {rep["problems"]}')
    finally: kb.repo_files = keep
    keep, calls = kb.load, []
    try:
        def twice(root): calls.append(1); got, rep = keep(root); return (got[:-1] if len(calls) == 2 else got), rep
        kb.load = twice; rc, o, e = run(d, 'check'); ok(rc == 2 and 'check: FAIL' in o, f'two builds that differ fail check: {rc} {o[-120:]}')
    finally: kb.load = keep
    d = repo(t / 'g5', **{'ops/design_rules.yaml': FILES['ops/design_rules.yaml'] + '  - id: DR01\n    text: Refuse a hand-typed cost row.\n    findings: ["rf:a_review1:other"]\n'}); p = kb.load(d)[1]['problems']          # as many findings, other ones
    ok(any('ops/design_rules.yaml' in x and 'dr:DR01 is used twice' in x for x in p), f'one rule id twice with the same words and other findings is named: {p}')
    inbox = grid_page('inbox', [*SAMPLE['inbox'], 'mood'], [[*SAMPLE['inbox'].values(), 'calm']])
    d = repo(t / 'g4', **{'evals/INBOX.md': inbox}); got, rep = kb.load(d); ok(not [r for r in got if r['source'] == 'evals/INBOX.md'] and any('does not know: "mood"' in x for x in rep['problems']), f'the rows of a table that cannot be placed are not half-read: {[r["id"] for r in got if r["source"] == "evals/INBOX.md"]} {rep["problems"]}')


def test_finding_builder_sweep(t):
    """The builder's own sweep before attack 4 (24 Dec 2026), on the real pages: these changes of a source's shape lost or changed items and
    `check` said ok. Each is a named refusal now."""
    probs = lambda d: kb.load(d)[1]['problems']
    d = repo(t / 'w1', **{'evals/INBOX.md': FILES['evals/INBOX.md'].replace('check the cost row', 'check the \0cost row')}); p = probs(d)
    ok(any('evals/INBOX.md' in x and 'NUL' in x for x in p), f'a NUL byte in a page is named: {p}')
    d = repo(t / 'w2', **{'channel/SCRIPT_FLAWS.md': 'The tables were turned into a list.\n\n- headline fragment: write a sentence\n- a second flaw\n'}); p = probs(d)
    ok(any('channel/SCRIPT_FLAWS.md' in x and 'no table row' in x for x in p), f'a table page whose tables are gone (bullets stay) is named: {p}')
    head = FILES['evals/INBOX.md'].split('\n')[0] + '\n' + FILES['evals/INBOX.md'].split('\n')[1] + '\n'
    for n, page in enumerate((FILES['evals/INBOX.md'] + '\n## More\n\n' + head, head + '\n## More\n\n' + FILES['evals/INBOX.md'], FILES['evals/INBOX.md'] + '\n' + head)):
        d = repo(t / f'w2{n}', **{'evals/INBOX.md': page}); p = probs(d)
        ok(any('evals/INBOX.md' in x and 'a header and no row' in x for x in p), f'a table that kept its header and lost every row is named ({n}): {p}')
    d = repo(t / 'wo0'); base = kb.load(d)[1]['outside']; total = lambda o: int(re.search(r'kb: (\d+) lines on \d+ pages are part of no item', o)[1])
    cases = (('evals/INBOX.md', '\n* okapi as a starred lesson\n', 1), ('evals/INBOX.md', '\n1. okapi as a numbered lesson\n', 1), ('evals/INBOX.md', '\n- okapi as a dashed lesson\n  on two lines\n', 2),
             ('evals/INBOX.md', '\nOkapi as a plain sentence.\n', 1), ('learning/PROBLEMS.md', '\n- okapi as a dashed lesson\n', 1), ('channel/PILOT_LESSONS.md', '\n* okapi as a starred lesson\n', 1),
             ('channel/SCRIPT_FLAWS.md', '\nOkapi as a plain sentence.\n', 1), ('evals/LESSONS_INDEX.md', '\n- okapi as a dashed lesson\n', 1), ('channel/PILOT_LESSONS.md', '\n- okapi as a dashed lesson\n  on two lines\n', 0),
             ('memory/MEMORY.md', '\n## Okapi as a heading\n', 1), ('memory/ARCHIVE.md', '\n<!-- okapi inside a comment -->\n', 1), ('memory/CORRECTIONS.md', "## Albert's exact words\n", "Okapi as a sentence before the bullets.\n\n## Albert's exact words\n"),
             ('.claude/skills/check/LEARNINGS.md', '- 2026-12-10', 'Okapi as a sentence before the first bullet.\n\n- 2026-12-10'))
    for n, (page, add, more) in enumerate(cases):
        text, more = (FILES[page] + add, more) if isinstance(more, int) else (FILES[page].replace(add, more, 1), 1)
        d = repo(t / f'wo{n + 1}', **{page: text}); got, rep = kb.load(d); o = run(d, 'search', 'cost')[1]; c = run(d, 'check')[1]; held = any('okapi' in r['what'].lower() for r in got)
        ok(not [x for x in rep['problems'] if 'looks like' not in x] and rep['outside'].get(page, 0) == base.get(page, 0) + more and (held if not more else not held and total(o) == sum(base.values()) + more and f'{page} {base.get(page, 0) + more}' in c),
           f'words written outside the items of {page} ({text[-30:].strip()[:14]}) are an item, or are counted, the count printed with every answer and the page listed by check: {rep["outside"]} {rep["problems"]} {o[:300]}')
    for n, (row, word) in enumerate((('| x | a lesson | tool named: t.py |\n', 'not a number'), ('| 1 | robotic opening again | a rule |\n', 'twice'), ('| 9 | a lesson the pilot page lacks | a rule |\n', 'not on this page'))):
        d = repo(t / f'wi{n}', **{'evals/LESSONS_INDEX.md': FILES['evals/LESSONS_INDEX.md'] + row}); p = probs(d)
        ok(any('LESSONS_INDEX' in x and word in x for x in p), f'an index row that is {word} is named: {p}')
    for n, part in enumerate(("## Albert's exact words\n", '## What Albert said, in our words\n', '## Not from Albert\n')):
        d = repo(t / f'w3{n}', **{'memory/CORRECTIONS.md': FILES['memory/CORRECTIONS.md'].replace(part, '')}); p = probs(d)
        ok(any('memory/CORRECTIONS.md' in x and 'part' in x for x in p), f'a part heading of the corrections page that is gone ({part.strip()}) is named, its bullets are not read as another kind: {p}')
    line = lambda **kw: json.dumps(dict(id='abc', task='t', utc='2026-12-15T00:00:00', **kw)) + '\n'
    for n, v in enumerate(([7], [None], [['zebra']], [{'a': 'zebra'}], {'a': 7}, {'a': ['zebra']}, [True])):
        for k in ('gotchas', 'gotcha', 'time_lost_on', 'time_lost'):
            d = repo(t / f'w4{n}{k}', **{'learning/retros/b.jsonl': line(**{k: v})}); got, rep = kb.load(d)
            ok(any('learning/retros/b.jsonl' in x and f'"{k}" is not words' in x for x in rep['problems']) and not [r for r in got if r['id'].startswith('rt:')], f'a retro whose {k} holds {json.dumps(v)} is named, not read as the word: {rep["problems"]}')
    for n, v in enumerate((['zebra one', 'zebra two'], 'zebra one', {'a': 'zebra one', 'b': 'zebra two'}, [])):
        d = repo(t / f'w5{n}', **{'learning/retros/b.jsonl': line(gotchas=v)}); got, rep = kb.load(d)
        ok(not rep['problems'] and len([r for r in got if r['id'].startswith('rt:')]) == (len(v) if not isinstance(v, str) else 1), f'a retro whose gotchas are {json.dumps(v)} is read: {rep["problems"]}')
    conf = kb.yaml.safe_load(SRC)
    ok({(s['type'], s['glob']) for s in conf['sources'] if s.get('required')} == set(kb.CORE), f'the pages the reader must always read are the required lines of the real sources page: {sorted(set(kb.CORE) ^ {(s["type"], s["glob"]) for s in conf["sources"] if s.get("required")})}')
    for n, (kind, glob) in enumerate(kb.CORE):
        i = next(k for k, s in enumerate(conf['sources']) if s['glob'] == glob); s = conf['sources'][i]
        other = 'inbox' if kind == 'bullets' else 'bullets'
        for m, (what, new) in enumerate((('removed', None), ('with a typo in its pattern', {**s, 'glob': glob + 'x'}), ('with required taken off', {k: v for k, v in s.items() if k != 'required'}),
                                         ('with required: false', {**s, 'required': False}), ('given to another reader', {**s, 'type': other}))):
            text = kb.yaml.safe_dump({**conf, 'sources': conf['sources'][:i] + ([new] if new else []) + conf['sources'][i + 1:]}, sort_keys=False)
            d = repo(t / f'w6{n}{m}', **{'ops/kb_sources.yaml': text}); rc, o, e = run(d, 'check')
            ok(rc == 2 and 'ops/kb_sources.yaml' in e and glob in e and 'no source is read' in e, f'the source line of {glob} {what} is a named refusal: {rc} {e[-200:]}')
    led = FILES['ops/review_findings/a_review1.csv']
    d = repo(t / 'w7', **{'ops/review_findings/a_review1.csv': led.replace(',R\x31,', ',,')}); p = probs(d)
    ok(any('a_review1.csv' in x and 'id' in x for x in p), f'a finding row with no id is named: {p}')
    d = repo(t / 'w8', **{'ops/review_findings/copy_of_a.csv': led}); p = probs(d)
    ok(any('ops/review_findings' in x and 'holds already' in x for x in p), f'one ledger file twice under two names is named (the ledger\'s own check of the whole folder): {p}')
    d = repo(t / 'w9', **{'ops/review_findings/notes.txt': 'zebra\n'}); p = probs(d)
    ok(any('ops/review_findings' in x and 'not .csv' in x for x in p), f'a file in the ledger folder that is not .csv is named: {p}')
    d = repo(t / 'w10', **{'.claude/skills/other/LEARNINGS.md': '- 2026-12-10 · a second skill lesson\n'})
    subprocess.run(['git', '-C', str(d), 'add', '-A'], check=True); ok(not probs(d), f'the tracked fixture reads clean: {probs(d)}')
    (d / '.claude/skills/other/LEARNINGS.md').unlink(); p = probs(d)
    ok(any('.claude/skills/other/LEARNINGS.md' in x and 'gone' in x for x in p), f'a source file that git still tracks and the folder no longer has is named: {p}')


def test_finding_removed_with_a_commit(t):
    """Rule 52 round before attack 4b: one file of a pattern removed AND the removal committed was named by nothing (a ledger file, a retro, a
    skill's lessons: every item it held gone, `check: ok`). Git's history names it; a removal that is meant is stated in ops/kb_sources.yaml."""
    git = lambda d, *a: subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', *a], check=True, capture_output=True)
    extra = {'.claude/skills/other/LEARNINGS.md': '- 2026-12-10 · a second skill lesson\n', 'learning/retros/c.jsonl': json.dumps(dict(id='abd', task='t', utc='2026-12-15T00:00:00', gotchas=['okapi gotcha'])) + '\n',
             'ops/review_findings/b_review1.csv': FILES['ops/review_findings/a_review1.csv'].replace('a_review1', 'b_review1').replace('trusted as typed', 'copied from another row'), 'learning/external-skills/outside.md': '- 2026-12-10 · a lesson of a skill from outside\n'}
    for n, f in enumerate(extra):
        d = repo(t / f'rm{n}', **extra); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'base'); ok(not kb.load(d)[1]['problems'], f'the committed fixture reads clean: {kb.load(d)[1]["problems"]}')
        git(d, 'rm', '-q', f); git(d, 'commit', '-qm', 'gone'); rc, o, e = run(d, 'check'); p = kb.load(d)[1]['problems']
        ok(rc == 2 and any(f in x and 'removed by a commit' in x for x in p) and f in run(d, 'search', 'cost')[1].split('\n')[0], f'{f} removed with a commit is named by check and in the first line of every answer: {rc} {p}')
        (d / 'ops/kb_sources.yaml').write_text(SRC + f'removed:\n  "{f}": "meant: the test says why"\n'); rc, o, e = run(d, 'check'); ok(rc == 0, f'{f}: a removal stated with its reason is accepted: {rc} {(o + e)[-300:]}')
        (d / f).parent.mkdir(parents=True, exist_ok=True); (d / f).write_text(extra[f]); (d / 'ops/kb_sources.yaml').write_text(SRC); ok(not kb.load(d)[1]['problems'], f'{f} put back reads clean: {kb.load(d)[1]["problems"]}')
    d = repo(t / 'rmv', **extra); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'base'); git(d, 'mv', '.claude/skills/other', '.claude/skills/renamed'); git(d, 'commit', '-qm', 'moved')
    ok(not kb.load(d)[1]['problems'], f'a file moved to another name of its pattern is not "removed": {kb.load(d)[1]["problems"]}')
    for n, (bad, word) in enumerate((('removed: [a.md]\n', 'removed'), ('removed:\n  "a.md": 7\n', 'removed'), ('removed:\n  "a.md": ""\n', 'removed'))):
        d = repo(t / f'rmc{n}', **{'ops/kb_sources.yaml': SRC + bad}); rc, o, e = run(d, 'check'); ok(rc == 2 and 'kb_sources.yaml' in e and word in e, f'a removed list that is not "file": why is refused: {rc} {e[-200:]}')
    # the one source line that is not among the twelve, with a real file of its kind (learn.py writes such pages)
    conf = kb.yaml.safe_load(SRC); i = next(k for k, s in enumerate(conf['sources']) if s['glob'] == 'learning/external-skills/*.md'); s = conf['sources'][i]; page = 'learning/external-skills/outside.md'
    d = repo(t / 'ex0', **{page: extra[page]}); got, rep = kb.load(d); ok(not rep['problems'] and any('skill from outside' in r['what'] and r['area'] == 'outside' for r in got), f'a lesson page of a skill from outside is read: {rep["problems"]}')
    for n, (what, new, word) in enumerate((('removed', None, 'not covered'), ('with a typo in its pattern', {**s, 'glob': s['glob'] + 'x'}, 'not covered'), ('given to the inbox reader', {**s, 'type': 'inbox'}, 'no item found'),
                                           ('given to the retro reader', {**s, 'type': 'retros'}, 'not a retro'), ('given to the design reader', {**s, 'type': 'design'}, 'not a list of rules'))):
        text = kb.yaml.safe_dump({**conf, 'sources': conf['sources'][:i] + ([new] if new else []) + conf['sources'][i + 1:]}, sort_keys=False)
        d = repo(t / f'ex{n + 1}', **{page: extra[page], 'ops/kb_sources.yaml': text}); rc, o, e = run(d, 'check')
        ok(rc == 2 and page in o + e and word in o + e, f'the source line of the outside skills {what}: the page is named ({word}): {rc} {(o + e)[-300:]}')
    keep = kb.subprocess.run
    try:
        kb.subprocess.run = lambda a, **kw: keep(['false'], **{k: v for k, v in kw.items()}) if a[:2] == ['git', 'log'] else keep(a, **kw)
        d = repo(t / 'rmg'); keep(['git', '-C', str(d), 'add', '-A'], check=True); git(d, 'commit', '-qm', 'base'); p = kb.load(d)[1]['problems']; ok(any('git log' in x for x in p), f'git cannot tell which files were removed: said, not read as none: {p}')
    finally: kb.subprocess.run = keep


def norm(s): return ' '.join(str(s).split())


def test_content_whole():
    """Attack 4, part A: whole cells reached no field (the inbox's seen cell, the Check column of the flaws page, the pilot page's Kind and How):
    the builder's sweep called a row "held" when ONE word of it stood in an item. Standing, on the REAL pages: every non-empty cell of every
    row, every value of every entry and every bullet lands WHOLE in one field of an item, or its column is declared left out (SCHEMA `left`,
    `unread`) and stands on docs/KNOWLEDGE_BASE.md with the reason. A cell that does not is named: page, row, column, words."""
    got, rep = kb.load(ROOT); by = {r['id']: r for r in got}; conf = kb.read_yaml((ROOT / kb.CONFIG).read_text()); files = kb.repo_files(ROOT)
    every = [norm(x) for r in got for x in r['also']]
    def lands(item, cell):
        c = norm(cell)
        return item is not None and any(c in norm(item[k]) for k in kb.FIELDS if k not in ('seen', 'also')) or any(c in a for a in (item or {}).get('also', []))
    pages, cells, miss, left = 0, 0, [], set()
    PRE = {'inbox': 'in:{}', 'pilot': 'pl:PL{}', 'flaws': 'sf:{}', 'problems': 'pb:{}'}
    for s in conf['sources']:
        kind, spec = s['type'], kb.SCHEMA[s['type']]
        for f in [f for f in files if kb.glob_re(s['glob']).match(f)]:
            pages += 1; text = (ROOT / f).read_text()
            if spec['kind'] == 'table':
                for r in kb.table_rows(text, [], kind, []):
                    idc = next(iter(spec['cols'])); item = by.get(PRE[kind].format(r[idc]))
                    for c in spec['cols']:
                        if not r[c] or c in spec.get('left', {}): continue
                        cells += 1
                        if not lands(item, r[c]): miss.append(f'{f}, row {r[idc]}, column "{c}": {r[c][:60]}')
                    if r.get('~rest'):
                        cells += 1
                        if not lands(item, r['~rest']): miss.append(f'{f}, row {r[idc]}, the cells beyond its table: {r["~rest"][:60]}')
                if kind == 'pilot':
                    pages += 1; ispec = kb.SCHEMA['index']; left |= {('index', c) for c in ispec['left']}
                    for r in kb.table_rows((ROOT / 'evals/LESSONS_INDEX.md').read_text(), [], 'index'):
                        cells += 1
                        if not lands(by.get(f'pl:PL{r["#"]}'), r['held by']): miss.append(f'evals/LESSONS_INDEX.md, row {r["#"]}, column "held by": {r["held by"][:60]}')
            elif spec['kind'] == 'yaml':
                for d in kb.read_yaml(text)[spec['top']]:
                    item = by.get(('af:' if kind == 'failures' else 'dr:') + d['id'])
                    for k, v in d.items():
                        for x in (v if isinstance(v, list) else [v]):
                            cells += 1
                            if not lands(item, x) and x not in by: miss.append(f'{f}, entry {d["id"]}, key "{k}": {str(x)[:60]}')
            elif spec['kind'] == 'jsonl':
                left |= {('retros', k) for k in spec['unread']}
                for line in text.splitlines():
                    d = json.loads(line); mine = [r for r in got if r['id'].startswith(f'rt:{d["id"]}:')]
                    for k in spec['keys']:
                        v = d.get(k)
                        for x in ([v] if isinstance(v, str) else [f'{a}: {b}' for a, b in v.items()] if isinstance(v, dict) else v or []):
                            if not x: continue
                            cells += 1
                            if k in ('utc', 'day'): hit = not mine or any(r['date'] == x[:10] for r in mine) or bool(d.get('utc') and k == 'day')
                            elif k in ('id', 'branch', 'task'): hit = not mine or any(lands(r, x) for r in mine)          # a retro with no lesson gives no item: its id, branch and task have nothing to describe
                            else: hit = any(lands(r, x) for r in mine) or any(norm(x) in a for a in every)          # or folded into the lesson it names
                            if not hit: miss.append(f'{f}, retro {d["id"]}, key "{k}": {str(x)[:60]}')
            elif spec['kind'] == 'ledger':
                left |= {('ledger', c) for c in spec['left']}
                for x in kb.ledger.read_file(ROOT / f, kb.ledger.kinds(ROOT)[0]):
                    if x['record'] != 'finding': continue
                    item = by.get(f'rf:{x["report"].removesuffix(".md")}:{x["id"]}')
                    for c in kb.ledger.COLS:
                        if not x[c] or c in spec['left']: continue
                        cells += 1
                        if not lands(item, x[c]): miss.append(f'{f}, row {x["id"]}, column "{c}": {x[c][:60]}')
            else:
                for _, line in kb.bullets(text):
                    cells += 1; words = norm(re.sub(r'^(?:\[[ xX]\] )?\d{4}-\d\d-\d\d\b\s*[·:]?\s*', '', line))
                    if not any(words in norm(r['what']) for r in got if r['source'] == f or f in r['also']) and not any(words in a for a in every): miss.append(f'{f}, a bullet: {line[:60]}')
    ok(not miss, f'{len(miss)} cell(s) of the real pages land whole in no field of their item, e.g. {miss[:6]}')
    page = (ROOT / 'docs/KNOWLEDGE_BASE.md').read_text()
    ok(all(f'`{c}`' in page.split('## Columns left out on purpose')[-1].split('\n## ')[0] for _, c in left), f'every column left out on purpose stands on the page with its reason: {sorted(c for _, c in left if f"`{c}`" not in page.split("## Columns left out on purpose")[-1].split(chr(10) + "## ")[0])}')
    ok(pages >= 150 and cells >= 9000, f'content whole: {pages} pages, {cells} cells'); print(f'content whole: {pages} pages, {cells} cells, {len(left)} columns left out on purpose')


def test_finding_seen_as_the_writer_writes_it(t):
    """Attack 4, part A: the inbox's seen count was read only from a cell of digits; scripts/evals.py writes "seen +1, near iNNN". Writer and reader
    against each other, in a copy of the tree's tools."""
    ok(kb.seen_count('3') == 3 and kb.seen_count('seen') == 1 and kb.seen_count('') == 1 and kb.seen_count('seen +1, near i083; seen +1, near i095; moved 22 Dec 2026') == 3 and kb.seen_count('near i5; seen +1, near i9') == 2, 'the count: a number, or one and one more for every mark')
    d = t / 'seen'; (d / 'scripts').mkdir(parents=True); (d / 'evals').mkdir()
    for f in (ROOT / 'scripts').glob('*.py'): shutil.copy(f, d / 'scripts' / f.name)
    (d / 'evals/INBOX.md').write_text('| id | date | source | agent | suggestion | flaw ID | seen | status/decision | due |\n|---|---|---|---|---|---|---|---|---|\n| i001 | 2026-12-14 | a retro | builder | check the cost row of every paid render job before launch | NEW |  | open | 2026-12-21 |\n')
    code = 'import sys; sys.path.insert(0, "scripts"); import evals\nfor s in ("check the cost row of every paid render job before the launch", "check the cost row of each paid render job before launch"): print(evals.inbox_add("a retro", "builder", s))'
    r = subprocess.run([sys.executable, '-c', code], cwd=d, capture_output=True, text=True, timeout=120); text = (d / 'evals/INBOX.md').read_text(); marks = text.count('seen +1')
    ok(r.returncode == 0 and marks >= 1, f'the writer marked a recurrence in its own form: {r.returncode} {marks} {r.stdout[-200:]}{r.stderr[-300:]}')
    e = repo(t / 'seen2', **{'evals/INBOX.md': text}); got = {x['id']: x for x in kb.load(e)[0]}
    ok(got['in:i001']['seen'] == 1 + marks and 'seen +1' in got['in:i001']['more'], f'the reader counts what the writer wrote, and keeps the cell: {got["in:i001"]["seen"]} {got["in:i001"]["more"]}')
    rc, o, _ = run(e, 'index', '--top'); ok('in:i001' in o and f'seen {1 + marks}' in o, f'a lesson seen again stands among the top traps: {o[:300]}')


def test_printed_commands(t):
    """Attack 4, part A: `for <area word>` printed "all of them: kb.py search ..." and that command left out 43 of 128. Every command the tool
    prints is run here and compared with what its line says. A print site of a `kb.py ...` command with no row below fails the test."""
    src = (ROOT / 'scripts/kb.py').read_text().split('def main(')[0] + (ROOT / 'scripts/kb.py').read_text().split('def main(')[1]
    sites = sorted(set(re.findall(r'kb\.py (search|for|show|check|stats|index|export)\b', '\n'.join(l for l in src.splitlines() if 'print(' in l or l.startswith('MORE') or 'return f' in l or 'rep[' in l))))
    TESTED = {'show', 'for', 'search', 'index'}; ok(set(sites) <= TESTED, f'every printed command has its check here: {sorted(set(sites) - TESTED)}'); n = 0
    ids = lambda o: re.findall(r'^(?:- )?((?:in|pl|sf|pb|rf|af|dr|rt|mem|sl|ow|oc):.*?)  \[', o, re.M)
    for word in ('voice', 'money', 'render', 'approval'):
        rc, o, _ = run(ROOT, 'for', word, '--n', '3'); n += 1
        m = re.search(r'(\d+) more item\(s\) are not filed under it', o); cmd = re.search(r'all of them: kb\.py (for \S+ --n \d+)', o)
        if not m: continue
        ok(bool(cmd), f'for {word}: the line with the command is printed: {o[-300:]}')
        rc, o2, _ = run(ROOT, *cmd[1].split()); part = o2.split('more item(s) are not filed under it')[1].split('all of them:')[0]; shown = ids(part)
        ok(rc == 0 and len(shown) == int(m[1]) and len(set(shown)) == len(shown), f'for {word}: "all of them" shows all {m[1]} of them: {len(shown)}')
        filed = re.search(rf'^{word}: (\d+) item\(s\)', o2, re.M)
        if filed: ok(len(ids(o2.split('more item(s) are not filed under it')[0])) == int(filed[1]), f'for {word}: and all {filed[1]} filed under it')
    rc, o, _ = run(ROOT, 'for', 'scripts/ship.sh', '--n', '2'); more = re.search(r'\.\.\. (\d+) more: (--n \d+)', o); n += 1
    ok(bool(more), f'a cut list says how to see the rest: {o[:300]}')
    rc, o2, _ = run(ROOT, 'for', 'scripts/ship.sh', *more[2].split()); ok(len(ids(o2.split('more item(s)')[0])) == int(more[1]) + 2 and ' more: --n ' not in o2, f'"N more: --n M" shows them all: {len(ids(o2.split("more item(s)")[0]))}')
    rc, o, _ = run(ROOT, 'search', 'cost', 'row', '--n', '5'); n += 1; ok(kb.MORE in o, 'search ends with the show line')
    for i in ids(o): rc, s, _ = run(ROOT, 'show', i); ok(rc == 0 and f'\nid: {i}\n' in s and f'no item {i}' not in s, f'"kb.py show <id>" shows {i}')
    rc, o, _ = run(ROOT, 'for', 'no-such-area-word-xyz'); try_ = re.search(r'try: kb\.py search "([^"]*)"', o); n += 1; ok(bool(try_) and run(ROOT, 'search', try_[1])[0] == 0, f'the "try: kb.py search" line runs: {o[:200]}')
    rc, o, e = run(ROOT, 'search', 'cost', '--area', 'no-such-area-xyz'); try_ = re.search(r'try `for ([^`]*)`', e); n += 1; ok(rc == 2 and bool(try_) and run(ROOT, 'for', try_[1])[0] == 0, f'the "try `for`" line runs: {e}')
    rc, o, _ = run(ROOT, 'index', '--top'); n += 1; ok(rc == 0 and 'generated by scripts/kb.py index' in o and len(ids(o)) == 30, f'the index names the command that makes it, and --top holds 30: {len(ids(o))}')
    print(f'printed commands: {n} run and compared ({len(sites)} kinds of command printed)')


def test_finding_attack4_rest(t):
    """Attack 4, part A, the other rows: a removal inside a merge commit, a removal staged with `git rm`, the note on a shallow copy (held by
    no test), odd arguments and a lost or non-UTF-8 output (tracebacks), a date in another spelling, status words in another case, the names
    of a retro's named sayings, a NUL byte in the lessons index."""
    git = lambda d, *a: subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', *a], check=True, capture_output=True, text=True).stdout.strip()
    extra = {'.claude/skills/other/LEARNINGS.md': '- 2026-12-10 · a second skill lesson\n', '.claude/skills/third/LEARNINGS.md': '- 2026-12-10 · a third skill lesson\n', 'learning/retros/c.jsonl': json.dumps(dict(id='abd', task='t', utc='2026-12-15T00:00:00', gotchas=['okapi gotcha'])) + '\n'}
    def base(name):
        d = repo(t / name, **extra); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'base'); git(d, 'branch', '-M', 'trunk'); return d
    def named(d, f, what):
        p = kb.load(d)[1]['problems']; ok(any(f in x and 'removed by a commit' in x for x in p) and run(d, 'check')[0] == 2, f'{what}: {f} is named: {p}')
    f = '.claude/skills/other/LEARNINGS.md'
    d = base('m1'); git(d, 'checkout', '-qb', 'side'); (d / 'side.txt').write_text('x'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'side'); git(d, 'checkout', '-q', 'trunk'); (d / 'main.txt').write_text('y'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'main')
    git(d, 'merge', '-q', '--no-ff', '--no-commit', 'side'); git(d, 'rm', '-q', f); git(d, 'commit', '-qm', 'merge side'); named(d, f, 'removed inside the merge commit itself')
    d = base('m2'); git(d, 'checkout', '-qb', 'side'); git(d, 'rm', '-q', f); git(d, 'commit', '-qm', 'side removes'); git(d, 'checkout', '-q', 'trunk'); (d / f).write_text('- 2026-12-10 · a second skill lesson, changed\n'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'main changes')
    subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', 'merge', '-q', 'side'], capture_output=True); git(d, 'rm', '-q', f); git(d, 'commit', '-qm', 'conflict resolved by removing'); named(d, f, 'a modify/delete conflict resolved by removing')
    d = base('m3'); git(d, 'checkout', '-qb', 's1'); (d / 'a.txt').write_text('x'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 's1'); git(d, 'checkout', '-q', 'trunk'); git(d, 'checkout', '-qb', 's2'); (d / 'b.txt').write_text('x'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 's2'); git(d, 'checkout', '-q', 'trunk')
    git(d, 'merge', '-q', '--no-commit', 's1', 's2'); git(d, 'rm', '-q', f); git(d, 'commit', '-qm', 'octopus'); named(d, f, 'removed inside a merge of three')
    d = base('m4'); git(d, 'checkout', '-qb', 'side'); git(d, 'rm', '-q', f); git(d, 'commit', '-qm', 'side removes'); git(d, 'checkout', '-q', 'trunk'); (d / 'main.txt').write_text('y'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'main'); git(d, 'merge', '-q', '--no-ff', 'side', '-m', 'merge'); named(d, f, 'removed on a side branch, then merged')
    d = base('m5'); git(d, 'checkout', '-qb', 'side'); (d / '.claude/skills/fourth').mkdir(); (d / '.claude/skills/fourth/LEARNINGS.md').write_text('- 2026-12-11 · a fourth\n'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'side adds'); git(d, 'checkout', '-q', 'trunk'); (d / 'main.txt').write_text('y'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'main'); git(d, 'merge', '-q', '--no-ff', 'side', '-m', 'merge')
    ok(not kb.load(d)[1]['problems'], f'a merge that removes nothing (one side added a source file) names nothing: {kb.load(d)[1]["problems"]}')
    d = base('st1'); git(d, 'rm', '-q', f); named(d, f, 'removed with git rm, not yet committed')
    d = base('st2'); git(d, 'mv', f, 'notes_elsewhere.md'); named(d, f, 'moved out of every pattern with git mv, not yet committed')
    d = base('st3'); git(d, 'mv', '.claude/skills/other', '.claude/skills/renamed'); ok(not kb.load(d)[1]['problems'], f'a staged move inside the pattern is not a removal: {kb.load(d)[1]["problems"]}')
    # the note on a shallow copy, on which a stated limit rests
    d = base('sh'); git(d, 'rm', '-q', f); git(d, 'commit', '-qm', 'gone'); (d / 'more.txt').write_text('x'); git(d, 'add', '-A'); git(d, 'commit', '-qm', 'later'); cut = t / 'shallow'
    subprocess.run(['git', 'clone', '-q', '--depth', '1', f'file://{d}', str(cut)], check=True, capture_output=True); got, rep = kb.load(cut); rc, o, e = run(cut, 'check')
    ok(any('cut short' in x for x in rep['notes']) and 'NOTE git history is cut short here' in o and rc == 0 and not rep['problems'], f'a shallow copy cannot see the older removal and SAYS so: {rc} {rep["notes"]} {rep["problems"]}')
    ok(not kb.load(d)[1]['notes'] and 'NOTE' not in run(base('sh2'), 'check')[1], 'a whole history prints no such note')
    # odd arguments and outputs: one named line, never a traceback (the same list as for the ledger's commands)
    d = repo(t / 'args'); n = 0
    for cmd in ('search cost', 'for money', 'index', 'show in:i001'):
        for bad in (['--n', '\u00b2'], ['--n', '-1'], ['--n', '1.5'], ['--n', ''], ['--n', '1234567'], ['--n'], ['--since', '20261224'], ['--since', '2026-13-45'], ['--since', '24 Dec'], ['--since', ''], ['--nope'], ['--kind']):
            n += 1; r = subprocess.run([sys.executable, str(ROOT / 'scripts/kb.py'), *cmd.split(), *bad], cwd=d, capture_output=True, text=True, timeout=60)
            ok('Traceback' not in r.stderr and r.returncode in (0, 2) and r.returncode == 2, f'kb.py {cmd} {bad}: a named refusal: {r.returncode} {r.stderr[-200:]}')
    for cmd in ('index --top', 'check'):
        for how, env in (('>&-', {}), ('> /dev/full', {}), ('>&- 2>&-', {}), ('', {'PYTHONIOENCODING': 'ascii'}), ('', {'PYTHONIOENCODING': 'latin-1'}), ('| head -1', {}), ('| true', {})):
            n += 1; r = subprocess.run(f'{sys.executable} {ROOT}/scripts/kb.py {cmd} {how}', shell=True, cwd=ROOT, capture_output=True, text=True, errors='replace', timeout=120, env={**os.environ, **env})
            ok('Traceback' not in r.stderr and 'Exception ignored' not in r.stderr and 'Error' not in r.stderr.replace('OSError', '') and (how != '> /dev/full' or 'CANNOT WRITE' in r.stderr), f'kb.py {cmd} {how} {env}: {r.returncode} {r.stderr[-200:]}')
    keep = kb.load
    try: kb.load = lambda root: [][1]; r = None; rc = run(d, 'search', 'x')[0]; ok(False, 'the stand-in did not raise')
    except IndexError: pass          # main itself lets it pass: the one catch stands where every command leaves (ledger.finish), run below
    finally: kb.load = keep
    r = subprocess.run([sys.executable, '-c', f'import sys; sys.path.insert(0, {str(ROOT / "scripts")!r}); import kb; kb.load = lambda root: [][1]; sys.argv = ["kb.py", "search", "x"]; kb.ledger.finish(kb.main, "kb")'], cwd=d, capture_output=True, text=True, timeout=60)
    ok(r.returncode == 2 and 'kb: CANNOT RUN: an error nobody foresaw (IndexError' in r.stderr and 'Traceback' not in r.stderr, f'an error nobody foresaw is one named line: {r.returncode} {r.stderr[-200:]}')
    print(f'odd arguments and outputs: {n} cases')
    # a date in another spelling is named (--since compares dates as written); status words in another case mean the same
    for n_, day in enumerate(('24 Dec 2026', '2026/12/24', 'Dec 24', '12/24/2026', '2026-13-45', '20261224')):
        d = repo(t / f'dt{n_}', **{'evals/INBOX.md': FILES['evals/INBOX.md'].replace('| i001 | 2026-12-14 |', f'| i001 | {day} |')}); p = kb.load(d)[1]['problems']
        ok(any('evals/INBOX.md' in x and 'YYYY-MM-DD' in x for x in p), f'an inbox date written "{day}" is named: {p}')
    inbox = FILES['evals/INBOX.md'].replace('| open |', '| Dropped: not needed |').replace('check: test:t.py', 'Check: test:t.py')
    d = repo(t / 'case', **{'evals/INBOX.md': inbox, 'evals/LESSONS_INDEX.md': FILES['evals/LESSONS_INDEX.md'].replace('tool named', 'Tool named'), 'channel/SCRIPT_FLAWS.md': FILES['channel/SCRIPT_FLAWS.md'].replace('[auto]', '[AUTO]')}); got = {r['id']: r for r in kb.load(d)[0]}
    ok('DROPPED' in kb.line(got['in:i001']) and got['in:i002']['held'] == 'check' and got['pl:PL1']['held'] == 'check' and got['sf:F\x31']['held'] == 'check', f'a status word with a capital means the same: {kb.line(got["in:i001"])} {got["in:i002"]["held"]} {got["pl:PL1"]["held"]} {got["sf:F1"]["held"]}')
    d = repo(t / 'names', **{'learning/retros/b.jsonl': json.dumps(dict(id='abc', task='t', utc='2026-12-15T00:00:00', gotchas={'ship.sh': 'hangs on a full disk'})) + '\n'}); got = [r for r in kb.load(d)[0] if r['id'].startswith('rt:')]
    ok(len(got) == 1 and got[0]['what'] == 'ship.sh: hangs on a full disk', f'a named saying keeps its name: {[r["what"] for r in got]}')
    for n_, (what, data) in enumerate((('a NUL byte', FILES['evals/LESSONS_INDEX.md'].replace('robotic', 'rob\0otic').encode()), ('bytes that are not text', FILES['evals/LESSONS_INDEX.md'].encode().replace(b'robotic', b'rob\xff\xfeotic')))):
        d = repo(t / f'ix{n_}'); (d / 'evals/LESSONS_INDEX.md').write_bytes(data); p = kb.load(d)[1]['problems']; ok(any('LESSONS_INDEX' in x and ('NUL' if n_ == 0 else 'cannot be read (UnicodeDecodeError)') in x for x in p) and run(d, 'check')[0] == 2, f'{what} in the lessons index is named: {p}')
    d = repo(t / 'word', **{'ops/design_rules.yaml': FILES['ops/design_rules.yaml'] + '  - zebra\n'}); p = kb.load(d)[1]['problems']; ok(any('entry 2' in x and 'not a set of keys and values' in x for x in p), f'an entry that is a word is named as what it is: {p}')
    d = repo(t / 'more'); got = {r['id']: r for r in kb.load(d)[0]}
    ok('seen: seen' in got['in:i001']['more'] and 'due: 2026-12-21' in got['in:i001']['more'] and got['sf:F\x31']['more'] == 'check: [auto]' and 'times: 7+' in got['pb:P\x31']['more'] and 'held by: tool named: ai_tells.py' in got['pl:PL1']['more'],
       f'the cells that are no field of their own stand in "more": {got["in:i001"]["more"]} | {got["sf:F1"]["more"]} | {got["pb:P1"]["more"]} | {got["pl:PL1"]["more"]}')
    rc, o, _ = run(d, 'search', 'ai_tells'); ok('pl:PL1' in o, f'and a search reads them: {o[:200]}')
    d = repo(t / 'flawfix', **{'channel/SCRIPT_FLAWS.md': '| ID | Flaw | Example | Check |\n|---|---|---|---|\n| P\x38 | a quoted figure with no source | 14 billion | Primary source first; one combined line per scene |\n'}); got = {r['id']: r for r in kb.load(d)[0]}
    ok(got['sf:P\x38']['fix'] == 'Primary source first; one combined line per scene' and 'sf:P\x38' in run(d, 'search', 'primary source combined line scene')[1], f'a flaws table with no "right" column: its check cell is the fix, and is found: {got["sf:P8"]}')


def test_finding_session_start(t):
    """scripts/session.sh start: what the knowledge base holds on the files this branch changes, at most five files and thirty lines, never blocking"""
    d = t / 'session'; (d / 'scripts').mkdir(parents=True); (d / '.claude/hooks').mkdir(parents=True)
    (d / 'scripts/session.sh').write_text((ROOT / 'scripts/session.sh').read_text())
    (d / '.claude/hooks/lib.sh').write_text('ROOT=$(git rev-parse --show-toplevel)\nSLUG=x\nsession_file() { echo "$ROOT/none.md"; }\n')
    (d / '.claude/hooks/session-start.sh').write_text('true\n')
    stub = 'import sys, pathlib, time\npathlib.Path("asked").write_text(" ".join(sys.argv[1:]))\nfor i in range(40): print("line", i)\n'
    git = lambda *a: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t.invalid', '-c', 'core.hooksPath=/dev/null', *a], cwd=d, check=True, capture_output=True)
    start = lambda: subprocess.run(['bash', 'scripts/session.sh', 'start'], cwd=d, capture_output=True, text=True, timeout=120)
    git('init', '-q'); git('add', '-A'); git('commit', '-q', '-m', 'base'); git('update-ref', 'refs/remotes/origin/main', 'HEAD')
    r = start()
    ok(r.returncode == 0 and 'already learned' not in r.stdout, f'no kb.py, nothing said: {r.stdout} {r.stderr}')
    (d / 'scripts/kb.py').write_text(stub)
    r = start()
    ok(r.returncode == 0 and 'already learned' in r.stdout and not (d / 'asked').exists(), f'nothing changed, kb.py is not asked: {r.stdout} {r.stderr}')
    for n in ('content/a.md', '.githooks/h', 'docs/1.md', 'docs/2.md', 'pipeline/3.py', 'scripts/4.py', 'scripts/5.py'):
        (d / n).parent.mkdir(exist_ok=True); (d / n).write_text('x\n')
    git('add', 'content', '.githooks', 'docs', 'pipeline', 'scripts/4.py', 'scripts/5.py'); git('commit', '-q', '-m', 'change')
    r = start(); asked = (d / 'asked').read_text() if (d / 'asked').exists() else ''
    ok(asked == 'for .githooks/h docs/1.md docs/2.md pipeline/3.py scripts/4.py --n 3', f'the first five changed code and page files are asked about: {asked!r}')
    ok(r.returncode == 0 and 'line 29' in r.stdout and 'line 30' not in r.stdout, f'thirty lines at most: {r.stdout[-200:]}')
    (d / 'scripts/kb.py').write_text('import sys\nprint("kb broke", file=sys.stderr)\nsys.exit(3)\n')
    r = start()
    ok(r.returncode == 0 and 'kb broke' in r.stdout, f'a kb.py that fails blocks nothing, and what it said is shown: {r.returncode} {r.stdout[-200:]} {r.stderr}')
    git('update-ref', '-d', 'refs/remotes/origin/main'); r = start()
    ok(r.returncode == 0 and 'fatal' not in r.stdout + r.stderr, f'no origin/main: nothing changed, and no git error: {r.stderr[-200:]}')
    git('update-ref', 'refs/remotes/origin/main', 'HEAD~1')
    (d / 'scripts/kb.py').write_text('import time\ntime.sleep(45)\nprint("too late", flush=True)\n')
    r = start()
    ok(r.returncode == 0 and 'too late' not in r.stdout, f'a kb.py that hangs is stopped at 30 s: {r.stdout[-200:]}')


def test_finding_source_keys(t):
    """A key of a source line typed wrong ("requred: true") was read as a source that is not required: its missing page then said nothing."""
    for name, text in (('a misspelt key', SRC.replace('glob: "learning/PROBLEMS.md", required: true', 'glob: "learning/PROBLEMS.md", requred: true')), ('required as a word', SRC.replace('glob: "learning/PROBLEMS.md", required: true', 'glob: "learning/PROBLEMS.md", required: "yes"'))):
        d = repo(t / f'sk{len(name)}', **{'ops/kb_sources.yaml': text}); rc, o, e = run(d, 'check'); ok(text != SRC and rc == 2 and 'ops/kb_sources.yaml has a source that is not' in o + e, f'{name}: {rc} {(o + e)[:200]}')
    ok('yaml' not in kb.READERS and set(kb.READERS) == set(kb.SCHEMA) - {'index'}, f'a reader exists for each declared kind and for nothing else: {sorted(kb.READERS)}')


def test_finding_name_net(t):
    """The words that mark a lessons page were matched anywhere in a path: a video folder, a picture, "bug" inside "debugging" all failed check."""
    for f, want in (('content/2026-12-30-biggest-investing-mistakes/script.md', False), ('content/topics/buffett-lessons.md', False), ('docs/DEBUGGING.md', False), ('pipeline/assets/error_bars.png', False),
                    ('docs/reviews/kb_findings_review9.md', False), ('debug_notes.txt', False), ('scripts/errors.py', False), ('tests/test_lessons.md', False), ('content/x/audits/lessons.md', True),
                    ('learning/external-skills/deep-research.md', True), ('learning/anything.md', True), ('memory/NOTES.md', True), ('channel/NEW_LESSONS.md', True), ('ops/mistakes.yaml', True), ('docs/gotcha.md', True), ('evals/flaw-list.csv', True)):
        ok(kb.lesson_like(f) == want, f'{f}: {"a lessons page" if want else "not a lessons page"}')
    d = repo(t / 'net', **{'content/2026-12-30-biggest-investing-mistakes/script.md': 'x\n', 'docs/DEBUGGING.md': 'x\n'}); ok(run(d, 'check')[0] == 0, 'a video folder and a page about debugging do not fail check')
    d = repo(t / 'net2', **{'channel/NEW_LESSONS.md': '- a lesson\n'}); rc, o, e = run(d, 'check'); ok(rc == 2 and 'channel/NEW_LESSONS.md' in o, f'a new lessons page that no source covers still does: {rc}')


def test_finding_for_area(t):
    """Attack 3, part A: the page's own example `for money` showed 7 items and none of the paid-twice findings: an area word reached only what is filed under it."""
    d = repo(t / 'area', **{'ops/review_findings/a_review1.csv': FILES['ops/review_findings/a_review1.csv'].replace('pipeline/spend_guard.py', 'scripts/other.py').replace('money-guard', 'records-ledger').replace('the cost row is trusted as typed', 'the job is paid twice after a kill'),
                           'memory/MEMORY.md': FILES['memory/MEMORY.md'] + '- 2026-12-12 · a raw note that money was spent twice _(main, m)_\n'})
    rc, o, e = run(d, 'for', 'money'); more = o.split('more item(s) are not filed under it')
    ok(len(more) == 2 and 'rf:a_review1:R\x31' in more[1] and more[1].index('rf:a_review1') < more[1].index('mem:h:') and 'kb.py search "money"' in more[1], f'the REAL finding about paying twice is shown, before a raw note, with the search command: {o}')
    rc, o, e = run(d, 'for', 'scripts/ship.sh'); ok('more item(s) are not filed' not in o, 'a path gets no such line')
    rc, o, e = run(ROOT, 'for', 'money', '--n', '8'); ok('dr:DR06' in o.split('more item(s) are not filed under it')[-1], f'on the real pages the paid-twice rule is in the answer: {o[-600:]}')


def test_finding_folded_dates(t):
    """A memory or retro line that names a pilot lesson is folded into it; its date and files went with it, so --since and `for <file>` lost the line."""
    d = repo(t / 'fold', **{'memory/MEMORY.md': FILES['memory/MEMORY.md'] + '- 2026-12-25 · zebraquagga again in scripts/ship.sh (PL\x31) _(main, m)_\n'})
    by = {r['id']: r for r in kb.load(d)[0]}; ok(by['pl:PL\x31']['date'] == '2026-12-25' and 'scripts/ship.sh' in by['pl:PL\x31']['files'], f'the newest date and the file stay on the item: {by["pl:PL" + chr(49)]}')
    ok('pl:PL\x31' in run(d, 'search', 'zebraquagga', '--since', '2026-12-25')[1] and 'pl:PL\x31' in run(d, 'for', 'scripts/ship.sh')[1], '--since and for find it')


# ---- the guard table of daf7ca10: rows no test held. One block per reading or answering step.
def mk(i, **kw):
    return dict(dict.fromkeys(kb.FIELDS, ''), id=i, kind=kw.pop('kind', 'lesson'), also=kw.pop('also', []), seen=kw.pop('seen', 1), **kw)


def said(fn, *a):
    o = io.StringIO()
    with contextlib.redirect_stdout(o): fn(*a)
    return o.getvalue()


@contextlib.contextmanager
def swapped(obj, name, value):
    old = getattr(obj, name); setattr(obj, name, value)
    try: yield
    finally: setattr(obj, name, old)


def test_finding_table_lines(t):
    """The line readers, case by case: padding, bars that are text, indented tables, blank lines, continuation lines."""
    for line, want in (('| a | b |  ', ['a', 'b']), ('  |  a  |  b', ['a', 'b']), (r'| a \| b |', ['a | b']), ('| `a | b |  ', ['`a', 'b']), ('| `x|y` | z |', ['`x|y`', 'z'])):
        ok(kb.cells(line) == want, f'cells({line!r}) == {want}: {kb.cells(line)}')
    ok(kb.bars(r'a `|` \| | x') == 1, f'only a bar that is not text counts: {kb.bars(r"a `|` " + chr(92) + "| | x")}')
    n = kb.outside('# h\n\n   \n- item\n  more\nloose\n  | t |\n')
    ok(n == 2, f'outside: the heading and the loose line only: {n}')
    bad = []
    rows = list(kb.table_rows('  | id | problem | cause | fix | status | times |\n  |---|---|---|---|---|---|\n  | P\x31 | a | b | c | d | 1 |\n', bad, 'problems'))
    ok(len(rows) == 1 and not bad, f'an indented table is read: {rows} {bad}')
    head = '| id | flaw | right |\n|---|---|---|\n| F\x31 | a | b |\n'
    for tail in ('text | with | bars |\n', '| x |\n'):
        bad = []; list(kb.table_rows('  ' + head.replace('\n|', '\n  |') + ('  ' if tail[0] == '|' else '') + tail, bad, 'flaws'))
        ok(len(bad) == 1, f'one fault for {tail!r} under an indented table: {bad}')
    bad = []; list(kb.table_rows(head + 'a | b |   \n', bad, 'flaws')); ok(len(bad) == 1 and 'first bar' in bad[0], f'a row without its first bar, spaces after its last: {bad}')
    bad = []; list(kb.table_rows('| zzz |\n|---|\n| 1 |\n\n', bad, 'flaws')); ok(not any('first bar' in b or 'no row under' in b for b in bad) and bad, f'a header that cannot be placed: its own faults only, a blank line is no row: {bad}')
    loose, bad = [], []
    rows = list(kb.table_rows('| id | flaw | right | check |\n|---|---|---|---|\n| F\x31 | a | b |\n| F\x32 |\n| F\x33 | a | b | c | | e |\n', bad, 'flaws', loose))
    ok([r['right'] for r in rows] == ['b', ''] and len(bad) == 1 and '1 cells' in bad[0], f'a short loose row keeps its cells, one cell is a fault: {rows} {bad}')
    ok(rows[-1].get('~rest') == 'b | c | e', f'empty further cells are not listed: {rows[-1]}')
    for text, faults, what in ((head.replace('|---|---|---|', '|---|---|---|\t'), 0, 'a tab after the line under a header'), ('  | zzz |\n  |---|\n  | 1 |\n   \n', 1, 'a line of spaces after a table is no row'),
                              (head.replace('\n|', '\n  |').replace('| id', '  | id', 1) + 'x |  \n', 1, 'one bar at the end of the line under an indented row')):
        bad = []; list(kb.table_rows(text, bad, 'flaws'))
        ok(sum('first bar' in b or 'under no header' in b for b in bad) == (1 if 'one bar' in what else 0) and bool(bad) == bool(faults), f'{what}: {bad}')
    ok(kb.typed({'a': ''}, {'a': (kb.MAY, kb.TEXT)}) == '', 'an optional key may be empty')
    bad = []; got = list(kb.entries('failures:\n  - {id: X1}\n  - {id: X2, failure: f}\n', bad, 'failures'))
    ok(len(bad) == 1 and '(X1)' in bad[0] and got == [dict(id='X2', agent='', date='', failure='f', prevented_by='')], f'the faulty entry is named by its id, an absent key is empty text: {bad} {got}')
    bad = []; list(kb.json_lines('   \n', bad, 'retros')); ok(bad == ['holds no retro line (an empty file)'], f'a page of spaces is empty: {bad}')
    bad = []; got = list(kb.json_lines('{"id": "a"}\n\n   \n', bad, 'retros')); ok(len(got) == 1 and not bad, f'blank lines are not retros: {bad}')
    stray = []; got = [x for _, x in kb.bullets('- a\n   \n  b\n', stray)]; ok(got == ['a'], f'a line of spaces ends a bullet: {got}')
    stray = []; list(kb.bullets('- a\n\n   \n- b\n', stray)); ok(stray == [], f'blank lines are not stray text: {stray}')
    b = lambda line, area='': kb.bullet('mem', 'lesson', line, 'p', area)['area']
    ok((b('x _(money, m)_'), b('x'), b('x _(money, m)_', 'video')) == ('money', '', 'video'), 'the area of a bullet: given, else the first word of its tail')


def test_finding_table_fields(tmp):
    """What each reader puts in date, held, seen and recur."""
    pilot = '| # | What went wrong | Found by | Guard now |\n|---|---|---|---|\n| 1 | robotic opening | A | g |\n| 2 | second | A | g |\n| 3 | third | A | g |\n'
    index = '| # | Lesson | Held by |\n|---|---|---|\n| 1 | a | Test named: t.py |\n| 2 | b | the writing rule |\n'
    reg = FILES['learning/PROBLEMS.md'] + ''.join(f'| P{i} | 24 Dec | w{i} | c | f | {s} | {n} |\n' for i, s, n in ((2, 'TOOL', ''), (3, 'VERIFIED', '3'), (4, 'OPEN', 'many'), (5, 'other', '1')))
    cols = kb.ledger.COLS
    base = dict(record='finding', date='2026-12-20', change='money-guard', round='1', report='b_review1', label='REAL', kind='bypass', source='gated review', caught_by='not said')
    led = ','.join(cols) + '\n' + ''.join(','.join(dict(base, id=i, description=f'words of {i}', prevention=p).get(c, '') for c in cols) + '\n' for i, p in (('a', 'test:t.py'), ('b', 'reviewer only: x'), ('c', '')))
    d = repo(tmp / 'tf', **{'channel/PILOT_LESSONS.md': pilot, 'evals/LESSONS_INDEX.md': index, 'learning/PROBLEMS.md': reg, 'ops/review_findings/b_review1.csv': led,
                            'channel/SCRIPT_FLAWS.md': '| ID | Flaw | Check |\n|---|---|---|\n| F\x31 | one | read aloud |\n\n## b\n\n| ID | Flaw | Right |\n|---|---|---|\n| F\x32 | two | r |\n',
                            'evals/INBOX.md': FILES['evals/INBOX.md'] + '| i003 |  | x | coach | no date yet | N | s | open | d |\n',
                            'learning/agent_failures.yaml': FILES['learning/agent_failures.yaml'] + '  - {id: S\x32, failure: nothing holds it}\n',
                            'memory/CORRECTIONS.md': "# t\nWhat Albert said is below.\n" + FILES['memory/CORRECTIONS.md']})
    records, rep = kb.load(d); by = {r['id']: r for r in records}
    ok(not rep['problems'], f'reads whole (an inbox row may have no date; a plain line that begins like a heading is none): {rep["problems"]}')
    held = lambda *ids: [by[i]['held'] for i in ids if i in by]
    pl = ('pl:PL\x31', 'pl:PL\x32', 'pl:PL\x33'); got = held(*pl)
    ok(got == ['check', 'rule', 'unknown'], f'pilot: {got}')
    ok(by['pl:PL\x33']['more'] == '', f'nothing more to say is empty: {by[pl[2]]["more"]!r}')
    got = held('sf:F\x31', 'sf:F\x32'); ok(got == ['rule', 'unknown'], f'flaws: {got}')
    got = [(by[f'pb:P{i}']['held'], by[f'pb:P{i}']['seen'], by[f'pb:P{i}']['recur']) for i in (2, 3, 4, 5)]
    ok(got == [('tool', 1, ''), ('tool', 3, ''), ('nothing', 2, 'times: many'), ('unknown', 1, '')], f'register: {got}')
    ok(held('rf:b_review1:a', 'rf:b_review1:b', 'rf:b_review1:c') == ['check', 'rule', 'unknown'], 'ledger: held by its prevention')
    ok(held('af:S\x31', 'af:S\x32') == ['check', 'nothing'], 'failures: held by what prevents it')


def test_finding_table_load(tmp):
    """The sources file and load(): what is refused, what is counted once, what is left out of the file list."""
    import yaml
    conf = kb.read_yaml(SRC)
    with_ = lambda **kw: kb.conf_fault(dict(conf, **kw))
    ok(with_() == '' and kb.conf_fault({k: v for k, v in conf.items() if k != 'not_a_source'}) == '', 'the page as it is, and one with no not_a_source, can be used')
    ok('removed list' in with_(removed={'a': '  '}), 'a removal with no reason is refused')
    for s in (5, {'type': 'bullets', 'glob': 5}, {'type': 'zzz', 'glob': 'a'}):
        ok('has a source' in with_(sources=conf['sources'] + [s]), f'refused: {s}')
    for skip in (['x'], {'a': 'why', 5: 'why'}):
        ok('not_a_source' in with_(not_a_source=skip), f'refused: {skip}')
    d = repo(tmp / 'tl0', **{'ops/kb_sources.yaml': yaml.safe_dump({k: v for k, v in conf.items() if k != 'not_a_source'})})
    ok(kb.load(d)[0], 'a sources page with no not_a_source loads')
    a, b = mk('dr:1', kind='design-rule', also=['x']), mk('dr:1', kind='design-rule', also=['y'])
    ok(not kb.same_item(a, b) and kb.same_item(a, dict(a)), 'two design rules with other findings are not one item')
    d = repo(tmp / 'tl1', **{'WORK/my_lessons.md': '- x\n'})
    with swapped(kb, 'repo_files', lambda root: None): rep = kb.load(d)[1]
    ok(rep['uncovered'] == [], f'without git the WORK folder and .git are still left out: {rep["uncovered"]}')
    d = repo(tmp / 'tl2', **{'notes.txt': 'x\n'})
    subprocess.run(['git', '-C', str(d), 'add', '-A'], check=True); (d / 'notes.txt').unlink()
    ok(not any('notes.txt' in p for p in kb.load(d)[1]['problems']), 'a deleted file that no source reads is no loss')
    flaws = FILES['channel/SCRIPT_FLAWS.md'] + '| F\x32 | two | r | c | further |\n'
    plain = dict(conf, sources=[{k: v for k, v in s.items() if k != 'loose' or s['type'] != 'flaws'} for s in conf['sources']])
    d = repo(tmp / 'tl3', **{'channel/SCRIPT_FLAWS.md': flaws, 'ops/kb_sources.yaml': yaml.safe_dump(plain)})
    ok(any('read loosely' in p for p in kb.load(d)[1]['problems']), 'a loose row of a source with no list of known ones is named')
    for n, (page, text) in enumerate((('memory/ARCHIVE.md', '* a star\n'), ('channel/SCRIPT_FLAWS.md', '| ID | Flaw |\n|---|---|\n'))):
        d = repo(tmp / f'tl4{n}', **{page: text}); p = [x for x in kb.load(d)[1]['problems'] if x.startswith(page)]
        ok(len(p) == 1 and ': 1 row(s) or fault(s)' in p[0], f'one fault is counted once, with no second "nothing found": {p}')
    d = repo(tmp / 'tl5', **{'memory/ARCHIVE.md': '- a\n* b\n', 'learning/retros/b.jsonl': '{"id": "z"}\n', 'evals/INBOX.md': FILES['evals/INBOX.md']})
    rep = kb.load(d)[1]
    ok(rep['read'].get('memory/ARCHIVE.md') == 1 and rep['read'].get('learning/retros/b.jsonl') == 0, f'a page with items and a fault, and a clean page with none, are both counted as read: {rep["read"]}')
    ok(all(rep['loose'].values()) and all(rep['outside'].values()), f'no page is listed with nothing to say: {rep["loose"]} {rep["outside"]}')
    d = repo(tmp / 'tl6', **{'ops/review_findings/bad.csv': 'nonsense\n'})
    p = [x for x in kb.load(d)[1]['problems'] if x.startswith('ops/review_findings')]
    ok(len(p) == 1, f'a damaged ledger file is named once: {p}')
    d = repo(tmp / 'tl7', **{'channel/SCRIPT_FLAWS.md': FILES['channel/SCRIPT_FLAWS.md'] + '| PL\x31 | a flaw with a lesson\'s number | r | c |\n', 'memory/MEMORY.md': '- told again (PL\x31)\n'})
    by = {r['id']: r for r in kb.load(d)[0]}
    ok(any('told again' in x for x in by['pl:PL\x31']['also']), 'a lesson number names the pilot lesson, whatever else carries it')


def test_finding_table_git(tmp):
    """git that fails or is not there: nothing is taken as listed or as not removed."""
    d = repo(tmp / 'tg', **{'keep.md': 'x\n', 'gone.md': 'x\n'})
    real = subprocess.run
    subprocess.run(['git', '-C', str(d), 'add', '-A'], check=True)
    subprocess.run(['git', '-C', str(d), '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'c'], check=True)
    (d / 'gone.md').unlink()
    listed = kb.repo_files(d)
    ok('keep.md' in listed and 'gone.md' not in listed and '' not in listed and kb.GONE == ['gone.md'], f'a deleted file is not listed: {kb.GONE}')
    none = tmp / 'tg_none'; none.mkdir(exist_ok=True)
    ok(kb.repo_files(none) is None, 'no repository: git cannot say')
    def failing(word, how):
        def run_(a, **kw):
            if word not in a: return real(a, **kw)
            if how == 'exit': return subprocess.CompletedProcess(a, 1, '', '')
            raise (OSError() if how == 'os' else subprocess.TimeoutExpired(a, 1))
        return run_
    for word, how, fn, want in (('ls-files', 'os', kb.repo_files, None), ('ls-files', 'time', kb.repo_files, None), ('diff', 'exit', lambda r: kb.removed_files(r, ['*.md']), (None, '')),
                                ('log', 'os', lambda r: kb.removed_files(r, ['*.md']), (None, '')), ('log', 'time', lambda r: kb.removed_files(r, ['*.md']), (None, ''))):
        with swapped(subprocess, 'run', failing(word, how)):
            try: got = fn(d)
            except Exception as e: got = e
        ok(got == want, f'git {word} {how}: {got!r}')


def test_finding_table_words(tmp):
    """Word forms, the sources' names, ids and the small answers."""
    got = {w: kb.stem(w) for w in ('costs', 'gas', 'glass', 'ring', 'adding', 'running', 'see')}
    ok(got == dict(costs='cost', gas='gas', glass='glass', ring='ring', adding='add', running='run', see='see'), f'word forms: {got}')
    ok(kb.words('the cost of it') == ['cost'], 'words every page holds are left out')
    ok(kb.sha('A  b\n') == kb.sha('a b') != kb.sha('ab'), 'an unstable id does not move with case or spacing')
    d = tmp / 'tw'; (d / 'ops').mkdir(parents=True)
    (d / kb.SYNONYMS).write_text('groups: ""\n'); ok(kb.synonyms(d) is None, 'a word where the groups belong is refused')
    ok(kb.search([], 'x') == [], 'nothing to search')
    ok(kb.nowhere([mk('a', what='cost')], 'ZEBRA cost') == ['zebra'], 'a word in capitals is looked for')
    long = kb.line(mk('a', what='w', like=['p', 'q', 'r']))
    ok(long.endswith('(and 3 like it: p, q...)') and kb.line(mk('a', what='w', like=['p', 'q'])).endswith('(and 2 like it: p, q)'), long)
    R = [mk('a', seen=2), mk('b', seen=2, kind='design-rule')]
    ok([r['id'] for r in kb.top(R, 5)] == ['b', 'a'], 'at the same count a design rule comes first')
    ok([x.get('like') for x in kb.once([mk('a', what='Same words'), mk('b', what='same words')])] == [['b']], 'copies that differ in case are one line')
    for p in ('scripts/x.py', 'other/x.py', 'scripts/y.py'):
        (d / p).parent.mkdir(exist_ok=True); (d / p).write_text('')
    subprocess.run(['git', 'init', '-q', str(d)], check=True)
    names_ = kb.full_names(d); ok('x.py' not in names_ and names_['y.py'] == 'scripts/y.py', f'only a name one file has: {names_}')
    with swapped(kb, 'repo_files', lambda root: None): ok(kb.full_names(d) == {}, 'no list of files, no names')


def test_finding_table_about(t):
    """`for`: which items a path or a word finds, in which order, and what is said of the rest."""
    hit = lambda rec, target, amap=None: [r['id'] for r in kb.about([rec], target, amap or {}, {})[0]]
    f = mk('a', files='docs/x.md')
    ok(hit(f, '  docs/x.md ') == ['a'] and hit(f, 'docs/') == ['a'], 'spaces and a trailing slash round a target')
    ok(hit(mk('a', area='x'), '') == [], 'an empty target finds nothing by a file it has not')
    for area, target in (('Test-Budget', 'test-budget'), ('test-budget', 'TEST-BUDGET'), ('Money guard', 'money'), ('money guard', 'MONEY')):
        ok(hit(mk('a', area=area), target) == ['a'], f'area {area} is found by {target}')
    ok('money' in kb.about([], 'Money', {'money': []}, {})[1] and kb.about([], 'zz', {}, {})[1].endswith('(none holds it)'), 'how the items were found is said')
    R = [mk('a', files='x.py'), mk('b', files='x.py', kind='process-problem'), mk('c', files='x.py', status='REAL')]
    got = [r['id'] for r in kb.about(R, 'x.py', {}, {})[0]]
    ok(got == ['c', 'b', 'a'], f'at one rank: a REAL finding, then a process problem, then the rest: {got}')
    W = [mk('mem:1', what='okapi one'), mk('pl:2', what='okapi two words here' + ' pad' * 80), mk('rf:r:3', what='okapi three words and more here', kind='review-finding', status='REAL'), mk('mem:4', what='okapi four')]
    o = said(kb.also_by_word, 'okapi', W, [W[3]], None, 9)
    order = [o.find(f'- {i} ') for i in ('rf:r:3', 'pl:2', 'mem:1')]
    ok('3 more item(s)' in o and -1 not in order and order == sorted(order) and 'mem:4' not in o, f'the rest: REAL findings and rules, then curated, then the others; none shown twice: {o}')
    ok(said(kb.also_by_word, 'okapi', W[:1], W[:1], None, 9) == '', 'nothing more, nothing said')
    ok(said(kb.also_by_word, 'a/okapi', W, [], None, 9) == '' and said(kb.also_by_word, 'okapi.md', W, [], None, 9) == '', 'a path is not searched as a word')


def test_finding_table_stats(t):
    R = [mk('pb:1', kind='process-problem', seen=2, held='tool'), mk('pb:2', kind='process-problem', held='tool'), mk('pb:3', kind='process-problem', seen=3, held='tool'), mk('rf:4', kind='review-finding', status='REAL', cause='bypass'), mk('l', seen=5, status='REAL', also=['rf:2']),
         mk('rf:1', kind='review-finding', status='REAL', cause='bypass'), mk('rf:2', kind='review-finding', status='REAL', cause='logic'), mk('rf:3', kind='review-finding', status='cosmetic', cause='logic'),
         mk('dr:1', kind='design-rule', also=['rf:1'])]
    def fake(*a, **kw): return subprocess.CompletedProcess(a, 0, '  First-pass rate: 5%\nother\n  repeats of a kind: 2\n', '')
    with swapped(subprocess, 'run', fake): out = kb.stats(R, {})
    ok(out[1] == 'Held by: tool 3, unknown 6' and out[2].endswith(': 2') and out[3].startswith('REAL review findings: 3;') and out[4].endswith(': 2'), f'the counts: {out}')
    ok(out[5:] == ['First-pass rate: 5% (last 7 days)', 'repeats of a kind: 2 (last 7 days)'], f'the two lines taken from review_stats: {out[5:]}')
    def broken(*a, **kw): raise OSError()
    with swapped(subprocess, 'run', broken):
        try: out = kb.stats(R, {})
        except OSError: out = ['raised']
    ok(out[-1].startswith('First-pass rate: NOT AVAILABLE'), f'no numbers is said: {out[-1]}')


def test_finding_table_commands(tmp):
    """The command line: what is refused, what each command prints."""
    inbox = FILES['evals/INBOX.md'] + '| i003 | 2026-12-16 | x | Quux | a quagga from the coach, café | N | s | open | d |\n'
    d = repo(tmp / 'tc', **{'evals/INBOX.md': inbox})
    rc, o, e = run(d, 'bogus'); ok(rc == 2 and 'kb.py search' in o, f'an unknown command shows the commands: {rc} {o[:80]}')
    rc, o, e = run(d, 'search', 'x', '--n'); ok(rc == 2 and '--n needs a value' in e, f'an option with no value: {rc} {e}')
    rc, o, e = run(d, 'search', 'quagga', '--area', 'QUUX'); ok(rc == 0 and 'in:i003' in o, f'--area takes any case: {rc} {o[-300:]} {e}')
    ok('leaves out' not in run(d, 'search', 'quagga')[1] and 'leaves out' in run(d, 'search', 'quagga', '--since', '2026-01-01')[1], '--since says what it leaves out')
    none = repo(tmp / 'tc0', **{'ops/kb_sources.yaml': None})
    rc, o, e = run(none, 'search', 'x', '--kind', 'lesson'); ok(rc == 2 and 'nothing could be read' in e, f'nothing read is said before an unknown kind: {e}')
    for cmd in ('check', 'stats'):
        ok('part of no item, by page: ' in run(d, cmd)[1], f'{cmd} lists the pages with lines no item holds')
    o = run(d, 'index')[1]; heads = [l for l in o.split('\n') if l.startswith('## ') and ': ' in l]
    ok(len(heads) == len(set(heads)) > 3 and any(h.endswith(': no area') for h in heads), f'one head for each kind and area: {heads}')
    top_ = run(d, 'index', '--top')[1]; ok('## Top traps' in top_ and not any(h in top_ for h in heads), '--top stops after the traps')
    o = run(d, 'for')[1]; ok('(no target): no item is filed under it' in o, f'for with no target: {o[:300]}')
    rc, o, _ = run(d, 'show'); ok(rc == 0 and 'no item  among' in o, f'show with no id: {o}')
    o = run(d, 'show', 'pl:PL\x31')[1]; ok('also: memory/MEMORY.md' in o and "['" not in o, f'the further source lines are printed as lines: {o}')
    raw = io.BytesIO(); out = io.TextIOWrapper(raw, encoding='ascii')
    with contextlib.redirect_stdout(out):
        try: rc = kb.main(['search', 'quagga'], d)
        except UnicodeError: rc = 'raised'
    out.flush(); ok(rc == 0 and b'caf\\xe9' in raw.getvalue(), f'a terminal that is not UTF-8 gets the sign written out: {rc}')
    (d / 'WORK').exists() and shutil.rmtree(d / 'WORK'); (d / 'WORK').write_text('a file, not a folder')
    try: rc, o, _ = run(d, 'search', 'quagga')
    except OSError: rc, o = 'raised', ''
    ok(rc == 0 and 'query log was not written' in o and 'in:i003' in o, f'a log that cannot be written stops nothing: {rc} {o[-200:]}')
    r = subprocess.run([sys.executable, '-c', 'import sys; sys.modules["yaml"] = None; sys.path.insert(0, sys.argv[1]); import kb', str(ROOT / 'scripts')], capture_output=True, text=True, timeout=30)
    ok(r.returncode == 1 and 'Error' in r.stderr and 'NOT AVAILABLE' not in r.stdout, f'an import without its package raises for the caller: {r.returncode} {r.stdout!r}')
    r = subprocess.run([sys.executable, '-c', 'import sys, runpy; sys.modules["yaml"] = None; runpy.run_path(sys.argv[1], run_name="__main__")', str(ROOT / 'scripts/kb.py')], capture_output=True, text=True, timeout=30)
    ok(r.returncode == 2 and 'yaml' in r.stdout and len(r.stdout.strip().split('\n')) == 1, f'the command names the missing package in one line: {r.returncode} {r.stdout!r}')


def test_finding_bundle_section(tmp):
    """state.learned_for_bundle: what the hand-off bundle gets when the knowledge base answers, fails or is not there."""
    import state
    bare = tmp / 'bs0'; bare.mkdir()
    with swapped(state, 'ROOT', bare): ok(state.learned_for_bundle(False) is None, 'a repo with no sources page has no section')
    d = tmp / 'bs'; (d / 'ops').mkdir(parents=True); (d / 'ops/kb_sources.yaml').write_text('x\n')
    seen = []
    def go(index, export=0, boom=None, full=False):
        def fake(a, **kw):
            if boom: raise boom
            seen.append(a[2:])
            return subprocess.CompletedProcess(a, *((index, 'IDX\n', 'first\nboom\n\n') if a[2] == 'index' else (export, '', '')))
        with swapped(state, 'ROOT', d), swapped(subprocess, 'run', fake):
            try: return state.learned_for_bundle(full)
            except Exception as e: return ('', f'raised {e!r}', '')
    got = go(0); ok(got[1].startswith('IDX\n') and 'WORK/kb/kb.jsonl (send it too' in got[1] and got[2] == 'scripts/kb.py' and seen[0] == ['index', '--top'], f'it answers: {got} {seen[:1]}')
    seen.clear(); got = go(0, export=1, full=True); ok('NOT written' in got[1] and seen[0] == ['index'], f'full, and the export fails: {got[1][-120:]} {seen[:1]}')
    got = go(3); ok(got[1] == 'NOT AVAILABLE: scripts/kb.py index ended 3: boom\n', f'the index fails: {got[1]!r}')
    got = go(0, boom=OSError()); ok(got[1] == 'NOT AVAILABLE: scripts/kb.py OSError\n', f'it cannot be run: {got[1]!r}')


def test_real():
    records, rep = kb.load(ROOT)
    ok(not rep['problems'], f'the real sources read whole: {rep["problems"]}')
    ok(not rep['uncovered'], f'no lessons-like file is uncovered: {rep["uncovered"]}')
    ok(len(records) > 1000 and len({r['id'] for r in records}) == len(records), f'{len(records)} items, ids unique')


if __name__ == '__main__':
    tmp = pathlib.Path(tempfile.mkdtemp())
    only = sys.argv[1:]      # test names: run these alone
    takes = {'test_good': lambda f: f(repo(tmp / 'good')), 'test_finding_K6': lambda f: f(), 'test_twenty': lambda f: f(), 'test_real': lambda f: f(), 'test_content_whole': lambda f: f()}
    order = ['test_good', 'test_faults', 'test_nothing_dropped', 'test_named_losses', 'test_answers', 'test_processes', 'test_twenty',
             *sorted(k for k in globals() if k.startswith('test_finding_')), 'test_ranking_weights', 'test_every_file_read_every_way', 'test_register_dates', 'test_broken_kb_stops_nothing', 'test_guards_attack2', 'test_guards_attack2_more', 'test_content_whole', 'test_printed_commands', 'test_real']
    try:
        for n in only or order: takes.get(n, lambda f: f(tmp))(globals()[n])
    finally: shutil.rmtree(tmp, ignore_errors=True)
    print('kb: ok' if not FAILS else f'kb: {len(FAILS)} failure(s)')
    sys.exit(1 if FAILS else 0)
