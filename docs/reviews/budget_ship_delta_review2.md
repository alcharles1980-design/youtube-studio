Area: money
REAL findings: 0
Reviewed: f64f9ac055bfa95837966b900b5f85b65999e050
The only non-record change since e37d7fc1 is the env line `CHECK_REPO_TEST_LIMIT: 900` with its two-line comment in .github/workflows/validate.yml, plus one appended row in ops/fix_rounds.csv; nothing under pipeline/, scripts/, tests/, .githooks/ or docs/CLOUD_CHECKS.md changed. The line sits in the same step as `bash scripts/repo_ci.sh`, the YAML loads, and the value only sets how long tests/check_repo.py waits for one file: a file over the limit is still added to the failures, and no assertion changes. The GitHub logs confirm four timeouts in a row (601.4, 600.5, 601.0, 600.9 s), and in a scratch clone at this commit the clean-tree test finished with exit 0 in 216 s, so it is slow on GitHub, not hung; no GitHub run with the 900 s limit was seen yet.

| id | label | what |
|---|---|---|
| S1 | safe-but-noted | The limit applies to all 7 shards. The clean-tree shard holds only that file: about 80 s of checks before it plus 900 s plus setup, roughly 17 to 18 min at worst. In a fuller shard (slowest seen 850 s) a hang can add up to 900 s, about 29 min on paper, so the 24-minute job limit cuts it first. The job is then not a success, the required job `test` exits 1 (it accepts only `success`), and that comes about 5 min before ship.sh stops waiting. The cost is that the "HUNG" line naming the file may be missing. |
| S2 | safe-but-noted | Slowest apt setup (10 min) plus 80 s plus a full 900 s is about 26 min, over the job limit: a slow but healthy run would be stopped as red, never passed. Long queueing for a runner could also outlast ship.sh's 30 min; ship.sh then stops without counting it as green. |
| S3 | safe-but-noted | The slowdown is not explained. All four timeouts came after a4ecdc25, and the part before the test files also rose from 56-64 s to about 80 s in every one of them. That fits slower runners or a heavier check on this branch. If the time passes about 750 s, split the test instead of raising the limit again. |
| S4 | cosmetic | The comment "then passed 600 s" can be read as succeeded; "ran over 600 s" is clearer. The job comment "slowest shard seen 11.0 min (661 s)" is out of date: a shard took 850 s on 25 Dec. |

Verdict: PASS
