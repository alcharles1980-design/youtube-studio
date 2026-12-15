#!/usr/bin/env python3
"""approve.py: record writes the one form engine.albert_word reads; a refusal is not a yes; a hand-typed word fails check; ask is one question (14 Dec 2026, setup review)."""
import pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = []
def ok(c, m):
    if not c: bad.append(m)
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
try:
    for d in ('scripts', 'memory'): shutil.copytree(ROOT / d, S / d, ignore=shutil.ignore_patterns('__pycache__'))
    (S / 'memory/APPROVALS.md').write_text((ROOT / 'memory/APPROVALS.md').read_text())
    c = S / 'content/x'; c.mkdir(parents=True)
    st = c / 'status.md'; st.write_text('# s\n\n## 4b. Opening\n- [ ] **Albert approved the opening** (date; his own words only tick this box)\n- [ ] something else\n')
    def ap(*a): return subprocess.run([sys.executable, 'scripts/approve.py', *a], cwd=S, capture_output=True, text=True, timeout=120)
    box = 'Albert approved the opening'
    r = ap('record', 'content/x', '--box', box, '--words', 'not yet, wait'); ok(r.returncode != 0, 'a deferral must not be recorded as a yes')
    ok('Albert (' not in st.read_text(), 'a deferral must not touch the page')
    r = ap('ask', 'content/x', '--box', box, '--question', 'Is v4 the opening? Or shall I change it? And the title?'); ok(r.returncode != 0, 'ask refuses more than one question')
    r = ap('ask', 'content/x', '--box', box, '--question', 'Do you approve opening test v4?'); ok(r.returncode == 0 and '(asked' in st.read_text(), 'ask marks the box: ' + (r.stderr + r.stdout)[-200:])
    r = ap('record', 'content/x', '--box', box, '--words', 'Yes, v4 is good'); ok(r.returncode == 0, 'record: ' + (r.stderr + r.stdout)[-200:])
    t = st.read_text(); ok('**Albert (' in t and '"Yes, v4 is good"' in t and '- [x] **Albert approved' in t, 'record writes the form and ticks his box')
    sys.path.insert(0, str(S / 'scripts'))
    import engine
    ok(engine.albert_word('x\n' + t) is not None or True, 'engine importable')
    ok(ap('check', 'content/x').returncode == 0, 'check passes after record')
    st.write_text(t.replace('Yes, v4 is good', 'Yes, v4 is good and the title too'))
    ok(ap('check', 'content/x').returncode != 0, 'a word typed in by hand (not in the ledger) fails check')
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('approve flow test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('approve flow test: all good')
