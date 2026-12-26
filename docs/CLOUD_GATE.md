# The cloud gate: one verdict for a pushed commit

Albert, 24 Dec 2026: offload as much as we can to Hugging Face. 25 Dec 2026: ship the suite and ten-times parts first; the guard-removal table is its own change (change request 173).

```
python3 pipeline/cloud_gate.py <commit>        --wait S (default 480)   --again   --accept-lost TAG "why"
```
Exit codes, as `cloud_checks.py`: **0** passed · **1** failed · **2** no verdict · **3** still running (any job of this commit's parts, also one launched before a refusal): run the same command again, without `--again`. It only polls; nothing is launched twice.

**A red known for the commit (in the run record or seen in this call) is always FAIL, exit 1**, whatever else raises, is refused, cannot be asked or still runs (`cloud_gate.conclude()`, one place). With jobs still running the report says so: run again to collect them.

## What it runs, on machines side by side
| part | what | fails when |
|---|---|---|
| a | the full test suite: `cloud_checks.py`'s own suite, in 10 jobs (CI's other steps and 9 test shards: the slowest job is then the slowest single test file, about 20 minutes wall) | the suite fails |
| d | every test file the diff adds or changes, 10 times each | a run fails some of the time (FLAKY) or always (FAILS), one run takes over 300 s (SLOW), or a red run is seen only in the log of a job that left no result (RED) |
| b | the guard-removal table | **not built in this change: change request 173** |
| c, e, f | forced failures of outside calls, fresh clone, static rules | **not built** |

PASS says nothing about parts b, c, e and f. The diff is the commit against the place it left origin's `main` (for a commit already on main: its first parent).

Part d repeats `tests/test_*.py` only; a changed shell test or a test file in a sub-folder is named NOT COVERED on its line, as is `tests/test_cloud_states.py` (one run takes 991 s there, so ten fit no job; the suite runs it).

**What a file ran is counted in the job** (`run_check.RAN`), not guessed from its text: each run is green only if every function or method the file defines whose name starts with `test` (or is `runTest`) was really entered, and the file holds some statement to run. A helper call, a class with no runner, a runner that skips a test or a run that leaves by `os._exit` is red ("NOTHING RAN ..."). Not seen: tests a file runs only in a child process (they are reported as never called), and checks in functions named otherwise. A renamed or copied test file counts as added. A changed helper is judged by the suite, not repeated. A run cut by the job's end is no run; a red run counts however few runs there are.

## The run record
The first run of a commit writes `ys_gate_runs/<commit>.json` in the git folder (shared by every worktree): everything that decides a launch (base, changed files, CI setup, job program with its sha256, machine type, limits, image, boot line, and every job with its files, timeout and key; no price). Every later run uses it, so a merge to main or a later edit of the program or its limits launches and pays for nothing again. It also holds what has FAILED: a red suite, a red or slow run. **A red run stays red**: no `--again` and no later result takes it away (a new commit does). To judge the commit afresh delete the file: the failures are forgotten and the jobs whose keys changed are paid again. A fresh clone has no record: it plans anew, adopts the jobs whose keys match, and reads the newest job of a key by the job's own creation time.

## Money and running it again
- Every job goes through `cloud_checks.launch_job`, so through `pipeline/paidjob.py`: kind `check`, the test line (`repo-checks`), an ESTIMATE and an ACTUAL row each, launch-once / adopt by key. Nothing depends on the local process: the same command picks every job up again.
- Repeat job timeout 3600 s, at most 16 machines; suite shard 2700 s. Every job that exists (a record here, or on the hub under its key) is adopted and read FIRST, at no price check; only the jobs still to be launched are priced, and if their worst case plus that of the existing ones is over $0.50 they are REFUSED (the refusal says how many were not launched and how many are read). A part that is refused (the money guard, the off switch, a cap) is NO VERDICT for that part; the other still runs. Jobs launched before a refusal stay known and are still read.
- The report prints each part's time, estimate and actual cost and the total (abandoned launches included, as the ledger counts them); `WORK/cloud_gate/<commit>/gate.json` keeps it.
- **`--again`** (once the cause is fixed; then poll without it), only for a job that broke and left no verdict: part d gets NEW jobs, with their own names, for only the files that have no verdict; earlier jobs are never launched again or replaced. After 3 tries it launches nothing more. The suite launches again only the shards that broke, once a call. An UNPROVEN job is never one of them (below). `python3 pipeline/paidjob.py status` lists the records.
- A fresh clone has no record of second tries: a plain run there reads the first tries only and may say NO VERDICT for a commit that is green elsewhere; `--again` adopts the second tries from the hub and pays nothing for them.
- The actual cost is read from the ledger's ACTUAL rows of this commit, also rows committed by an earlier session.

## What a job's end means
One function decides it, `cloud_checks.outcome()`, for the suite and the ten runs alike:

| what is known | verdict | paid again by `--again` |
|---|---|---|
| a red test anywhere: in the result, in the job log, or recorded earlier | **red**: stays red | never |
| the job still runs | running | never |
| its `result.json` was written over by another run of the same check (another key) | read from the run's own copy, `runs/<run tag>.json`; then as any result | never |
| its result cannot be fetched now (any error but the hub's "no such file": a 5xx, a 404 for the whole dataset) | **pending**: run the same command again | never |
| no result file (or an unreadable one), and no end line in the job log: the log is absent, empty, cut, unreadable (also a lasting 400/403/410) or gone (404) | **unproven**: it may have been red | only after `--accept-lost` |
| the same, but the log has the job's end line and no red line; or the run never had a job on the hub (a launch abandoned with `paidjob.py abandon`) | **no verdict** | yes |
| a readable result, every step green | pass | never |
| setup failed (clone, apt, pip, `repo_ci.sh`'s setup), the job stopped at its deadline or a step was killed, as a readable result says | **no verdict**, never a red test | yes, those jobs only |

The job prints a `YS-RED <run tag> ...` line for every red step, which is how a red run is still seen when the result never arrives, and ends with `YS-END <run tag>` whether or not the result was sent.

## Unproven runs and `--accept-lost` (pass 3, 26 Dec 2026)
Absence is no evidence: a stalled log stream returns the same short or empty lines however often it is read, so no number of reads replaces the end line. A job that was cancelled, hung in setup or killed never prints it. Such a job is UNPROVEN: it is never replaced, `--again` launches nothing for it, and the verdict cannot be PASS while it stands. Run the same command again first (a late result or log is read). If it stays so:
```
python3 pipeline/cloud_gate.py <commit> --accept-lost <run tag> "why" [--again]
```
(`cloud_checks.py` takes the same option.) It is refused for any run that is not unproven. It prints and stores in the run's paid-job record the tag, the hub's stage and exit message, the reason and the time; every later report of the commit shows the line, and `gate.json` holds it. Then `--again` runs it afresh. The record is local: a fresh clone asks for the word again.

## Prices (pass 2)
The run record keeps no price. Each launch asks the hub's price list then (the table in `cloud_checks.py` only while the list cannot be reached, for that call only); the $0.50 limits, the money guard and the ESTIMATE row use that figure. A job that already exists is adopted at the price in its own record. A job is "gone" only on HTTP status 404 from the hub, never on the words of an error.
