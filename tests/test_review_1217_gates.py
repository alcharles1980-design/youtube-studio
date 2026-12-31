#!/usr/bin/env python3
"""Fresh review of 17 Dec 2026, ten findings (approve.py, deliver.py, launch_job.py, contract_check.py, retake_passages.py, at_time.py, qa_report.py, prep_lines.py, render_video.py).
Every block fails on the code before the fix. Nothing is uploaded: deliver.py and launch_job.py run only as dry runs or with a mocked upload. Run: python3 tests/test_review_1217_gates.py"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
for s in ('scripts', 'pipeline/qa', 'pipeline/voice'): sys.path.insert(0, str(ROOT / s))
fails = []
def expect(c, m):
    if not c: fails.append(m)
def sh(*a, cwd=None, env=None):
    p = subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True, timeout=300, cwd=cwd or ROOT, env={**os.environ, **(env or {})}); return p.returncode, p.stdout + p.stderr

# ---- 1 and 2: approve.py record --ask checks, approve.py raise
ASK = lambda i, vid, cov: f'''- id: "{i}"
  ask: "Is it right?"
  raised: "2026-12-14"
  why: "w"
  unblocks: "u"
  status: "open"
  blocks: "now"
  default: "(ours) yes"
  source: "content/x/status.md"
  video: "{vid}"
  covers: "{cov}"
'''
tmp = pathlib.Path(tempfile.mkdtemp()); S = tmp / 'r'
try:
    shutil.copytree(ROOT / 'scripts', S / 'scripts', ignore=shutil.ignore_patterns('__pycache__')); (S / 'memory').mkdir(); (S / 'ops').mkdir()
    asks = S / 'ops/asks.yaml'; asks.write_text(ASK('a-other', 'y', 'something else') + '\n' + ASK('a-here', 'x', 'approved the opening') + '\n' + ASK('a-wrongphrase', 'x', 'not in this box'))
    for f in ('x', 'y'): (S / 'content' / f).mkdir(parents=True); (S / 'content' / f / 'status.md').write_text('# s\n\n## 4b. Opening\n- [ ] **Albert approved the opening** (his own words only)\n')
    (S / 'content/x/media.json').write_text('{}')
    st = S / 'content/x/status.md'; st0, a0 = st.read_text(), asks.read_text()
    ap = lambda *a: sh('scripts/approve.py', *a, cwd=S)
    rec = lambda ask: ap('record', 'content/x', '--box', 'approved the opening', '--words', 'yes it is good', '--source', 'chat, 16 Dec 2026 09:00 ET', '--date', '16 Dec 2026', '--ask', ask)
    for bad in ('a-other', 'a-wrongphrase', 'nope'):
        rc, out = rec(bad)
        expect(rc != 0 and st.read_text() == st0 and asks.read_text() == a0 and not (S / 'memory/APPROVALS.md').exists(), f'record --ask {bad} was not refused cleanly (rc {rc}); status/asks/ledger changed: {out[-200:]}')
    rc, out = rec('a-here'); y = asks.read_text()
    expect(rc == 0 and y.count('status: "answered"') == 1 and 'answer: "yes it is good"' in y, f'record --ask with the right ask did not answer exactly that ask: {out[-200:]}')
    st.write_text(st0); (S / 'memory/APPROVALS.md').unlink()
    rc, out = rec('a-here'); expect(rc != 0 and 'already answered' in out and st.read_text() == st0, f'an answered ask was overwritten by record --ask: {out[-200:]}')
    # raise
    asks.write_text(a0)
    R = lambda *a: ap('raise', '--id', 'new-q', '--ask', 'Is the title right?', '--why', 'needed', '--unblocks', 'the title', *a)
    rc, out = R('--blocks', 'now'); t = asks.read_text()
    expect(rc == 0 and '- id: "new-q"' in t and '  status: "open"' in t and t.startswith(a0.rstrip('\n')), f'raise wrote no ask: {out[-200:]}')
    sys.path.insert(0, str(S / 'scripts'))
    rc, out = sh('-c', 'import sys; sys.path.insert(0, "scripts"); import engine; a = [x for x in engine.load_asks() if x["id"] == "new-q"]; print(len(a), a[0]["blocks"], a[0]["status"])', cwd=S)
    expect(out.split()[:3] == ['1', 'now', 'open'], f'the raised ask does not reload: {out[-200:]}')
    t1 = asks.read_text(); rc, out = R(); expect(rc != 0 and asks.read_text() == t1, 'raise accepted a repeated id')
    for extra in (['--blocks', 'someday'], ['--stop', 'bogus'], ['--covers', 'x'], ['--video', 'nope', '--covers', 'c']):
        rc, out = ap('raise', '--id', 'q2', '--ask', 'Q?', '--why', 'w', '--unblocks', 'u', *extra); expect(rc != 0 and asks.read_text() == t1, f'raise accepted {extra}')
    rc, out = ap('raise', '--id', 'q3', '--ask', 'Q?', '--why', 'a "quoted" word', '--unblocks', 'u'); expect(rc != 0 and asks.read_text() == t1, 'raise accepted a straight quote')
    rc, out = ap('raise', '--id', 'q4', '--ask', 'Q?', '--why', 'w', '--unblocks', 'u', '--video', 'x', '--covers', 'approved the opening', '--stop', 'approval-without-words'); expect(rc == 0 and 'stop: "approval-without-words"' in asks.read_text(), f'raise with video/covers/stop failed: {out[-200:]}')
finally: shutil.rmtree(tmp, ignore_errors=True)

# ---- 3: launch_job voices the file it is given
import contract_check, launch_job as lj
bdh = getattr(lj, 'bare_date_hits', lambda *a: 'missing')
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); v = d / '2026-01-01-case'; (v / 'voice').mkdir(parents=True)
    other = v / 'voice/retake_lines.json'; main = v / 'voice/lines.json'
    main.write_text(json.dumps([dict(p=0, s=0, sec='Hook', text='A.', say='It was the twenty-second of January.')]))
    other.write_text(json.dumps([dict(p=0, s=0, sec='Hook', text='A.', say='It was twenty-two January.'), dict(p=1, s=0, sec='Chapter 1', text='B.', say='A body line.')]))
    rows = json.load(open(other))
    expect(bdh(rows, v) == [(0, 'twenty-two January')], f'launch_job did not see the bare date in the file being voiced: {bdh(rows, v)}')
    expect(bdh(json.load(open(main)), v) == [], 'a good date was flagged')
    contract_check.LINES_FILE = str(other)
    try: expect(contract_check.load_lines(v)[0]['say'].startswith('It was twenty-two'), 'contract_check.load_lines ignores LINES_FILE (the voice gate reads voice/lines.json, not the file voiced)')
    finally: contract_check.LINES_FILE = None
    (v / 'status.md').write_text('## 4. Script cold review (gate 4)\n- [x] fresh review\n\n## 4b. Opening (hook only)\n- [x] **Albert approved the opening** (date)\n')
    rc, out = sh('pipeline/voice/launch_job.py', 'p', other, '--hook-only', '--timeout', '1200')
    expect('FAIL DATES' in out and 'twenty-two January' in out and 'would be REFUSED' in out, f'the dry run did not print the bare-date refusal for the voiced file: {out[-400:]}')
    rc, out = sh('pipeline/qa/contract_check.py', v, '--stage', 'voice', '--lines', d / 'missing.json'); expect(rc != 0 and 'not a file' in out, 'contract_check --lines accepted a missing file')

# ---- 4: deliver.py
import deliver
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); v = d / 'content/2026-01-01-case'; v.mkdir(parents=True)
    mj = json.dumps({'repo_id': 'Greattests/youtube-studio-media', 'folder': 'videos/2026-01-01-case/', 'files': {}}, indent=2) + '\n'; (v / 'media.json').write_text(mj)
    ups = []; up = lambda *a: ups.append(a); pre = lambda *a: (1, 'PACE: FAIL\n')
    mp4, md, mkv = d / 'a.mp4', d / 'final_check.md', d / 'a.mkv'
    for f in (mp4, md, mkv): f.write_bytes(b'x' * 50)
    rc, out = deliver.deliver(v, mkv, 'full-v1-a.mkv', upload=up, pre=pre); expect(rc == 2 and not ups, f'an .mkv was delivered without pre_albert: {rc} {out}')
    rc, out = deliver.deliver(v, md, 'full-v1-notes.mp4', upload=up, pre=pre); expect(rc == 2 and not ups, 'a .md named .mp4 was accepted')
    rc, out = deliver.deliver(v, mp4, 'full-v1-a.md', upload=up, pre=pre); expect(rc == 2 and not ups, 'an .mp4 named .md (skips pre_albert) was accepted')
    rc, out = deliver.deliver(v, mp4, 'full-v1-a.mp4', for_review='short', upload=up, pre=pre); expect(rc == 2 and not ups, f'a short --for-albert-review reason was checked only AFTER the upload: ups={ups}')
    try: rc, out = deliver.deliver(v, mp4, 'full-v1-a.mp4', upload=up, pre=pre, dry_run=True)
    except TypeError: rc, out = 9, ['no dry_run']
    expect(rc == 0 and not ups and (v / 'media.json').read_text() == mj and 'DRY RUN' in out[0], f'dry run uploaded or wrote media.json: {out}')
    rc, out = sh('scripts/deliver.py', v, '--file', mp4, '--name', 'full-v1-a.mp4', '--dry-run'); expect(rc == 0 and 'DRY RUN' in out and (v / 'media.json').read_text() == mj, f'CLI --dry-run failed: {out[-300:]}')
    rc, out = sh('scripts/deliver.py', v, '--file', mp4, '--name', 'full-v1-a.mp4', '--for-albert-review', 'x', '--dry-run'); expect(rc == 2, 'CLI: short reason not refused in a dry run')

# ---- 5: BARE_DATE case
for s in ('one may happen', 'Nine march past', 'we may march on a one march'): expect(contract_check.bare_dates(s) == [], f'plain English flagged as a date: {s!r}')
expect(contract_check.bare_dates('on twenty-two January') and contract_check.bare_dates('Nine March it was') and contract_check.bare_dates('on THIRTY-ONE January'), 'a real bare date was missed')

# ---- 6: retake swap
import retake_passages as rp
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d); fp, rk = d / 'full', d / 'retake'
    for p in (fp, rk): (p / 'wav').mkdir(parents=True)
    (fp / 'wav/000.wav').write_bytes(b'o'); (rk / 'wav/000.wav').write_bytes(b'n')
    sub = [dict(text='t', full_row=0)]
    try: rp.swap(sub, fp, rk, rk); r = False
    except SystemExit as e: r = 'retake pick' in str(e)
    except Exception: r = False
    expect(r and (rk / 'wav/000.wav').read_bytes() == b'n' and not (rk / 'retake.json').exists(), 'swap wrote over the retake pick folder')
    (d / 'sub.json').write_text(json.dumps(sub))
    rc, out = sh('pipeline/voice/retake_passages.py', 'swap', d / 'sub.json', fp, rk, d / 'new'); expect(rc != 0 and not (d / 'new').exists(), f'swap ran without --lines: {out[-200:]}')

# ---- 7: at_time
with tempfile.TemporaryDirectory() as d:
    v = pathlib.Path(d); (v / 'voice').mkdir()
    (v / 'voice/hook_durs.json').write_text(json.dumps(dict(durs=[10.0])))
    (v / 'voice/hook_sentences.json').write_text(json.dumps([dict(text='Hook.', t0=0, dur=9, sec='Hook')]))
    (v / 'voice/body_sentences.json').write_text(json.dumps([dict(text='Body.', t0=0, dur=5, sec='C1')]))
    rc, out = sh('pipeline/qa/at_time.py', v, 'abc'); expect(rc == 2 and 'Traceback' not in out and 'not a time' in out, f'a bad time gave a traceback or the wrong code: rc {rc} {out[-200:]}')
    rc, out = sh('pipeline/qa/at_time.py', v, '5:00'); expect(rc == 2 and 'past the end (video is 0:15)' in out and 'Traceback' not in out, f'a time past the end: rc {rc} {out[-200:]}')
    rc, out = sh('pipeline/qa/at_time.py', v, '0:12'); expect(rc == 0 and 'Body.' in out, f'a good time failed: {out[-200:]}')

# ---- 8: qa_report --help
rc, out = sh('pipeline/qa/qa_report.py', '--help'); expect(rc == 0 and 'Combined QA report' in out, f'qa_report --help exits {rc}')

# ---- 9: prep_lines dates
import prep_lines as pl
pl.load_pron(None)
for s, want in [('It fell 0 March.', '0 March'), ('It fell in March 3 times.', 'March 3 times'), ('March 5 years on.', 'March 5 years'), ('Listed on 22 January.', 'the twenty-second of January'), ('On March 3 it fell.', 'March the third')]:
    expect(want in pl.spoken_dates(s), f'spoken_dates({s!r}) = {pl.spoken_dates(s)!r}, want {want!r} in it')
expect('zeroth' not in pl.spoken_dates('0 March') and 'zeroth' not in pl.say('0 March'), '"0 March" became "the zeroth"')

# ---- 10: render_video flag as reason
rc, out = sh('pipeline/render/engine/render_video.py', '/nonexistent-video', '/tmp/rv-1217-never-made', '--for-albert-review', '--allow-plan-holds')
expect(rc != 0 and 'needs a reason' in out and not pathlib.Path('/tmp/rv-1217-never-made').exists(), f'--allow-plan-holds was taken as the reason: {out[-250:]}')
src = (ROOT / 'pipeline/render/engine/render_video.py').read_text()
expect('if _note:' in src, 'render_video swallows the plan_holds note when spec.py cannot load')

print('\n'.join(fails) if fails else 'review 17 Dec 2026 gates test: all good (10 findings)'); sys.exit(1 if fails else 0)
