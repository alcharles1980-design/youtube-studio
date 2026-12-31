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
    # P125: `answer`. No word list judges his sentence: --means says what it means (reviews 1 and 2)
    import yaml
    def topic(i, **extra):
        a = dict(id=i, ask='Which angle?', raised='2026-12-14', why='w', unblocks='u', status='open', blocks='now', default='(ours) 1', source='channel/LAUNCH.md')
        a.update(extra); return '- ' + '  '.join(f'{k}: "{v}"\n' for k, v in a.items())
    y = lambda: (S / 'ops/asks.yaml').read_text()
    one = lambda i: next(a for a in yaml.safe_load(y()) if a['id'] == i)
    src = ('--date', '16 Dec 2026', '--source', 'chat, 16 Dec 2026 10:00 ET')
    an = lambda i, w, means, *x: ap('answer', i, '--words', w, *(x or src), *(('--means', means) if means else ()))
    (S / 'ops/asks.yaml').write_text(ASK + topic('t1')); was = y(); ledger = (S / 'memory/APPROVALS.md').read_text(); page = st.read_text()
    for i, w in enumerate(("I'm not sure", "I don't know", 'ok, but not yet')):      # the three review cases
        (S / 'ops/asks.yaml').write_text(was)
        r = an('t1', w, 'other'); ok(r.returncode == 0 and one('t1')['status'] == 'open' and one('t1')['heard'] == w, f'"{w}" as other: kept, still open: ' + r.stderr[-200:])
        (S / 'ops/asks.yaml').write_text(was)
        r = an('t1', w, None); ok(r.returncode != 0 and y() == was, f'"{w}" with no --means changes nothing')
    r = an('t1', 'tell me more?', 'other'); r = an('t1', 'later', 'other'); ok(one('t1')['heard'] == 'tell me more? | later' and one('t1')['status'] == 'open', 'a second remark is added to the first: ' + y()[-300:])
    for w in ('No', 'No, keep it private'):
        (S / 'ops/asks.yaml').write_text(was)
        r = an('t1', w, 'no'); ok(r.returncode == 0 and one('t1')['status'] == 'answered' and one('t1')['answer'] == w and one('t1')['means'] == 'no', f'a plain "{w}" can be recorded: ' + (r.stdout + r.stderr)[-200:])
    ok(an('t1', 'yes', 'yes').returncode != 0, 'an answered ask is not answered twice')
    (S / 'ops/asks.yaml').write_text(was)
    r = an('t1', 'Credo, the "first" \\ angle', 'yes'); ok(r.returncode == 0 and one('t1')['answer'] == "Credo, the 'first' / angle" and 'chat, 16 Dec 2026 10:00 ET (16 Dec 2026)' in y(), 'yes closes, and the file stays readable: ' + r.stderr[-200:])
    (S / 'ops/asks.yaml').write_text(was)
    for why, r in (('unknown id', an('nope', 'yes', 'yes')), ('a made-up meaning', an('t1', 'yes', 'maybe')), ('no source', an('t1', 'yes', 'yes', '--date', '16 Dec 2026')),
                   ('a source of "."', an('t1', 'yes', 'yes', '--date', '16 Dec 2026', '--source', '.')), ('no letters', an('t1', '1', 'yes')), ('a date ahead', an('t1', 'yes', 'yes', '--date', '16 Dec 2099', '--source', 'chat, 09:00'))):
        ok(r.returncode != 0 and y() == was, f'answer must refuse ({why}) and change nothing: ' + r.stderr[-150:])
    # tied to a box in ANY field: refused, with the record command
    for why, extra in (('source', dict(source='content/x/status.md (section 10, the thumbnail box)')), ('unblocks', dict(unblocks='the three template boxes')), ('covers', dict(video='x', covers='approved the opening')),
                       ('box', dict(box='thumbnail')), ('a status-page reference', dict(why='see the status page, section 4'))):
        (S / 'ops/asks.yaml').write_text(topic('b1', **extra)); two = y()
        r = an('b1', 'yes', 'yes'); ok(r.returncode != 0 and y() == two and 'approve.py record content/' in r.stderr, f'tied by {why}: refused with the record command: ' + r.stderr[-200:])
    (S / 'ops/asks.yaml').write_text(topic('b2')); st.write_text(page + '\n- [ ] the choice (ask b2)\n'); r = an('b2', 'yes', 'yes'); ok(r.returncode != 0 and 'status.md names it' in r.stderr, 'a status page that names the ask ties it: ' + r.stderr[-200:])
    st.write_text(page + '\n  (a note that mentions ask `b2`)\n'); r = an('b2', 'yes', 'yes'); ok(r.returncode == 0, 'a note that only mentions the ask is not a box: ' + r.stderr[-200:])
    st.write_text(page); ok((S / 'memory/APPROVALS.md').read_text() == ledger, 'answer writes no ledger row and no status page')
finally: shutil.rmtree(tmp, ignore_errors=True)
if bad: print('approve close test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('approve close test: all good')
