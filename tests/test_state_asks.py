"""Albert's queue and the legacy exception (setup review, 14 Dec 2026; the pilot's opening box has no recorded words and blocked `engine.py start`).
Run: python3 tests/test_state_asks.py   (also with TZ=UTC)"""
import datetime, importlib.util, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import state_fixture as fx
sys.path.insert(0, str(ROOT / 'scripts'))
import engine
fails = []
asks = engine.load_asks()
if len(asks) < 15: fails.append(f'only {len(asks)} asks seeded')
ids = [a['id'] for a in asks]
if len(ids) != len(set(ids)): fails.append('repeated ask id')
for need in ('nvidia-opening-v4', 'joined-voice-standard', 'pilot-opening-words', 'create-channel', 'rotate-two-keys', 'script-gate4-rounds', 'voice-round-cost', 'end-card-next-video',
             'name-pronunciation', 'structure-study-continue', 'music', 'gate-order-wording', 'logos-policy', 'economy-news-lane', 'audience-definition', 'narrower-hf-token', 'deny-rules-settings',
             'outside-ai-script-lines', 'bundle-private-detail'):
    if need not in ids: fails.append(f'ask {need} missing')
try:
    import yaml      # a real YAML reader reads the file the same way as our small reader
    ya = yaml.safe_load((ROOT / 'ops/asks.yaml').read_text())
    for a, b in zip(asks, ya):
        if a['id'] != b['id'] or a['ask'] != b['ask']: fails.append(f"YAML reader disagrees on {a['id']}")
    if len(ya) != len(asks): fails.append('YAML reader finds another number of asks')
