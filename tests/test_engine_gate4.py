"""Gate 4 and Albert's word (round 2, finding 14; contracts C2 and C3).
 - `engine.round_limit()` is the one number (ops/engine.json max_fix_rounds, pinned here to 3).
 - A `[~]` an agent wrote never closes a box that is Albert's or that says he decides.
 - With more scored rounds than the limit, the gate-4 rounds box is open whatever it says, until his own word dated on or after the last round accepts it.
 - Rounds are counted from evals/gate_log.csv AND the saved scorecard files: the larger; renaming an audit file cannot lower the count.
 - His "no" (**Albert (D Mon YYYY, no):** "words") is not a yes: the box stays open and the engine says: rework, then ask again.
Run: python3 tests/test_engine_gate4.py"""
import csv, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import state_fixture as fx
fails = []
REAL = json.loads((fx.ROOT / 'ops/engine.json').read_text())
if REAL.get('max_fix_rounds') != 3: fails.append(f"ops/engine.json says max_fix_rounds {REAL.get('max_fix_rounds')!r}: the rule is \"at most 3 rounds, then Albert decides\" (3)")
BOX = 'Fresh agent with `pipeline/qa/cold_review_prompt.md`, saved in audits/: scorecard **85+**; every REAL finding fixed; at most 3 rounds, then Albert decides (any departure written here)'
SEC = '/'.join(['content', fx.SECOND])


def scorecards(d, n, start=1):
    for i in range(start, start + n): (d / SEC / 'audits' / f'2026-12-1{3 + (i > 2)}_scorecard-round{i}.md').write_text(f'Score: 8{i}/100\n')


def ask(d, code):
    r = fx.py(d, 'import engine, json\n' + code)
    if r.returncode: fails.append('engine call failed: ' + r.stderr[-300:])
    return r.stdout.strip()


d = fx.make_repo('video/second')
try:
    if ask(d, 'print(engine.round_limit())') != '3': fails.append('engine.round_limit() is not 3')
    cfg = d / 'ops/engine.json'; c = json.loads(cfg.read_text()); c['max_fix_rounds'] = 5; cfg.write_text(json.dumps(c))
    if ask(d, 'print(engine.round_limit())') != '5': fails.append('round_limit() does not read ops/engine.json')
    c['max_fix_rounds'] = 3; cfg.write_text(json.dumps(c))
    st = lambda: json.loads(ask(d, "v = engine.video_state(engine.CONTENT / '" + fx.SECOND + "'); print(json.dumps({k: v.get(k) for k in ('who', 'stage', 'next', 'rounds', 'prepare', 'rework')}))"))
    # 1. an agent's [~] on the gate-4 rounds box (it says Albert decides): the box stays open
    fx.edit(d, SEC + '/status.md', '- [ ] Fresh agent with', '- [~] Fresh agent with')
    s = st()
    if not s['stage'].startswith('4.'): fails.append(f"an agent's [~] on a box that says Albert decides closed it: stage is {s['stage']}")
    fx.edit(d, SEC + '/status.md', '- [~] Fresh agent with', '- [ ] Fresh agent with')
    # 2. seven scored rounds (> 3): even a ticked box is open, and the step is for Albert, not for an agent
    scorecards(d, 7)
    fx.edit(d, SEC + '/status.md', '- [ ] Fresh agent with', '- [x] Fresh agent with')
    s = st()
    if s['rounds'] != 7 or not s['stage'].startswith('4.') or not s['prepare']: fails.append(f'seven rounds but the ticked gate-4 box is not open for Albert: {s}')
    if 'decision is his' not in s['next']: fails.append('the step does not say the decision is his')
    # 3. renaming or deleting the audit files does not lower the count while gate_log.csv holds the rows
    rows = [dict(date='2026-12-14', video=fx.SECOND, kind='cold', draft=f'd{i}', round=str(i), score='80', verdict='FIX FIRST', real='3') for i in range(1, 8)]
    with open(d / 'evals/gate_log.csv', 'a', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=open(d / 'evals/gate_log.csv').readline().strip().split(',')); [w.writerow(r) for r in rows]
    for f in (d / SEC / 'audits').glob('*scorecard*'): f.rename(f.with_name('renamed-' + f.name[-12:]))
    s = st()
    if s['rounds'] != 7 or not s['stage'].startswith('4.'): fails.append(f'moving the audit files lowered the round count: {s}')
    # 4. his word dated before the last round does not close it; dated on or after, it does
    fx.edit(d, SEC + '/status.md', '- [x] Fresh agent with', '- [x] **Albert (13 Dec 2026):** "TEST ONLY not Albert: go on" Fresh agent with')
    if not st()['stage'].startswith('4.'): fails.append('a word given before the last round closed the gate')
    fx.edit(d, SEC + '/status.md', '**Albert (13 Dec 2026):** "TEST ONLY not Albert: go on"', f'**Albert ({fx.day(0)}):** "TEST ONLY not Albert: accept it"')
    fx.edit(d, SEC + '/status.md', '- [ ] Fresh fact review', '- [x] Fresh fact review')   # the other gate-4 box, so only the rounds box could hold it
    s = st()
    if s['stage'].startswith('4.'): fails.append(f'his own word dated after the last round did not close the gate: {s}')
    # 5. rounds allowed (C3): 3, plus one for each word of his given after the limit was reached (one word = one more round)
    box = BOX + f' **Albert ({fx.day(0)}):** "TEST ONLY not Albert: one more round"'
    n = ask(d, "print(engine.rounds_allowed(engine.CONTENT / '" + fx.SECOND + "', '''" + box + "'''))")
    if n != '4': fails.append(f'one word after the limit should allow 4 rounds, got {n}')
    n = ask(d, "print(engine.rounds_allowed(engine.CONTENT / '" + fx.SECOND + "', '''" + BOX + f" **Albert (1 Dec 2026):** \"TEST ONLY not Albert: early\"" + "'''))")
    if n != '3': fails.append(f'a word given before the limit was reached must not pre-pay a round, got {n}')
