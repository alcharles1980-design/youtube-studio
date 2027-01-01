Reviewed: 315689a91d27322a95cb45ea9b9eff4dd10219ce
Verdict: PASS
REAL findings: 0
Area: ship-checks

Scope: only the difference from 383986bf (passed by the fourth review) to HEAD. HEAD was confirmed with git rev-parse, and the ready-for-review record names this commit.

| Finding | Label | Where | What is wrong | Exact fix |
|---|---|---|---|---|
| finding-1 | safe-but-noted | tests/test_c9_clean_tree.py:20 | Now that commit_for.py is listed, a later edit that makes ship.sh really run it would not turn this test's list check red (tried: it stays green). The same is true of the other names listed as "only named" (tempcap.py, ci_shards.py, ci_reuse.py, step_done.sh, merge_main.sh). ship.sh does not run it today, and the test still runs ship.sh itself and checks the tree. | Optional: keep the "only named" scripts in a second set, and fail when a command line of ship.sh or session.sh starts one of them with python3 or bash. |
| finding-2 | safe-but-noted | tests/test_c9_clean_tree.py:67 | The new-areas call runs in a scratch repo where ops/fix_areas.yaml did not change, so it ends with "nothing added" (exit 1). The path that finds an addition is not run here. From its code that path only compares and prints. | Optional: add a new area in the scratch copy's last commit, so the adding path runs too. |

## 1. Up to 6f31a3f1: record-keeping only
Seven files changed: the saved fourth review, one fix-round row, one retro, and the lines generated from it (lessons inbox, showrunner page, processed list, memory). No script, hook, workflow, test or rule page changed.

## 2. The fix
- After 6f31a3f1 only tests/test_c9_clean_tree.py changed (4 lines added, 1 removed).
- Why the test was red: its list check looks for any text of the form scripts/NAME in ship.sh, not for real calls. This branch added commit_for.py to the list of guarded files at scripts/ship.sh:332. The loop there only runs git diff on each name. That is the only mention in ship.sh, and session.sh has none. So the builder's explanation is right.
- The test is not blinded. In a scratch copy (deleted), the list check was run four ways: as committed, green; with a made-up unlisted script call added to ship.sh, red and naming it; with the new list entry removed, red with the GitHub message; with a real commit_for.py call added, green (finding-1).
- commit_for.py is also exercised. The new job gets past the card, owner and path checks and stops at "has no change to commit" (exit 1), as its comment says. The job goes through the same tracked-file, new-file and leftover-trace checks as every other entry.
- Can it write a tracked file when a ship, session end or check calls it? Nothing in those calls it: a search of scripts, tests, hooks and workflows finds only its own test, which works in a scratch repo. Its success path makes a commit by design and edits no file's content.
- Every script name in ship.sh and session.sh is now listed.

## 3. Runs
- tests/test_c9_clean_tree.py: PASS, "all good", exit 0, all 24 commands clean. It took 8 min 27 s on this busy machine, against the 3 to 4 minutes its header states; the two added calls are short.
- Several commands exit non-zero inside the scratch copy (ship.sh and session.sh end among them). This test judges only what they leave behind, not their exit codes, and this change does not alter that.
- scripts/state.py check: current, exit 0. The work copy is unchanged.
