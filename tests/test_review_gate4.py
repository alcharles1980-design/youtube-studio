#!/usr/bin/env python3
"""contract_check: the round rule and the evidence rule, in one scratch repo (setup review round 2, 15 Dec 2026; R1-R4, R25, R26).
 - "at most 3 rounds, then Albert decides": rounds = the larger of the gate_log rows and the saved audit files; ONE yes-word of his on the gate's rounds box allows
   ONE more round; a word on another box, a "no" and an agent-written [~] reason allow none; renaming or deleting files cannot lower the count.
 - a review file counts only when its sha256 is in a gate_log row for that video and kind (a report typed by hand, or edited after saving, does not).
Every status page here is built from the template with ALL boxes of the section ticked, whatever their number (R26)."""
import csv, hashlib, pathlib, re, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from review_fixture import Scratch, ROOT, HEADER
bad = []
def ok(c, m):
    if not c: bad.append(m)
def tick_section(text, num):
    """Tick EVERY box of section `num` ("4" or "4b"); returns the text and how many boxes it ticked."""
    out, sec, n = [], None, 0
    for line in text.split('\n'):
        if line.startswith('## '):
            h = re.match(r'## (\d+[a-z]?)\.', line); sec = h.group(1) if h else None
        elif sec == num and re.match(r'\s*- \[ \] ', line): line = line.replace('[ ]', '[x]', 1); n += 1
        out.append(line)
    return '\n'.join(out), n
