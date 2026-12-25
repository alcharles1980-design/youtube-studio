Area: money
REAL findings: 0
Reviewed: b74d971ed3982dd21285c8dc56703069a8cd8e96
The net change since e37d7fc1 is only what was expected: 3 code places in tests/check_repo.py, the new tests/time_limits.txt, two rows in ops/fix_rounds.csv and record files (docs/reviews, learning, memory, evals, sessions); validate.yml is identical (0 diff lines). Run in a scratch copy: no value in the file gave a limit under the default, none skipped a test, and made-up hanging tests put through check_repo's own loop were stopped and reported as HUNG at 7 s (raised) and 3 s (default; an entry of 1 was ignored). check_repo --no-tests exits 0 with the good file, and test_tree_guard.py and test_ci_timeouts.py exit 0; the full suite and the real 900 s run on GitHub were not run here.

| id | label | what |
|---|---|---|
| L1 | safe-but-noted | A line with one word or a non-number stops check_repo with a Python traceback (IndexError / ValueError at line 326), exit 1: red, nothing passes. |
| L2 | safe-but-noted | A name that is not a test file is silently ignored (exit 0), unlike slow_tests.txt, which fails on one; a typo or rename just leaves the default 600 s. |
| L3 | safe-but-noted | There is no upper bound on a value (99999999 is accepted); the shard job's own 24-minute limit and ship.sh's 30-minute wait still end it red on GitHub, but a local run has only this limit. |
| L4 | safe-but-noted | 900 s for one test plus up to 10 min of apt is 25 min, over the 24-minute shard limit, and the workflow comment's margin (slowest shard 11.0 min) predates this. Worst case is a job-timeout red, never a false pass. |

Verdict: PASS
