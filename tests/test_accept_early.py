#!/usr/bin/env python3
"""Albert's recorded yes on the rounds box accepts the cold review and the viewer test at ANY round count (31 Dec 2026). review.py already refused a further
round for an accepted script, but the voice-stage contract check demanded one unless the rounds were past the limit. The fact review is never waived.
Temp folder, real status page, approvals ledger, review files and gate_log rows; nothing is stubbed. Every word below is a test fixture, not Albert.
Run: python3 tests/test_accept_early.py"""
import pathlib, shutil, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'pipeline/qa')); sys.path.insert(0, str(ROOT / 'scripts'))
import versions, approve, contract_check as cc
engine = versions.engine
bad = []
def ok(c, m):
    if not c: bad.append(m)

WORDS = 'TEST ONLY not Albert: accept it'
BOX = 'Fresh agent with `pipeline/qa/cold_review_prompt.md`: at most 7 rounds, then Albert decides'
MARK = {'yes': '', 'no': ', no', 'not-yet': ', not yet'}

def row(day, box, yn='yes', video='x', words=WORDS):
    return f'| {day} Dec 2026 | {video} | {box} | "{words}" | {yn} | TEST ONLY fixture |\n'

def case(cold=5, viewer=5, word='yes', day=31, changed=False, fact='PASS', score=83, viewer_says='PASS', typed=False, counts=None,
         edit=lambda v, status, rows: (status, rows)):
    """One video folder: `cold` / `viewer` scored rounds dated 30 Dec 2026 (gate_log rows; the last one saved), his word dated `day` Dec, and with
    changed=True a later draft that only the fact review read. -> {label: [(level, message)]}."""
    tmp = pathlib.Path(tempfile.mkdtemp()); v = tmp / 'content' / 'x'
    keep = engine.ROOT, approve.LEDGER
    try:
        (v / 'audits').mkdir(parents=True); (tmp / 'memory').mkdir(); (tmp / 'evals').mkdir()
        engine.ROOT, approve.LEDGER = tmp, tmp / 'memory/APPROVALS.md'
        (v / 'claims.yaml').write_text('claims: []\n')
        script = lambda n: (v / 'script.md').write_text(f'# S\n\n## Hook\n[note] Spoken words, draft {n}.\n\n## Sources\n')
        stamp = lambda: f"Script sha: {versions.sha(v / 'script.md')}\nClaims sha: {versions.sha(v / 'claims.yaml')}\nScreen sha: {versions.screen_sha(v)}\n"
        script(1)
        (v / 'audits/2026-12-30_scorecard_draft1.md').write_text(stamp() + f'\nScore: {score}/100\nFact integrity: PASS\n')
        (v / 'audits/2026-12-30_value_review_draft1.md').write_text(stamp() + f'\nViewer test: {viewer_says}\n')
        if changed: script(2)
        if fact: (v / 'audits/2026-12-31_fact_review_draft2.md').write_text(stamp() + f'\nFact integrity: {fact}\n')
        rows = [f'2026-12-30,x,{k},d,{i},{"FIX FIRST" if k == "cold" else "PASS"}' for k, n in (('cold', cold), ('viewer', viewer)) for i in range(1, n + 1)]
        (tmp / 'evals/gate_log.csv').write_text('\n'.join(['date,video,kind,draft,round,verdict'] + rows) + '\n')
        line = f'- [x] {BOX}' + (f' **Albert ({day} Dec 2026{MARK[word]}):** "{WORDS}"' if word else '')
        status = f'## 4. Script cold review (gate 4)\n{line}\n- [x] Viewer test (`pipeline/qa/value_review_prompt.md`)\n'
        n = counts or (cold, viewer); rows = []
        if word and not typed: rows = [row(day, f'{BOX} [rounds when recorded: cold={n[0]} viewer={n[1]}]', word)]
        status, rows = edit(v, status, rows)
        (v / 'status.md').write_text(status)
        approve.LEDGER.write_text('| date | video | box | words | answer | source |\n|---|---|---|---|---|---|\n' + ''.join(rows))
        out = []
        cc.check_cold_viewer(v, lambda l, m: out.append((l, m)), 'voice')
        cc.check_reviewed(v, lambda l, m: out.append((l, m)), 'voice')
        return {k: [(l, m) for l, m in out if m.startswith(k)] for k in ('SCORECARD', 'VALUE_REVIEW', 'REVIEWED-VERSION')}
    finally:
        engine.ROOT, approve.LEDGER = keep; shutil.rmtree(tmp, ignore_errors=True)

