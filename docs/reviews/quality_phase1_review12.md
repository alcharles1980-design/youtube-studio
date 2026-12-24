Area: ship-checks

Fresh-context review 12 (narrow) of ops/quality-system, /home/claude/ys-q1, 1554c502..6574a942. Nothing in the repo was edited.

| ID | Label | Finding | Evidence |
|---|---|---|---|
| R12-1 | safe-but-noted | Scope is as claimed. `git diff --stat 1554c502..HEAD` shows only evals/LESSONS_INDEX.md changed (+4 -6), and the tree is clean. | git diff --stat; git status --porcelain is empty |
| R12-2 | safe-but-noted | The index equals a fresh build. `python3 scripts/evals.py lessons --check` prints "evals/LESSONS_INDEX.md is current", rc 0. `handoff_check.py --before-push` prints HANDOFF-READY, rc 0. `check_repo.py --no-tests` prints "all good", 89 s. | command output, this review |
| R12-3 | REAL | The rebuild marks lessons 215 (cloud_render v2 run record) and 216 (spend counted by HF job id) as "tool named: test_ids.py" and drops them from the "No automatic check" list (71 -> 69; tool-named 93 -> 95). That is wrong. tests/test_ids.py tests the id allocator. It uses "PL" + 215/216 only as sample ids it claims (lines 19, 78, 85, 89, 90: `ids(w,'claim','PL','--n','2') == (0,'215 216')`). It checks neither lesson. The cause is in `_named_by_any_tool` in scripts/evals.py (around line 198). Its regex `\bPL\W{0,3}...\b{n}\b` matches the allocator's fixture strings. LOOP_FILES leaves out the learning loop's own files for this same reason, but it does not leave out ids.py / test_ids.py. So the index now overstates coverage, and two unchecked lessons have left the coach's to-do list. The "is current" check passes because the generator is wrong; the build itself is consistent. Any later lesson id that appears in the allocator tests will be miscounted the same way. Fix: add 'ids.py' and 'test_ids.py' to LOOP_FILES (or skip id-allocator fixtures), run `lessons --write` again, and add a test that 215/216 are not tied to test_ids.py. | scripts/evals.py:195-203; tests/test_ids.py:19,78,85,89,90; channel/PILOT_LESSONS.md rows 215, 216 (guards name cloud_render.py / spend.py, not test_ids.py) |
| R12-4 | safe-but-noted | Review 11 passed 1554c502, but at that commit `lessons --check` fails (checked in a temporary worktree: "differs from a fresh build", rc 1). So 1554c502 was not handoff-ready, and review 11 missed it. The drift came from tests/test_ids.py (3d965a11 / 9aa57b0e, both before 1554c502), which is the same false tie as R12-3. | git worktree at 1554c502, lessons --check rc=1 |
| R12-5 | cosmetic | `check_repo.py --no-tests` prints "tests run (184): ..." even though it warns that no test files were run. The label is misleading. | check_repo output |

Verdict: FAIL
Reviewed commit: 6574a9421fe8457ce78ee3e16d19ccd823c1b4b0
REAL findings: 1
