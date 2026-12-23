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
    h = getattr(rules, 'line_hash', lambda u, r: '0')(next(u for u in rules.read_units(d) if u.own_id == 'PL3'), {})
    (d / 'rules/meta.jsonl').write_text(json.dumps(dict(id='PL3', status='proposed', line_hash=h)) + '\n')
    ok('PL3' not in rules.build(d).split('## Left out on purpose')[0], 'a record with status proposed takes the line out')
    with open(d / 'rules/meta.jsonl', 'a') as f: f.write(json.dumps(dict(id='PL3', status='active', line_hash=h)) + '\n')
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
    ok(all(x['status'] in ('enforced', 'manual') for x in sum(reg.for_('scriptwriter', 'script'), [])), '`for` lists a rule that is not in force')
    for bad in (('nobody', 'script'), ('builder', 'nonsense')):
        try: reg.for_(*bad); fails.append(f'for{bad} did not refuse')
        except KeyError: pass
    ok(reg.find('PL110')[0]['id'] == 'PL110', 'find by exact id')
    cases = json.loads((ROOT / kb.EVAL).read_text())
    ok(len(cases) >= 20, f'only {len(cases)} retrieval cases')
    ok(len(json.loads((ROOT / 'rules/retrieval_heldout.json').read_text())) >= 10, 'the held-out set of review 1 is missing cases')
    for engine in (['fts5'] if kb.has_fts5() else []) + ['python']:
        for name, cases_file in (('builder', 'rules/retrieval_eval.json'), ('held out', 'rules/retrieval_heldout.json')):
            r = kb.evaluate(ROOT, engine=engine, cases_file=cases_file, reg=reg)
            print(f"retrieval ({engine}, {name}): recall@10 {r['recall']:.3f}, MRR {r['mrr']:.3f}, first {r['top1']}/{r['cases']}")
            ok(r['recall'] >= kb.PASS_RECALL, f"{engine} {name}: recall@10 {r['recall']:.3f} < {kb.PASS_RECALL}: {[m['q'] for m in r['misses']]}")
    stages = set(rules.KEYS) | set(kb.WORK_STAGES)
    for f in sorted((ROOT / '.claude/agents').glob('*.md')):
        m = re.findall(rf'`python3 scripts/rules\.py for {re.escape(f.stem)} ([\w-]+)`', f.read_text())
        ok(m and all(s in stages for s in m), f'card {f.stem}: no `python3 scripts/rules.py for {f.stem} <stage>` line with a real stage')
    r = subprocess.run([sys.executable, str(ROOT / 'scripts/rules.py'), 'for', 'voice-producer', 'voice'], capture_output=True, text=True)
    ok(r.returncode == 0 and r.stdout.startswith(f'RULESET {reg.version}'), 'the CLI does not stamp the ruleset version: ' + (r.stdout + r.stderr)[:200])

# ---- review 1 (23 Dec 2026): the PAGES are the truth; metadata never silently overrides them
import shutil

def fixture(d):
    (d / 'channel').mkdir(parents=True); (d / 'memory').mkdir(); (d / 'rules').mkdir(); (d / '.claude/agents').mkdir(parents=True)
    shutil.copytree(ROOT / 'scripts', d / 'scripts', ignore=shutil.ignore_patterns('__pycache__'))
    (d / '.claude/agents/art-director.md').write_text('x'); (d / '.claude/agents/packager.md').write_text('x')
    (d / 'channel/PILOT_LESSONS.md').write_text('# Lessons\n\n## 5. Process\n| # | What went wrong | Found by | Guard now | Kind |\n|---|---|---|---|---|\n'
        '| 1 | Cards were half empty zebra | Albert | a check fails it | Pictures |\n'
        '| 2 | Text past its card edge yak, the packager reads the title | review | keep it inside | Pictures |\n'
        '| 3 | Scene wallpaper gnu | review | a fill check; waits for his v2 notes | Pictures |\n')
    (d / 'channel/CHECKLIST.md').write_text('# C\n\n## Ending and after upload\n- [ ] Pinned comment with sources okapi\n\n## Before the render\n- [ ] Stills checked\n')
    (d / 'channel/RULES.md').write_text('# R\n\n## R11 Review\n- (Dated line, 18 Dec 2026 ET: the limit is now **5 scored rounds**, then he decides.)\n'
        '- (Dated line, 18 Dec 2026 20:12 ET (Albert, chat: "Change the rule you can do 7 rounds without my go ahead automatically"): the limit is now **7 scored rounds**, then he decides. This replaces the 5 above.)\n')
    (d / 'channel/POLICY.md').write_text('# P\n\n## Uploads\n- Videos uploaded by an unverified project stay private quokka until the audit passes, which is a long wait for any new '
        'channel that has only just started to publish its first videos on the platform this year.\n  **(No longer true since 2 Nov 2026: see point A.)**\n')
    (d / 'memory/CORRECTIONS.md').write_text("# C\n\n## Albert's exact words\n- 2026-12-18 - flaw PL1 - \"Cards must be full\" - source: chat\n")
    return d

