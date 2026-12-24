"""The project manager's tool (scripts/pm.py, 17 Dec 2026): each REAL condition makes `check` fail, a clean state passes, WARN never fails.
Fixtures only: plain data and a fake git, so no real ask, branch or spend can turn this red or green. The tool must also write no tracked file (C9).
PM_PATH=<file> runs the same tests against another copy of pm.py (how the 'fails without its code' proof is made: remove a clause, run, restore).
Run: python3 tests/test_pm.py   (exit 1 on a failure)"""
import contextlib, datetime as dt, importlib.util, io, os, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
spec = importlib.util.spec_from_file_location('pm_under_test', os.environ.get('PM_PATH', str(ROOT / 'scripts/pm.py')))
pm = importlib.util.module_from_spec(spec); spec.loader.exec_module(pm)
fails = []
def ok(c, m):
    if not c: fails.append(m)
T = dt.date(2026, 12, 17)
D = lambda n: T - dt.timedelta(days=n)
ASK = lambda i, **k: dict(dict(id=i, ask=f'question {i}?', since=D(1), asked=D(1), raised=D(1), blocks='later', status='open', video='', covers=''), **k)

def clean():
    d = dict(today=T, settings=dict(wip_limit=2, start_without_asking=False), wip=1, queue=[dict(id=5, title='Five', pillar='A', status='Idea')],
             videos=[dict(folder='2026-12-14-x', spent=1.0, open=3)], brakes=[], inbox_overdue=[], inbox_soon=[], branches=[], branches_note='',
             month='2026-12', month_spent=3.0, month_budget=40, video_budget=5, local_only={}, state_problems=[])
    d['hygiene'] = pm.ask_hygiene([ASK('a1')], {}, T)
    return d
def codes(d, level=None): return [c for l, c, _ in pm.findings(d) if level in (None, l)]

# clean passes
ok(codes(clean(), 'REAL') == [], f'clean state shows REAL findings: {codes(clean())}')

# each REAL condition
d = clean(); d['hygiene'] = pm.ask_hygiene([ASK('a1', video='v', covers='opening approved')], {'v': [dict(state='done', text='opening approved **Albert (16 Dec 2026):** "yes"', recorded=True)]}, T)
ok('ask-answered-still-open' in codes(d, 'REAL'), 'answered-but-open ask is not REAL')
d = clean(); d['hygiene'] = pm.ask_hygiene([ASK('a1', video='v', covers='opening approved')], {'v': [dict(state='done', text='opening approved', recorded=False)]}, T)
ok('ask-answered-still-open' not in codes(d), 'a box ticked with no recorded word was counted as answered')
d = clean(); d['hygiene'] = pm.ask_hygiene([ASK('a1', video='v', covers='opening approved')], {'v': [dict(state='open', text='opening approved', recorded=False)]}, T)
ok('ask-answered-still-open' not in codes(d), 'an open box was counted as answered')
d = clean(); d['hygiene'] = pm.ask_hygiene([ASK('a1', video='v', covers='then Albert decides', stop='status-behind-the-work')], {'v': [dict(state='done', text='at most 3 rounds, then Albert decides **Albert (18 Dec 2026):** "yes"', recorded=True)]}, T)
ok('ask-answered-still-open' not in codes(d), 'an ask with stop: (a rounds box opened again by the round limit) was counted as answered (19 Dec 2026)')
d = clean(); d['brakes'] = [dict(level='STOP', code='wip-limit', message='3 in production', ask='', listed=False)]
ok('engine-stop-unlisted' in codes(d, 'REAL'), 'an unlisted STOP is not REAL')
d = clean(); d['brakes'] = [dict(level='STOP', code='approval-without-words', message='x', ask='a1', listed=True)]
ok('engine-stop-unlisted' not in codes(d) and 'engine-stop-listed' in codes(d, 'WARN'), 'a listed STOP must be WARN only')
d = clean(); d['inbox_overdue'] = [dict(id='i001', agent='coach', due='2026-12-10', suggestion='do it')]
ok('inbox-overdue' in codes(d, 'REAL'), 'an overdue INBOX row is not REAL')
d = clean(); d['branches'] = [('origin/video/old', 8)]
ok('branch-stale' in codes(d, 'REAL'), 'a branch unmerged for 8 days is not REAL')
d = clean(); d['branches'] = [('origin/video/new', 7)]
ok('branch-stale' not in codes(d) and 'branch-old' in codes(d, 'WARN'), 'a 7-day branch must be WARN only (REAL is over 7)')
d = clean(); d['branches'] = [('origin/video/new', 1)]
ok(codes(d) == [], 'a 1-day branch must show nothing')
# budgets are the ENGINE's brakes (pm.py keeps no copy): an unlisted month-budget STOP is REAL, one listed by an open ask `stop: "month-budget"` is WARN only
import engine
it = dict(level='STOP', code='month-budget', video='', box='', message='$41 logged')
ok(engine.listed_ask(it, [dict(id='b1', status='open', stop='month-budget')]) == 'b1', 'engine: an open ask with stop month-budget must list the STOP')
ok(engine.listed_ask(it, [dict(id='b1', status='answered', stop='month-budget')]) == '', 'engine: an answered ask must not list it')
ok(engine.listed_ask(it, [dict(id='b1', status='open', stop='wip-limit')]) == '', 'engine: another stop code must not list it')
ok(engine.listed_ask(it, [dict(id='b1', status='open')]) == '', 'engine: an ask with no stop key must not list it')
iv = dict(level='STOP', code='video-budget', video='v-x', box='', message='over')
ok(engine.listed_ask(iv, [dict(id='b2', status='open', stop='video-budget', video='v-x')]) == 'b2' and engine.listed_ask(iv, [dict(id='b2', status='open', stop='video-budget', video='other')]) == '', 'engine: a video-budget ask lists only its own video')
d = clean(); d['brakes'] = [dict(level='STOP', code='month-budget', message='$41', ask='', listed=False)]
ok('engine-stop-unlisted' in codes(d, 'REAL'), 'an unlisted month-budget STOP is not REAL')
d['brakes'][0].update(ask='b1', listed=True); ok(codes(d, 'REAL') == [], 'a month-budget STOP that Albert has been asked about must not make check fail')

