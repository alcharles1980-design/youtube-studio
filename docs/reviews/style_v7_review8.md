Reviewed: e7f4bac2da4e39df90cfd543025891603d6005d8
Verdict: PASS
REAL findings: 0
Area: review-gates

HEAD contains the local origin/main, which is cb8cafaa1a118abaf886f39dacb2201250bd7c89. Read only; the copy is unchanged and clean. The commit was announced ready for review.

| Name | Label | Where | What is wrong | Exact fix |
|---|---|---|---|---|
| finding-1 | safe-but-noted | tests/test_style_v7.py; tests/ci_durations.json | The test is not quick: one timed run took 45 s (26 s of processor time) on a busy machine (load about 4). It is not in the recorded durations, so `affected.py` counts it as 5 s, and `--first` (meant for files of 20 s or less) keeps it. No limit breaks: the whole-tree list already adds up to about 2,160 recorded seconds, so the tool already says to run the whole suite, and the whole suite runs this test anyway. | Record its time when the durations are next refreshed from GitHub. No change needed now. |

## 1. Record-keeping only: confirmed
Eight files changed. Seven are records: the saved review, one row in ops/fix_rounds.csv (its hash equals the saved review file), the retro, its id in learning/processed.txt, one inbox row, one MEMORY.md line and one count in learning/agents/showrunner.md. The eighth is scripts/affected.py, one line. No other code, check, test, rule page or status page changed.

## 2. The one line: right
- WHOLE_TREE is the right list. The test scans every page and script under ten folders for retired names, so any file can turn it red without being named in it.
- OUTSIDE would be wrong: the test reads only the repo, not branches or the date. HAND would be wrong: it maps changed paths to tests, and here nearly any path counts.
- The tuple is valid: 31 names, all text, no duplicates, in alphabetical order.
- The test budget test passes. It guards spending, not run time; run time is covered in finding-1.

## 3. Checks run
- tests/test_affected.py: all good, including "every test that lists a folder of the repo is in a hand list or excused by name", the one that was red on GitHub.
- tests/test_style_v7.py: 0 failures.
- tests/test_test_budget.py: all good.
- scripts/state.py check: generated files are current.
- Not run here: the full suite, test_docs_quotes, test_c9_clean_tree, check_repo.
