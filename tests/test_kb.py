#!/usr/bin/env python3
"""scripts/kb.py on a small fixed repo (stated results), then on the real one. No network. Run as a script."""
import contextlib, io, json, pathlib, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import kb

FAILS = []


def ok(cond, what):
    if not cond: FAILS.append(what); print('FAIL', what)


FILES = {
    'ops/fix_areas.yaml': 'money: [pipeline/spend_guard.py, pipeline/hf_wan_launch.py]\n',
    'ops/finding_kinds.yaml': (ROOT / 'ops/finding_kinds.yaml').read_text(),
    'ops/review_findings/a_review1.csv': ','.join(kb.ledger.COLS) + '\n' +
        'finding,2026-12-20,money-guard,1,a_review1,R1,REAL,bypass,,,pipeline/spend_guard.py,the cost row is trusted as typed,not said,,,gated review\n',
    'learning/PROBLEMS.md': '| id | first seen | problem (cost) | cause; how it recurs | fix so far | status | times |\n|---|---|---|---|---|---|---|\n'
        '| P1 | 23 Dec | a merge was refused | a lease | exemption | RULE | 7+ |\n',
    'memory/CORRECTIONS.md': "## Albert's exact words\n- 2026-12-14 · \"do not repeat rows\"\n## What Albert said, in our words\n- 2026-12-13 · robotic narration\n## Not from Albert\n",
    'evals/INBOX.md': '| id | date | source | agent | suggestion | flaw ID | seen | status/decision | due |\n|---|---|---|---|---|---|---|---|---|\n'
        '| i001 | 2026-12-14 | x | builder | check the cost row twice | N1 | seen | open | 2026-12-21 |\n\n'
        '| i002 | 2026-12-14 | x | coach | a blank line above must not turn this row into a header | N2 | seen | check: test:t.py | 2026-12-21 |\n',
    'channel/PILOT_LESSONS.md': '| # | What went wrong | Found by | Guard now |\n|---|---|---|---|\n| 1 | robotic opening | Albert | ai_tells.py |\n| 2 | a row with a later column | him | a rule | Auto |\n',
    'channel/SCRIPT_FLAWS.md': '| ID | Flaw | Right | Check |\n|---|---|---|---|\n| F1 | headline fragment | a sentence | [auto] |\n',
    'memory/MEMORY.md': '- 2026-12-10 · a cost row can be lost in a merge _(main, m)_\n- 2026-12-11 · robotic openings again (PL1) _(main, m)_\n- an odd bullet with no date\n',
    '.claude/skills/check/LEARNINGS.md': '- 2026-12-10 · check each file in a loop\n',
    'learning/retros/b.jsonl': json.dumps(dict(id='abc', task='t', utc='2026-12-15T00:00:00', gotchas=['pipes hide exit codes'])) + '\n',
    'memory/ARCHIVE.md': '- 2026-12-09 · an archived lesson about zebra ledgers\n',
    'learning/agent_failures.yaml': 'failures:\n  - {id: S1, agent: showrunner, date: "2026-12-14", failure: launched without its inputs, prevented_by: scripts/review.py launch}\n',
    'evals/LESSONS_INDEX.md': '| # | Lesson | Held by |\n|---|---|---|\n| 1 | robotic opening | tool named: ai_tells.py |\n',
    'ops/kb_synonyms.yaml': (ROOT / 'ops/kb_synonyms.yaml').read_text(),
    'ops/design_rules.yaml': 'rules:\n  - id: DR01\n    text: Refuse a hand-typed cost row.\n    findings: ["rf:a_review1:R1"]\n',
}