# WARN never fails check
d = clean(); d['hygiene'] = pm.ask_hygiene([ASK('a1', since=D(9), asked=D(9), blocks='now'), ASK('a2', blocks='now', asked=None, raised=D(1), since=D(1)), ASK('a3', ask='question a1?')], {}, T)
ok({'ask-stale', 'ask-never-asked', 'ask-duplicate'} <= set(codes(d, 'WARN')), f'hygiene WARNs missing: {codes(d)}')
d['local_only'] = {'v': ['final/x.mp4']}; d['state_problems'] = ['sessions/active/b.md']; d['inbox_soon'] = [dict(id='i2')]; d['videos'][0]['spent'] = 6.0
ok({'media-local-only', 'state-stale', 'inbox-due-soon'} <= set(codes(d, 'WARN')), f'WARNs missing: {codes(d)}')
ok(codes(d, 'REAL') == [], 'a WARN made a REAL')

# hygiene: two asks with the same video and covers phrase are duplicates; asks with no covers are not
h = pm.ask_hygiene([ASK('a', video='v', covers='x'), ASK('b', video='v', covers='x', ask='other?')], {}, T)
ok(h['duplicates'] and h['duplicates'][0][0] == 'b', 'same video+covers not seen as duplicate')
h = pm.ask_hygiene([ASK('a', video='v', ask='one?'), ASK('b', video='v', ask='two?')], {}, T)
ok(not h['duplicates'], 'two asks about one video with no covers were called duplicates')

# branches from a fake git
def fake_git(refs, heads, fail=()):
    def run(*a, cwd=None):
        if a[0] in fail: return None
        if a[0] == 'ls-remote': return ''.join(f'abc\trefs/heads/{h}\n' for h in heads)
        if a[0] == 'for-each-ref' and '--no-merged' in a: return refs
        if a[0] == 'for-each-ref': return '\n'.join(l.split(' ')[0] for l in refs.splitlines()) + '\n'
        return ''
    return run
