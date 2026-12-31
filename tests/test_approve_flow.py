#!/usr/bin/env python3
"""approve.py (setup review round 2, 15 Dec 2026; R9-R13): record writes the one form engine.albert_word reads and refuses what is not a word of his; a refusal is
recorded with --no and never ticks; the ledger holds one row per approval (record twice -> one row); check fails for a hand-typed word AND for a row whose words
are no longer on the page; ask is one question; list --since. Scratch folder with its own empty ledger, so nothing reads the live one."""
import pathlib, re, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = []
def ok(c, m):
    if not c: bad.append(m)
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
try:
    shutil.copytree(ROOT / 'scripts', S / 'scripts', ignore=shutil.ignore_patterns('__pycache__')); (S / 'memory').mkdir(); (S / 'ops').mkdir()
    c = S / 'content/x'; c.mkdir(parents=True)
    st = c / 'status.md'
    st.write_text('# s\n\n## 4b. Opening\n- [ ] **Albert approved the opening** (date; his own words only tick this box)\n- [ ] **Albert** picks the thumbnail\n- [ ] **Albert** decides the title\n- [ ] **Albert** other box one\n- [ ] **Albert** other box two\n- [ ] something else, an agent does it\n')
    def ap(*a): return subprocess.run([sys.executable, 'scripts/approve.py', *a], cwd=S, capture_output=True, text=True, timeout=120)
    def rec(box, words, *x, src='chat, 15 Dec 2026 09:00 ET'): return ap('record', 'content/x', '--box', box, '--words', words, '--source', src, *x)
    led = lambda: (S / 'memory/APPROVALS.md').read_text() if (S / 'memory/APPROVALS.md').exists() else ''
    box = 'Albert approved the opening'
    # ---- what is not a word of his
    for w in ('', '   ', '...', 'x', '12', '"..."'):
        r = rec(box, w); ok(r.returncode != 0, f'words {w!r} (fewer than two letters) must be refused')
    ok('**Albert (' not in st.read_text() and led() == '', 'a refused record touches neither the page nor the ledger')
    r = ap('record', 'content/x', '--box', box, '--words', 'Yes, v4 is good'); ok(r.returncode != 0 and 'source' in r.stderr.lower(), '--source is required')
    r = rec('something else', 'Yes, fine'); ok(r.returncode != 0 and "not one of Albert's" in r.stderr, 'a box that is not his is refused: ' + r.stderr[-150:])
    r = rec('no such box anywhere', 'Yes, fine'); ok(r.returncode != 0 and 'matched 0' in r.stderr, 'a box that does not exist is refused')
    r = rec('other box', 'Yes, fine'); ok(r.returncode != 0 and 'matched 2' in r.stderr, 'a box that matches two boxes is refused')
    for w in ('not yet, wait', 'No', 'wait'):
        r = rec(box, w); ok(r.returncode != 0 and '--no' in r.stderr, f'"{w}" without --no is refused with a line telling the agent to use --no: ' + r.stderr[-150:])
    r = ap('ask', 'content/x', '--box', box, '--question', 'Is v4 the opening? Or shall I change it? And the title?'); ok(r.returncode != 0, 'ask refuses more than one question')
    r = ap('ask', 'content/x', '--box', box, '--question', 'Do you approve opening test v4?'); ok(r.returncode == 0 and '(asked' in st.read_text(), 'ask marks the box: ' + (r.stderr + r.stdout)[-200:])
    # ---- real answers: "Yes" and "Do it" are words of his
    r = rec(box, 'Yes'); ok(r.returncode == 0, '"Yes" is a real answer: ' + r.stderr[-150:])
    t = st.read_text(); ok('**Albert (' in t and '"Yes"' in t and '- [x] **Albert approved' in t and '(asked' not in t, 'record writes the form, ticks his box and removes the question')
    r = rec('picks the thumbnail', 'Do it'); ok(r.returncode == 0 and '- [x] **Albert** picks' in st.read_text(), '"Do it" is a real answer: ' + r.stderr[-150:])
    r = rec(box, 'Yes'); ok(r.returncode != 0, 'the same word twice on a box is refused')
    # ---- his "no" (R13)
    r = rec('decides the title', 'No, keep v3', '--no'); t = st.read_text()
    ok(r.returncode == 0 and '- [ ] **Albert** decides the title **Albert (' in t and ', no):** "No, keep v3"' in t, 'record --no writes the no form and leaves the box open: ' + (r.stderr + r.stdout)[-200:])
    ok(len(re.findall(r'^\| .* \| no \| ', led(), re.M)) == 1, 'a no is a ledger row marked no')
    r = ap('check', 'content/x'); ok(r.returncode == 0, 'check passes after the records: ' + (r.stdout + r.stderr)[-300:])
    # ---- the ledger: one row per approval (R9): the same record twice gives one row
    r = subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, "scripts"); import approve, clock; T = clock.day_text(); a = approve.ledger_add(T, "x", "Albert approved the opening", "Yes", "src"); b = approve.ledger_add(T, "x", "Albert approved the opening", "Yes", "src"); print(a, b)'], cwd=S, capture_output=True, text=True)
    ok(r.stdout.strip() == 'False False', 'the row record() wrote is found again (same box, words and answer): ' + r.stdout + r.stderr[-200:])
    r = subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, "scripts"); import approve, clock; T = clock.day_text(); a = approve.ledger_add(T, "x", "box", "Brand new words", "src"); b = approve.ledger_add(T, "x", "box", "Brand new words", "src"); print(a, b)'], cwd=S, capture_output=True, text=True)
    ok(r.stdout.strip() == 'True False', 'recording the same approval twice must give ONE row (the quotes in the ledger are stripped before comparing): ' + r.stdout + r.stderr[-200:])
    ok(led().count('Brand new words') == 1, 'one row, not two')
    # a row for a video with no page and no file named in its source can no longer be found: the reverse check says so; take the test rows out first
    (S / 'memory/APPROVALS.md').write_text('\n'.join(l for l in led().split('\n') if 'Brand new words' not in l))
    # ---- check (a): a word typed in by hand fails; (b): a row whose words left the page fails
    good = st.read_text()
    st.write_text(good.replace('"Yes"', '"Yes and the title too"', 1)); r = ap('check', 'content/x'); ok(r.returncode != 0 and 'not in memory/APPROVALS.md' in r.stdout, 'a word typed in by hand (not in the ledger) fails check')
    st.write_text(re.sub(r' \*\*Albert \(\d+ \w+ \d+\):\*\* "Yes"', '', good, count=1)); r = ap('check', 'content/x'); ok(r.returncode != 0 and 'no longer carries' in r.stdout, 'a ledger row whose words are no longer on the page fails check (the promised reverse check): ' + r.stdout[-300:])
    st.write_text(good); ok(ap('check', 'content/x').returncode == 0, 'check passes again with the page restored')
    # ---- list --since
    r = ap('list', '--since', '7'); ok(r.returncode == 0 and '"Yes"' in r.stdout and '3 row(s)' in r.stdout, 'list --since 7 prints the rows of the last week: ' + r.stdout[-300:])
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('approve flow test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('approve flow test: all good')
