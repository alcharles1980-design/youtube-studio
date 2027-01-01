Area: review-gates
Reviewed: 9634da91a63976b401fe5ec1fa200cac235b43e0
REAL findings: 1
Verdict: FIX FIRST

Base: `git diff a5fcaf5c..HEAD`. Round 3, a delta review. Run in throwaway clones under /tmp (one with all remote branches). r2-1 and r2-2 are both fixed as asked. The r2-2 fix opens one new fault.

## Findings
| Name | Label | Where | What | Exact fix |
|---|---|---|---|---|
| r3-1 | REAL | scripts/kb.py `all_lessons` (with the new `append(live_file(), ...)` in `learn`) | A lesson that came back is read as closed again when the later branch's file name sorts before the file that first filed it. Rows of different files are merged in file-name order, so the old closed row overwrites the newer open one. Reproduced: learn and lock on t/lessons, commit, branch t/later, learn the same words. It prints "OPEN again" and `open --here` lists it, but `kb.py open` answers "0 open lesson(s)". `lock --once` there also copies the old `by` (the check that did not hold) into the new row, because `had` is the stale closed row. Ordinary names do this (a lesson first filed on video/x that returns on ops/y). The new test passes only because work-c sorts after work-b. | Stamp each row in `append` (`row = dict(row, at=now().astimezone(datetime.timezone.utc).isoformat())`) and in `all_lessons` merge the per-file rows sorted by `at` (rows with none first, in read order). Tried in a clone: `open` lists it, `lock` closes it, tests/test_kb.py passes. Test: run the later-branch case with a name that sorts before the first (work/a-later) and assert on `open` without `--here`. |
| r3-2 | safe-but-noted | channel/SCRIPT_FLAWS.md:188 on the `before scriptwriter script` card | Now its own piece, it reads "the limit is now **5 scored rounds**" with no mark, under WENT WRONG BEFORE. It is not one of the lines rules.py takes out, so kb.py agrees with rules.py; the page itself is out of date (the limit is 7). The card also shows main's old AGENT_STANDARDS "at most 3" row beside the corrected one, which should go once this branch is merged. | On the page, add the usual superseded mark to that dated line. |

## The checks
1. **r2-1:** `rules_kb.all_units(ROOT)[0]` marks 26 lines out; with all remote branches kb.py holds all 26 as NOT IN FORCE, 0 served as in force, 0 absent. The card for "how many scored review rounds before Albert decides, limit" no longer shows RULES.md:112 as in force; the 7-round rule (RULES.md:113, AGENT_STANDARDS.md:84, DECISIONS.md:104) is there (see r3-2 for what else is).
2. **r2-2:** on a branch made from the one that closed it, `open --here` lists the lesson (exit 1) and `handoff_check.check_lessons` returns False. Fixed; see r3-1 for the view without `--here`.
3. **Split of "(Added" / "(Dated line" lines:** 69 such lines in the indexed pages; in none did a withdrawn parent leave its split line unmarked, or the reverse of a mark get lost. `eval` 21/24, as docs/KB.md now says.
   **Cache key of `withdrawn`:** now covers channel/ with subfolders, the meta file, AGENTS.md, CLAUDE.md, rules.py and rules_kb.py; no fault found.
   **`test_env`:** with 3 values already set it makes 5; git in that environment shows the machine's three and the two added. Right.
   **Round-limit row:** matches `max_fix_rounds` 7 in ops/engine.json and memory/DECISIONS.md:104 (line 134, "3 rounds, then me", says it does not change that number).
   tests/test_kb.py passes on HEAD. The full suite was not run.

Nothing was edited, committed or pushed in the work copy (sessions/costs.csv was already modified when the review began).