def rk(d, *a): return subprocess.run([sys.executable, str(d / 'scripts/rules.py'), *a], cwd=d, capture_output=True, text=True, timeout=120)
def edit_page(d, rel, old, new): p = d / rel; t = p.read_text(); assert old in t; p.write_text(t.replace(old, new))

if (ROOT / 'scripts/rules_kb.py').is_file():
    with tempfile.TemporaryDirectory() as td:
        d = fixture(pathlib.Path(td)); R = lambda: kb.Registry(d)
        rk(d, 'build'); ok(rk(d, 'check').returncode == 0, 'T: the clean fixture does not pass check: ' + rk(d, 'check').stdout)
        # T4 status says whether a check holds it; approval needs his recorded words
        g = R().get('PL1'); ok(g['status'] in ('enforced', 'manual') and g['approved_by'] == 'albert' and g['approval_ref'].startswith('memory/CORRECTIONS.md:'), f'T4: PL1 {g["status"]} {g.get("approved_by")}')
        ok(R().get('PL2').get('approved_by') == 'ours', 'T4: a line with no recorded words of his must be ours')
        x = R().get('PL3'); ok(x.get('approved_by') == 'awaiting Albert' and 'AWAITING' in kb.line_of(x), 'T4: a page line that waits for his notes does not say so')
        # T5 superseded by the page marker; the replacing line is the live one
        rr = [y for y in R().items if 'scored rounds' in y['text'] and y['id'].startswith('DL-')]
        ok([y['status'] == 'superseded' for y in rr] == [True, False], f'T5: {[(y["id"], y["status"]) for y in rr]}')
        # T6 reference lines get a status, and find shows the whole line with its note
        o = rk(d, 'find', 'quokka').stdout; ok('SUPERSEDED' in o and 'No longer true since 2 Nov 2026' in o, 'T6: find hides that the line is no longer true: ' + o[:300])
        # T3 a guessed agent never hides a cross-cutting rule
        here, cross = R().for_('art-director', 'pictures')
        ok('PL2' in {y['id'] for y in here + cross}, 'T3: PL2 (guessed for the packager) is hidden from the art-director')
        # T2 stage follows the page
        ok('publish' in next(y for y in R().items if 'okapi' in y['text'])['stages'], 'T2: fixture box not at publish')
        if hasattr(kb, 'seed'): kb.seed(d)      # the old code froze its guesses here
        edit_page(d, 'channel/CHECKLIST.md', '- [ ] Pinned comment with sources okapi\n', ''); edit_page(d, 'channel/CHECKLIST.md', '- [ ] Stills checked\n', '- [ ] Stills checked\n- [ ] Pinned comment with sources okapi\n')
        ok(next(y for y in R().items if 'okapi' in y['text'])['stages'] == ['pictures'], 'T2: the box moved section but its stage did not')
        # T1 a record never beats the page, and goes stale when the line changes
        ok(rk(d, 'confirm', 'PL1', 'status=active').returncode == 0 and rk(d, 'meta-check').returncode == 0, 'T1: a fresh record must pass')
        edit_page(d, 'channel/PILOT_LESSONS.md', 'a check fails it', 'NOT IN FORCE, withdrawn')
        rk(d, 'build'); r = rk(d, 'check')
        ok(R().get('PL1')['status'] not in ('enforced', 'manual', 'active'), 'T1: an old record keeps a withdrawn rule in force')
        ok(r.returncode == 1 and 'STALE PL1' in r.stdout, 'T1: check does not name the stale record: ' + r.stdout[-300:])
        ok(rk(d, 'confirm', 'PL1', 'status=active').returncode == 0 and 'CONFLICT PL1' in rk(d, 'check').stdout, 'T1: a record that contradicts the page marker is not reported')
        # T2 orphans
        with open(d / 'rules/meta.jsonl', 'a') as f: f.write(json.dumps(dict(id='CL-00000000', line_hash='0')) + '\n')
        ok('ORPHAN CL-00000000' in rk(d, 'check').stdout, 'T2: an orphan record is not reported')
        # T10 the handoff check fails on them
        hc = load('handoff_check'); got = hc.check_kb(d)
        ok(got[0] is False, f'T10: handoff check_kb does not fail on a stale record: {got}')
        # T17 one bad line: a message with its number, no traceback
        with open(d / 'rules/meta.jsonl', 'a') as f: f.write('{not json\n')
        r = rk(d, 'build'); ok(r.returncode != 0 and 'meta.jsonl:' in r.stderr and 'Traceback' not in r.stderr, 'T17: ' + r.stderr[-300:])

    # T7 the real SpaceX scriptwriter brief: inside the budget, or it says so and names what is past it; nothing is cut
    b = subprocess.run([sys.executable, 'scripts/engine.py', 'brief', 'scriptwriter', '2026-12-17-spacex-filings-story'], cwd=ROOT, capture_output=True, text=True, timeout=300).stdout
    block = b.split('## Rules for this stage', 1)[-1]
    ok('rules.py stage every' in block.split('\n')[0], 'T3: the brief header has lost the pointer to `rules.py stage every`')
    here, cross = reg.for_('scriptwriter', 'script')
    lost = [x['id'] for x in here + cross if x['id'] not in block]
    ok(not lost, f'T7: rules missing from the brief: {lost[:8]}')
    rules_part = block.split('## OVER THE RULES BUDGET')[0]
    big = len(rules_part.split()) > 2500 or len(rules_part.strip().splitlines()) > 120
    ok(big == ('## OVER THE RULES BUDGET' in block), f'T7: {len(rules_part.split())} words, {len(rules_part.strip().splitlines())} lines and the over-budget note is {"missing" if big else "there"}')
    if big: ok('rules are past the budget' in block and re.search(r'second pass: \S+', block), 'T7: the overflow is not listed')
    # T5 on the real pages: the 5-round line is gone, the 7-round line reaches whoever saw it
    ok('DL-c8149c7b' not in block and reg.get('DL-c8149c7b')['status'] == 'superseded', 'T5: the 5-round line is still shown as live')

