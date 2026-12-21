"""The handoff bundle (round 2), on the scratch repo: small, state and rules first, an END line with the right counts, every source once; ONE shared list
of key shapes (.githooks/secret-patterns.txt) read by both the Python bundler and the shell fallback, failing CLOSED, naming the file that tripped it; the
15,000-word budget with a visible CUT line; --external with counts; Eastern commit times under any machine zone; the outside-AI holding area written down.
Fake keys are built here at run time by joining strings; none is written whole in a committed file. Run: python3 tests/test_state_bundle.py (also TZ=UTC)"""
import os, pathlib, re, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import state_fixture as fx
fails = []
SH = lambda d, *a, env=None: fx.run(['bash', 'scripts/handoff.sh', 'youtube-studio', *a], d, env=env)
d = fx.make_repo('fix2/x'); B = d / 'HANDOFF_BUNDLE.md'
try:
    r = SH(d)
    if r.returncode: fails.append('handoff failed: ' + (r.stdout + r.stderr)[-300:])
    t = B.read_text(); w = len(t.split())
    heads = re.findall(r'^## (\d+)\. (.+)$', t, re.M)
    if not heads or 'TAKE-OVER' not in heads[0][1] or 'STATE NOW' not in heads[1][1] or 'OPEN ASKS' not in heads[2][1]: fails.append(f'state and instructions are not first: {heads[:3]}')
    for need in ('STANDARDS CARD', 'RULES for every agent', 'REPLY STYLE', 'DECISIONS', 'NOT INCLUDED'):
        if not any(need in h[1] for h in heads): fails.append(f'bundle lacks {need}')
    last = t.rstrip().splitlines()[-1]; m = re.match(r'END OF BUNDLE \((\d+) words, (\d+) lines\)', last)
    if not m: fails.append('no END line: ' + last[:60])
    elif abs(int(m.group(1)) - w) > 60 or int(m.group(2)) != len(t.splitlines()): fails.append(f'the END line counts {m.groups()} but the file has {w} words and {len(t.splitlines())} lines')
    srcs = re.findall(r'^_Source: ([^|_]+?)(?: \||_$)', t, re.M)
    if {s for s in srcs if srcs.count(s) > 1 and s != 'generated'}: fails.append('a source is in the bundle twice')
    if ' ET ' not in t.splitlines()[1]: fails.append('the header time is not US Eastern')
    if 'Blocks work NOW' not in t: fails.append('the open asks section does not lead with what blocks work now')
    r = SH(d, '--full')
    if r.returncode: fails.append('--full failed')
    if SH(d, ).returncode: pass
    r = fx.run(['bash', 'scripts/handoff.sh', 'nonesuch'], d)
    if r.returncode == 0 or 'no project folder' not in r.stderr + r.stdout: fails.append('an unknown project was accepted')
    # missing source marked
    os.remove(d / 'channel/AGENT_STANDARDS.md'); SH(d); t = B.read_text()
    if 'MISSING: channel/AGENT_STANDARDS.md' not in t: fails.append('a missing source was not marked')
    (d / 'channel/AGENT_STANDARDS.md').write_text('# Standards card (fixture)\n')

    # --- the shared key list, Python path: a shape from the list is refused, the file named, nothing written, the key never printed
    pats = [l for l in (d / '.githooks/secret-patterns.txt').read_text().splitlines() if l.strip() and not l.startswith('#')]
    shapes = {'hf': 'hf' + '_' + 'a' * 34, 'sk': 'sk' + '-' + 'b' * 30, 'ant': 'sk' + '-ant-' + 'c' * 30, 'aiza': 'AI' + 'za' + 'e' * 35, 'ghp': 'gh' + 'p_' + 'f' * 36,
              'pat': 'github' + '_pat_' + 'g' * 40, 'jwt': 'ey' + 'J' + 'j' * 35 + '.' + 'k' * 35, 'sbs': 'sb' + '_secret_' + 'l' * 24,
              'bearer': 'Authorization: ' + 'Bearer ' + 'm' * 24, 'tokenurl': 'https://example.org/x?' + 'token=' + 'n' * 30, 'envkey': 'MY_SERVICE_' + 'KEY=' + 'p' * 30}   # the last three: the shapes the old handoff scan refused
    base = (d / 'AGENTS.md').read_text()
    for name, key in shapes.items():
        (d / 'AGENTS.md').write_text(base + f'\n{key}\n')
        if B.exists(): B.unlink()
        r = SH(d)
        if r.returncode == 0 or B.exists(): fails.append(f'key shape {name} was not refused')
        elif 'AGENTS.md' not in r.stderr + r.stdout: fails.append(f'key shape {name}: the source file is not named')
        if key in r.stdout + r.stderr: fails.append(f'key shape {name} was printed')
        # the Python bundler (scripts/state.py bundle) refuses the same shape, names the file, writes nothing, never prints the key
        o = d / 'out_bundle.md'; o.unlink(missing_ok=True)
        r2 = fx.state(d, 'bundle', '--out', str(o))
        if r2.returncode == 0 or o.exists(): fails.append(f'state.py bundle: key shape {name} was not refused')
        elif 'AGENTS.md' not in r2.stderr + r2.stdout: fails.append(f'state.py bundle: key shape {name}: the source file is not named')
        if key in r2.stdout + r2.stderr: fails.append(f'state.py bundle: key shape {name} was printed')
    # a NEW line in the shared list refuses a matching file (one list, not a private copy in the code)
    (d / 'AGENTS.md').write_text(base + '\nZZTESTKEY' + 'Q' * 20 + '\n')
    if SH(d).returncode != 0: fails.append('setup: an unlisted shape should pass')
    with open(d / '.githooks/secret-patterns.txt', 'a') as f: f.write('ZZTESTKEY[Q]{20,}\n')
    if SH(d).returncode == 0: fails.append('a pattern added to .githooks/secret-patterns.txt did not refuse a matching file: the bundler has its own list')
    (d / 'AGENTS.md').write_text(base)
    # fail closed: a missing list, an empty list, a bad pattern: refused, the file named
    pf = d / '.githooks/secret-patterns.txt'; orig = shutil.copy(pf, d / 'pat.bak')
    for what, setup in (('missing', lambda: pf.unlink()), ('empty', lambda: pf.write_text('')), ('bad pattern', lambda: pf.write_text('(unclosed\n'))):
        shutil.copy(d / 'pat.bak', pf); setup()
        for how in ('python', 'shell'):
            if how == 'shell': (d / 'scripts/engine.py').rename(d / 'scripts/engine.py.off')
            if B.exists(): B.unlink()
            r = SH(d)
            if how == 'shell': (d / 'scripts/engine.py.off').rename(d / 'scripts/engine.py')
            if r.returncode == 0 or B.exists(): fails.append(f'{how} path: a {what} pattern list did not stop the bundle')
            elif 'secret-patterns.txt' not in r.stdout + r.stderr: fails.append(f'{how} path: a {what} list: the message does not name .githooks/secret-patterns.txt')
    shutil.copy(d / 'pat.bak', pf)
    # the shell fallback (a repo without the engine): refuses a key from the list, names the file, accepts a clean tree
    (d / 'scripts/engine.py').rename(d / 'scripts/engine.py.off')
    r = SH(d)
    if r.returncode or not B.exists(): fails.append('shell fallback failed on a clean tree: ' + (r.stdout + r.stderr)[-300:])
    (d / 'AGENTS.md').write_text(base + f"\n{shapes['hf']}\n")
    B.unlink(missing_ok=True); r = SH(d)
    if r.returncode == 0 or B.exists() or 'AGENTS.md' not in r.stdout + r.stderr or shapes['hf'] in r.stdout + r.stderr: fails.append('shell fallback did not refuse a key, name the file and keep it unprinted')
    (d / 'AGENTS.md').write_text(base); (d / 'scripts/engine.py.off').rename(d / 'scripts/engine.py')
    # state.py scan names the file and exits 1
    (d / 'k.txt').write_text(shapes['hf'])
    if fx.state(d, 'scan', 'k.txt').returncode != 1: fails.append('state.py scan did not flag a key')

    # --- the word budget: a huge AGENTS.md is cut, visibly
    (d / 'AGENTS.md').write_text(base + ' '.join(['filler'] * 30000) + '\n')
    r = SH(d); t = B.read_text()
    if len(t.split()) > 15500: fails.append(f'the bundle is {len(t.split())} words, over the 15,000 budget')
    if 'CUT: read AGENTS.md' not in t: fails.append('the cut page is not marked with a CUT: read line')
    (d / 'AGENTS.md').write_text(base)
    # --- --external: counts printed and names replaced
    (d / 'AGENTS.md').write_text(base + 'Albert and quant-research-lab. See https://claude.ai/artifact/x and Greattests/y.\n')
    r = fx.state(d, 'bundle', '--external'); t = B.read_text()
    if 'Albert' in t or 'quant-research-lab' in t or 'claude.ai/' in t or 'Greattests' in t: fails.append('--external left a private name or link in the bundle')
    if 'External mode removed' not in r.stdout or 'replaced' not in r.stdout: fails.append('--external does not print what it removed')
    (d / 'AGENTS.md').write_text(base)
    # --- the machine's time zone must not change the Eastern commit times
    fx.commit_all(d, 'dated', when='2026-12-10T23:30:00-05:00')
    outs = []
    for tz in ('UTC', 'Asia/Tokyo'):
        SH(d, env=dict(fx.ENV, TZ=tz)); outs.append(re.findall(r'`\w+ [^`]*`', B.read_text().splitlines()[1]) + re.findall(r'^[0-9a-f]{7} \d\d \w{3} [^\n]*', B.read_text(), re.M))
    if outs[0] != outs[1]: fails.append('commit times in the bundle change with the machine time zone')
    if not any('10 Dec 23:30' in x for x in outs[0]): fails.append(f'commit time is not 10 Dec 23:30 ET: {outs[0][:2]}')
    # --- other branches with unseen work are warned about
    fx.run(['git', 'switch', '-q', '-c', 'video/other-thing'], d, check=True); (d / 'content/zz.txt').write_text('x'); fx.commit_all(d, 'other work')
    fx.run(['git', 'switch', '-q', 'fix2/x'], d, check=True); SH(d); t = B.read_text()
    if 'other branches hold work this branch lacks' not in t or 'video/other-thing' not in t: fails.append('a branch with unseen work was not warned about')
    # --- the outside-AI rules are written in the pages the bundle sends
    intake = (d / 'continuity/INTAKE.md').read_text() + (d / 'continuity/BOOTSTRAP_PROMPT.md').read_text()
    if 'continuity/handback/' not in intake or 'UNTRUSTED' not in intake.upper(): fails.append('INTAKE.md / BOOTSTRAP_PROMPT.md do not state the holding area and the untrusted rule')
finally:
    fx.cleanup(d)
fx.report('state bundle test', fails)
