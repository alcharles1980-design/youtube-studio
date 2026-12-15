"""`state.py show`: at most 60 lines, every video with its stage and next step, Albert's queue oldest first with days, other work copies,
schedules, where files sent to Albert are stored, warnings (stale state, uncommitted work, STOP). Run: python3 tests/test_state_show.py"""
import json, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import state_fixture as fx
fails = []
d = fx.make_repo('video/nvidia-jensen-huang')
try:
    fx.state(d, 'write'); fx.commit_all(d, 'state')
    out = fx.state(d, 'show').stdout
    n = len(out.splitlines())
    if n > 60: fails.append(f'show prints {n} lines')
    for need in ('WHERE WE ARE', 'VIDEOS', 'nvidia-jensen-huang', 'buffett-real-engine', 'WAITING ON ALBERT', 'OTHER LIVE WORK COPIES', 'SCHEDULES', 'FILES SENT TO ALBERT', 'WARNINGS', 'day'):
        if need not in out: fails.append(f'show lacks {need}')
    if 'STALE' in out: fails.append('show says stale right after write')
    if 'Greattests/youtube-studio-media' not in out: fails.append("show does not say where the pilot's files are stored (media.json)")
    if 'structure study' not in out.lower(): fails.append('show does not list the structure-study schedule')
    # lots of asks: still 60 lines
    a = d / 'ops/asks.yaml'
    extra = ''.join(f'\n- id: "x{i}"\n  ask: "Question number {i}?"\n  since: "2026-12-{1 + i % 14:02d}"\n  why: "w"\n  unblocks: "u"\n  status: "open"\n' for i in range(60))
    a.write_text(a.read_text() + extra)
    out2 = fx.state(d, 'show').stdout
    if len(out2.splitlines()) > 60: fails.append(f'show prints {len(out2.splitlines())} lines with 80 asks')
    if 'STALE' not in out2: fails.append('show did not warn that the generated state is stale after asks changed')
    # uncommitted work and a sent-but-not-stored file are warned about
    (d / 'new_file.txt').write_text('x')
    out3 = fx.state(d, 'show').stdout
    if 'uncommitted' not in out3: fails.append('show does not warn about uncommitted files')
    if 'sent to Albert but media.json lists no stored file' not in out3: fails.append('show does not warn that the file sent to Albert is not stored (review 01 R5)')
    # a STOP brake is shown
    st = d / 'content/2026-12-12-buffett-real-engine/status.md'
    st.write_text(st.read_text().replace('v5 opening test approved by Albert 13 Dec 2026', 'v5 opening test approved by Albert (date lost)'))
    if 'STOP:' not in fx.state(d, 'show').stdout: fails.append('show does not show a STOP brake')
    # CAN RUN WITHOUT ALBERT is a section of its own; the wake-up rule is written in the protocol
    if 'CAN RUN WITHOUT ALBERT' not in out: fails.append('show lacks the "can run without Albert" section')
    if 'schedules its own next wake-up' not in (d / 'continuity/PROTOCOL.md').read_text(): fails.append('PROTOCOL.md lacks the wake-up rule')
    # the home copy of the voice page: differing -> warned (read only), same or absent -> quiet
    import tempfile
    home = pathlib.Path(tempfile.mkdtemp()); (home / '.claude/youtube').mkdir(parents=True)
    env = dict(fx.ENV, HOME=str(home))
    (home / '.claude/youtube/voice.md').write_text('a calm voice, short sentences, 6-10 minute videos')
    o = fx.run([sys.executable, 'scripts/state.py', 'show'], d, env=env).stdout
    if 'voice.md differs from channel/voice.md' not in o: fails.append('a differing home voice.md was not warned about')
    if (home / '.claude/youtube/voice.md').read_text() != 'a calm voice, short sentences, 6-10 minute videos': fails.append('show changed the home voice.md (it must only read)')
    (home / '.claude/youtube/voice.md').write_bytes((d / 'channel/voice.md').read_bytes())
    if 'voice.md differs' in fx.run([sys.executable, 'scripts/state.py', 'show'], d, env=env).stdout: fails.append('an identical voice.md was warned about')
    fx.cleanup(home)
finally:
    fx.cleanup(d)
print('\n'.join(fails) if fails else 'state show test: all good'); sys.exit(1 if fails else 0)
