#!/usr/bin/env python3
"""Gate 4's decision rule, end to end (final fixes G1, G3, G4; 15 Dec 2026). "At most 3 rounds, then Albert decides."
Part A (a scratch git repo with the real review tools; every word of his goes in through scripts/approve.py, never by hand):
  - every launch that prepares a brief is a round whether or not it is saved: launch, throw the report away, relaunch twice, the fourth launch is refused (G4);
    each launch commits its own row of evals/gate_log.csv (message "review launch: <kind> round <n> for <video>", Co-Authored-By line)
  - no word: refused. A word dated BEFORE the latest round counts for nothing. A word typed by hand counts for nothing (G3).
  - his yes (dated on or after the latest round): accepted as it stands, NO further round. His no: exactly ONE more round, then a new word.
Part B (the engine): at the limit with no word the next step is ASK (prepare it and send it with approve.py ask); once "(asked <date>)" is on the box: WAIT;
  a hand-typed form on the rounds box is a STOP that is not listed (exit 1) and allows nothing.
Run: python3 tests/test_gate_decision.py"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from review_fixture import Scratch, git
import state_fixture as fx
bad = []
def ok(c, m):
    if not c: bad.append(m)
BOX = 'at most 3 scored rounds, then Albert decides'
T = Scratch(); S, c = T.S, T.c
try:
    launch = lambda *x: T.rv('launch', 'cold', 'content/x', '--draft', '5', *x)
    def drop_report():
        rec = T.rec('cold'); (S / rec['report']).unlink(missing_ok=True)
    r = launch(); ok(r.returncode == 0, 'round 1: ' + r.stderr[-200:])
    for n in (2, 3):
        drop_report(); r = launch('--relaunch'); ok(r.returncode == 0, f'relaunch makes round {n}: ' + r.stderr[-200:])
    rows = [x for x in T.rows() if x['kind'] == 'cold' and x['verdict'] == 'LAUNCHED']
    ok(len(rows) == 3, f'three launches wrote three LAUNCHED rows, got {len(rows)}')
    msg = git(S, 'log', '-3', '--format=%B').stdout
    ok('review launch: cold round 3 for x' in msg and 'Co-Authored-By: Claude <noreply@anthropic.com>' in msg, 'each launch commits its own gate_log row with the message and the Co-Authored-By line: ' + msg[:200])
    ok(git(S, 'status', '--porcelain', '--', 'evals/gate_log.csv').stdout.strip() == '', 'the gate_log row is committed, not left in the working tree')
    ok(T.rec('cold')['head'] == git(S, 'rev-parse', 'HEAD').stdout.strip(), 'the recorded HEAD is the commit after the launch row')
    drop_report(); r = launch('--relaunch'); ok(r.returncode == 3 and 'Albert' in r.stderr, 'the fourth launch (three thrown away) needs his decision: rc %s %s' % (r.returncode, r.stderr[-200:]))
    ok(len([x for x in T.rows() if x['verdict'] == 'LAUNCHED']) == 3, 'a refused launch writes no row')
    ap = lambda *x: T.ap('record', 'content/x', '--box', 'then Albert decides', '--source', 'TEST ONLY fixture', *x)
    # a word typed by hand allows nothing (G3)
    st = c / 'status.md'; t0 = st.read_text(); j = t0.index('\n', t0.index('cold_review_prompt.md'))
    st.write_text(t0[:j] + ' **Albert (15 Dec 2026, no):** "TEST ONLY not Albert: typed by hand"' + t0[j:]); T.commit('hand')
    r = launch('--relaunch'); ok(r.returncode == 3, 'a hand-typed no allows no round: rc %s' % r.returncode)
    st.write_text(t0); T.commit('clean')
    # a word dated BEFORE the latest round (today) counts for nothing: a no, then a yes
    r = ap('--words', 'TEST ONLY not Albert: too early', '--no', '--date', '14 Dec 2026'); ok(r.returncode == 0, 'record: ' + r.stderr[-150:]); T.commit('early no')
    r = launch('--relaunch'); ok(r.returncode == 3, 'a no dated before the latest round allows nothing: rc %s' % r.returncode)
    # his yes dated today: accepted as it stands; no further round
    r = ap('--words', 'TEST ONLY not Albert: accept it'); ok(r.returncode == 0, 'record yes: ' + r.stderr[-150:]); T.commit('yes')
    r = launch('--relaunch'); ok(r.returncode == 3 and 'accepted' in r.stderr, 'after his yes no round is launched without a later word: ' + r.stderr[-200:])
    # 18 Dec 2026: his yes decides only the kinds that had reached the limit; the viewer test (0 rounds) of the same section still runs
    r = T.rv('launch', 'viewer', 'content/x', '--draft', '5'); ok(r.returncode == 0, 'after his yes on the cold rounds, the viewer test (no round yet) still launches: rc %s %s' % (r.returncode, r.stderr[-200:]))
    r = launch('--relaunch'); ok(r.returncode == 3, 'a viewer round after his yes does not reopen the cold review: rc %s' % r.returncode)
    # his no: ONE more round, then a new word
    r = ap('--words', 'TEST ONLY not Albert: redo it', '--no'); ok(r.returncode == 0, 'record no: ' + r.stderr[-150:]); T.commit('no')
    r = launch('--relaunch'); ok(r.returncode == 0, 'one more round after his no: ' + r.stderr[-200:])
    drop_report(); r = launch('--relaunch'); ok(r.returncode == 3, 'a second round after a no, with no new word, is refused: rc %s' % r.returncode)
    r = ap('--words', 'TEST ONLY not Albert: and once more', '--no'); T.commit('no 2')
    r = launch('--relaunch'); ok(r.returncode == 0, 'a new no allows one more: ' + r.stderr[-200:])
finally: T.cleanup()

# ---- Part B: the engine
d = fx.make_repo('video/second')
try:
    SEC = 'content/' + fx.SECOND
    rows = ''.join(f'2026-12-14,{fx.SECOND},,,,,,,,cold,d{i},{i},80,FIX FIRST,3,,,\n' for i in (1, 2, 3))
    with open(d / 'evals/gate_log.csv', 'a') as fh: fh.write(rows)
    nx = fx.engine(d, 'next').stdout
    ok('Prepare this for Albert' in nx, 'at the limit with no word the next step is ASK: ' + nx[:300])
    r = fx.approve(d, 'ask', SEC, '--box', 'then Albert decides', '--question', 'Do you accept the script as it stands?'); ok(r.returncode == 0, 'approve.py ask works on the rounds box: ' + r.stderr[-200:])
    v = json.loads(fx.py(d, "import engine, json; v = engine.video_state(engine.CONTENT / '" + fx.SECOND + "'); print(json.dumps(dict(who=v['who'], stage=v['stage'])))").stdout)
    ok(v['who'] == 'Albert' and v['stage'].startswith('4.'), f'once asked the step is WAIT (who Albert): {v}')
    fx.edit(d, SEC + '/status.md', '(asked', '**Albert (' + fx.day(0) + '):** "TEST ONLY not Albert: typed by hand" (asked')
    r = fx.engine(d, 'check', '--json'); j = json.loads(r.stdout)
    hand = [i for i in j['items'] if i['code'] == 'typed-by-hand' and i['video'] == fx.SECOND]
    ok(r.returncode == 1 and hand and not hand[0]['listed'], f'a hand-typed form on the rounds box is a STOP, not listed, exit 1: rc {r.returncode} {hand}')
    v = json.loads(fx.py(d, "import engine, json; v = engine.video_state(engine.CONTENT / '" + fx.SECOND + "'); print(json.dumps(dict(who=v['who'], blocked=v['decisions']['4']['blocked'])))").stdout)
    ok(v['blocked'], f'a hand-typed word does not lift the block: {v}')
finally: fx.cleanup(d)
if bad: print('gate decision test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('gate decision test: all good')