refs = f'origin/HEAD 1\norigin/main 1\norigin/video/a {int(dt.datetime(2026,12,5,12,tzinfo=dt.timezone.utc).timestamp())}\n'
br, note = pm.unmerged_branches(T, fake_git(refs, ['main', 'video/a']))
ok(note == '' and [n for n, _ in br] == ['origin/video/a'] and br[0][1] == 12, f'unmerged_branches (all fetched): {br} {note}')
br, note = pm.unmerged_branches(T, fake_git(refs, ['main', 'video/a', 'wip/b', 'study']))
ok('2 origin branch(es) not fetched' in note and 'wip/b' in note and 'report --fetch' in note, f'unfetched origin heads must be named, not "none": {note!r}')
d = clean(); d['branches_note'] = note; ok('branches-unknown' in codes(d, 'WARN'), 'unfetched note not shown as a finding')
br, note = pm.unmerged_branches(T, fake_git(refs, ['main', 'video/a'], fail=('ls-remote',)))
ok('could not be listed' in note, f'a failed ls-remote must say so: {note!r}')
br, note = pm.unmerged_branches(T, fake_git(refs, ['main', 'video/a']), fetch_failed=True)
ok('fetch failed' in note, f'a failed fetch must be in the note: {note!r}')
br, note = pm.unmerged_branches(T, lambda *a: None)
ok(br == [] and 'unknown' in note, 'an unreadable remote must say so, not say "none"')
d = clean(); d['branches_note'] = note
ok('branches-unknown' in codes(d, 'WARN'), 'unknown branches not shown')

# work copies with uncommitted files
import tempfile
wt = tempfile.mkdtemp()
def wt_git(*a, cwd=None):
    if a[0] == 'worktree': return f'worktree {pm.ROOT}\nbranch refs/heads/main\n\nworktree {wt}\nbranch refs/heads/study\n\n'
    if a[0] == 'status': return ' M a\n?? b\n' if cwd == wt else ''
    return ''
ok(pm.worktrees(wt_git) == [(wt, 'study', 2)], f'worktrees: {pm.worktrees(wt_git)}')
d = clean(); d['worktrees'] = pm.worktrees(wt_git); ok('worktree-dirty' in codes(d, 'WARN') and codes(d, 'REAL') == [], 'a dirty work copy must be a WARN')
ok(pm.worktrees(lambda *a, cwd=None: None) == [], 'an unreadable worktree list must not crash')

# state tool crash is REAL; an unreadable status.md is a WARN that names it; one ask is counted as a duplicate once
d = clean(); d['state_error'] = 'state.py crashed (KeyError)'; ok('state-tool-crashed' in codes(d, 'REAL'), 'a state.py crash must be REAL')
d = clean(); d['state_problems'] = ['x.md']; ok('state-tool-crashed' not in codes(d) and 'state-stale' in codes(d, 'WARN'), 'stale state stays WARN')
d = clean(); d['unreadable'] = ['2026-12-14-x']; ok('status-unreadable' in codes(d, 'WARN') and '2026-12-14-x' in str(pm.findings(d)), 'an unreadable status.md must be a WARN naming it')
h = pm.ask_hygiene([ASK('a', video='v', covers='x', ask='same?'), ASK('b', video='v', covers='x', ask='same?')], {}, T)
ok(len(h['duplicates']) == 1, f"an ask matching on covers AND text must be listed once: {h['duplicates']}")
h = pm.ask_hygiene([ASK('a1', video='v', covers='opening')], {'v': [dict(state='done', text='opening', recorded=True)]}, T)
ok('approve.py close --ask a1 content/v' in h['answered_open'][0][1], 'the answered-ask line must print the command that can run: ' + str(h['answered_open']))

# the report stays phone-short with 200 stale asks (22 Dec 2026: one WARN line per ask made 144 lines). Fixture only; the engine's two reads are faked.
d = clean()
asks = [ASK(f'q{n:03d}', since=D(8 + n), asked=D(8 + n), blocks='now' if n % 2 else 'later') for n in range(200)] + [ASK(f'n{n}', blocks='now', asked=None) for n in range(20)]
d.update(asks=asks, hygiene=pm.ask_hygiene(asks, {}, T), snap={}, schedules=[], inbox_open=[],
         queue_albert=[dict(id=a['id'], video='', blocks=a['blocks'], since=a['since'], asked=a['asked']) for a in asks])
