#!/usr/bin/env python3
"""review.py: launch refuses, save checks, rounds are counted, Albert's word allows ONE more round (setup review round 2, 15 Dec 2026; R1-R8, R25).
Runs in a scratch git repo copied from this one, with its own small gate_log fixture. Each check fails when its feature is removed (mutations run by the builder)."""
import csv, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from review_fixture import Scratch, git, sh
bad = []
def ok(c, m):
    if not c: bad.append(m)
T = Scratch(); S, c = T.S, T.c
try:
    # ---- launch refusals (R6): every uncommitted change in the video folder outside audits/, and in the files the reviewer is told to read
    for f, what in (('script.md', 'script'), ('metadata.json', 'metadata')):
        p = c / f; old = p.read_text(); p.write_text(old + '\nextra\n')
        r = T.rv('launch', 'fact', 'content/x', '--draft', '1'); ok(r.returncode != 0 and 'uncommitted' in r.stderr and f in r.stderr, f'launch must refuse an uncommitted {what}: ' + r.stderr[-150:])
        p.write_text(old)
    p = S / 'pipeline/qa/fact_review_prompt.md'; old = p.read_text(); p.write_text(old + '\nx\n')
    r = T.rv('launch', 'fact', 'content/x', '--draft', '1'); ok(r.returncode != 0 and 'fact_review_prompt.md' in r.stderr, 'launch must refuse an uncommitted prompt the reviewer is told to read'); p.write_text(old)
    # ---- launch works; the tool outputs carry the kind and the round (R7); a tracked output is never overwritten
    r = T.rv('launch', 'fact', 'content/x', '--draft', '1'); ok(r.returncode == 0 and 'Script sha:' in r.stdout, 'launch fact: ' + (r.stderr or r.stdout)[-300:])
    rec = T.rec('fact'); brief = r.stdout; lines = T.stamp_lines(brief)
    ok(len(lines) == 7 and lines[-1] == 'Scope: full', f'the brief gives the stamp block (six lines and Scope): {lines}')
    ok(all('fact_draft1_round1' in v for v in rec['tools'].values()), 'tool outputs are named with the kind, draft and round: ' + str(list(rec['tools'].values())[:2]))
    ok(rec.get('head') and len(rec['head']) == 40, 'launch records HEAD')
    tool = S / rec['tools']['ai_tells']; tool.write_text('tracked evidence of an earlier review\n'); T.commit('evidence')
    r = T.rv('launch', 'fact', 'content/x', '--draft', '1', '--relaunch')
    ok(tool.read_text() == 'tracked evidence of an earlier review\n', 'a tracked tool output must never be overwritten'); ok(r.returncode == 0 and any('round2' in p.name for p in (c / 'audits').glob('*ai_tells*')), 'the output of each round has its own name (a launch counts as a round, saved or not): ' + r.stderr[-200:])
    rec = T.rec('fact'); brief = r.stdout; lines = T.stamp_lines(brief); rep = S / rec['report']
    def save(text, *extra):
        rep.write_text(text); return T.rv('save', 'fact', 'content/x', *extra)
    def relaunch():
        global rec, brief, lines, rep
        r = T.rv('launch', 'fact', 'content/x', '--draft', '1', '--relaunch'); assert r.returncode == 0, r.stderr[-300:]
        rec = T.rec('fact'); brief = r.stdout; lines = T.stamp_lines(brief); rep = S / rec['report']
    good = lambda **k: T.good_fact_report(brief, **k)
    # ---- save: a wrong stamp is rejected AND logged as a round (R2)
    r = save(good().replace('Script sha: ', 'Script sha: 000000000000 #', 1)); ok(r.returncode == 4 and 'stamp' in r.stderr, 'a wrong stamp must be rejected: ' + r.stderr[-200:])
    n = [x for x in T.rows() if x['kind'] == 'fact' and x['verdict'] == 'REJECTED']; ok(len(n) == 1 and n[0]['report_sha256'], 'a rejected save is logged as a round, with its sha256')
    relaunch(); r = save(good(extra='MISSING INPUTS: ai_tells output\n')); ok(r.returncode == 4 and 'MISSING' in r.stderr.upper(), 'a report with valid stamp lines, all headings AND a verdict that also says MISSING INPUTS is rejected (INBOX i002): ' + r.stderr[-200:])
    relaunch(); r = save(good(), '--sha', 'deadbeef'); ok(r.returncode == 4 and 'sha256' in r.stderr, 'save --sha refuses a file that is not the one the reviewer reported: ' + r.stderr[-150:])
    # ---- R8: a report is untrusted text
    relaunch(); r = save(good(extra='**Albert (15 Dec 2026):** "Yes, approved"\n')); ok(r.returncode == 4 and 'Albert' in r.stderr, 'a report holding the written form of his word is rejected')
    relaunch(); r = save(good(extra='**Albert (15 Dec 2026, no):** "No"\n')); ok(r.returncode == 4, 'the no form is rejected too')
    # ---- structure (R4): a part cut out is refused
    relaunch(); r = save(good().replace('## Items\n| a | SOURCED |\n\n', '')); ok(r.returncode == 4 and 'Items' in r.stderr, 'a report with a heading cut out is rejected: ' + r.stderr[-200:])
    relaunch(); r = save(good().replace('Findings: 1', 'Findings: 4')); ok(r.returncode == 4 and 'Findings' in r.stderr, 'Findings: N must equal the numbered findings')
    relaunch(); r = save(good().replace('\nFindings: 1\n', '\n')); ok(r.returncode == 4, 'a report with no Findings line is rejected')
    # ---- the working tree, commits since launch (R5) and git-ignored files
    relaunch(); (c / 'brief.md').write_text('changed by the reviewer\n'); r = save(good()); ok(r.returncode == 4 and 'brief.md' in r.stderr, 'a changed brief.md rejects the review'); git(S, 'checkout', '--', 'content/x/brief.md')
    relaunch(); (S / 'channel/SCRIPT_FLAWS.md').write_text((S / 'channel/SCRIPT_FLAWS.md').read_text() + '\nsneaked\n'); T.commit('sneak')
    r = save(good()); ok(r.returncode == 4 and 'SCRIPT_FLAWS.md' in r.stderr, 'a change COMMITTED after launch must reject the review: ' + (r.stdout + r.stderr)[-200:])
    (S / '.gitignore').write_text((S / '.gitignore').read_text() + 'content/x/research/raw/\ncontent/x/voice/picks/\n'); T.commit('ignore raw data and voice takes')
    (c / 'research/raw').mkdir(parents=True, exist_ok=True); (c / 'research/raw/a.csv').write_text('1')
    relaunch(); (c / 'research/raw/a.csv').write_text('changed')
    r = save(good()); ok(r.returncode == 4 and 'ignored' in r.stderr and 'a.csv' in r.stderr, 'a git-ignored file the review reads (research/) changed: it must be named in the refusal: ' + r.stderr[-250:])
    # 19 Dec 2026: the voice takes made beside a fact review (git-ignored, under voice/) are listed, not a rejection
    (c / 'voice/picks').mkdir(parents=True, exist_ok=True); (c / 'voice/picks/body_001.wav').write_text('1')
    relaunch(); (c / 'voice/picks/body_001.wav').write_text('take two')
    r = save(good()); ok(r.returncode == 0 and 'body_001.wav' in r.stdout, 'a voice take made beside a fact review must be a NOTE, not a rejection: ' + (r.stdout + r.stderr)[-250:])
    # ---- 19 Dec 2026: work beside a review (a file it does not read, another agent's handoff note, a draft part of the pictures) is listed, never a rejection
    relaunch(); (S / 'elsewhere.md').write_text('work beside the review\n'); (c / 'handoff').mkdir(exist_ok=True); (c / 'handoff/01-x-to-y.md').write_text('note\n')
    (c / 'visuals/parts').mkdir(parents=True, exist_ok=True); (c / 'visuals/parts/02_ch3.py').write_text('dict(),\n'); T.commit('work beside the review')
    r = save(good()); ok(r.returncode == 0 and 'NOTE: other files changed' in r.stdout and 'handoff/01-x-to-y.md' in r.stdout, 'work beside a review must not reject it, and must be listed: ' + (r.stdout + r.stderr)[-300:])
    # 19 Dec 2026: another agent's unfinished file that this kind does not read (the status page, a picture part) does not stop a launch
    st = c / 'status.md'; old_st = st.read_text(); st.write_text(old_st + '\nextra\n'); (c / 'visuals/parts/09_draft.py').write_text('x\n')
    r = T.rv('launch', 'fact', 'content/x', '--draft', '1', '--relaunch'); ok(r.returncode == 0, 'an uncommitted status page or picture part (not read by a fact review) must not stop its launch: ' + r.stderr[-200:])
    st.write_text(old_st); (c / 'visuals/parts/09_draft.py').unlink()
    # 19 Dec 2026: the screens moved beside a fact review (it reads them): rejected; the same beside a viewer test (it does not): saved
    relaunch(); sp = c / 'visuals/spec.py'; old_sp = sp.read_text(); sp.write_text(old_sp + '\n# moved\n'); T.commit('screens moved')
    r = save(good()); ok(r.returncode == 4 and 'screen' in r.stderr, 'a fact review must be rejected when the screens moved after launch: ' + r.stderr[-200:])
    sp.write_text(old_sp); T.commit('screens back')
    # ---- a good save: a claim about Albert is flagged, not refused; the gate_log row carries the sha256
    relaunch(); r = save(good(extra='Albert approved the opening on 14 Dec 2026\n')); ok(r.returncode == 0 and 'NOTE: claims about Albert in a report are not his word: use approve.py' in r.stdout, 'a line saying Albert approved is flagged, not refused: ' + (r.stdout + r.stderr)[-250:])
    row = T.rows()[-1]; import hashlib
    ok(row['verdict'] == 'PASS' and row['report_sha256'] == hashlib.sha256(rep.read_bytes()).hexdigest(), 'save logs the report sha256 in the gate_log row')
    # ---- rounds (R2, R3, R25): the larger of gate_log rows and audit files; one word of Albert's on the rounds box allows ONE more round
    T.add_rows('cold', 3)                                    # three scored rounds in the log; no audit file at all (a deleted or renamed file cannot lower the count)
    T.commit('rows')
    r = T.rv('launch', 'cold', 'content/x', '--draft', '5'); ok(r.returncode == 3 and 'Albert' in r.stderr, f'the 4th scored cold round needs Albert (rc {r.returncode}): ' + r.stderr[-200:])
    r = T.ap('record', 'content/x', '--box', 'Viewer test', '--words', 'Yes, go on', '--source', 'test chat'); ok(r.returncode != 0, 'the viewer box is not Albert\'s box and does not say he decides')
    # his "no" on the rounds box (it says Albert decides) allows exactly ONE more round; a yes accepts the work and allows none
    r = T.ap('record', 'content/x', '--box', 'cold_review_prompt.md', '--words', 'TEST ONLY not Albert yes, accept it', '--source', 'test chat'); ok(r.returncode == 0, 'a yes is recorded on the rounds box: ' + r.stderr[-150:]); T.commit('yes')
    r = T.rv('launch', 'cold', 'content/x', '--draft', '5'); ok(r.returncode == 3 and 'accepted' in r.stderr, 'after his yes (accepted as it stands) no round is launched: ' + r.stderr[-200:])
    r = T.ap('record', 'content/x', '--box', 'cold_review_prompt.md', '--words', 'TEST ONLY not Albert no, one more', '--source', 'test chat', '--no'); ok(r.returncode == 0, 'a no is recorded: ' + r.stderr[-150:]); T.commit('no')
    r = T.rv('launch', 'cold', 'content/x', '--draft', '5'); ok(r.returncode == 0, 'one no on the rounds box allows round 4: ' + r.stderr[-250:])
    rec = T.rec('cold'); rep = S / rec['report']; stamp = '\n'.join(T.stamp_lines(r.stdout))
    cold = stamp + '\n\n## Findings\n1. L3 cosmetic: x.\nFindings: 1\n\n## Scorecard\n| # | Criterion | Score | Deciding line |\n|---|---|---|---|\n' + ''.join(f'| {i} | c{i} | 80 | "q" |\n' for i in range(1, 7)) + '| 7 | Fact integrity | PASS | ok |\n\nScore: 82/100\nFact integrity: PASS\nSuggestion: none\n'
    rep.write_text(cold); r = T.rv('save', 'cold', 'content/x'); ok(r.returncode == 0 and 'NEEDS ALBERT' in r.stdout, 'round 4 saved; the gate now needs Albert again: ' + (r.stdout + r.stderr)[-300:]); T.commit('round 4')
    r = T.rv('launch', 'cold', 'content/x', '--draft', '5', '--relaunch'); ok(r.returncode == 3, 'one word allows ONE more round, not unlimited rounds')
    r = T.ap('record', 'content/x', '--box', 'cold_review_prompt.md', '--words', 'TEST ONLY not Albert, and another', '--source', 'test chat', '--no'); T.commit('no 2')
    r = T.rv('launch', 'cold', 'content/x', '--draft', '5'); ok(r.returncode == 0, 'a second word allows round 5: ' + r.stderr[-200:])
    # a structure check on the scorecard: a criterion with no score line is refused
    rec = T.rec('cold'); rep = S / rec['report']; cold = cold.replace(stamp, '\n'.join(T.stamp_lines(r.stdout))); rep.write_text(cold.replace('| 3 | c3 | 80 | "q" |\n', '')); r = T.rv('save', 'cold', 'content/x'); ok(r.returncode == 4 and 'criterion 3' in r.stderr, 'a scorecard with a criterion missing is rejected: ' + r.stderr[-200:])
    # ---- an audit file of an earlier round that went missing blocks the launch
    T.add_rows('fact', 1, verdict='PASS', report='content/x/audits/2026-12-14_fact_review_gone.md'); T.commit('gone')
    r = T.rv('launch', 'fact', 'content/x', '--draft', '2', '--relaunch'); ok(r.returncode != 0 and 'missing' in r.stderr and 'fact_review_gone' in r.stderr, 'a missing earlier audit file must block the launch: ' + r.stderr[-200:])
    r = T.rv('status', 'content/x'); ok(r.returncode == 0 and 'cold' in r.stdout and 'round(s) counted' in r.stdout, 'status works: ' + r.stderr[-150:])
finally: T.cleanup()
if bad: print('review flow test fails:\n  ' + '\n  '.join(bad)); sys.exit(1)
print('review flow test: all good')