def repo(d, **changes):
    d = pathlib.Path(d)
    files = {**FILES, 'ops/kb_sources.yaml': (ROOT / 'ops/kb_sources.yaml').read_text(), **changes}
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
    for want in ('rf:a_review1:R1', 'pb:P1', 'in:i001', 'in:i002', 'pl:PL1', 'pl:PL2', 'sf:F1', 'dr:DR01', 'rt:abc:0'):
        ok(want in ids, f'the source\'s own id {want}: {ids}')
    ok(sum(i.startswith('ow:h:') for i in ids) == 1 and sum(i.startswith('oc:h:') for i in ids) == 1, f'words and ours are told apart, unstable ids marked: {ids}')
    by = {r['id']: r for r in records}
    ok(by['pl:PL1']['also'] and 'robotic openings again' in by['pl:PL1']['also'][0] and not any('openings again' in r['what'] for r in records),
       'a bullet naming PL1 is a second source line of PL1, not a second item')
    ok(by['pb:P1']['seen'] == 7 and by['pb:P1']['held'] == 'rule', f'register: {by["pb:P1"]}')
    ok(by['in:i002']['held'] == 'check' and by['in:i001']['held'] == 'nothing', 'inbox held by its status')
    ok(rep['loose'] == {'channel/PILOT_LESSONS.md': 1}, f'the row with a later column is counted: {rep["loose"]}')
    for cmd in (('search', 'cost'), ('check',), ('for', 'pipeline/spend_guard.py'), ('index', '--top')):
        ok('1 rows read loosely' in run(d, *cmd)[1], f'{cmd[0]} names the loosely read rows')
    ok(by['pl:PL2']['what'] == 'a row with a later column' and not by['pl:PL2']['fix'] and not by['pl:PL2']['cause'], f'no field of a loose row is guessed: {by["pl:PL2"]}')
    got = [r['id'].split(':h:')[0] for _, r in kb.search(records, 'cost row', 4)]
    ok(got == ['dr:DR01', 'in:i001', 'mem', 'rf:a_review1:R1'], f'stated ranking: {got}')
    a, b = run(d, 'export'), run(d, 'export')
    ok(a[0] == 0 and a[1] == b[1] and len(a[1].splitlines()) == len(records) and all(list(json.loads(l)) == sorted(kb.FIELDS) for l in a[1].splitlines()), 'two exports are the same bytes, every field on every line')
    rc, o, _ = run(d, 'show', next(i for i in ids if i.startswith('mem:h:')))
    ok(rc == 0 and 'unstable id' in o, f'show says an h: id is unstable: {o}')
    rc, o, _ = run(d, 'for', 'pipeline/spend_guard.py')
    ok(rc == 0 and 'rf:a_review1:R1' in o, f'for, by file: {o}')
    rc, o, _ = run(d, 'for', 'pipeline/hf_wan_launch.py')
    ok(rc == 0 and 'rf:a_review1:R1' in o and 'money' in o, f'for, by the area of another file: {o}')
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
             ('one id, two sets of words', {'channel/SCRIPT_FLAWS.md': FILES['channel/SCRIPT_FLAWS.md'] + '| F1 | something else | y | z |\n'}, 'used twice'))
    for n, (what, change, word) in enumerate(cases):
        d = repo(tmp / f'f{n}', **change)
        rc, o, _ = run(d, 'search', 'cost row')
        ok(rc == 0 and 'NOT READ' in o.splitlines()[0] and word in o.splitlines()[0] and 'cost row' in o, f'{what}: search still answers and names it: {rc} {o[:300]}')
        for cmd in ('check', 'stats'):
            rc, o, _ = run(d, cmd)
            ok(rc == 2 and word in o, f'{what}: {cmd} fails: {rc} {o[:300]}')
    d = repo(tmp / 'u', **{'docs/render_lessons.md': '- x\n'})
    rc, o, _ = run(d, 'check')
    ok(rc == 0 and 'WARNING not covered' in o and 'docs/render_lessons.md' in o, f'a lessons file no source covers is named: {o}')
    d = repo(tmp / 's', **{'.claude/skills/new-one/LEARNINGS.md': '- a brand new skill lesson\n'})
    ok('brand new skill lesson' in run(d, 'search', 'brand new')[1], 'a new skill file is read by its pattern, with no list to edit')
    d = repo(tmp / 'none', **{'ops/kb_sources.yaml': None})
    rc, _, e = run(d, 'search', 'x'); ok(rc == 2 and 'nothing could be read' in e, f'nothing readable is exit 2: {rc} {e}')