lv = lambda r, k: [l for l, _ in r[k]]

r = case()
ok(lv(r, 'SCORECARD') == ['PASS'], f'accepted at 5 rounds, score 83: the cold review passes by his word: {r["SCORECARD"]}')
ok(WORDS in r['SCORECARD'][0][1] and '2026-12-31' in r['SCORECARD'][0][1], f'the PASS line quotes his word and its day: {r["SCORECARD"]}')
r = case(viewer_says='FIX FIRST'); ok(lv(r, 'VALUE_REVIEW') == ['PASS'], f'accepted at 5 rounds: a viewer test that is not a pass is accepted too: {r["VALUE_REVIEW"]}')
for name, kw in (('no word', dict(word=None)), ('a word dated before the latest review', dict(day=29)), ('a no', dict(word='no')), ('a not yet', dict(word='not-yet')), ('a word typed by hand', dict(typed=True))):
    r = case(viewer_says='FIX FIRST', **kw)
    ok(lv(r, 'SCORECARD') == ['FAIL'] and lv(r, 'VALUE_REVIEW') == ['FAIL'], f'{name} accepts nothing: {r["SCORECARD"]} {r["VALUE_REVIEW"]}')
    r = case(changed=True, **kw)
    ok(lv(r, 'SCORECARD') == ['FAIL'] and lv(r, 'VALUE_REVIEW') == ['FAIL'], f'{name} accepts no earlier draft: {r["SCORECARD"]} {r["VALUE_REVIEW"]}')
# he accepted, then asked for one change: only the fact review is run again
r = case(changed=True)
ok(lv(r, 'SCORECARD') == ['PASS'] and lv(r, 'VALUE_REVIEW') == ['PASS'], f'accepted, then the draft changed: cold and viewer pass by his word: {r["SCORECARD"]} {r["VALUE_REVIEW"]}')
ok(WORDS in r['VALUE_REVIEW'][0][1], f'the viewer line quotes his word: {r["VALUE_REVIEW"]}')
ok(lv(r, 'REVIEWED-VERSION') == ['PASS'], f'with a current passing fact review: {r["REVIEWED-VERSION"]}')
for name, fact in (('missing', None), ('failing', 'FAIL')):
    r = case(changed=True, fact=fact); ok(lv(r, 'REVIEWED-VERSION') == ['FAIL'], f'a {name} fact review is never waived by his word: {r["REVIEWED-VERSION"]}')
# Marvell's shape: viewer at the limit of 7, cold under it (engine's 'decided' names the viewer only); his yes was asked about the cold score
r = case(cold=6, viewer=7, score=84)
ok(lv(r, 'SCORECARD') == ['PASS'], f'his yes with the viewer at the limit and cold under it accepts the cold review: {r["SCORECARD"]}')
# past the limit: as before
r = case(cold=8, viewer=8, viewer_says='FIX FIRST'); ok(lv(r, 'SCORECARD') == ['PASS'] and lv(r, 'VALUE_REVIEW') == ['PASS'], f'past the limit, accepted: {r}')
r = case(cold=8, viewer=8, word=None, viewer_says='FIX FIRST'); ok(lv(r, 'SCORECARD') == ['FAIL'] and lv(r, 'VALUE_REVIEW') == ['FAIL'], f'past the limit, no word: {r}')
# a round launched after the counts his word was recorded with reopens it
r = case(cold=6, viewer=5, counts=(5, 5)); ok(lv(r, 'SCORECARD') == ['FAIL'], f'a later cold round than his word saw: {r["SCORECARD"]}')
r = case(cold=6, viewer=7, counts=(5, 7)); ok(lv(r, 'SCORECARD') == ['FAIL'], f'the same with the viewer at the limit: {r["SCORECARD"]}')


# ---- where his yes must NOT count (up to the limit)
LAB = f'{BOX} [rounds when recorded: cold=5 viewer=5]'
both = lambda r: (lv(r, 'SCORECARD'), lv(r, 'VALUE_REVIEW'))
def refused(name, **kw):
    r = case(viewer_says='FIX FIRST', **kw); ok(both(r) == (['FAIL'], ['FAIL']), f'{name} accepts nothing: {r["SCORECARD"]} {r["VALUE_REVIEW"]}')
