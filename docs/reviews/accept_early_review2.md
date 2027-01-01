Reviewed: bc36c0cc38831b0f7a9133f4863b68055daf3400
REAL findings: 0
Verdict: PASS
Area: review-gates

Base: origin/main d47bd85b (diff `origin/main...HEAD`). The request carried READY FOR REVIEW for e34eae81; HEAD adds only 13 rows to sessions/costs.csv. Tree clean before and after. The three REAL findings of review 1 are fixed.

## Findings
| Name | Label | Where | What | Exact fix |
|---|---|---|---|---|
| finding-1 | safe-but-noted | scripts/approve.py, ledger_add `covers` | Missing test only. Taking `same_box(r, new)` out of the rounds-box branch leaves accept_early, gate_decision, approve_flow and not_yet green. The shipped code is right; the kinds in the label already separate one section's rounds box from another's, so the condition matters only when the box text was reworded. | Follow-up test: same counts, reworded box, same words and day: a second row is written. |
| finding-2 | safe-but-noted | scripts/approve.py `cell` with scripts/engine.py ledger_row_for | His words with a vertical bar in them ("Yes / go on" typed with a bar) are kept with the bar on the page and with a slash in the ledger, so they never match and his yes counts for nothing. Fails on the safe side. Not caused by this change: neither `cell` nor the word match is touched by it. | Follow-up: in `record`, replace the bar in the words before both writes. |
| finding-3 | safe-but-noted | scripts/engine.py gate_decision, `allowed` | A "No" first given on the pictures box and then on the script rounds box the same day, followed by a round, can allow one round too many. In the random test below it came up 6 times, in the same three runs (212, 726, 778) on origin/main and here. Same family as P141; not made worse. | Add the case to P141. |
| finding-4 | safe-but-noted | content/BOARD.md at HEAD | Not a code fault, but it turns the repo check red. The cost rows in HEAD are stamped 2027-01-01 UTC, so the board's spend line moves to 2027-01 and the saved board is out of date: `engine.py board --check` exits 0 on e34eae81 and 1 on HEAD. | Before shipping: `python3 scripts/engine.py board --write` and commit the page. |

## Review 1's three findings
1. **Changed brief hidden by a changed script:** fixed. Viewer test with an old Brief sha: FAIL with the script unchanged and FAIL with it changed; the cold review still passes. With the brief unchanged: PASS in both.
2. **A yes taken back, then typed again by hand:** fixed. Yes, no (both through the real `approve.py record`), then the same yes typed on the page: FAIL, also when the same yes stands on another box. Yes, no, yes, all recorded: PASS.
3. **The same short answer first given on another box:** fixed. The rounds box gets its own ledger row and both checks pass; repeats after another round are covered by the random test.

## The checks
1. **`decision_words`, real videos.** gate_decision, decision_words and round_check (with and without a new round) for sections 4, 4b and 6 of every video, old code against new, on main and on all 14 `origin/video/*` branches. The one difference is the builder's: one SpaceX pictures count goes from 13 to 14 (main and the 11 branches that hold it; three older SpaceX branches show none). No accepted, allowed, blocked, rework or launch answer changes.
2. **`decision_words`, random test.** 1,500 random histories, 7,611 steps, of scored rounds, yes, no and not-yet on the rounds box and answers on two other boxes, all through the real `approve.py record`, compared with a separately written rule.
   | Wrong answers | origin/main | HEAD |
   |---|---|---|
   | gate_decision accepted, should not be | 53 | 0 |
   | gate_decision not accepted, should be | 98 | 0 |
   | rounds allowed: too few / too many | 15 / 6 | 0 / 6 (finding-3) |
   | voice check refuses what he accepted, up to the limit | 5,297 | 0 |
   | voice check refuses what he accepted, past the limit | 51 | 0 |
   | voice check accepts too much, up to the limit | 0 | 0 |
   | voice check accepts too much, past the limit | 34 | 2 (P142; both histories also fail on main) |
3. **Callers.** review.py launch uses round_check with a new round: unchanged on every real video. `engine.py board` and `approve.py check`: same output before and after on the three videos. `pm.py check` and `state.py show`: same exit codes; the only differing lines were my uncommitted overlay and another helper's work copy changing meanwhile.
4. **Three videos, voice stage, four files overlaid in detached worktrees** (their own copies equal origin/main):
   - Credo: 1 FAIL to 0. Cold review draft 14 (83) by "1. Yes".
   - Oracle: 2 FAIL to 0. Cold review and viewer test of draft 12, stale, by his recorded yes.
   - Marvell: 2 FAIL to 1. Cold review draft 9 (84) by "2. Yes"; REVIEWED-VERSION still fails, as known.
   - No other line of output changed. On main's own videos the cold, viewer and fact lines keep their level; one SpaceX line has new wording.
5. **Mutations, 11 in a scratch worktree:** 10 make tests/test_accept_early.py fail (in_force, the taken-back guard, brief_changed in both files, the later-round date, the seen count, the n-th row, the borrowed "no", own rows off, the dedupe counts). One survives: finding-1.
6. **Tests, one at a time, all exit 0:** accept_early, scorecard_accepted, review_1217_struct, approve_flow, approve_close, not_yet, gate_order, review_gate4, launch_rounds_guard, gate_decision, engine_gate4, engine_drift, contract_says, topic_yes, review_flow, review_1217_gates, review_1217_loop, review_findings, review_structure, pm, state_check_json, guard_list, card_ownership, fix_rounds, script_accepted, learn_flow, pipeline_launch, monotony_gate, page_commands, pipeline_round2, append_only.
7. **"left processes running" in tests/test_review_1217_struct.py:** this change does not cause it. The diff adds no subprocess, thread or background call, and that test reaches the changed files only through short commands that it waits for. Run here under the same wrapper the cloud uses (scripts/tempcap.py): exit 0, nothing left, 127 s. I did not find the cause on the shard. A possible one, not shown: git's own background clean-up after the commits, merge and push the test makes in scratch repos.

8. **check_repo --no-tests (lints only):** one failure, the out-of-date board of finding-4.

Not run: the full suite.
