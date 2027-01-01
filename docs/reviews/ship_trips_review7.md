Reviewed: 27380b247ed450c0939c64f3de0ed0ccbea46a77
Verdict: PASS
REAL findings: 0
Area: ship-checks

Scope: only what changed since c46c24ae (passed by the sixth review). HEAD was confirmed with git rev-parse, and the ready-for-review record names this commit. HEAD contains the local origin/main, d0e01e9ca7dc12945f0e4ce387e0335454fa9e36, which was also main's tip on GitHub when asked.

| Finding | Label | Where | What is wrong | Exact fix |
|---|---|---|---|---|
| finding-1 | safe-but-noted | ops/fix_areas.yaml | No line names main's new scripts/style.py, so a later change to only that file may need an area named by hand. This comes from main, not this branch, and does not affect the merge. | Optional: a later change adds it to an area. |

The notes of the earlier reviews still stand; the code they speak of is unchanged.

## 1. This branch's own commits
- Two only: the merge, and one after it that changes a count (78 to 80) on the generated showrunner page. The other commits in the range came in from main.
- No code, check, test or rule page was edited outside the merge.

## 2. The merge
- Code change against main, before and after: identical patch text for scripts, tests, hooks, pipeline and the owner table (index and hunk-position lines ignored). 18 files, 667 lines added, 68 removed.
- Over the whole repo, the only patch differences are in surrounding record lines and the generated count. No code file was changed by both sides.
- Both sides touched seven files, all records. Six keep every line that either side added; the seventh is the generated showrunner page, which was rebuilt.
- learning/PROBLEMS.md: every line of both sides is there, with no repeated line and no two rows with the same number. This branch's nine rows run from one hundred and twenty to one hundred and twenty-eight; main's two are one hundred and thirty and one hundred and thirty-one. The gaps in the numbers were not caused by this merge.
- ops/kept_branches.txt: main's new line, then this branch's; none lost, none twice.
- scripts/affected.py: main's new WHOLE_TREE entry (test_style_v7.py) is intact, and this branch does not change the file.
- No conflict markers are left in the record, code, test or channel folders.

## 3. Runs (one at a time, with nice; all exit 0)
- Asked for: test_affected, test_docs_quotes, state.py check (current).
- Also: test_style_v7, test_commit_for, test_guard_list, test_after_pass, test_pm_kept_branches, rules.py check, pm.py check (0 REAL), and fix_rounds.py check against main.
- Not run: the clean-tree test, test_test_budget and check_repo (the builder reports them passing after the merge), and the whole suite.
- The work copy is unchanged.
