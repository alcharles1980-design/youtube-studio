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
    rbox = lambda kind: {'cold': 'cold_review_prompt.md', 'viewer': 'value_review_prompt.md', 'pictures': 'visual_review_prompt.md', 'opening': 'Fresh opening review'}[kind]
    def put_word(kind, text, no=False, date='15 Dec 2026'):
        st = c / 'status.md'; t = st.read_text(); sec = {'cold': '## 4.', 'viewer': '## 4.', 'pictures': '## 6.', 'opening': '## 4b.'}[kind]
        i = t.index(sec); j = t.index('\n', t.index(rbox(kind), i)); form = f' **Albert ({date}{", no" if no else ""}):** "{text}"'
        st.write_text(t[:j] + form + t[j:])
    # five scored cold rounds in the log and as files, no word of his
    T.add_rows('cold', 5)
    for i in range(1, 6): (c / 'audits' / f'2026-12-14_scorecard_draft{i}.md').write_text('Score: 86/100\n')
    ok(fail(lines('GATE-4')), 'GATE-4 must FAIL with 5 scored rounds and no word: ' + str(lines('GATE-4'))[:200])
    # a [~] reason written by an agent cannot waive it
    # one word allows ONE more round: 3 + 1 = 4 rounds are allowed, 5 are not
    put_word('cold', 'TEST ONLY not Albert, keep going')
    ok(fail(lines('GATE-4')), 'one word must not allow the fifth round (3 + 1 = 4): ' + str(lines('GATE-4'))[:200])
    put_word('cold', 'TEST ONLY not Albert, and again')
    ok(not fail(lines('GATE-4')) and any('PASS' in l for l in lines('GATE-4')), 'two words allow rounds 4 and 5: ' + str(lines('GATE-4'))[:200])
    # a word dated BEFORE the latest round does not allow a later round
    st = c / 'status.md'; t = st.read_text(); st.write_text(re.sub(r'\*\*Albert \(15 Dec 2026\)', '**Albert (10 Dec 2026)', t))
    ok(fail(lines('GATE-4')), 'words dated before the latest round (14 Dec) allow nothing: ' + str(lines('GATE-4'))[:200])
    st.write_text(t)
    # a word on another box of the section, and a "no", allow nothing
    st.write_text(re.sub(r' \*\*Albert \(15 Dec 2026\):\*\* "[^"]*"', '', t)); put_word('viewer', 'TEST ONLY not Albert, on the viewer box'); put_word('viewer', 'TEST ONLY not Albert, on the viewer box again'); put_word('cold', 'TEST ONLY not Albert, refused', no=True)
    ok(fail(lines('GATE-4')), 'a word on another box, and a no, allow no round: ' + str(lines('GATE-4'))[:200])
    # renaming the files cannot lower the count (the log still has 5 rows); deleting the log rows cannot either (the files remain)
    put_word('cold', 'TEST ONLY not Albert, one'); st.write_text(re.sub(r' \*\*Albert \(15 Dec 2026\):\*\* "TEST ONLY not Albert, one"', '', st.read_text()))
    for f in (c / 'audits').glob('*scorecard*'): f.rename(c / 'audits' / (f.name.replace('scorecard', 'moved')))
    ok(fail(lines('GATE-4')), 'renaming the scorecards must not lower the count: ' + str(lines('GATE-4'))[:200])
    for f in (c / 'audits').glob('*moved*'): f.rename(c / 'audits' / (f.name.replace('moved', 'scorecard')))
    (S / 'evals/gate_log.csv').write_text(','.join(HEADER) + '\n')
    ok(fail(lines('GATE-4')), 'deleting the gate_log rows must not lower the count (the files remain): ' + str(lines('GATE-4'))[:200])
    # the other scored gates are checked by the same function (R25)
    for f in (c / 'audits').glob('*scorecard*'): f.unlink()
    T.add_rows('viewer', 6)
    ok(fail(lines('ROUNDS-VIEWER')), 'a 6th viewer round (3 + the two words on the viewer box = 5) must FAIL: ' + str(lines('ROUNDS'))[:200])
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
