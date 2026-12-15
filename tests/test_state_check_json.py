"""`engine.py check --json` follows contract C1, and ONE function (engine.moves) says which video may move (round 2, findings 2-6; the legacy-exception list is gone).
Exit codes: 0 no STOP; 3 every STOP is listed (an OPEN ask names that video AND its `covers` phrase is in that box); 1 a STOP that is not listed; 2 the engine could not read a file.
A held video is offered nowhere: not in `next`, `show`, "CAN RUN WITHOUT ALBERT", its session file or `brief`; another video is not held by it.
Run: python3 tests/test_state_check_json.py"""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import state_fixture as fx
fails = []
KEYS = {'level', 'code', 'video', 'box', 'message', 'listed', 'ask'}


def cj(d):
    r = fx.engine(d, 'check', '--json')
    try: j = json.loads(r.stdout)
    except ValueError: fails.append(f'check --json did not print JSON: {r.stdout[:100]!r} {r.stderr[-150:]!r}'); return r, {}
    if j.get('exit_code') != r.returncode: fails.append(f'the process exit code {r.returncode} is not the JSON exit_code {j.get("exit_code")}')
    return r, j


d = fx.make_repo('video/pilot')
try:
    # --- the pilot's ticked box has no words: a STOP on the pilot, listed through its ask; exit 3
    r, j = cj(d)
    stops = [i for i in j.get('items', []) if i['level'] == 'STOP']
    if r.returncode != 3 or len(stops) != 1: fails.append(f'expected exit 3 and one STOP, got rc {r.returncode} and {len(stops)} STOP')
    for i in j.get('items', []):
        if set(i) != KEYS: fails.append(f'item fields are {sorted(i)}, not {sorted(KEYS)}')
        if len(i['box']) > 80: fails.append('box is longer than 80 characters')
    if stops and not (stops[0]['code'] == 'approval-without-words' and stops[0]['video'] == fx.PILOT and stops[0]['listed'] is True and stops[0]['ask'] == 'pilot-words' and stops[0]['box'].startswith('v5 opening test approved')):
        fails.append(f'the pilot STOP is not described as the contract says: {stops[0]}')
    if not isinstance(j.get('stop'), int) or not isinstance(j.get('warn'), int) or j.get('stop') != 1: fails.append('stop / warn counts are wrong')
    # --- nothing legacy is left
    if (d / 'ops/legacy_exceptions.yaml').exists() or 'load_legacy' in (d / 'scripts/engine.py').read_text(): fails.append('the legacy-exception mechanism is still there')
    # --- ONE answer to "may this video move": the pilot is held everywhere, the second video is not
    nx = fx.engine(d, 'next', '--json')
    try: nj = json.loads(nx.stdout)
    except ValueError: nj = {}; fails.append(f'engine next --json is not JSON (rc {nx.returncode}): {nx.stderr[-200:]}')
    if nj and (nj['next'].get('action') != 'work' or nj['next'].get('folder') != fx.SECOND): fails.append(f"next offers {nj['next']} (the second video's work was expected; the pilot is held)")
    nxt_text = fx.engine(d, 'next').stdout
    if 'render_video.py' in nxt_text.split('WAITING ON ALBERT')[0]: fails.append("next offers the held pilot's step")
    sh = fx.state(d, 'show').stdout
    pl = [l for l in sh.splitlines() if l.startswith('- pilot:')]
    if not pl or 'HELD' not in pl[0]: fails.append(f'show does not say the pilot is held: {pl}')
    if 'render_video.py' in sh: fails.append("show offers the held pilot's step (render_video.py)")
    can = sh.split('CAN RUN WITHOUT ALBERT')[1].split('OTHER LIVE')[0] if 'CAN RUN WITHOUT ALBERT' in sh else ''
    if 'second' not in can or 'pilot' in can: fails.append(f'CAN RUN WITHOUT ALBERT is wrong: {can[:200]!r}')
    fx.state(d, 'objective', 'build a faceless YouTube channel business', '--task', 'fixture'); fx.state(d, 'write')
    sess = (d / 'sessions/active/video-pilot.md').read_text()
    if 'Status: blocked' not in sess or 'HELD by a STOP' not in sess.split('## Next step')[1].split('##')[0] or 'render_video.py' in sess.split('## Next step')[1].split('## ')[0]: fails.append("the pilot's own session file offers its step or does not say HELD")
    b = fx.engine(d, 'brief')
    if b.returncode or fx.SECOND not in b.stdout or fx.PILOT in b.stdout.split('\n')[0]: fails.append(f'brief with no folder did not brief the second video: {b.stdout[:120]!r}')
    bp = fx.engine(d, 'brief', 'pilot')
    if bp.returncode != 1 or '## HELD' not in bp.stdout or '## The step' in bp.stdout: fails.append('brief of the held pilot did not say HELD (or printed a step)')
    if len(b.stdout.split()) > 800 or 'none yet' not in b.stdout: fails.append('brief is over 800 words or does not say "none yet" for the missing handoff note')
    # --- a STOP on the pilot does not stop a new video from starting
    s = fx.engine(d, 'start', '3', '--date', '2026-12-15')
    if s.returncode: fails.append('start of another video refused because of a STOP on the pilot: ' + (s.stdout + s.stderr)[-200:])
    fx.run(['git', 'checkout', '-q', '--', '.'], d); fx.run(['git', 'clean', '-fdq'], d)
finally:
    fx.cleanup(d)

