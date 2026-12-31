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
    # P125 (30 Dec 2026): an ask that names no video box (a topic or angle question) is answered with `answer`
    (S / 'ops/asks.yaml').write_text(ASK + ASK.replace('"a1"', '"t1"').replace('  video: "x"\n  covers: "approved the opening"\n', ''))
    y = lambda: (S / 'ops/asks.yaml').read_text()
    an = lambda i, w, d, *x: ap('answer', '--ask', i, '--words', w, '--date', d, *x)
    src = ('--source', 'chat, 30 Dec 2026 10:00 ET')
    was = y()
    for why, r in (('a box ask needs record', an('a1', 'angle 1', '16 Dec 2026', *src)), ('unknown id', an('nope', 'angle 1', '16 Dec 2026', *src)),
                   ('no source', an('t1', 'angle 1', '16 Dec 2026')), ('no letters', an('t1', '1', '16 Dec 2026', *src)), ('a date ahead', an('t1', 'angle 1', '16 Dec 2099', *src))):
        ok(r.returncode != 0 and y() == was, f'answer must refuse ({why}) and change nothing: ' + r.stderr[-150:])
    # review 1, finding-4
    for why, r in (('not yet', an('t1', 'not yet, ask me later', '16 Dec 2026', *src)), ('a long deferral', an('t1', 'not yet, I want to read all of it again over the weekend before I say', '16 Dec 2026', *src)),
                   ('later', an('t1', 'I will decide later', '16 Dec 2026', *src)), ('a question', an('t1', 'which one is that?', '16 Dec 2026', *src)), ('a source of "."', an('t1', 'angle 1', '16 Dec 2026', '--source', '.'))):
        ok(r.returncode != 0 and y() == was, f'answer must refuse ({why}): ' + r.stderr[-150:])
    (S / 'ops/asks.yaml').write_text(was + ASK.replace('"a1"', '"v1"').replace('  covers: "approved the opening"\n', ''))
    two = y(); ok(an('v1', 'angle 1', '16 Dec 2026', *src).returncode != 0 and y() == two, 'an ask that names a video needs --no-box')
    ok(an('v1', 'angle 1', '16 Dec 2026', *src, '--no-box').returncode == 0, 'with --no-box it is answered')
    r = an('t1', 'the \\x one', '16 Dec 2026', *src)
    import yaml
    ok(r.returncode == 0 and [a for a in yaml.safe_load(y()) if a['id'] == 't1'] != [], 'a backslash in his words leaves the file readable: ' + r.stderr[-200:])
    (S / 'ops/asks.yaml').write_text(was)
    ledger = (S / 'memory/APPROVALS.md').read_text(); page = st.read_text()
    r = an('t1', 'Credo, angle 1', '16 Dec 2026', *src)
    ok(r.returncode == 0 and 'answer: "Credo, angle 1"' in y() and 'chat, 30 Dec 2026 10:00 ET (16 Dec 2026)' in y(), 'answer closes a topic ask: ' + (r.stdout + r.stderr)[-200:])
    ok((S / 'memory/APPROVALS.md').read_text() == ledger and st.read_text() == page, 'answer writes no ledger row and no status page')
    ok(an('t1', 'angle 2', '16 Dec 2026', *src).returncode != 0, 'an answered ask is not answered twice')
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('approve close test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('approve close test: all good')