except ImportError: pass
snap = engine.snapshot()
q = snap['queue_albert']
dates = [x['since'] for x in q if x['since']]
if dates != sorted(dates): fails.append('the queue is not oldest first')
if not any(x['id'] == 'nvidia-opening-v4' for x in q): fails.append('open ask missing from the queue')
board = engine.render_board(snap)
if 'Waiting on Albert now' not in board or 'pilot-opening-words' not in board or 'Legacy exceptions' not in board: fails.append('board lacks the asks or the legacy exception')
if len([l for l in board.splitlines() if 'Albert approved the opening' in l]) > 1: fails.append('one approval shown twice on the board')
if re.search(r'\d+ days?\]', board): fails.append('the board counts days (it must print the date asked and stay the same all day)')
# no STOP on the real repo any more (the pilot box no longer blocks everything)
stops = [m for l, m, _ in engine.brakes(snap)[0] if l == 'STOP']
if stops: fails.append(f'STOP brakes on the repo: {stops[:1]}')
if not any('legacy exception pilot-opening-v5' in m for l, m, _ in engine.brakes(snap)[0] if l == 'WARN'): fails.append('the legacy exception is not warned about')
# fixture: no exception -> STOP (and the board shows the STOP); answered ask -> STOP; missing ask -> STOP
d = fx.make_repo()
try:
    leg = d / 'ops/legacy_exceptions.yaml'
    text = leg.read_text()
    def stops_in(d):
        r = fx.run([sys.executable, 'scripts/engine.py', 'check'], d); return r.returncode, r.stdout
    rc, out = stops_in(d)
    if rc != 0: fails.append('fixture: engine check fails with the exception in place: ' + out[-300:])
    leg.write_text('# none\n')
    rc, out = stops_in(d)
    if rc not in (1, 3) or 'approval ticked without Albert' not in out: fails.append('without the exception the pilot box must STOP')
    b = fx.run([sys.executable, 'scripts/engine.py', 'board'], d).stdout
    if 'STOP brakes on now' not in b: fails.append('the board does not show a STOP brake')
    nx = fx.run([sys.executable, 'scripts/engine.py', 'next'], d).stdout
    if 'STOP' not in nx: fails.append('next does not show a STOP')
    # the STOP holds the pilot only: `next` still offers other work, `start` works for another topic, and `check` says the STOP is already waiting on Albert
    if 'NEXT: WAIT' in nx: fails.append('a STOP on the pilot made next say WAIT for everything')
    rj = fx.run([sys.executable, 'scripts/engine.py', 'check', '--json'], d)
    cj = json.loads(rj.stdout)
    if rj.returncode != 3 or cj['exit_code'] != 3 or not any(i['listed'] and i['level'] == 'STOP' for i in cj['items']): fails.append(f'check --json: a STOP already waiting on Albert must exit 3: rc {rj.returncode}')
    rs = fx.run([sys.executable, 'scripts/engine.py', 'start', '31', '--date', '2026-12-15'], d)
    if rs.returncode: fails.append('start of another video refused because of a STOP on the pilot: ' + (rs.stdout + rs.stderr)[-200:])
    br = fx.run([sys.executable, 'scripts/engine.py', 'brief', 'nvidia-jensen-huang'], d)
    if br.returncode or 'Read first' not in br.stdout or 'Brakes on this video' not in br.stdout: fails.append('engine brief did not print a brief')
    a0 = d / 'ops/asks.yaml'; a0t = a0.read_text()
    a0.write_text(a0t.replace('video: "2026-12-12-buffett-real-engine"\n', ''))      # no open ask names the pilot now
    if fx.run([sys.executable, 'scripts/engine.py', 'check', '--json'], d).returncode != 1: fails.append('a STOP nobody is waiting on must exit 1')
    a0.write_text(a0t)
    leg.write_text(text)
    a = d / 'ops/asks.yaml'; at = a.read_text()
    def answered(text, aid):       # the block of one ask with status answered and his words
        blocks = text.split('\n- id:'); out = []
        for b in blocks:
            if b.lstrip().startswith(f'"{aid}"') or b.lstrip().startswith(aid):
                b = re.sub(r'  status: "?open"?', '  status: "answered"\n  answer: "yes, approved"', b)
            out.append(b)
        return '\n- id:'.join(out)
    a.write_text(answered(at, 'pilot-opening-words'))
    rc, out = stops_in(d)
    if rc not in (1, 3) or 'has answered ask' not in out: fails.append('an answered ask must turn the exception into a STOP until his words are in the box: ' + out[-200:])
    a.write_text(at.replace('- id: "pilot-opening-words"', '- id: "someone-else"', 1))
    rc, out = stops_in(d)
    if rc not in (1, 3) or 'not in ops/asks.yaml' not in out: fails.append('an exception naming a missing ask must STOP')
    a.write_text(at)
    # two open boxes for one approval: warned, listed once
    v = d / 'content/2026-12-14-nvidia-jensen-huang/status.md'
    t = v.read_text()
    rc, out = stops_in(d)
    if 'two open boxes ask for the same approval' not in out and 'Albert approved the opening' in t.split('## 8.')[-1]: fails.append('the duplicate approval was not warned about')
    a.write_text(answered(at, 'music'))
    nx = fx.run([sys.executable, 'scripts/engine.py', 'next'], d).stdout
    if '(music)' in nx: fails.append('an answered ask is still in the queue')
    # an ask with a missing field is refused with a one-line message
    a.write_text(at + '\n- id: bad\n  ask: "x"\n  since: 2026-12-14\n  status: open\n')
    r = fx.run([sys.executable, 'scripts/engine.py', 'check'], d)
    if r.returncode == 0 or 'has no why' not in (r.stdout + r.stderr): fails.append('an ask without a field was accepted')
finally:
    fx.cleanup(d)
# his word is compared with US Eastern today, not the machine's UTC day (review 02 finding 13), also when the machine runs on UTC
import clock
real = clock.now
clock.now = lambda: datetime.datetime(2026, 12, 14, 22, 30, tzinfo=clock.TZ)       # 22:30 ET on the 14th = 03:30 UTC on the 15th
try:
    if not engine.albert_word('**Albert (14 Dec 2026):** "yes"'): fails.append('his word dated 14 Dec was refused at 22:30 ET on 14 Dec')
    if engine.albert_word('**Albert (15 Dec 2026):** "yes"'): fails.append('a word dated tomorrow (ET) was accepted')
finally:
    clock.now = real
src = (ROOT / 'scripts/engine.py').read_text()
if 'datetime.date.today()' in src or 'datetime.now(' in src.replace('datetime.datetime.now(TZ)', ''): fails.append('engine.py still reads the machine clock')
print('\n'.join(fails) if fails else 'state asks test: all good'); sys.exit(1 if fails else 0)