def test_nothing_dropped(tmp):
    """K1, K2, K4, K5, K13 and siblings: words that are in a source are held and searched, or the loss is named."""
    two = json.dumps(dict(id='abc', gotchas=['pipes hide exit codes'])) + '\n' + json.dumps(dict(id='def', gotchas='a single gotcha string')) + '\n'
    d = repo(tmp / 'n', **{'learning/retros/b.jsonl': two,
        '.claude/skills/v/LEARNINGS.md': '- 2026-12-13: thumbnails of faceless channels\n',
        'memory/MEMORY.md': FILES['memory/MEMORY.md'] + '- a bullet that names PL1 and i001 in passing (see PL1)\n- same words here _(a, m)_\n- same words here _(b, m)_\n- 2026-12-12: dated with a colon\n',
        'channel/SCRIPT_FLAWS.md': '| ID | Flaw | Wrong (real example) | Right | Check |\n|---|---|---|---|---|\n| F1 | headline fragment | cheaper than lending | a sentence | [auto] |\n| F2 | another | x |\n',
        'channel/PILOT_LESSONS.md': '| # | What went wrong | Found by | Guard now |\n|---|---|---|---|\n| 1 | robotic opening | Albert | scripts/ai_tells.py |\n',
        'memory/again.md': ''})
    records, rep = kb.load(d)
    by = {r['id']: r for r in records}
    ok(not rep['problems'], f'reads whole: {rep["problems"]}')
    ok('rt:def:0' in by and by['rt:def:0']['what'] == 'a single gotcha string', 'every retro line is read, and a string is not cut into letters')
    sl = [r for r in records if r['id'].startswith('sl:') and 'thumbnails' in r['what']]
    ok(sl and sl[0]['date'] == '2026-12-13', f'a "- date: text" bullet keeps its words and date: {sl}')
    ok(any('in passing' in r['what'] for r in records), 'a bullet that names two items stays its own item')
    ok(by['pl:PL1']['files'] == 'scripts/ai_tells.py' and 'pl:PL1' in run(d, 'for', 'scripts/ai_tells.py')[1], 'the file a guard names is found by `for`')
    ok([x['id'] for _, x in kb.search(records, 'cheaper than lending', 1)] == ['sf:F1'], 'the wrong example of a flaw is searched')
    ok(by['sf:F2']['held'] == 'unknown', 'a flaw whose check cell was not read is not called held by a rule')
    ok([x['id'] for _, x in kb.search(records, 'robotic openings again', 1)] == ['pl:PL1'], 'the attached words are searched')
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
    reg = FILES['learning/PROBLEMS.md'] + '| P2 | 24 Dec | many waits | c | f | OPEN | several |\n'
    inbox = FILES['evals/INBOX.md'] + '| i003 | 2026-12-16 | x | coach | cost row idea that was dropped | N3 | seen | dropped: no | 2026-12-21 |\n| i004 | 2026-12-31 | x | money | a newer note filed under the area only | N4 | seen | open | 2027-01-07 |\n'
    d = repo(tmp / 'a', **{'learning/PROBLEMS.md': reg, 'evals/INBOX.md': inbox, 'ops/fix_areas.yaml': FILES['ops/fix_areas.yaml'] + 'empty:\n'})
    records, _ = kb.load(d)
    by = {r['id']: r for r in records}
    ok(by['pb:P2']['seen'] == 2 and by['pb:P2']['recur'] == 'times: several', 'no number of times is made up')
    ok('DROPPED' in run(d, 'search', 'idea')[1], 'a dropped row says so')
    ok(all(r['seen'] > 1 for r in kb.top(records, 30)), 'the top traps hold only items seen more than once')
    for t in ('money', './pipeline/spend_guard.py', str(d / 'pipeline/spend_guard.py'), 'empty'):
        rc, o, _ = run(d, 'for', t); ok(rc == 0 and ('rf:a_review1:R1' in o) == (t != 'empty'), f'for {t}: {o[:300]}')
    got = [x['id'] for x in kb.about(records, 'pipeline/spend_guard.py', kb.areas(d))[0]]
    ok(got[:1] == ['rf:a_review1:R1'] and 'in:i004' in got, f'for ranks a hit by file before a newer hit by area: {got}')
    rc, o, _ = run(d, 'search', 'cost row', '--kind', 'design-rule'); ok('dr:DR01' in o and 'in:i001' not in o, f'--kind: {o}')
    rc, o, _ = run(d, 'search', 'cost row', '--since', '2026-12-16'); ok('in:i003' in o and 'in:i001' not in o, f'--since: {o}')
    rc, _, e = run(d, 'search', 'x', '--kind', 'lessons'); ok(rc == 2 and 'design-rule' in e, f'a wrong kind is refused with the list: {e}')
    rc, _, e = run(d, 'search', 'x', '--area', 'nowhere'); ok(rc == 2 and 'area' in e, e)
    o = run(d, 'show', 'PL1', 'in:i001')[1]; ok('did you mean pl:PL1' in o and 'id: in:i001' in o, f'show answers for each id and suggests: {o}')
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


