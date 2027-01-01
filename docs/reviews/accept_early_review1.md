Reviewed: 18f82bc315466a684ac29cd6d3b9d1fb7275736b
Verdict: FIX FIRST
REAL findings: 3
Area: review-gates

Base: origin/main (diff `origin/main...18f82bc3`). Tree clean before and after. The request did not carry a "READY FOR REVIEW" line; the main chat asked for the review directly, so it was done.

The change does what it is for on the three real videos. Three edge cases found by running the code are wrong. Each has a small fix.

## Findings
| Name | Label | Where | What | Exact fix |
|---|---|---|---|---|
| finding-1 | REAL | pipeline/qa/contract_check.py:1335 (cause: pipeline/qa/versions.py:258-259, the `stalebrief` test in review_status) | Accepts too much. The code says a changed brief still needs a new viewer test up to the limit. That holds only if the script did not change too. review_status looks at the brief only when the script is current, so script changed + promises changed = `stale`, and his yes passes it. Reproduced (A2 below): brief changed alone = FAIL; brief and script changed = PASS. On origin/main both FAIL. | When the viewer test is `stale`, also compare its "Brief sha:" with versions.brief_sha(v), and refuse if they differ. Best done in review_status (return a flag), because tests/test_scorecard_accepted.py passes a file name that does not exist, so reading the file in contract_check crashes it. Add the case "brief and script both changed". |
| finding-2 | REAL | pipeline/qa/contract_check.py:1315 | Accepts too much; needs a word typed by hand, so unlikely. He says yes on the rounds box, then no, both recorded; the same yes typed again by hand after the no is accepted, because the old yes row is still found. The ledger's last answer for that box is no. Reproduced (D below): cold review FAIL on origin/main, PASS here. This is not P141: that row is about another box and says the voice check is safe up to the limit. | Read `approve.in_force(e.ledger_rows())` in place of `e.ledger_rows()`. It drops a yes that a later no or not-yet on the same box took back. Tried: D fails again, tests/test_accept_early.py still passes. Add the case. |
| finding-3 | REAL | pipeline/qa/contract_check.py:1315-1320 with scripts/approve.py:109 (ledger_add) | Refuses too much. If he gave the same short answer ("Yes") to another box of that video earlier the same day, `approve.py record` on the rounds box writes the page but no new ledger row ("already in the ledger"). So there is no row with the rounds label, and the voice check fails the script he accepted. At the same moment gate_decision says accepted and review.py refuses another round, so the script is stuck. Reproduced with the real `record` (B1 below). It fails on the safe side, and `record --again` gets past it, but no message says so. tests/test_accept_early.py "the same short answer first given on another box" passes only because its fixture writes both rows, which the tool does not do without --again. | In ledger_add, treat a yes on a rounds box (label "[rounds when recorded") as a repeat only when same_box() is true, as is done for no and not-yet. Tried: B1 writes the second row; test_approve_flow, test_approve_close and test_not_yet pass. Make the test record through approve.record. |
| finding-4 | safe-but-noted | pipeline/qa/contract_check.py:1312 | Past the limit the check does not ask whether his word saw the later rounds of this kind. Cold at 7 and viewer at 5 when he said yes, then viewer rounds 6, 7, 8 the same day: 6 and 7 FAIL, 8 PASS. origin/main gives the same three answers, so this change does not cause it. review.py can launch those rounds because the viewer was under the limit when he spoke. | Follow-up: ask for the "seen" count past the limit too, when the row has the label. |
| finding-5 | safe-but-noted | pipeline/qa/contract_check.py:1314 | Missing test only. Taking out `if word[0] < max(rounds...)` leaves tests/test_accept_early.py green: in the late-round case gate_decision already refuses. Taking out the video-name, `yn == 'yes'` or `accepted` conditions also leaves it green; in the cases tested, another guard refuses first. The shipped conditions are right. | Follow-up test: viewer at the limit, a cold round dated after his word but within the recorded count. |
| finding-6 | cosmetic | pipeline/qa/contract_check.py, check_cold_viewer | "Albert accepted the fixed draft" is also printed for a draft changed after his yes, which he may not have seen. | Say "accepted the script on <date>; the draft may have changed since". |

## The checks
1. **Real videos, voice stage, before and after** (detached worktrees, only contract_check.py replaced; engine.py, versions.py, approve.py and contract_check.py on all three branches equal origin/main):
   - Credo: 1 FAIL to 0 FAIL. Cold review draft 14 (83) passes by "1. Yes".
   - Oracle: 2 FAIL to 0 FAIL. Cold review and viewer test of draft 12 are stale against draft 13 and pass by his yes; the fact review of draft 13 is current and PASS.
   - Marvell: 2 FAIL to 1 FAIL. Cold review draft 9 (84) passes by "2. Yes". REVIEWED-VERSION still fails (ledger changed), as it should.
   - No other line of output changed. In all three, the Brief sha of the newest viewer test equals the brief now. With trial fixes for findings 1 and 2 in contract_check.py, the contract_check output for the three videos was the same as above.
2. **Reproductions** (the test's own fixture, real status page, ledger and gate_log in a temp folder):
   - A1 brief changed: FAIL. A2 brief and script changed: PASS (main: FAIL).
   - B0 "Yes" on the rounds box: PASS. B1 the same "Yes" on another box earlier that day: FAIL, while `gate accepted: True | launch ok: False`. B2 the same with --again: PASS.
   - C viewer rounds 6 / 7 / 8 after his yes: FAIL / FAIL / PASS (main: the same).
   - D yes, no, then the same yes typed by hand: cold PASS (main: FAIL).
3. **Held when attacked** (the cases in tests/test_accept_early.py, run): no word, a no, a not-yet, an older date, another box, another video's row, another day's row, a later scored round, no review file, an unstamped review. The fact review is never waived: missing or failing still FAILs.
4. **Mutation checks** (in a scratch worktree, not the branch): dropping the "seen" count, the rounds label, or the `stale` condition makes tests/test_accept_early.py fail. Four others stay green, see finding-5.
5. **Tests run, one at a time, all pass:** accept_early, scorecard_accepted, script_accepted, not_yet, review_gate4, gate_order, review_1217_gates, review_1217_loop, review_flow, review_structure, review_findings, review_count_real, review_reads_tools, launch_rounds_guard, pipeline_round2, approve_flow, approve_close, joined_lines, contract_says, pre_albert_evidence, engine_drift, r14_outline, r17_scope, r18_wiring, story_standard, counterparty, evidence_check, docs_quotes, and `versions.py selftest`. There is no tests/test_versions*.py.
   tests/test_speedup_preview.py failed twice while another helper's render (Anthropic) held /tmp/ys-heavy.lock, then passed 5 of 5 when run again with YS_HEAVY_WAIT=240. Not caused by this change.

P140 and P141 are not made worse. Not run: the full suite and check_repo.
