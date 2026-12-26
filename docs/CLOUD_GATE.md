# The cloud gate: one verdict for a pushed commit

Albert, 24 Dec 2026: offload as much as we can to Hugging Face. 25 Dec 2026: ship the suite and ten-times parts first; the guard-removal table is its own change (change request 173).

```
python3 pipeline/cloud_gate.py <commit>        --wait S (default 480)   --again
```
Exit codes, as `cloud_checks.py`: **0** passed · **1** failed · **2** no verdict · **3** still running (any job of this commit's parts, also one launched before a refusal): run the same command again, without `--again`. It only polls; nothing is launched twice.

## What it runs, on machines side by side
| part | what | fails when |
|---|---|---|
| a | the full test suite: `cloud_checks.py`'s own suite, in 10 jobs (CI's other steps and 9 test shards: the slowest job is then the slowest single test file, about 20 minutes wall) | the suite fails |
| d | every test file the diff adds or changes, 10 times each | a run fails some of the time (FLAKY) or always (FAILS), one run takes over 300 s (SLOW), or a red run is seen only in the log of a job that left no result (RED) |
| b | the guard-removal table | **not built in this change: change request 173** |
| c, e, f | forced failures of outside calls, fresh clone, static rules | **not built** |

PASS says nothing about parts b, c, e and f. The diff is the commit against the place it left origin's `main` (for a commit already on main: its first parent).

Part d repeats `tests/test_*.py` only; a changed shell test or a test file in a sub-folder is named NOT COVERED on its line, as is `tests/test_cloud_states.py` (one run takes 991 s there, so ten fit no job; the suite runs it), and a test file that would run nothing FAILS (`cloud_checks.runs_no_test`, read from the parsed file: empty, or tests that nothing at module level can reach; a runner that skips every test is not seen). A renamed or copied test file counts as added. A changed helper is judged by the suite, not repeated. A run cut by the job's end is no run; a red run counts however few runs there are.

## The run record
The first run of a commit writes `ys_gate_runs/<commit>.json` in the git folder (shared by every worktree): everything that decides a launch (base, changed files, CI setup, job program with its sha256, machine type, limits, image, boot line, and every job with its files, timeout and key; no price). Every later run uses it, so a merge to main or a later edit of the program or its limits launches and pays for nothing again. It also holds what has FAILED: a red suite, a red or slow run. **A red run stays red**: no `--again` and no later result takes it away (a new commit does). To judge the commit afresh delete the file: the failures are forgotten and the jobs whose keys changed are paid again. A fresh clone has no record: it plans anew, adopts the jobs whose keys match, and reads the newest job of a key by the job's own creation time.

## Money and running it again
- Every job goes through `cloud_checks.launch_job`, so through `pipeline/paidjob.py`: kind `check`, the test line (`repo-checks`), an ESTIMATE and an ACTUAL row each, launch-once / adopt by key. Nothing depends on the local process: the same command picks every job up again.
- Repeat job timeout 3600 s, at most 16 machines; suite shard 2700 s. A part whose worst case is over $0.50 is REFUSED: nothing of it is launched (when all its jobs already exist, nothing is priced and their results are read). A part that is refused (the money guard, the off switch, a cap) is NO VERDICT for that part; the other still runs. Jobs launched before a refusal stay known.
- The report prints each part's time, estimate and actual cost and the total (abandoned launches included, as the ledger counts them); `WORK/cloud_gate/<commit>/gate.json` keeps it.
- **`--again`** (once the cause is fixed; then poll without it), only for a job that broke and left no verdict: part d gets NEW jobs, with their own names, for only the files that have no verdict; earlier jobs are never launched again or replaced. After 3 tries it launches nothing more. The suite launches again only the shards that broke, once a call. `python3 pipeline/paidjob.py status` lists the records.
- A fresh clone has no record of second tries: a plain run there reads the first tries only and may say NO VERDICT for a commit that is green elsewhere; `--again` adopts the second tries from the hub and pays nothing for them.
- The actual cost is read from the ledger's ACTUAL rows of this commit, also rows committed by an earlier session.

## What a job's end means
One function decides it, `cloud_checks.outcome()`, for the suite and the ten runs alike:

| what is known | verdict | paid again by `--again` |
|---|---|---|
| a red test anywhere: in the result, in the job log, or recorded earlier | **red**: stays red | never |
| the job still runs | running | never |
| its `result.json` was written over by another run of the same check (another key) | read from the run's own copy, `runs/<run tag>.json`; then as any result | never |
| its result cannot be fetched now (any error but the hub's "no such file": a 5xx, a 404 for the whole dataset), or it left no result and its job log cannot be read now, or that log is not known to be WHOLE yet | **pending**: run the same command again | never |
| it left no result and there is nothing more to wait for: the run never had a job on the hub (a launch abandoned with `paidjob.py abandon`), or the hub answers HTTP 404 for the job | **no verdict** | yes |
| a readable result, every step green | pass | never |
| setup failed (clone, apt, pip, `repo_ci.sh`'s setup), the job stopped at its deadline, was killed (out of memory), cancelled or died; no result and no red line in the log | **no verdict**, never a red test; the message says when the log is unclear | yes, those jobs only |

The job prints a `YS-RED <run tag> ...` line for every red step, which is how a red run is still seen when the result never arrives. A job killed in the middle of the repo check has printed nothing about its tests: no verdict.


## When a job log counts (pass 2, 26 Dec 2026)
The hub's log call returns the lines that have arrived and raises nothing when the stream pauses, so one read proves nothing. A red line in any read is a red test, at once. "No red line" counts only in a WHOLE log:
- the job's own last line `YS-END <run tag>` is in it (the job program prints it whether or not the result was sent); or
- for a job that never got there (killed, stopped at its deadline, cancelled, launched before 26 Dec 2026): a read at least 30 seconds after an earlier one gives the same lines (`WORK/cloud_checks/log_seen/` keeps the earlier one), so the next call of the same command normally settles it.
Until then the job is pending and `--again` launches nothing for it.

## Prices (pass 2)
The run record keeps no price. Each launch asks the hub's price list then (the table in `cloud_checks.py` only while the list cannot be reached, for that call only); the $0.50 limits, the money guard and the ESTIMATE row use that figure. A job that already exists is adopted at the price in its own record. A job is "gone" only on HTTP status 404 from the hub, never on the words of an error.