d['inbox_overdue'] = [dict(id=f'i{n}', agent='coach', due='2026-12-10', suggestion='do it') for n in range(12)]
d['videos'] = [dict(folder='2026-12-14-x', spent=1.0, open=3, stage='6. Pictures')]
real_moves, real_items = pm.engine.moves, pm.engine.brake_items
pm.engine.moves, pm.engine.brake_items = lambda snap, items=None: {'2026-12-14-x': dict(next='wait')}, lambda snap, today: ([],)
try: rep = pm.render_report(d).splitlines()
finally: pm.engine.moves, pm.engine.brake_items = real_moves, real_items
ok(len(rep) < 90, f'200 stale asks: the report is not phone-short ({len(rep)} lines)')
stale = [l for l in rep if l.startswith('- WARN ask-stale')]
ok(len(stale) == 1 and '200 items' in stale[0] and 'oldest: q199, q198, q197 ' in stale[0] and 'python3 scripts/state.py show' in stale[0] and 'python3 scripts/pm.py risks' in stale[0], f'stale asks not one summary line with the oldest ids: {stale[:3]}')
ok(sum(l.startswith('- WARN ask-never-asked') for l in rep) == 1, 'a flood of never-asked asks is not one line')
ok(all(any(l.startswith(f'- REAL inbox-overdue: i{n} ') for l in rep) for n in range(12)), 'REAL findings (more than the collapse limit) must each keep their own line')
ok(sum(c == 'ask-stale' for c in codes(d)) == 200, 'the full list (risks) must keep every stale ask')

# every section with a line per item is cut with a count, so the page stays short however much there is (24 Dec 2026: 39 unmerged branches turned every change
# request red). Each section alone with 60 items (30 videos), then all at once; the engine's two reads are faked.
import re
def page(**over):
    d = clean(); d.update(asks=[], hygiene=pm.ask_hygiene([], {}, T), snap={}, schedules=[], inbox_open=[], queue_albert=[], videos=[])
    d.update(over)
    real_moves, real_items = pm.engine.moves, pm.engine.brake_items
    pm.engine.moves, pm.engine.brake_items = lambda snap, items=None: {v['folder']: dict(next='wait') for v in d['videos']}, lambda snap, today: ([],)
    try: return pm.render_report(d).splitlines()
    finally: pm.engine.moves, pm.engine.brake_items = real_moves, real_items
def vid(n, **k): return dict(dict(folder=f'2026-12-14-v{n:02d}', spent=0, open=0, stage='6. Pictures'), **k)
SECTIONS = dict(      # name -> (facts with many items, how an item line looks, how many item lines there are, what the count line must say)
    branches=(dict(branches=[(f'origin/kept/b{n:02d}', 1) for n in range(60)]), r'- origin/kept/b\d+: 1d$', 60, 'unmerged branches: `python3 scripts/pm.py branches`'),
    production=(dict(videos=[vid(n, open=3) for n in range(30)]), r'- v\d+: 6\. Pictures \|', 30, 'videos: `python3 scripts/engine.py board`'),
    deadlines=(dict(videos=[vid(n, due='2026-12-20') for n in range(60)]), r'- v\d+: after-upload step due', 60, 'after-upload steps: `python3 scripts/engine.py board`'),
    schedules=(dict(schedules=[dict(job=f'job {n}', when='daily', off=False) for n in range(60)]), r'- on job \d+ \|', 60, 'jobs: ops/SCHEDULES.md'),
    spend=(dict(videos=[vid(n, spent=1 + n) for n in range(30)]), r'- v\d+: \$\d', 30, 'videos with spend: sessions/costs.csv'),
    risks=(dict(brakes=[dict(level='WARN', code=f'c{n:02d}', message='m', ask='', listed=False) for n in range(60)]), r'- WARN ', 60, 'WARN lines: `python3 scripts/pm.py risks`'))
everything = {}
for name, (facts, item, total, rest) in SECTIONS.items():
    rep = page(**facts)
    shown = sum(bool(re.match(item, l)) for l in rep)
    more = [l for l in rep if l.startswith('- ... and ') and l.endswith(rest)]
    ok(len(rep) < 90, f'{name}: {len(rep)} lines')
    ok(more == [f'- ... and {total - shown} more {rest}'], f'{name}: {shown} of {total} shown, count line: {more}')
    for k, v in facts.items(): everything[k] = everything.get(k, []) + v
