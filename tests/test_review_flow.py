#!/usr/bin/env python3
"""review.py: launch refuses, save checks (14 Dec 2026, setup review). Runs in a scratch git repo copied from this one."""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'content/2026-12-14-nvidia-jensen-huang'
bad = []
def ok(c, m):
    if not c: bad.append(m)
def sh(args, cwd, **k): return subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=300, **k)
def git(cwd, *a): return sh(['git', '-c', 'user.email=t@t', '-c', 'user.name=t', *a], cwd)
def rec_of(c):
    fs = sorted((c / 'audits/_launch').glob('*fact*.json'), key=lambda f: f.stat().st_mtime)
    return json.loads(fs[-1].read_text())
def rv(S, *a): return sh([sys.executable, 'scripts/review.py', *a], S)
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
try:
    S.mkdir()
    for d in ('scripts', 'pipeline', 'ops', 'channel', 'evals', 'memory', 'learning', '.claude'):
        shutil.copytree(ROOT / d, S / d, ignore=shutil.ignore_patterns('__pycache__', '*.mp4', '*.wav'))
    c = S / 'content/x'; (c / 'visuals').mkdir(parents=True); (c / 'audits').mkdir()
    for f in ('script.md', 'claims.yaml', 'status.md', 'brief.md'): shutil.copy(SRC / f, c / f)
    for f in ('spec.py', 'hook_page.py'): shutil.copy(SRC / 'visuals' / f, c / 'visuals' / f)
    git(S, 'init', '-q'); git(S, 'add', '-A'); git(S, 'commit', '-qm', 's')
    # 1. uncommitted change to script.md: refused
    (c / 'script.md').write_text((c / 'script.md').read_text() + '\nextra\n')
    r = rv(S, 'launch', 'fact', 'content/x', '--draft', '1'); ok(r.returncode != 0 and 'uncommitted' in r.stderr + r.stdout, 'launch must refuse uncommitted script.md')
    git(S, 'checkout', 'content/x/script.md')
    # 2. launch, then a report with a wrong stamp is rejected
    r = rv(S, 'launch', 'fact', 'content/x', '--draft', '1'); ok(r.returncode == 0 and 'Script sha:' in r.stdout, 'launch fact works: ' + (r.stderr or r.stdout)[-200:])
    rec = rec_of(c); rep = S / rec['report']
    lines = [l.strip() for l in r.stdout.splitlines() if l.strip().split(':')[0] in ('Script sha', 'Claims sha', 'Revision', 'Claims blob', 'Spoken sha', 'Screen sha', 'Scope')]
    ok(len(lines) == 7, f'brief shows six stamp lines and Scope, got {len(lines)}')
    rep.write_text('\n'.join(lines).replace('Script sha: ', 'Script sha: 000000000000 #') + '\nFact integrity: PASS\nSuggestion: none\n')
    r = rv(S, 'save', 'fact', 'content/x'); ok(r.returncode != 0, 'wrong Script sha must be rejected')
    # 3. MISSING INPUTS report is rejected (relaunch)
    r = rv(S, 'launch', 'fact', 'content/x', '--draft', '1', '--relaunch'); ok(r.returncode == 0, 'relaunch: ' + (r.stderr or r.stdout)[-200:])
    rec = rec_of(c); rep = S / rec['report']
    rep.write_text('\n'.join(lines) + '\nMISSING INPUTS: ai_tells output\n')
    r = rv(S, 'save', 'fact', 'content/x'); ok(r.returncode != 0 and 'MISSING' in (r.stderr + r.stdout).upper(), 'MISSING INPUTS report must be rejected')
    # 4. good report but another file changed: rejected
    r = rv(S, 'launch', 'fact', 'content/x', '--draft', '1', '--relaunch'); rec = rec_of(c); rep = S / rec['report']
    rep.write_text('\n'.join(lines) + '\nFact integrity: PASS\nSuggestion: none\n'); (c / 'brief.md').write_text('changed by the reviewer\n')
    r = rv(S, 'save', 'fact', 'content/x'); ok(r.returncode != 0 and 'brief.md' in r.stderr + r.stdout, 'a changed brief.md must reject the review: ' + (r.stderr + r.stdout)[-200:])
    git(S, 'checkout', 'content/x/brief.md')
    # 5. clean save passes and logs a row
    r = rv(S, 'launch', 'fact', 'content/x', '--draft', '1', '--relaunch'); rec = rec_of(c); rep = S / rec['report']
    rep.write_text('\n'.join(lines) + '\nFact integrity: PASS\nSuggestion: none\n')
    r = rv(S, 'save', 'fact', 'content/x'); ok(r.returncode == 0 and 'PASS' in r.stdout, 'clean save: ' + (r.stderr + r.stdout)[-300:])
    ok('fact' in (S / 'evals/gate_log.csv').read_text().splitlines()[-1], 'save logs a gate_log row')
    # 6. the 4th scored round is refused without Albert's word
    for i in range(1, 5): (c / 'audits' / f'2026-12-14_scorecard_draft{i}.md').write_text('x\n')
    git(S, 'add', '-A'); git(S, 'commit', '-qm', 'r')
    r = rv(S, 'launch', 'cold', 'content/x', '--draft', '5'); ok(r.returncode == 3 and 'Albert' in r.stderr + r.stdout, f'4th scored round needs Albert (rc {r.returncode})')
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('review flow test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('review flow test: all good')
