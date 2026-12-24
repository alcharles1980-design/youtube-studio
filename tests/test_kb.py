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
    ok(rc == 0 and 'nothing names it' in o and 'bypass 1' in o and 'traps' in o, f'for never answers with nothing: {o}')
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


def test_real():
    records, rep = kb.load(ROOT)
    missing = [p for p in rep['problems'] if 'learning/PROBLEMS.md' not in p]          # it arrives with ops/problem-register
    ok(not missing, f'the real sources read whole: {missing}')
    ok(not rep['uncovered'], f'no lessons-like file is uncovered: {rep["uncovered"]}')
    ok(len(records) > 1000 and len({r['id'] for r in records}) == len(records), f'{len(records)} items, ids unique')


if __name__ == '__main__':
    tmp = pathlib.Path(tempfile.mkdtemp())
    try:
        test_good(repo(tmp / 'good')); test_faults(tmp); test_real()
    finally: shutil.rmtree(tmp, ignore_errors=True)
    print('kb: ok' if not FAILS else f'kb: {len(FAILS)} failure(s)')
    sys.exit(1 if FAILS else 0)
