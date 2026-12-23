"""The rules knowledge base (scripts/rules_kb.py, 23 Dec 2026). Run: python3 tests/test_rules_kb.py
1. A line that only SAYS "proposal" is in force (fail-first: rules.py dropped it); a line marked NOT IN FORCE, or whose record says proposed, is not.
2. `for` returns every rule of the stage with no cap; `find` passes the retrieval test set with FTS5 and with the pure-python fallback.
3. The metadata is append-only (the last line for an id wins) and every agent card names `rules.py for <itself> <stage>` with a real stage."""
import pathlib, re, sys, json, tempfile, importlib.util, subprocess
ROOT = pathlib.Path(__file__).resolve().parent.parent
def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / f'scripts/{name}.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
rules = load('rules')
fails = []
def ok(cond, msg):
    if not cond: fails.append(msg)

LESSONS = ('# Lessons\n\n## 3. Voice\n| # | What went wrong | Found by | Guard now | Kind |\n|---|---|---|---|---|\n'
           '| 1 | Cards were half empty zebra | Albert | proposal: cards size to their content | Pictures |\n'
           '| 2 | Endings rushed yak | listen | PROPOSAL, ours, NOT IN FORCE: re-pick | Proposal |\n'
           '| 3 | Scene wallpaper gnu | review | a check fails it | Pictures |\n')
with tempfile.TemporaryDirectory() as td:
    d = pathlib.Path(td); (d / 'channel').mkdir()
    (d / 'channel/PILOT_LESSONS.md').write_text(LESSONS)
    view = rules.build(d); body, left = view.split('## Left out on purpose')
    ok('PL1' in body, 'a lesson whose guard says "proposal: ..." must be in force (the line was dropped by the word)')
    ok('PL2' not in body and 'Endings rushed' in left, 'a NOT IN FORCE line stays out')
    (d / 'rules').mkdir()
    (d / 'rules/meta.jsonl').write_text(json.dumps(dict(id='PL3', status='proposed', guessed=False)) + '\n')
    ok('PL3' not in rules.build(d).split('## Left out on purpose')[0], 'a record with status proposed takes the line out')
    with open(d / 'rules/meta.jsonl', 'a') as f: f.write(json.dumps(dict(id='PL3', status='active')) + '\n')
    ok('PL3' in rules.build(d).split('## Left out on purpose')[0], 'the last record for an id wins')

rows = {u.own_id: u for u in rules.build_model(ROOT)[0] if u.kind == 'lesson'}      # the lesson ROW itself (a checklist box may carry the id while the row is dropped)
for i in ('PL97', 'PL105', 'PL107', 'PL109', 'PL110', 'PL111'):
    ok(not rows[i].out, f'the row of {i} is left out of the current rules: {rows[i].out}')
ok(rows['PL75'].out, 'PL75 is NOT IN FORCE and must stay out')

if not (ROOT / 'scripts/rules_kb.py').is_file():
    fails.append('scripts/rules_kb.py is missing')
else:
    kb = load('rules_kb')
    reg = kb.Registry(ROOT)
    for stage in ('script', 'pictures', 'voice', 'render'):
        here, cross = reg.for_('showrunner', stage)
        got = {x['id'] for x in here + cross}
        sec = rules.stage_text(rules.build(ROOT), stage)
        missing = [i for i in re.findall(r'^- \*\*([^*]+)\*\*', sec, re.M) if i not in got]
        ok(not missing, f'`for showrunner {stage}` lacks ids the current rules list for the stage: {missing[:8]}')
    ok({x['id'] for x in reg.for_('art-director', '6')[0]} == {x['id'] for x in reg.for_('art-director', 'pictures')[0]}, 'stage number and key differ')
    ok(any('Compute' in x['text'] for x in reg.for_('builder', 'ship')[0]), '`for builder ship` lacks the spend rule')
    ok(all(x['status'] == 'active' for x in sum(reg.for_('scriptwriter', 'script'), [])), '`for` lists a rule that is not in force')
    for bad in (('nobody', 'script'), ('builder', 'nonsense')):
        try: reg.for_(*bad); fails.append(f'for{bad} did not refuse')
        except KeyError: pass
    ok(reg.find('PL110')[0]['id'] == 'PL110', 'find by exact id')
    cases = json.loads((ROOT / kb.EVAL).read_text())
    ok(len(cases) >= 20, f'only {len(cases)} retrieval cases')
    for engine in (['fts5'] if kb.has_fts5() else []) + ['python']:
        r = kb.evaluate(ROOT, engine=engine)
        print(f"retrieval ({engine}): recall@10 {r['recall']:.3f}, MRR {r['mrr']:.3f}, first {r['top1']}/{r['cases']}")
        ok(r['recall'] >= kb.PASS_RECALL, f"{engine}: recall@10 {r['recall']:.3f} < {kb.PASS_RECALL}: {[m['q'] for m in r['misses']]}")
    stages = set(rules.KEYS) | set(kb.WORK_STAGES)
    for f in sorted((ROOT / '.claude/agents').glob('*.md')):
        m = re.findall(rf'`python3 scripts/rules\.py for {re.escape(f.stem)} ([\w-]+)`', f.read_text())
        ok(m and all(s in stages for s in m), f'card {f.stem}: no `python3 scripts/rules.py for {f.stem} <stage>` line with a real stage')
    r = subprocess.run([sys.executable, str(ROOT / 'scripts/rules.py'), 'for', 'voice-producer', 'voice'], capture_output=True, text=True)
    ok(r.returncode == 0 and r.stdout.startswith(f'RULESET {reg.version}'), 'the CLI does not stamp the ruleset version: ' + (r.stdout + r.stderr)[:200])

if fails:
    print('FAIL rules kb:'); [print(' -', f) for f in fails]; sys.exit(1)
print('rules kb test: all good')
