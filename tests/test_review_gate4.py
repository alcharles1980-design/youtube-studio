#!/usr/bin/env python3
"""contract_check GATE-4: more than 3 scored cold-review rounds and no Albert word in the one form = FAIL; with his word it passes (14 Dec 2026, setup review)."""
import pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'content/2026-12-14-nvidia-jensen-huang'
bad = []
def ok(c, m):
    if not c: bad.append(m)
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
try:
    for d in ('scripts', 'pipeline', 'ops', 'channel'): shutil.copytree(ROOT / d, S / d, ignore=shutil.ignore_patterns('__pycache__'))
    c = S / 'content/x'; (c / 'visuals').mkdir(parents=True); (c / 'audits').mkdir()
    for f in ('script.md', 'claims.yaml', 'status.md', 'brief.md'): shutil.copy(SRC / f, c / f)
    shutil.copy(SRC / 'visuals/spec.py', c / 'visuals/spec.py')
    for f in (c / 'audits').glob('*'): f.unlink()
    for i in range(1, 6): (c / 'audits' / f'2026-12-14_scorecard_draft{i}.md').write_text('Score: 86/100\n')
    st = c / 'status.md'; t = st.read_text()
    t = re.sub(r'\*\*Albert \(\d+ \w+ \d{4}\):\*\* "[^"]*"', '', t)    # no Albert word anywhere
    st.write_text(t)
    def gate4():
        r = subprocess.run([sys.executable, 'pipeline/qa/contract_check.py', str(c), '--stage', 'voice'], cwd=S, capture_output=True, text=True, timeout=300)
        return [l for l in r.stdout.splitlines() if 'GATE-4' in l]
    l = gate4(); ok(any(x.lstrip().startswith('FAIL') for x in l), 'GATE-4 must FAIL with 5 scored rounds and no Albert word: ' + str(l)[:200])
    t = st.read_text(); i = t.index('## 4.'); j = t.index('\n', t.index('- [', i))
    st.write_text(t[:j] + ' **Albert (14 Dec 2026):** "Yes, keep going"' + t[j:])
    l = gate4(); ok(not any(x.lstrip().startswith('FAIL') for x in l), 'GATE-4 passes with his word in the one form: ' + str(l)[:200])
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('gate-4 test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('gate-4 test: all good')