rep = page(**everything)
ok(len(rep) < 90, f'every section full at once: {len(rep)} lines')
ok(sum(l.startswith('- ... and ') for l in rep) == 6, f"every full section says how many more: {[l for l in rep if l.startswith('- ... and ')]}")
rep = page(branches=[(f'origin/old/b{n:02d}', 30) for n in range(40)])      # REAL findings are never cut
ok(sum(l.startswith('- REAL branch-stale') for l in rep) == 40, 'a REAL finding was cut from the page')
ok(sum(not l.startswith('- REAL ') for l in rep) < 90, 'REAL lines apart, the page is not short')
_d = dict(clean(), branches=[(f'origin/kept/b{n:02d}', 1) for n in range(60)])      # nothing is lost: the full list is one command away
_real_gather, pm.gather, _o = pm.gather, lambda **k: _d, io.StringIO()
with contextlib.redirect_stdout(_o): _rc = pm.main(['branches'])
pm.gather = _real_gather
ok(_rc == 0 and sum(l.startswith('- origin/kept/') for l in _o.getvalue().splitlines()) == 60, f'pm.py branches does not list every branch: {_rc} {_o.getvalue()[:80]}')

# media.json
ok(pm.local_only_media(['final/a.mp4', 'voice/b.wav', 'voice/picks/c.wav'], ['final/a.mp4', 'voice/picks/']) == ['voice/b.wav'], 'local_only_media wrong')

# plan
d = clean(); p = pm.plan_lines(d)
ok(len(p) == 1 and 'Albert naming the topic' in p[0] and '#5' in p[0], f'plan: {p}')
d['settings'] = dict(wip_limit=1, start_without_asking=True); d['wip'] = 1
ok('free slot' in pm.plan_lines(d)[0], 'plan does not say a slot is needed')
d['wip'] = 0; ok('engine.py start 5' in pm.plan_lines(d)[0], 'a free first topic must name the start command')

# check exit code through main (gather faked)
pm.gather = lambda **k: clean()
_q = io.StringIO(); _c = contextlib.redirect_stdout(_q); _c.__enter__()
ok(pm.main(['check']) == 0, 'check on a clean state must exit 0')
d = clean(); d['inbox_overdue'] = [dict(id='i1', agent='coach', due='2026-01-01', suggestion='x')]; pm.gather = lambda **k: d
ok(pm.main(['check']) == 1, 'check with a REAL finding must exit 1')
ok(pm.main(['risks']) == 0 and pm.main(['plan']) == 0 and pm.main(['bogus']) == 1, 'risks/plan exit 0, an unknown command exit 1')
_c.__exit__(None, None, None)

# the real repo: report runs, and the tool writes no tracked file
before = subprocess.run(['git', 'status', '--porcelain', '--', 'scripts', 'channel', 'content', 'ops', 'memory', 'evals'], cwd=ROOT, capture_output=True, text=True).stdout
r = subprocess.run([sys.executable, str(ROOT / 'scripts/pm.py'), 'report'], cwd=ROOT, capture_output=True, text=True)
after = subprocess.run(['git', 'status', '--porcelain', '--', 'scripts', 'channel', 'content', 'ops', 'memory', 'evals'], cwd=ROOT, capture_output=True, text=True).stdout
ok(r.returncode == 0 and 'IN PRODUCTION' in r.stdout and 'ALBERT' in r.stdout and 'RISKS' in r.stdout, f'real report failed: {r.stderr[-200:]}')
ok(before == after, 'pm.py report changed the working tree')
# the real repo, as a smoke check of the caps: it must hold whatever the repo and GitHub hold today (each cap is tested above on fixtures)
ok(sum(not l.startswith('- REAL ') for l in r.stdout.splitlines()) < 90, 'the report is not phone-short (REAL lines are not counted: each must be listed, and how many are due is a date, not a fault of the report)')

if fails: print('\n'.join(fails)); print(f'FAIL: {len(fails)}'); sys.exit(1)
print('ok: every REAL condition fails check, a clean state and WARNs pass, branches/plan/media/hygiene work on fixtures, the real report runs and writes nothing')