def accepted(name, **kw):
    r = case(viewer_says='FIX FIRST', **kw); ok(both(r) == (['PASS'], ['PASS']), f'{name}: both pass by his word: {r["SCORECARD"]} {r["VALUE_REVIEW"]}')
def on_box(line_start):
    """His word sits on another box of the page; the rounds box has none."""
    def edit(v, status, rows):
        word = f' **Albert (31 Dec 2026):** "{WORDS}"'
        status = status.replace(word, '')
        if line_start == 'viewer': status = status.replace('value_review_prompt.md`)', 'value_review_prompt.md`)' + word)
        else: status += f'## 7. Voice\n- [x] **Albert** listened{word}\n'
        return status, [row(31, 'Viewer test' if line_start == 'viewer' else '**Albert** listened [rounds when recorded: cold=5 viewer=5]')]
    return edit
refused('a word on the viewer box, not the rounds box', edit=on_box('viewer'))
refused('a word on a box of another section', edit=on_box('other'))
refused('a ledger row of another video', edit=lambda v, s, rows: (s, [row(31, LAB, video='y')]))
refused('a ledger row of another day', edit=lambda v, s, rows: (s, [row(30, LAB)]))
refused('a word copied by hand onto the rounds box from a yes he gave on another box', edit=lambda v, s, rows: (s, [row(31, 'Albert approved the opening')]))
refused('a word copied by hand from a yes on the pictures rounds box', edit=lambda v, s, rows: (s, [row(31, 'Pictures cold review [rounds when recorded: pictures=9]')]))
def late_round(v, status, rows):
    with open(engine.ROOT / 'evals/gate_log.csv', 'a') as f: f.write('2027-01-01,x,cold,d,6,FIX FIRST\n2027-01-01,x,viewer,d,6,PASS\n')
    return status, [row(31, f'{BOX} [rounds when recorded: cold=6 viewer=6]')]
refused('a word dated before the latest scored round (the saved review is older than the word)', edit=late_round)
for yn, mark in (('no', ', no'), ('not-yet', ', not yet')):
    def later(v, status, rows, yn=yn, mark=mark):
        return status.replace(f'"{WORDS}"', f'"{WORDS}" **Albert (31 Dec 2026{mark}):** "TEST ONLY not Albert: stop"'), rows + [row(31, LAB, yn, words='TEST ONLY not Albert: stop')]
    refused(f'a yes followed by a "{yn}"', edit=later)

# ---- where it MUST count
accepted('the same short answer first given on another box that day, then on the rounds box', edit=lambda v, s, rows: (s, [row(31, 'Albert approved the opening')] + rows))
accepted('the same short answer first given on the pictures rounds box', edit=lambda v, s, rows: (s, [row(31, 'Pictures cold review [rounds when recorded: pictures=9]')] + rows))
accepted('a no followed by his yes', edit=lambda v, s, rows: (s.replace('**Albert', '**Albert (30 Dec 2026, no):** "TEST ONLY not Albert: no" **Albert'), [row(30, LAB, 'no', words='TEST ONLY not Albert: no')] + rows))
accepted('a word dated the same day as the latest round', day=30)

# ---- a yes does not create or repair a review
def gone(v, status, rows):
    for f in (v / 'audits').glob('*_draft1.md'): f.unlink()
    return status, rows
refused('no saved review at all', edit=gone)
def unstamped(v, status, rows):
    for f in (v / 'audits').glob('*_draft1.md'): f.write_text(f.read_text().replace('Script sha:', 'Was sha:'))
    return status, rows
refused('a review that does not say which script it read (up to the limit)', edit=unstamped)
def new_promise(v, status, rows):
    (v / 'brief.md').write_text('# B\n\n## After watching\n- one\n- two\n- three\n')
    f = v / 'audits/2026-12-30_value_review_draft1.md'; f.write_text('Brief sha: 000000000000\n' + f.read_text())
    return status, rows
r = case(edit=new_promise); ok(lv(r, 'VALUE_REVIEW') == ['FAIL'], f'promises changed after the viewer test still need a new test (up to the limit): {r["VALUE_REVIEW"]}')

if bad: print('accept-early test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('accept-early test: all good')