# ---- review 2 (23 Dec 2026), U1-U4
def kbrun(d, *a): return rk(d, *a)
if (ROOT / 'scripts/rules_kb.py').is_file():
    # U1 the real cases: a mention, a range end-point, a superseded row and an open question are not his approval
    for i in ('PL50', 'KB-90257af5', 'P8', 'P16'):
        x = reg.get(i); ok(x is not None and x['approved_by'] != 'albert', f'U1: {i} shows approved: albert ({x and x["approval_ref"]})')
    sup = [n for n, l in enumerate((ROOT / 'memory/DECISIONS.md').read_text().splitlines(), 1) if 'SUPERSEDED' in l]
    bad = [x['id'] for x in reg.items if x['approval_ref'] in {f'memory/DECISIONS.md:{n}' for n in sup}]
    ok(sup and not bad, f'U1: approval cites a SUPERSEDED row: {bad}')
    for i, ref in (('V13', 'memory/APPROVALS.md:'), ('F29', 'memory/CORRECTIONS.md:'), ('R10', 'memory/DECISIONS.md:'), ('R13', 'memory/DECISIONS.md:'), ('R5', 'memory/DECISIONS.md:')):
        x = reg.get(i); ok(x['approved_by'] == 'albert' and str(x['approval_ref']).startswith(ref), f'U1: the real approval of {i} is lost: {x["approved_by"]} {x["approval_ref"]}')
    with tempfile.TemporaryDirectory() as td:
        d = fixture(pathlib.Path(td))
        (d / 'memory/CORRECTIONS.md').write_text("# C\n\n## Albert's exact words\n")
        (d / 'memory/DECISIONS.md').write_text('# D\n\n| Date | Project | Decision | Why | Decided by |\n|---|---|---|---|---|\n'
            '| d | p | Rule R11 (Albert): reviews [SUPERSEDED] | w | Albert |\n'
            '- d: Folder audit (Albert: "check the pinned comment okapi twice"): PL1 and PL2-PL3 were touched, the script said "Scene wallpaper gnu at all".\n')
        ok(all(y['approved_by'] != 'albert' for y in kb.Registry(d).items), 'U1: a mention, a range end-point, DECISIONS prose or a superseded row counts as approval: '
           + str([(y['id'], y['approval_ref']) for y in kb.Registry(d).items if y['approved_by'] == 'albert']))
    # U2 the reviewer's case on the real pages: confirm a box, move it to another section, the record is stale
    with tempfile.TemporaryDirectory() as td:
        d = pathlib.Path(td)
        for rel in ('channel', 'scripts', 'memory', 'rules', '.claude/agents', 'content/_template'):
            shutil.copytree(ROOT / rel, d / rel, ignore=shutil.ignore_patterns('__pycache__'))
        r = rk(d, 'confirm', 'CL-0214dbfc', 'stages=publish')
        ok(r.returncode == 0 and rk(d, 'meta-check').returncode == 0, 'U2: a fresh record must pass: ' + r.stdout + rk(d, 'meta-check').stdout[-300:])
        p = d / 'channel/CHECKLIST.md'; lines = p.read_text().splitlines()
        u = next(u for u in kb.Registry(d).units if u.uid == 'CL-0214dbfc'); box = lines.pop(u.line - 1)
        lines.insert(next(n for n, l in enumerate(lines) if l.startswith('## Before the render')) + 1, box); p.write_text('\n'.join(lines) + '\n')
        r = rk(d, 'meta-check')
        ok(r.returncode == 1 and 'STALE CL-0214dbfc' in r.stdout, 'U2: the box moved section and its record did not go stale: ' + r.stdout[-300:])
        ok(kb.Registry(d).get('CL-0214dbfc')['stages'] != ['publish'], 'U2: the pinned stage outlives the move')
    # U3 a SUPERSEDED heading retires everything under it, on the real page and in the fixture
    for h in reg.find('number explained', k=50) + reg.find('card panel background accent colour', k=50):
        ok(h['status'] not in kb.LIVE or not re.search(r'#162034|#22C55E|#0B1220', h['text']), f'U3: the dark palette is shown in force: {h["id"]}')
    old = [x for x in reg.items if '#162034' in x['text']]
    ok(old and old[0]['status'] == 'superseded' and 'Shorts layout numbers' in str(old[0]['why_out']), 'U3: the dark palette row is not retired with its heading quoted')
    ok(any(x['status'] in kb.LIVE for x in reg.items if 'A/B test (Albert, 13 Dec 2026)' in x['text'] and any('STYLE' in s for s in x['source'])), 'U3: the section after the end marker was retired too')
    with tempfile.TemporaryDirectory() as td:
        d = fixture(pathlib.Path(td))
        (d / 'channel/STYLE.md').write_text('# S\n\n## Old banner: SUPERSEDED\n\n## Next one\n- alpha beta gamma delta quokka one\n\n<!-- end of SUPERSEDED -->\n\n## Live\n- alpha beta gamma delta numbat two\n\n'
            '## Dead with text: SUPERSEDED\n- alpha beta gamma delta bilby three\n### Child\n- alpha beta gamma delta dingo four\n## Sibling\n- alpha beta gamma delta wombat five\n')
        st = {w: y['status'] for y in kb.Registry(d).items for w in ('quokka', 'numbat', 'bilby', 'dingo', 'wombat') if w in y['text']}
        ok(st == dict(quokka='superseded', numbat='manual', bilby='superseded', dingo='superseded', wombat='manual'), f'U3: {st}')
    # U4 honest scores, and the two misses of review 2 (their wording is now SEEN: a regression check, not a measure)
    out = subprocess.run([sys.executable, str(ROOT / 'scripts/rules.py'), 'eval'], capture_output=True, text=True, timeout=300).stdout
    ok('builder set' in out and 'NOT held out' in out and 'unseen set' in out and ((ROOT / 'rules/retrieval_unseen.json').is_file() or 'unproven' in out), 'U4: eval does not say which sets the builder has read: ' + out[:600])
    for q, rx in (('can I publish the video myself', r'never upload|Uploading and publishing are Albert|uploading, publishing|tick a box that is his'),
                  ('how should dates be read aloud', r'the Nth of|twenty-second|\bV14\b')):
        for engine in (['fts5'] if kb.has_fts5() else []) + ['python']:
            hits = reg.find(q, k=10, engine=engine)
            ok(any(h['status'] in kb.LIVE and re.search(rx, h['text'], re.I) for h in hits), f'U4 {engine}: {q!r} finds no live rule that answers: {[h["id"] for h in hits]}')

# review 1 T14: money
c = (ROOT / '.claude/commands/costs.md').read_text()
ok('$3' in c and '$1' not in c, 'T14: costs.md still names the $1 limit')

if fails:
    print('FAIL rules kb:'); [print(' -', f) for f in fails]; sys.exit(1)
print('rules kb test: all good')