def test_bundle():
    """K6: an external bundle never writes or names the uncleaned export, and holds no private term."""
    import state
    out = ROOT / 'WORK/kb/kb.jsonl'
    before = out.stat().st_mtime_ns if out.is_file() else None
    for full in (False, True):
        title, text, src = state.learned_for_bundle(full, external=True)
        parts, _ = state.externalise([(title, text, src)])
        clean = parts[0][1]
        for term in state.private_terms(): clean = clean.replace(term, '[x]')          # the pass bundle() makes over its whole text
        ok('kb.jsonl' not in clean and 'No JSON-lines copy' in clean, f'full={full}: no export is named, and it says so')
    ok((out.stat().st_mtime_ns if out.is_file() else None) == before, 'no export is written for an external bundle')
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / 'b.md'
        r = subprocess.run([sys.executable, str(ROOT / 'scripts/state.py'), 'bundle', '--full', '--external', '--out', str(f)], cwd=ROOT, capture_output=True, text=True, timeout=200)
        ok(r.returncode == 0, f'the external bundle builds: {r.stderr[-300:]}')
        body = f.read_text() if f.is_file() else ''
        sec = body.split('. WHAT WE HAVE LEARNED')[-1].split('\n---\n')[0]
        left = [t for t in state.private_terms() if t in sec]
        ok('WHAT WE HAVE LEARNED' in body and 'kb.jsonl' not in body and not left, f'external: the section holds none of the private terms ({len(left)} left) and no export')


QUESTIONS = [('merging lease', 'in:i479'), ('explain numbers', 'oc:h:c94247fade'), ('paid job launched twice', 'pl:PL214'), ('git clone shallow', 'in:i264'), ('machine rebooted', 'pl:PL200'),
             ('forged approval', 'dr:DR02'), ('time out', 'dr:DR10'), ('flat delivery', 'sf:V13'), ('double charge', 'pl:PL214'), ('monotonous voice', 'pl:PL23'), ('robot voice', 'pl:PL1'),
             ('rate limited', 'rf:film_review1:F6'), ('timing out', 'dr:DR10'), ('worker restarted', 'pl:PL41'), ('cloned shallow repo', 'mem:h:7bc7f35a10'), ('clone copies the whole history disk', 'in:i264'),
             ('retyped review report', 'af:S5'), ('test hangs forever', 'rf:pcache_review3:S1'), ('time limit test hung', 'mem:h:0a0dedb413'), ('out of disk space', 'pl:PL86')]


def test_twenty():
    """The attacker's 20 questions on the real sources: 7 had the wanted item in the top 10 before (24 Dec), 13 after. A floor, as sources grow."""
    records, _ = kb.load(ROOT)
    g = kb.synonyms(ROOT)
    hits = 0
    for q, want in QUESTIONS:
        got = kb.once([r for _, r in kb.search(records, q, 40, g)])[:10]
        hits += any(want == r['id'] or want in r.get('like', []) for r in got)
    ok(hits >= 11, f'{hits} of 20 wanted items are in the top 10 (13 on 24 Dec; under 11 the search got worse)')


def test_real():
    records, rep = kb.load(ROOT)
    missing = [p for p in rep['problems'] if 'learning/PROBLEMS.md' not in p]          # it arrives with ops/problem-register
    ok(not missing, f'the real sources read whole: {missing}')
    ok(not rep['uncovered'], f'no lessons-like file is uncovered: {rep["uncovered"]}')
    ok(len(records) > 1000 and len({r['id'] for r in records}) == len(records), f'{len(records)} items, ids unique')


if __name__ == '__main__':
    tmp = pathlib.Path(tempfile.mkdtemp())
    try:
        test_good(repo(tmp / 'good')); test_faults(tmp); test_nothing_dropped(tmp); test_named_losses(tmp); test_answers(tmp); test_processes(tmp); test_bundle(); test_twenty(); test_real()
    finally: shutil.rmtree(tmp, ignore_errors=True)
    print('kb: ok' if not FAILS else f'kb: {len(FAILS)} failure(s)')
    sys.exit(1 if FAILS else 0)