# --- the pilot alone: nothing is offered
d = fx.make_repo('video/pilot', second=False)
try:
    nx = fx.engine(d, 'next', '--json')
    try: act = json.loads(nx.stdout)['next']['action']
    except Exception: act = '?'
    if act != 'ask' and act != 'wait': fails.append(f'with only the held pilot, next offers {act!r} (wait, or ask which topic comes next, were expected)')
    if 'render_video.py' in nx.stdout.split('"queue_albert"')[0]: fails.append("next --json offers the held pilot's step")
    if fx.engine(d, 'brief').returncode != 1: fails.append('brief with no folder briefed a held video')
finally:
    fx.cleanup(d)

# --- a forged tick on another box, with an open ask for the same video that does NOT cover that box: exit 1
d = fx.make_repo('video/second')
try:
    fx.edit(d, 'content/' + fx.SECOND + '/status.md', '## 5. Lines (gate 5)', '## 4c. Pictures plan\n- [x] **Albert said yes** to the picture plan (date)\n\n## 5. Lines (gate 5)')
    r, j = cj(d)
    forged = [i for i in j.get('items', []) if i['level'] == 'STOP' and i['video'] == fx.SECOND]
    if r.returncode != 1 or not forged or forged[0]['listed']: fails.append(f'a forged tick on a box no ask covers must exit 1 (the second video has another open ask): rc {r.returncode}, {forged}')
    # the pilot's ask closed (answered): its STOP is no longer listed
    ay = (d / 'ops/asks.yaml').read_text()
    (d / 'ops/asks.yaml').write_text(ay.replace('status: "open"\n  blocks: "now"\n  default: "(ours) Say it again now in one line."', 'status: "answered"\n  answer: "TEST ONLY not Albert: yes"\n  blocks: "now"\n  default: "(ours) Say it again now in one line."'))
    fx.edit(d, 'content/' + fx.SECOND + '/status.md', '- [x] **Albert said yes** to the picture plan (date)', '- [ ] **Albert said yes** to the picture plan (date)')
    r, j = cj(d)
    pil = [i for i in j.get('items', []) if i['level'] == 'STOP' and i['video'] == fx.PILOT]
    if r.returncode != 1 or not pil or pil[0]['listed']: fails.append(f'with the pilot ask answered the STOP must not be listed (exit 1): rc {r.returncode}, {pil}')
    # words recorded in the one form: the STOP is gone, exit 0
    # first a word TYPED BY HAND (not in memory/APPROVALS.md): still a STOP, and a new one (G3), never listed
    fx.edit(d, 'content/' + fx.PILOT + '/status.md', 'approved by Albert 13 Dec 2026 04:17 ET (render/v5-opening-test.mp4)', f'approved by Albert 13 Dec 2026 04:17 ET **Albert ({fx.day(1)}):** "TEST ONLY not Albert: yes"')
    r, j = cj(d)
    hand = [i for i in j.get('items', []) if i['code'] == 'typed-by-hand']
    if r.returncode != 1 or not hand or hand[0]['listed']: fails.append(f'a word typed by hand must be a STOP that is not listed (exit 1): rc {r.returncode}, {hand}')
    fx.run(['git', 'checkout', '-q', '--', 'content'], d)
    ra = fx.approve(d, 'record', 'content/' + fx.PILOT, '--box', 'v5 opening test approved', '--words', 'TEST ONLY not Albert: yes', '--source', 'TEST ONLY fixture chat', '--date', fx.day(1))
    if ra.returncode: fails.append('approve.py record failed in the fixture: ' + ra.stderr[-200:])
    r, j = cj(d)
    if r.returncode != 0 or j.get('stop') != 0: fails.append(f'with his words recorded there must be no STOP (exit 0): rc {r.returncode}, stop {j.get("stop")}')
    # an unreadable status page: exit 2, the reason on stderr
    (d / 'content' / fx.SECOND / 'status.md').write_bytes(b'\xff\xfe\x00## 1. x\n- [ ] y\n')
    r, j = cj(d)
    if r.returncode != 2 or not r.stderr.strip(): fails.append(f'an unreadable status page must exit 2 with the reason on stderr: rc {r.returncode}, stderr {r.stderr[-100:]!r}')
    if j.get('exit_code') != 2: fails.append('the JSON of a failed check must say exit_code 2')
    fx.run(['git', 'checkout', '-q', '--', '.'], d)
    (d / 'ops/asks.yaml').write_text('- id: "x"\n  ask: "a"\n')       # an unreadable ask file is a failure of the engine too
    if fx.engine(d, 'check', '--json').returncode != 2: fails.append('an ask file with missing fields must exit 2')
finally:
    fx.cleanup(d)
# --- G2: a hand tick on a box an open ask COVERS but that only waits for his yes or no (no `stop:` field) must exit 1; the pilot ask carries the field and still lists its own STOP
d = fx.make_repo('video/second')
try:
    fx.edit(d, 'content/' + fx.SECOND + '/status.md', '- [ ] **Albert approved the opening**', '- [x] **Albert approved the opening**')
    r, j = cj(d)
    forged = [i for i in j.get('items', []) if i['level'] == 'STOP' and i['video'] == fx.SECOND]
    if r.returncode != 1 or not forged or forged[0]['listed']: fails.append(f'G2: a hand tick on the opening box (an open ask only waits for his yes) must exit 1, not 3: rc {r.returncode}, {forged}')
    pil = [i for i in j.get('items', []) if i['level'] == 'STOP' and i['video'] == fx.PILOT]
    if not pil or not pil[0]['listed'] or pil[0]['ask'] != 'pilot-words': fails.append(f'G2: the pilot STOP must stay listed through the ask that carries stop: approval-without-words: {pil}')
finally:
    fx.cleanup(d)
fx.report('state check json test', fails)
