"""approve.py close --ask <id> content/<folder> (17 Dec 2026): closes an ask only when its box carries his word AND memory/APPROVALS.md holds it. Scratch repo, own ledger."""
import pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = []
def ok(c, m):
    if not c: bad.append(m)
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
ASK = '''- id: "a1"
  ask: "Is the opening right?"
  raised: "2026-12-14"
  why: "w"
  unblocks: "u"
  status: "open"
  blocks: "now"
  default: "(ours) yes"
  source: "content/x/status.md"
  video: "x"
  covers: "approved the opening"
'''
try:
    shutil.copytree(ROOT / 'scripts', S / 'scripts', ignore=shutil.ignore_patterns('__pycache__')); (S / 'memory').mkdir(); (S / 'ops').mkdir()
    (S / 'ops/asks.yaml').write_text(ASK); c = S / 'content/x'; c.mkdir(parents=True); st = c / 'status.md'
    st.write_text('# s\n\n## 4b. Opening\n- [ ] **Albert approved the opening** (his own words only)\n')
    ap = lambda *a: subprocess.run([sys.executable, 'scripts/approve.py', *a], cwd=S, capture_output=True, text=True, timeout=120)
    r = ap('close', '--ask', 'a1', 'content/x'); ok(r.returncode != 0 and 'status: "open"' in (S / 'ops/asks.yaml').read_text(), 'an open box must not close the ask: ' + r.stderr[-150:])
    st.write_text(st.read_text().replace('- [ ]', '- [x]').rstrip() + ' **Albert (16 Dec 2026):** "yes, it is good"\n')
    r = ap('close', '--ask', 'a1', 'content/x'); ok(r.returncode != 0 and 'status: "open"' in (S / 'ops/asks.yaml').read_text(), 'a word typed by hand (not in the ledger) must not close the ask: ' + r.stderr[-150:])
    st.write_text('# s\n\n## 4b. Opening\n- [ ] **Albert approved the opening** (his own words only)\n')
    r = ap('record', 'content/x', '--box', 'approved the opening', '--words', 'yes, it is good', '--source', 'chat, 16 Dec 2026 09:00 ET', '--date', '16 Dec 2026'); ok(r.returncode == 0, 'record: ' + r.stderr[-150:])
    r = ap('record', 'content/x', '--box', 'approved the opening', '--words', 'yes, it is good', '--source', 'chat, 16 Dec 2026 09:00 ET', '--date', '16 Dec 2026', '--ask', 'a1'); ok(r.returncode != 0, 'record refuses a second time (the case close exists for)')
    r = ap('close', '--ask', 'a1', 'content/x'); y = (S / 'ops/asks.yaml').read_text()
    ok(r.returncode == 0 and 'status: "answered"' in y and 'answer: "yes, it is good"' in y, 'close must answer the ask with his ledger words: ' + (r.stdout + r.stderr)[-200:])
    r = ap('close', '--ask', 'a1', 'content/x'); ok(r.returncode != 0, 'closing an answered ask is refused')
    r = ap('close', '--ask', 'nope', 'content/x'); ok(r.returncode != 0, 'unknown id refused')
    # INBOX i030 (28 Dec 2026): `ask --ask` writes the day on the ask; `record --ask` answers it in the same step
    (S / 'ops/asks.yaml').write_text(ASK); st.write_text('# s\n\n## 4b. Opening\n- [ ] **Albert approved the opening** (his own words only)\n')
    r = ap('ask', 'content/x', '--box', 'approved the opening', '--question', 'Do you approve it?', '--ask', 'nope'); ok(r.returncode != 0 and '(asked' not in st.read_text(), 'ask with an unknown id changes nothing')
    r = ap('ask', 'content/x', '--box', 'approved the opening', '--question', 'Do you approve it?', '--ask', 'a1'); y = (S / 'ops/asks.yaml').read_text()
    ok(r.returncode == 0 and y.count('  asked: "20') == 1 and 'status: "open"' in y, 'ask --ask writes its asked day: ' + (r.stderr + y)[-300:])
    r = ap('record', 'content/x', '--box', 'approved the opening', '--words', 'go ahead', '--source', 'chat, 28 Dec 2026 09:00 ET', '--ask', 'a1'); y = (S / 'ops/asks.yaml').read_text()
    ok(r.returncode == 0 and 'status: "answered"' in y and 'answer: "go ahead"' in y, 'record --ask answers the matching question: ' + (r.stderr + y)[-300:])
    # PILOT_LESSONS 103 / INBOX i219: the same short answer to a new question on the same day gets its own ledger row, only with --again
    rec = lambda src, *x: ap('record', 'content/x', '--box', 'approved the opening', '--words', 'go ahead', '--source', src, *x)
    n = lambda: (S / 'memory/APPROVALS.md')\
        .read_text().count('| "go ahead" |'); before = n()
    ok(rec('chat, 28 Dec 2026 09:05 ET').returncode != 0 and n() == before, 'the same word again without --again is refused')
    r = rec('chat, 28 Dec 2026 09:05 ET', '--again'); ok(r.returncode == 0 and n() == before + 1, 'record --again keeps his second "go ahead" as its own row: ' + (r.stdout + r.stderr)[-200:])
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('approve close test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('approve close test: all good')
