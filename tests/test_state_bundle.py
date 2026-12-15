"""The handoff bundle (setup review; review 02 findings 1-3, 5-8, 11, 14): small, state and instructions first, an END line with the word count,
every source once, a key scan that names the file and writes nothing, missing and cut sources marked, a warning when other branches hold work.
Run: python3 tests/test_state_bundle.py   (also with TZ=UTC)"""
import os, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import state_fixture as fx
fails = []
d = fx.make_repo('fix/state')
B = d / 'HANDOFF_BUNDLE.md'
try:
    r = fx.run(['bash', 'scripts/handoff.sh', 'youtube-studio'], d)
    if r.returncode: fails.append('handoff failed: ' + r.stderr[-300:])
    t = B.read_text(); w = len(t.split())
    if w > 15000: fails.append(f'default bundle is {w} words (limit 15000)')
    heads = re.findall(r'^## (\d+)\. (.+)$', t, re.M)
    if not heads or 'TAKE-OVER' not in heads[0][1] or 'STATE NOW' not in heads[1][1] or 'OPEN ASKS' not in heads[2][1]: fails.append(f'state and instructions are not first: {heads[:3]}')
    if not any('VIDEO STATUS PAGE' in h[1] and 'nvidia' in h[1] for h in heads): fails.append("the live video's status page is not in the bundle")
    for need in ('STANDARDS CARD', 'RULES for every agent', 'REPLY STYLE', 'DECISIONS', 'NOT INCLUDED'):
        if not any(need in h[1] for h in heads): fails.append(f'bundle lacks {need}')
    last = t.rstrip().splitlines()[-1]
    m = re.match(r'END OF BUNDLE \((\d+) words, (\d+) lines\)', last)
    if not m: fails.append('no END line: ' + last[:60])
    elif abs(int(m.group(1)) - w) > 60 or int(m.group(2)) != len(t.splitlines()): fails.append(f'the END line counts {m.groups()} but the file has {w} words and {len(t.splitlines())} lines')
    srcs = re.findall(r'^_Source: ([^|_]+?)(?: \||_$)', t, re.M)
    dup = {s for s in srcs if srcs.count(s) > 1 and s not in ('generated',)}
    if dup: fails.append(f'a source is in the bundle twice: {dup}')
    if 'Generated 20' not in t or ' ET ' not in t.splitlines()[1]: fails.append('the header time is not US Eastern')
    # --full: everything once, no duplicates (POLICY was in twice)
    fx.run(['bash', 'scripts/handoff.sh', 'youtube-studio', '--full'], d)
    tf = B.read_text(); srcf = re.findall(r'^_Source: ([^|_]+?)(?: \||_$)', tf, re.M)
    if len(tf.split()) < 30000 or [s for s in set(srcf) if srcf.count(s) > 1 and s != 'generated']: fails.append('--full is not the whole set, or has a repeated source')
    # unknown project: refuse, say what exists
    r = fx.run(['bash', 'scripts/handoff.sh', 'nonesuch'], d)
    if r.returncode == 0 or 'no project folder' not in r.stderr + r.stdout: fails.append('an unknown project was accepted')
    # missing and cut sources are marked, not silent
    os.remove(d / 'channel/AGENT_STANDARDS.md')
    fx.run(['bash', 'scripts/handoff.sh', 'youtube-studio'], d); t = B.read_text()
    if 'MISSING: channel/AGENT_STANDARDS.md' not in t or 'WARNING: MISSING sources' not in t: fails.append('a missing source was not marked')
    if 'WARNING: CUT sources' not in t or '[cut: the first' not in t: fails.append('a cut source was not marked')
    # key scan: twelve shapes built here (never written whole in a committed file), each refused, the source named, nothing written, the key never printed
    shapes = {'hf': 'hf' + '_' + 'a' * 34, 'sk': 'sk' + '-' + 'b' * 30, 'ant': 'sk' + '-ant-' + 'c' * 30, 'proj': 'sk' + '-proj-' + 'd' * 30, 'aiza': 'AI' + 'za' + 'e' * 35,
              'ghp': 'gh' + 'p_' + 'f' * 36, 'pat': 'github' + '_pat_' + 'g' * 40, 'bearer': 'Bearer ' + 'h' * 30, 'tok': 'token=' + 'i' * 24,
              'jwt': 'ey' + 'J' + 'j' * 25 + '.' + 'k' * 25 + '.sig', 'sbs': 'sb' + '_secret_' + 'l' * 24, 'kv': 'MY_API' + '_KEY=' + 'm' * 28}
    base = (d / 'AGENTS.md').read_text()
    for name, key in shapes.items():
        (d / 'AGENTS.md').write_text(base + f'\n{key}\n')
        if B.exists(): B.unlink()
        r = fx.run(['bash', 'scripts/handoff.sh', 'youtube-studio'], d)
        if r.returncode == 0 or B.exists(): fails.append(f'key shape {name} was not refused')
        elif 'AGENTS.md' not in r.stderr + r.stdout: fails.append(f'key shape {name}: the source file is not named')
        if key in r.stdout + r.stderr: fails.append(f'key shape {name} was printed')
    (d / 'AGENTS.md').write_text(base)
    # work on another branch is warned about; a branch with no session file too
    fx.run(['git', 'switch', '-q', '-c', 'video/other-thing'], d, check=True)
    (d / 'content/zz.txt').write_text('x'); fx.commit_all(d, 'other work')
    fx.run(['git', 'switch', '-q', 'fix/state'], d, check=True)
    os.remove(d / 'sessions/active/fix-state.md') if (d / 'sessions/active/fix-state.md').exists() else None
    fx.run(['bash', 'scripts/handoff.sh', 'youtube-studio'], d); t = B.read_text()
    if 'other branches hold work this branch lacks' not in t or 'video/other-thing' not in t: fails.append('a branch with unseen work was not warned about')
    if 'has no session file' not in t: fails.append('a missing session file was not warned about')
    # the pre-push self-test must not delete the real bundle (builder D's test uses a temp path); the scan command works on files
    open(d / 'k.txt', 'w').write(shapes['hf'])
    if fx.state(d, 'scan', 'k.txt').returncode != 1: fails.append('state.py scan did not flag a key')
finally:
    fx.cleanup(d)
print('\n'.join(fails) if fails else 'state bundle test: all good'); sys.exit(1 if fails else 0)
