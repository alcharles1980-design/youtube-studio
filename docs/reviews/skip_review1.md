Reviewed: 5c902f1cf88ec09abf9b622a14263bfd09802ed2
Verdict: FIX FIRST
REAL findings: 1

Fresh code review of ops/skip-truth against dfdf27ce. Area: review-gates.

| # | Label | Where | Finding |
|---|---|---|---|
| finding 1 | REAL | scripts/review.py, PASS_CLAIM / NOT_PASSED in precheck_gate | True reasons are refused, so WHEN a skip is allowed has changed for honest launches. |
| finding 2 | safe-but-noted | same place | False claims in other words still launch; the true result is stored beside them. |
| finding 3 | safe-but-noted | scripts/ship.sh, page-test block | A change to learning/PROBLEMS.md alone never starts test_problem_register, the test that reads that page. |
| finding 4 | safe-but-noted | scripts/precheck.py, stamp_ok (older behaviour) | A PASS stamp survives a later FAIL of the same version. |
| finding 5 | cosmetic | learning/PROBLEMS.md | The code cites P118, but that row is only on the video/anthropic branches, not here or on main. |

## finding 1 (proof, run in a scratch repo after a real precheck: script FAIL, 1 of 6)
Each of these gave exit 2, "give a reason that states it truly":
- "the PASS of 05:08 is for the older draft"
- "precheck 23/24 PASS; the 1 FAIL is SCREEN-CHANGED, which this review replaces" (near the wording of the real fact rounds 46 and 47 in evals/gate_log.csv, lines 214 and 216)
- "precheck did not come back clean, one known row"

Regex only, also refused: "precheck has not fully passed", "one check fails, the other five pass", "needs a second pass by the reviewer", "clean clone has no media so precheck fails", "the Green Bay chart row fails and is known".
Real fact rounds 54 to 56 ("Script stage passed in the pictures precheck ...") use the same word and would now be refused unless a PASS is on record.
Rewording gets past it, so nothing is blocked for good, but the message calls a true reason untrue.
Suggested fix: the true result is always stored, so refuse only a bare claim. Let a reason through when it also states a failure ("1 FAIL", "fails", "did not come back clean") or says the pass belongs to another draft, version or time. Match "pass", "clean" and "green" only when they speak of the precheck or its checks. Add the three run cases above as tests.

## finding 2
Run end to end, exit 0 with a FAIL on record: "all six fine, launching now"; "0 checks failed, all checks OK today"; "precheck succeeded, no errors at all".
Each row and launch record reads "(last precheck: script FAIL, 1 FAIL of 6 checks at <commit>)" before the claim, so a reader is not misled. The P118 row asks only for "0 FAIL" and "passed". Not counted as REAL for those two reasons. The docstring's "a reason that claims a pass ... is refused" is wider than what the code does. "0 checks failed" and "N of N" are cheap to add; a word list will never be complete.

## finding 3
A broken row P999 committed to learning/PROBLEMS.md: test_problem_register fails, the trigger (channel evals) is empty, and check_repo --no-tests passes (exit 0). It would go red only on GitHub. The test reads only learning/PROBLEMS.md, learning/LOOP.md and AGENTS.md. Add learning/PROBLEMS.md, learning/LOOP.md and AGENTS.md to its trigger.
Other tests that name channel/ or evals/ and took about a second or less here are not in the list: test_docs_quotes, test_docs_order, test_claim_words, test_append_only, test_page_commands, test_screen_words.

## finding 4
With a PASS stamp of this version (written by hand for the test) and then a real precheck FAIL of the same version, launch still printed "PRECHECK: precheck script PASS". That launch then stopped at the round limit, so no row was written. The check tools are not part of the hash, so this can happen after a tool change. Not made by this change, but the new last.json could now settle it.

## Checked and fine
- Stale version: after a new commit the claim is refused with "no precheck of this version on record". Dirty tree: refused with a FAIL on record; launch also refuses uncommitted files in its next step (read, not run). A precheck over uncommitted files keeps no result (read, not run).
- Case: the match ignores case ("ALL SIX PASS", "zero FAILs" are caught).
- Round count and old rows: the diff touches neither the counting nor append_gate_row; only the note's precheck text grew from 160 to 400 characters. evals/gate_log.csv is unchanged on this branch. No script under scripts/ or pipeline/ parses the "precheck:" text. test_append_only, test_review_flow and test_launch_rounds_guard pass.
- Page tests: about 21 s for the five together (11 s and 9 s for the two slow ones; the change says about 19 s). All pass now. Each has a 90 s limit; on a very loaded machine that could stop a ship wrongly (not seen).
- If no merge base is found, the page tests are silently not run (read, not run).
- Join with main: first parent is the session commit, second is dfdf27ce; it changed no file in scripts/, tests/ or learning/ compared with d4edd519. No log or retro file differs from main, so there is no row order to judge.
- Fail-first: with main's scripts, the new skip test and both new page-test cases (channel, evals) fail; on this commit test_speedup_precheck and test_ship_fast pass.

Limits: test_ship_fast was judged with SHIP_FAKE_FREE_GB=50, because free disk hovered around the 6 GB floor (5.4 GB at the lowest, partly my own first clone). The whole suite was not run. The work copy was only read.
