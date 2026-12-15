"""Albert's queue (round 2: asks only, no legacy exception; contract C1, C7).
Real ops/asks.yaml is checked for shape only (counts, ids, words); behaviour is tested on the scratch repo.
Run: python3 tests/test_state_asks.py   (also with TZ=UTC)"""
import datetime, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import state_fixture as fx
sys.path.insert(0, str(ROOT / 'scripts'))
import engine
fails = []
asks = engine.load_asks()
ids = [a['id'] for a in asks]
if len(ids) != len(set(ids)): fails.append('repeated ask id')
if len(asks) < 15: fails.append(f'only {len(asks)} asks')
# An "asked" date is a claim that the question really went to Albert. No pin on today's list (it changes every time he is asked):
# the date must be a real day, not before "raised", not in the future, and where the covered status box carries its own
# "(asked D Mon YYYY)" note the two dates must agree (15 Dec 2026: the first version pinned three ids and broke on the next true ask).
import datetime as _dt
sys.path.insert(0, str(ROOT / 'scripts'))
import clock as _clock
_MON = {m: i + 1 for i, m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
def _day(s):
    try: return _dt.date.fromisoformat(str(s))
    except ValueError: return None
for a in asks:
    if not a.get('asked'): continue
    d = _day(a['asked'])
    if d is None: fails.append(f"{a['id']}: asked {a['asked']!r} is not a date"); continue
    if d > _clock.today(): fails.append(f"{a['id']}: asked {a['asked']} is in the future")
    r = _day(a.get('raised', ''))
    if r and d < r: fails.append(f"{a['id']}: asked {a['asked']} is before raised {a['raised']}")
    if a.get('video') and a.get('covers'):
        page = ROOT / 'content' / a['video'] / 'status.md'
        boxes = [ln for ln in (page.read_text().splitlines() if page.exists() else []) if ln.lstrip().startswith('- [') and a['covers'] in ln]
        for ln in boxes:
            m = re.search(r'\(asked (\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4})', ln)
            if m and _dt.date(int(m.group(3)), _MON[m.group(2)], int(m.group(1))) != d:
                fails.append(f"{a['id']}: asked {a['asked']} but its status box says (asked {m.group(1)} {m.group(2)} {m.group(3)})")
for a in asks:
    if a['blocks'] not in engine.BLOCKS: fails.append(f"{a['id']}: blocks {a['blocks']!r}")
    if '(ours)' not in a['default']: fails.append(f"{a['id']}: the default is not marked (ours)")
    if a['source'].startswith('/tmp') or '/tmp/' in a['source']: fails.append(f"{a['id']}: source is a /tmp path")
    else:
        for part in a['source'].split(';'):
            if not (ROOT / part.strip().split(' ')[0]).exists(): fails.append(f"{a['id']}: source {part.strip()} is not in the repo")
    if re.search(r'\b(PR|CI|merge|branch|worktree)\b', a['ask']): fails.append(f"{a['id']}: a git word in the question (Albert does not use them)")
    if a.get('asked') and not a.get('raised'): fails.append(f"{a['id']}: asked without raised")
if (ROOT / 'ops/legacy_exceptions.yaml').exists(): fails.append('ops/legacy_exceptions.yaml still exists (the legacy mechanism is removed)')
if 'LEGACY' in (ROOT / 'scripts/engine.py').read_text(): fails.append('engine.py still mentions LEGACY')

d = fx.make_repo('fix2/x')
try:
    def chk(): r = fx.engine(d, 'check', '--json'); return r.returncode, (json.loads(r.stdout) if r.stdout.strip().startswith('{') else {}), r.stderr
    rc, cj, _ = chk()
    stops = [i for i in cj['items'] if i['level'] == 'STOP']
    if rc != 3 or len(stops) != 1 or not stops[0]['listed'] or stops[0]['video'] != fx.PILOT: fails.append(f'the pilot STOP should be listed through its ask (exit 3): {rc} {stops}')
    # remove the ask's video: the STOP is no longer listed -> exit 1
    a = d / 'ops/asks.yaml'; at = a.read_text()
    a.write_text(at.replace('  video: "2026-12-12-pilot"\n', ''))
    if chk()[0] != 1: fails.append('a STOP nobody waits on must exit 1')
    # the covers phrase must be in THIS box: another phrase does not list it
    a.write_text(at.replace('covers: "v5 opening test approved by Albert 13 Dec 2026"', 'covers: "some other box"'))
    if chk()[0] != 1: fails.append('an ask whose covers phrase is not in the box listed the STOP')
    a.write_text(at)
    # an answered ask no longer lists
    a.write_text(at.replace('status: "open"', 'status: "answered"\n  answer: "TEST ONLY not Albert: yes"', 1))
    if chk()[0] != 1: fails.append('an answered ask still lists the STOP')
    a.write_text(at)
    # the STOP holds the pilot only: next offers other work; the second video can still move
    nx = fx.engine(d, 'next').stdout
    if 'NEXT: WAIT' in nx: fails.append('a STOP on the pilot made next say WAIT for everything')
    # asks loader refusals (exit 2, reason on stderr)
    for name, bad, want in (('repeated id', at + '\n' + at.split('\n\n')[0] + '\n', 'repeated'), ('bad blocks', at.replace('blocks: "later"', 'blocks: "sometime"'), 'blocks'),
                            ('tmp source', at.replace('source: "channel/LAUNCH.md"', 'source: "/tmp/x.md"', 1), 'source'), ('default not ours', at.replace('(ours) None.', 'None.'), '(ours)')):
        a.write_text(bad)
        r = fx.engine(d, 'check', '--json')
        if r.returncode != 2 or want not in r.stderr: fails.append(f'{name}: expected exit 2 naming {want!r}, got {r.returncode} {r.stderr[-150:]}')
    a.write_text(at)
    # order: blocks now first, oldest first; asked before not-asked on the same date
    r = fx.py(d, 'import engine, json; print(json.dumps([[x["id"], x["blocks"], str(x["since"])] for x in engine.albert_queue([])]))')
    got = json.loads(r.stdout) if r.returncode == 0 else []
    if [g[0] for g in got] != ['pilot-words', 'second-opening', 'music', 'channel-name'] and [g[0] for g in got[:2]] != ['pilot-words', 'second-opening']: fails.append(f'queue order wrong: {got} {r.stderr[-200:]}')
    if [g[1] for g in got] != sorted([g[1] for g in got], key=engine.BLOCKS.index): fails.append(f'queue not grouped by blocks: {got}')
    sh = fx.state(d, 'show').stdout
    if sh.find('pilot-words') > -1 and sh.find('channel-name') > -1 and sh.find('pilot-words') > sh.find('channel-name'): fails.append('show lists a later ask before a now ask')
finally:
    fx.cleanup(d)
# his word is compared with US Eastern today, not the machine's UTC day
import clock
real = clock.now
clock.now = lambda: datetime.datetime(2026, 12, 14, 22, 30, tzinfo=clock.TZ)
try:
    if not engine.albert_word('**Albert (14 Dec 2026):** "yes"'): fails.append('his word dated 14 Dec was refused at 22:30 ET on 14 Dec')
    if engine.albert_word('**Albert (15 Dec 2026):** "yes"'): fails.append('a word dated tomorrow (ET) was accepted')
finally:
    clock.now = real
src = (ROOT / 'scripts/engine.py').read_text()
if 'datetime.date.today()' in src or 'datetime.now(' in src.replace('datetime.datetime.now(TZ)', ''): fails.append('engine.py still reads the machine clock')
fx.report('state asks test', fails)
