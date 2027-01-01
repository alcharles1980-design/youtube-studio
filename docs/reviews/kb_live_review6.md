Area: review-gates
Reviewed: 30e038356d56b06fa001458b90031921bebf2a0a
REAL findings: 0
Verdict: PASS

Delta `git diff 01ae5145..HEAD`, run in throwaway clones under /tmp/r6 (a bare origin, work copies m, A, B, C, zlast, E, and a second clone as "another machine"), with the old kb.py beside the new one.

## Findings
| Name | Label | Where | What | Exact fix |
|---|---|---|---|---|
| r6-1 | safe-but-noted | scripts/kb.py `all_lessons` | A local branch with unpushed commits and no work copy is not read. A lesson reopened there shows its older closed state until the branch is checked out or pushed (then it is right). The old code did the same. `worktree.sh done` keeps the branch and is meant for merged or pushed ones. | Optional: in the `for-each-ref` call of `all_lessons`, add `'refs/heads'` after `'refs/remotes/origin'`. Not tried. |
| r6-2 | safe-but-noted | scripts/kb.py `all_lessons` against `sources` (`DAYS`) | `open` reads every remote branch; `find` indexes only branches with a commit in the last 14 days. A lesson that exists only on an older remote branch is listed by `open` and not found by `find`. Reproduced with a branch dated 5 Dec. Before the delta neither showed it. | Optional; none needed for this delta. |
| r6-3 | safe-but-noted | scripts/kb.py `all_lessons`, rows without `t` | 24 of the 29 rows in ops-kb-live.jsonl were written before `t` existed, so they all count as time 0 and are joined in reading order. Joining each shorter version of the file after the full one changed one thing: with only the first 2 rows, Lf3bf75e shows its earlier holder (still closed). No remote branch holds such a version today (none holds learning/live at all), and new rows always get `t`. | None needed. |
| r6-4 | cosmetic | scripts/kb.py `KB.at` | r5-3 stands: the merged row can name the file of an older row (ops-A.jsonl:1 for text written on E). | Optional. |

## The checks
1. **The walk** (one script): filed on A, closed on A, back on B, B merged to main, B's work copy and branch removed, closed on C, back on D (remote only, other machine), closed from a copy that never held it. After each step, from every work copy, `find` by the old words and by the newest fix's words, `before`, and `open` agreed: one row, right state, newest fix. 0 wrong. The old code gave 44 wrong results in the same walk. r5-1, r4-1, r3-1 and r2-2 are gone together.
2. **`open --here`** reads only this branch's own file, unchanged: after step 7 it is empty everywhere, because the open row is on D. E showed it open when it was filed there.
3. **Stale remote branches** with a newer commit but older rows, names sorting first and last: never beat the newer row.
4. **Unpushed branch without a work copy:** r6-1. **Detached work copy:** works.
5. **No remotes:** `open`, `learn` (new and recurring), `find` and the unknown-id message of `lock` all work.
6. **Speed**, work copy, 65 remote refs (not 38): `all_lessons` 0.35 to 0.40 s; loading the search 1.3 to 1.4 s against 1.0 to 1.1 s before. With 38 branches each holding 5 lesson files of their own (950 lessons): `open` 1.1 s, `find` 2.1 s.
7. **Nothing else broke:** tests/test_kb.py passes. eval is 21 of 24 with the old and the new code. That is 0.88, under the script's own 0.9 line, so `kb.py eval` exits 1; not caused by this delta.

The full test suite was not run. Nothing was edited or committed in the work copy (sessions/costs.csv was already modified there).
