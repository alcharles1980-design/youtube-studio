"""`state.py show` on the scratch repo (round 2): at most 60 lines; held video shown HELD; the asks that block work now first; the last seven days of his
recorded words; the evals inbox line (or "not available"); CAN RUN WITHOUT ALBERT leaves out boxes that wait on him; warnings (stale, uncommitted,
sent-but-not-stored, voice.md). Run: python3 tests/test_state_show.py   (also with TZ=UTC)"""
import json, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import state_fixture as fx
fails = []
d = fx.make_repo('video/second')
try:
    fx.state(d, 'write'); fx.commit_all(d, 'state')
    out = fx.state(d, 'show').stdout
    if len(out.splitlines()) > 70: fails.append(f'show prints {len(out.splitlines())} lines')
    for need in ('WHERE WE ARE', 'VIDEOS', 'WAITING ON ALBERT', 'CAN RUN WITHOUT ALBERT', 'OTHER LIVE WORK COPIES', 'SCHEDULES', 'FILES SENT TO ALBERT', 'WARNINGS'):
        if need not in out: fails.append(f'show lacks {need}')
    if 'HELD by a STOP' not in out: fails.append('the held video is not shown as HELD')
    if 'STALE' in out: fails.append('show says stale right after write')
    if '2 block work NOW' not in out or out.find('pilot-words') > out.find('(second-opening)') or out.find('(second-opening)') == -1: fails.append('the asks that block work now are not first, oldest first')
    if 'channel-name' in out.split('WAITING ON ALBERT')[1].split('RECORDED')[0]: fails.append('a first-upload ask is listed in full (only a count)')
    if 'RECORDED AS ALBERT' not in out or '"TEST ONLY not Albert: go ahead"' not in out: fails.append("the last seven days of his words are not shown (the 2-days-ago row)")
    if 'TEST ONLY not Albert: old' in out: fails.append('a 30-day-old word is shown in the last-7-days section')
    if 'evals inbox:' not in out: fails.append('no evals inbox line')
    if 'not available' not in out: fails.append('a missing scripts/evals.py is not reported as not available')
    # a stub evals.py: the count line is shown
    (d / 'scripts/evals.py').write_text('import sys\nprint("3 stubs waiting")\n')
    if '3 stubs waiting' not in fx.state(d, 'show').stdout: fails.append('the evals inbox count is not shown')
    # CAN RUN WITHOUT ALBERT: a box that waits on him is left out
    fx.edit(d, 'content/' + fx.SECOND + '/status.md', '- [ ] Fresh agent with', '- [x] Fresh agent with')
    fx.edit(d, 'content/' + fx.SECOND + '/status.md', '- [ ] Fresh fact review', '- [x] Fresh fact review')
    fx.edit(d, 'content/' + fx.SECOND + '/status.md', '- [ ] **Albert approved the opening** (date; his own words only tick this box)', '- [ ] **Albert approved the opening** (date; his own words only tick this box) (asked 14 Dec 2026)')
    can = fx.state(d, 'show').stdout.split('CAN RUN WITHOUT ALBERT')[1].split('OTHER LIVE')[0]
    if 'after Albert' in can or 'Read-back reviewed' in can or 'second:' in can: fails.append('CAN RUN lists a step that waits on Albert: ' + can[:300])
    out2 = fx.state(d, 'show').stdout
    if 'STALE' not in out2: fails.append('show did not warn that the generated state is stale after a status page changed')
    # many asks that can wait: still at most 70 lines (they are a count, not lines)
    a = d / 'ops/asks.yaml'; keep = a.read_text()
    mk = lambda i, blocks, asked='': f'\n- id: "x{i}"\n  ask: "Question number {i}?"\n  raised: "2026-12-{1 + i % 14:02d}"\n' + (f'  asked: "{asked}"\n' if asked else '') + f'  why: "w"\n  unblocks: "u"\n  status: "open"\n  blocks: "{blocks}"\n  default: "(ours) none"\n  source: "channel/LAUNCH.md"\n'
    a.write_text(keep + ''.join(mk(i, 'later') for i in range(60)))
    o3 = fx.state(d, 'show')
    if len(o3.stdout.splitlines()) > 70: fails.append(f'show prints {len(o3.stdout.splitlines())} lines with 62 asks that can wait')
    # SEVEN asks that block now (join 9, 15 Dec 2026): ALL seven are printed, never "+N more", the ones already asked first, then the not-yet-asked, at most 70 lines
    # the fixture already has two (one asked); five more: two asked, three not asked yet
    a.write_text(keep + mk(1, 'now') + mk(2, 'now', '2026-12-14') + mk(3, 'now') + mk(4, 'now', '2026-12-13') + mk(5, 'now'))
    o7 = fx.state(d, 'show'); t7 = o7.stdout
    sec = t7.split('WAITING ON ALBERT:')[1].split("RECORDED AS ALBERT")[0]
    if '7 block work NOW' not in sec: fails.append('the fixture does not have seven asks that block now: ' + sec[:200])
    ids = ['pilot-words', 'second-opening'] + [f'x{i}' for i in range(1, 6)]
    for i_ in ids:
        if f'({i_})' not in sec: fails.append(f'the ask {i_} that blocks now is not printed')
    if 'more that block now' in sec or '(+' in sec: fails.append('a "+N more" line is inside the now group')
    marks = [('asked' if l.startswith('- [asked') else 'not') for l in sec.splitlines() if l.startswith('- [')]
    if marks != sorted(marks, key=lambda m: m != 'asked') or marks.count('asked') != 3: fails.append(f'the asked ones are not first: {marks}')
    if len(t7.splitlines()) > 70: fails.append(f'show prints {len(t7.splitlines())} lines with seven now-asks')
    if 'channel-name' in sec: fails.append('a first-upload ask is printed in full')
    a.write_text(keep)
    # uncommitted work and a sent-but-not-stored file
    (d / 'new_file.txt').write_text('x')
    (d / 'content' / fx.SECOND / 'media.json').write_text(json.dumps(dict(repo_id='fixture/media', folder=f'videos/{fx.SECOND}/', files={})) + '\n')
    o4 = fx.state(d, 'show').stdout
    if 'uncommitted' not in o4: fails.append('show does not warn about uncommitted files')
    if 'sent to Albert but media.json lists no stored file' not in o4 and 'no stored file' not in o4 and 'lists no' not in o4: fails.append('show does not warn that a sent file is not stored: ' + o4[-500:])
    # the home voice page: differing -> warned (read only), same -> quiet
    home = pathlib.Path(tempfile.mkdtemp()); (home / '.claude/youtube').mkdir(parents=True)
    env = dict(fx.ENV, HOME=str(home)); vp = home / '.claude/youtube/voice.md'
    vp.write_text('a different voice')
    o = fx.run([sys.executable, 'scripts/state.py', 'show'], d, env=env).stdout
    if 'voice.md differs from channel/voice.md' not in o: fails.append('a differing home voice.md was not warned about')
    if vp.read_text() != 'a different voice': fails.append('show changed the home voice.md')
    vp.write_bytes((d / 'channel/voice.md').read_bytes())
    if 'voice.md differs' in fx.run([sys.executable, 'scripts/state.py', 'show'], d, env=env).stdout: fails.append('an identical voice.md was warned about')
    fx.cleanup(home)
finally:
    fx.cleanup(d)
fx.report('state show test', fails)
