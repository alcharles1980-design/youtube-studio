"""Generated files are idempotent (round 2, finding 1; contract C6): `state.py write` twice a minute apart, or after a commit that changes nothing the
files read, changes no file; the tracked generated files hold no clock time and no commit id; `check` passes after both.
Fails on the round-1 code (its first line carried 'from commit <hash> at <minute>'). Run: python3 tests/test_state_idempotent.py"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import state_fixture as fx
fails = []
d = fx.make_repo('video/second')
WRITE_AT = '''import datetime, clock
clock.now = lambda: datetime.datetime({y}, {m}, {dd}, {h}, {mi}, tzinfo=clock.TZ)
import state
state.write()
'''
try:
    fx.state(d, 'objective', 'build a faceless YouTube channel business', '--task', 'fixture task'); fx.state(d, 'write')
    fx.commit_all(d, 'first write')
    # 1. the same write a minute later (the patched clock moves): no file may change
    r1 = fx.py(d, WRITE_AT.format(y=2026, m=12, dd=15, h=10, mi=1)); r2 = fx.py(d, WRITE_AT.format(y=2026, m=12, dd=15, h=10, mi=2))
    st = fx.run(['git', 'status', '--short'], d).stdout.strip()
    if st or 'wrote' in r1.stdout + r2.stdout: fails.append(f'write twice a minute apart changed files: {st!r} {r1.stdout[-120:]!r} {r2.stdout[-120:]!r}')
    # 2. an unrelated commit (no generated file reads it): write again, still nothing
    (d / 'notes.txt').write_text('unrelated'); fx.commit_all(d, 'unrelated')
    r3 = fx.state(d, 'write')
    st = fx.run(['git', 'status', '--short'], d).stdout.strip()
    if st or 'wrote' in r3.stdout: fails.append(f'write after an unrelated commit changed files: {st!r}')
    if fx.state(d, 'check').returncode: fails.append('check fails after an unrelated commit')
    # 3. the tracked generated files carry no time and no commit id
    head = fx.run(['git', 'rev-parse', '--short', 'HEAD'], d).stdout.strip()
    for rel in ('sessions/active/video-second.md', 'sessions/active/video-second.state.json', 'projects/youtube-studio/STATE.md', 'content/BOARD.md'):
        t = (d / rel).read_text()
        if re.search(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2} ET|\d{4}-\d{2}-\d{2}T\d{2}:\d{2}|Generated from commit|at \d{2}:\d{2}', t): fails.append(f'{rel} holds a clock time')
        if re.search(r'from commit|last_commit|"commit"|generated_et|updated_utc', t) or head in t: fails.append(f'{rel} holds a commit id or a time key')
    # 4. a commit that DOES change what is read (a status page) makes the files stale, and one write brings them back, and a second write changes nothing
    fx.edit(d, 'content/' + fx.SECOND + '/status.md', '- [ ] Fresh fact review', '- [x] Fresh fact review')
    if fx.state(d, 'check').returncode != 1: fails.append('a changed status page did not make check fail')
    fx.state(d, 'write'); fx.commit_all(d, 'status')
    again = fx.state(d, 'write')
    if again.stdout.strip() or fx.run(['git', 'status', '--short'], d).stdout.strip(): fails.append('write after write changed a file')
finally:
    fx.cleanup(d)
fx.report('state idempotent test', fails)
