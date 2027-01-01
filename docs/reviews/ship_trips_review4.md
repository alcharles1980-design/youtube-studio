Reviewed: 383986bfa0cf8a851abc9784be5a6875bdceb25b
Verdict: PASS
REAL findings: 0
Area: ship-checks

HEAD confirmed with git rev-parse; the ready-for-review record names this commit. The local origin/main is e55ef6c339ccbb58fad960908137ff30ba025a11 and HEAD contains it (it is the merge base).

| Finding | Label | Where | What is wrong | Exact fix |
|---|---|---|---|---|
| finding-1 | safe-but-noted | scripts/after_pass.py:87 (FINDING_ROW) | A row's first cell is excused when another cell only STARTS with a label word. A row whose first cell is a rule number and whose text begins "Open each chapter with..." slips the lint. Main excused the first cell of every row, so this is still tighter than before. | Require the label to fill its cell: after the label allow only stars, spaces or a note in brackets, then the next bar. |
| finding-2 | safe-but-noted | scripts/after_pass.py:84 (PRODUCT_R2) | The one product name followed by "storage", "bucket" or "object" is excused even after the word "rule" ("breaks rule ... storage"). Main refused that. It needs a very odd sentence; a different real id on the same line is still caught. | Do not excuse it when the word before it is rule, breaks, against or per. |
| finding-3 | safe-but-noted | scripts/after_pass.py, main, half_written_area branch | After a killed run, a later refused run has already put ops/fix_areas.yaml back, yet says "nothing was written". Only the tool's own unfinished line goes. (Known from the third review.) | Restore the file after the faults are judged. |
| finding-4 | safe-but-noted | scripts/commit_for.py:67 | A broken pattern in ops/file_owners.tsv ends in a Python traceback, not a refusal in words. Nothing is committed. (Known.) | Catch re.error and die naming the row. |
| finding-5 | safe-but-noted | tests/test_guard_list.py | Missing test only. With the "pattern also reaches older files" check removed from fix_rounds.py this file still passes, because its case is also stopped by the already-in-an-area check. tests/test_after_pass.py does turn red. | Add a case whose pattern reaches an old file that is in no area. |
| finding-6 | cosmetic | .githooks/commit-msg:28-34 | With no table, or no matching row, the hint reads "its (or Agent: owner, ...", and a missing table also prints a shell error. The commit is refused either way (run with both). | Run the sed only when an owner was found; put the error redirect before the input redirect. |
| finding-7 | cosmetic | scripts/after_pass.sh:3-4 | The usage comment lacks --new-area. The help text and docs/AFTER_PASS.md have it. | Add it. |

## 1. The removal
- Compared with the commit before it, only the command, its helpers, its engine-page line and its tests are gone; the problem row is rewritten and the kept-branch line added.
- scripts/approve.py, scripts/pm.py, channel/ENGINE.md, ops/asks.yaml and tests/test_approve_close.py are byte for byte main's. So no helper, flag or fixture is left that could close an ask without his words.
- A search of the whole repo found no call, page, card, generated page or tool message naming the command. Two lines speak of it as removed: the problem row (marked OPEN) and the kept-branch line. Its short commit id equals the tip of the kept branch on origin.
- state.py check, rules.py check and both evals.py checks: current. pm.py check: nothing blocking.

## 2. The whole remaining change
- Lint: every id in the current-rules page is caught bare, letter suffixes and heading-only ids included. Compared with main's lint on seven channel pages, the only ids no longer flagged are two rule numbers that a page names but no page defines, plus the first-cell case in finding-1.
- New area: changed, narrowed, removed or redefined old areas, a dropped comment, a pattern reaching an older file, a pattern matching nothing, and a new file already in an area all stop. A change of fix_rounds.py on the same branch stops too. A frozen area's files are compared without rename detection, so moving one out is still caught.
- Owner table: the hook still decides from its own fixed pattern, the same as main's; the table only fills the hint. Missing and malformed tables were run: the hook refused the helper and commit_for.py refused.
- commit_for.py: agents with a shell, files owned by another, a second signature line, deletions, old reports and other metadata keys are refused.
- All faults at once: every check of main's version is still asked, and any fault returns before the first write.
- Stale branches: only a stale branch that is not the one shipped becomes a warning; the shipped branch, any other blocking finding, or a count that does not match still stops. pm.py itself is unchanged.
- ship.sh: the early review check is extra; the later one remains.
- prevideo.py and ytr.py: the empty, null and hole cases end in words, and the skill copies are identical.

## 3. Tests
Run one at a time with nice, all passing: after_pass, commit_for, guard_list, handoff_check, prevideo_empty, approve_close, approve_flow, ship_lock (33 of 33), page_commands, pm_kept_branches. The whole suite was not run.
Eleven guards were removed one at a time in a scratch copy (now deleted): ownership, the helper refusal, the showrunner refusal, older files, already in an area, lines added only at the end, own stale branch, stale findings only, files already taken, refuse on faults, known rules. Each turned at least one test file red. The work copy is unchanged.
