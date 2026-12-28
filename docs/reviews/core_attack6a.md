Area: cloud-gate
Reviewer: pass 6, attacker A (money, records, failure)
REAL findings: 1
Reviewed: 1fd782091c99f8d34d9ebb0a53b2b4d2e55acb44

| id | label | what | proof command | file:line |
|---|---|---|---|---|
| A1 | REAL | New in 346a965a (c13bbd0c does not do it). `cloud_checks.py tests` is refused for ever on the $0.50 cap by jobs that ended long ago, and the printed next step does not help. The new sum in `buy` counts every open run record of the commit at the stage last WRITTEN; `over` holds only jobs this command observed, and `tests` observes only its own slot (`others()` is called for `suite` and the gate only). Shown: 20 commands `tests <files> --timeout 3600` on one commit: 16 bought, 4 refused; all 16 jobs end green, 0 run on the hub; the 4 refused commands again, three times: exit 2 each time, nothing bought, "worst case $0.51 with the 16 unfinished jobs of part a is over the $0.50 a check may cost; run the same command again". Both the count and the step are wrong. The old commit buys all 20. Also shown with one uncollected cpu-xl job ($0.33) and a second file. The slot line and docs say "the same command once the printed reason is gone": it never goes by that command. Ways out that work but are not printed: `paidjob.py reconcile`, the other `tests` commands again, or a gate or `suite` run. LIKELIHOOD: likely in batch use, never for the gate or `suite`, which read all the commit's jobs. The ledger shows 30 to 35 `tests` jobs per commit bought this way on 27 Dec; 62 of its 469 `tests` launches would meet this cap at launch. It then sticks if the person repeats only the refused commands, as told; repeating the whole batch clears it. No money is lost and no verdict is wrong. Small fix: before refusing, refresh the stage of the records about to be counted (`paidjob.refresh`), and test it with a `tests` command | `cd /home/claude/scratch_core_rev_6a && python3 s/batch.py $PWD/r` (before the change: `python3 s/batch.py $PWD/old`; cpu-xl: `python3 s/stale.py`) | pipeline/cloud_checks.py:550-554 (`over` built at :530; `others` skipped for `tests` at :677) |
| A2 | safe-but-noted | The same new sum makes separate `tests` commands of one commit share one $0.50, also while their jobs really run: a batch of 30 at 3600 s now gets 16 at a time (the cap used to count only the command's own slot). Stricter, and in line with "with those still out" in docs/CLOUD_CHECKS.md:35, but no page says that different `tests` commands now count together | as A1, first line of the output | pipeline/cloud_checks.py:551 |
| A3 | safe-but-noted | follow-up: no test runs a `tests` command beside other jobs of the commit whose records are behind; `test_a_job_read_as_over_does_not_hold_the_cap_though_its_record_is_behind` covers the gate only | read | tests/test_cloud_line.py |
| A4 | cosmetic | The two sums round differently (`launch`: price a minute x time; `buy`: price an hour to 5 places, records to 4). At a sum of exactly $0.50 the last job can pass the first and be refused by the second until the others end. Read, not run | none | pipeline/cloud_checks.py:529, 553 |

Counts: 1 REAL, 2 safe-but-noted, 1 cosmetic.

What held (stub hub, nothing spent):
- Cap, real processes: 8 races of two or three processes (gate, `suite`, `--shards 13`, `--timeout 5400`, prices $0.0005 to $0.0011, three with the gate killed part way). Highest part a total $0.4950, no job bought twice, no deadlock, each went on to PASS (`s/multi.py`).
- Whole stories: 94 random ones of 5 to 9 commands, with crashes, outages, short and late listings, lost launches, a second command in the middle, price changes and fresh clones, then the printed next steps followed to the end (`s/rnd.py`). None broke the cap, lost a red, gave a false PASS or FAIL, booked a job twice or not at all, or got stuck. Stories stop at the first fault; a fresh clone switches off the cap and double-buy checks of that story (two machines are outside the design). `tests` was used on two file sets only there, so A1 could not show.
- Fixed stories: month end with a crash and a fresh clone, a second work tree that saw a red and was removed, main moved on to the commit, `pictures` beside a gate (`s/old_faults.py`; its "STILL main moved" line is my wrong expectation: the base is the same commit there, so PASS is right).
- Earlier faults really gone: C1 of core_attack5a (`s/multi.py`); 1a-C1, 2a-A1, 2a-A2, 2a-A3, 3a-A1, 3a-A2, practice 7 P1 and practice 8 Q1 (`s/old_faults.py`).
- tests/test_cloud_line.py is green here (107 s).

Not reached: the other cloud test files, the real hub, the job program run_check.py (its change was read only), `accept-lost` or `abandon` by two processes at once, a damaged record during a race.

Verdict: FAIL
