Area: review-gates
Reviewed: fb0c647ea07c9eb6bc2fd6fef3592decb9edd381
REAL findings: 1
Verdict: FIX FIRST

Delta `git diff 98131e47..HEAD`, run in a throwaway clone under /tmp/r5, with throwaway repos of several worktrees, the meaning model on, and the old kb.py beside the new one.

## Findings
| Name | Label | Where | What | Exact fix |
|---|---|---|---|---|
| r5-1 | REAL | scripts/kb.py `KB.__init__` (`cur = ... all_lessons()`) | The state shown is joined from the work copies on this machine only, but the index also holds origin/main and remote-only branches. Their newer row is now deleted and the old state shown. Reproduced: a lesson closed on main and in every work copy; a branch learns the same words with a new `--fix`, merges to origin/main, its work copy is removed; `git fetch`. Until a work copy merges main, `find` and `before` show one row, "DO INSTEAD: shut it, held by: channel/RULES.md". The open row with the new fix, which is on main, cannot be found, even by its own words. The same happens with a branch pushed from another machine. This is a regression: the old code showed both rows. (Without a new `--fix` the old code was wrong too.) | `def all_lessons(here=False, more=()):` and, after `rows, n = [], 0`, read `more` first: for each line of each text, the same `json.loads` / `isinstance` / `id` test, then `n += 1; rows.append((float(r.get('t') or 0), n, None, r))`. In `KB.__init__`, before `cur`: `far = [git('cat-file', 'blob', c).decode(errors='replace') for c, p in self.where.items() if any(kind_of(x) == 'lesson' for _, x in p)]`, and use `all_lessons(more=far)`. Tried in the clone: one row, OPEN, new fix, for both cases, with and without `--fix`; a lesson closed on origin/main reads closed; two remote-only branches give one row; tests/test_kb.py passes; eval 22 of 24. Test: reopen on a branch, push it, remove its work copy, fetch; `find` from another copy shows one OPEN row with the new fix. |
| r5-2 | safe-but-noted | scripts/kb.py `open` / `all_lessons` | `open` does not list a lesson reopened only on origin/main or on a remote-only branch ("0 open lesson(s)" in the r5-1 case). It was so before this delta, and its text says "on this machine". | None needed for this delta. |
| r5-3 | cosmetic | scripts/kb.py `KB.at` | The merged row can point at the older file: on work/z-later the shown text comes from work-z-later.jsonl, the address says work-b.jsonl:1. From a third copy it says "[only on branch work/b]" though the row shown was written on work/z-later. The branch named does hold the lesson. | Optional. |

## The checks
1. **r4-1:** gone between work copies. `find` and `before`, later file sorting before and after the first, with and without a new `--fix`, asked from three work copies: one row, OPEN, newest fix. It remains for rows outside the work copies: r5-1.
2. **Remote-only lesson (no work copy has it):** still found, with "[only on branch work/b]".
3. **`find --here`:** shows the lesson on both branches that hold it, not on a branch that does not. The note is absent on a holding branch and present elsewhere.
4. **Word and meaning index:** both reach the merged row by the new fix's words and by a paraphrase of the old text (in a three-piece repo, so the ranking itself was hardly tested).
5. **eval:** clone 22 of 24 with the old and the new code; work copy 21 of 24. Not worse.
6. **As a user:** `before builder infra "merge main into a branch"` gives a sensible card: merge_main.sh, the merge lease rule and the append-only log problems are on it. No lesson is served twice.
7. tests/test_kb.py passes on HEAD. The full suite was not run.

Nothing was edited or committed in the work copy.