tmpl = (ROOT / 'content/_template/status.md').read_text()
status, n4 = tick_section(tmpl, '4'); ok(n4 >= 3, f'the template section 4 has {n4} boxes')
status, n4b = tick_section(status, '4b'); status, n6 = tick_section(status, '6')
T = Scratch(status_from=status); S, c = T.S, T.c
cc = lambda stage='voice': subprocess.run([sys.executable, 'pipeline/qa/contract_check.py', str(c), '--stage', stage], cwd=S, capture_output=True, text=True, timeout=300).stdout.splitlines()
def lines(label, stage='voice'): return [l for l in cc(stage) if label in l]
fail = lambda ls: any(l.lstrip().startswith('FAIL') for l in ls)
try:
    BOXQ = 'then Albert decides'
    def put_word(text, no=False, date='15 Dec 2026'):
        """His word goes onto the page ONLY through scripts/approve.py (a fake one: TEST ONLY not Albert)."""
        r = T.ap('record', 'content/x', '--box', BOXQ, '--words', text, '--source', 'TEST ONLY fixture', '--date', date, *(['--no'] if no else []))
        ok(r.returncode == 0, 'approve.py record failed: ' + r.stderr[-200:])
    s0 = (c / 'status.md').read_text(); i0 = s0.index('cold_review_prompt.md'); k0 = s0.rindex('- [x]', 0, i0)      # the rounds box is OPEN, as on a real page
    (c / 'status.md').write_text(s0[:k0] + '- [ ]' + s0[k0 + 5:])
    rfail = lambda ls: any('DECISION IS MISSING' in l for l in ls)
    keep_status, keep_ledger = (c / 'status.md').read_text(), (S / 'memory/APPROVALS.md').read_text()
    def reset_words(): (c / 'status.md').write_text(keep_status); (S / 'memory/APPROVALS.md').write_text(keep_ledger)
    # five scored cold rounds in the log and as files, no word of his
    T.add_rows('cold', 5, date='2026-12-14')
    for i in range(1, 6): (c / 'audits' / f'2026-12-14_scorecard_draft{i}.md').write_text('Score: 86/100\n')
    ok(rfail(lines('GATE-4')), 'GATE-4 must FAIL with 5 scored rounds and no word: ' + str(lines('GATE-4'))[:200])
    ok('ALBERT' in ' '.join(lines('GATE-4')), 'the failure must name his decision as what is missing')
    # a word TYPED BY HAND (not in memory/APPROVALS.md) counts for nothing (G3)
    st = c / 'status.md'; t0 = st.read_text(); j = t0.index('\n', t0.index('cold_review_prompt.md')); st.write_text(t0[:j] + ' **Albert (15 Dec 2026):** "TEST ONLY not Albert, typed by hand"' + t0[j:])
    ok(rfail(lines('GATE-4')), 'a word typed by hand must not allow anything: ' + str(lines('GATE-4'))[:200])
    reset_words()
    # a word dated BEFORE the latest round (14 Dec) counts for nothing, a yes or a no
    put_word('TEST ONLY not Albert, too early', date='10 Dec 2026')
    ok(rfail(lines('GATE-4')), 'a yes dated before the latest round must accept nothing: ' + str(lines('GATE-4'))[:200])
    reset_words(); put_word('TEST ONLY not Albert, too early no', no=True, date='10 Dec 2026')
    ok(rfail(lines('GATE-4')), 'a no dated before the latest round must allow nothing: ' + str(lines('GATE-4'))[:200])
    # a YES dated on or after the latest round: he accepts the work as it stands; the rule passes for EVERY kind of the section (viewer too); no further round
    reset_words(); T.add_rows('viewer', 6, date='2026-12-14'); put_word('TEST ONLY not Albert, accept it')
    ok(not fail(lines('GATE-4')) and any('PASS' in l for l in lines('GATE-4')), 'a yes dated after the latest round accepts: ' + str(lines('GATE-4'))[:200])
    ok(not fail(lines('ROUNDS-VIEWER')) or not lines('ROUNDS-VIEWER'), 'the yes accepts the viewer rounds of the section too: ' + str(lines('ROUNDS'))[:200])
    # a NO dated on or after the latest round: rework, exactly ONE more round
    reset_words(); (S / 'evals/gate_log.csv').write_text(','.join(HEADER) + '\n'); T.add_rows('cold', 5, date='2026-12-14')
    put_word('TEST ONLY not Albert, rework', no=True)
    ok(not rfail(lines('GATE-4')), 'a no allows the rounds already run and one more: ' + str(lines('GATE-4'))[:200])
    T.add_rows('cold', 1, date='2026-12-15'); ok(not rfail(lines('GATE-4')), 'one round after the no is allowed: ' + str(lines('GATE-4'))[:200])
    T.add_rows('cold', 1, date='2026-12-15'); ok(rfail(lines('GATE-4')), 'a second round after a no needs a new word: ' + str(lines('GATE-4'))[:200])
    # renaming the files cannot lower the count (the log still has the rows); deleting the log rows cannot either (the files remain)
    reset_words(); (S / 'evals/gate_log.csv').write_text(','.join(HEADER) + '\n'); T.add_rows('cold', 5, date='2026-12-14')
    for f in (c / 'audits').glob('*scorecard*'): f.rename(c / 'audits' / (f.name.replace('scorecard', 'moved')))
    ok(rfail(lines('GATE-4')), 'renaming the scorecards must not lower the count: ' + str(lines('GATE-4'))[:200])
    for f in (c / 'audits').glob('*moved*'): f.rename(c / 'audits' / (f.name.replace('moved', 'scorecard')))
    (S / 'evals/gate_log.csv').write_text(','.join(HEADER) + '\n')
    ok(rfail(lines('GATE-4')), 'deleting the gate_log rows must not lower the count (the files remain): ' + str(lines('GATE-4'))[:200])
    # the other scored gates are checked by the same function (R25)
    for f in (c / 'audits').glob('*scorecard*'): f.unlink()
    T.add_rows('viewer', 6)
    ok(fail(lines('ROUNDS-VIEWER')), 'a 6th viewer round with no word must FAIL: ' + str(lines('ROUNDS'))[:200])
    # ---- the evidence rule (R1, R4): a fact review typed by hand does not count; one the tool saved does; one edited after saving does not
    blk = subprocess.run([sys.executable, 'pipeline/qa/versions.py', 'block', 'fact', str(c)], cwd=S, capture_output=True, text=True).stdout
    rv = c / 'audits/2026-12-15_fact_review_draft1.md'; body = blk + '\nFact integrity: PASS\n'; rv.write_text(body)
    L = lines('REVIEWED-VERSION'); ok(fail(L) and 'not saved through the tool' in ' '.join(L), 'a hand-typed fact review must not count as evidence: ' + str(L)[:300])
    with open(S / 'evals/gate_log.csv', 'a', newline='') as fh:
        csv.DictWriter(fh, fieldnames=HEADER, lineterminator='\n').writerow(dict(date='2026-12-15', video='x', kind='fact', draft='1', round='1', verdict='PASS', report='content/x/audits/2026-12-15_fact_review_draft1.md', report_sha256=hashlib.sha256(rv.read_bytes()).hexdigest()))
    L = lines('REVIEWED-VERSION'); ok(not fail(L) and any(l.startswith('PASS') for l in L), 'a report whose sha256 is in the log counts: ' + str(L)[:300])
    rv.write_text(body.replace('PASS', 'PASS ')); L = lines('REVIEWED-VERSION'); ok(fail(L) and 'not saved through the tool' in ' '.join(L), 'a report edited after it was saved must not count: ' + str(L)[:300])
    rv.write_text(body); (c / 'audits/2026-12-15_fact_review_draft2.md').write_text(body)
    L = lines('REVIEWED-VERSION'); ok(fail(L), 'a second hand-typed copy (newest file, no row) must not count: ' + str(L)[:300])
finally: T.cleanup()
if bad: print('gate-4 test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('gate-4 test: all good')