finally:
    fx.cleanup(d)

# --- his "no": not a yes; the engine says rework, then ask again; asked again later parks it
d = fx.make_repo('video/second')
try:
    no = f'**Albert ({fx.day(1)}, no):** "TEST ONLY not Albert: the voice is too fast"'
    fx.edit(d, SEC + '/status.md', '- [ ] **Albert approved the opening** (date; his own words only tick this box)', f'- [ ] **Albert approved the opening** (date; his own words only tick this box) (asked {fx.day(2)}) {no}')
    fx.edit(d, SEC + '/status.md', '- [ ] Fresh agent with', '- [x] Fresh agent with'); fx.edit(d, SEC + '/status.md', '- [ ] Fresh fact review', '- [x] Fresh fact review')
    out = ask(d, "v = engine.video_state(engine.CONTENT / '" + fx.SECOND + "'); print(json.dumps({k: v.get(k) for k in ('who', 'next', 'rework', 'agent')}))")
    s = json.loads(out)
    if s['who'] != 'agent' or not s['rework'] or f"Albert said no on {fx.day(1)}: rework, then ask again" not in s['next']: fails.append(f'his "no" was not read as rework: {s}')
    if 'the voice is too fast' not in s['next']: fails.append('the "no" does not carry his words')
    nx = fx.engine(d, 'next').stdout
    if 'rework, then ask again' not in nx: fails.append('engine next does not say rework, then ask again')
    if json.loads(ask(d, "print(json.dumps(bool(engine.albert_word('''" + no + "'''))))")): fails.append('a "no" was read as a yes by albert_word')
    # asked again after the no: waiting on him
    fx.edit(d, SEC + '/status.md', f'(asked {fx.day(2)})', f'(asked {fx.day(0)})')
    s = json.loads(ask(d, "v = engine.video_state(engine.CONTENT / '" + fx.SECOND + "'); print(json.dumps({k: v.get(k) for k in ('who', 'rework')}))"))
    if s['who'] != 'Albert' or s['rework']: fails.append(f'asked again after his no, the box should wait on him: {s}')
    # a [x] on his box with only the "no" is a STOP (a no is not his word)
    fx.edit(d, SEC + '/status.md', '- [ ] **Albert approved the opening**', '- [x] **Albert approved the opening**')
    if '"approval-without-words"' not in fx.engine(d, 'check', '--json').stdout: fails.append('a ticked box with only his "no" was not a STOP')
finally:
    fx.cleanup(d)
fx.report('engine gate 4 test', fails)
