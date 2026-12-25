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
| d | every test file the diff adds or changes, 10 times each | a run fails some of the time (FLAKY) or always (FAILS), or one run takes over 300 s (SLOW) |
| b | the guard-removal table | **not built in this change: change request 173** |
| c, e, f | forced failures of outside calls, fresh clone, static rules | **not built** |

PASS says nothing about parts b, c, e and f. The diff is the commit against the place it left origin's `main` (for a commit already on main: its first parent).

Part d repeats `tests/test_*.py` only; a changed shell test or a test file in a sub-folder is named NOT COVERED on its line, and a test file that would run nothing (test_ functions, no `__main__` runner) FAILS. A run cut by the job's end is no run; a red run counts however few runs there are.

## The run record
The first run of a commit writes `ys_gate_runs/<commit>.json` in the git folder (shared by every worktree): everything that decides a launch (base, changed files, CI setup, job program with its sha256, machine type, limits, image, boot line, and every job with its files, timeout, price and key). Every later run uses it, so a merge to main or a later edit of the program or its limits launches and pays for nothing again. It also holds what has FAILED: a red suite, a red or slow run. **A red run stays red**: no `--again` and no later result takes it away (a new commit does). To judge the commit afresh delete the file: the failures are forgotten and the jobs whose keys changed are paid again. A fresh clone has no record: it plans anew, adopts the jobs whose keys match, and reads the newest job of a key by the job's own creation time.

## Money and running it again
- Every job goes through `cloud_checks.launch_job`, so through `pipeline/paidjob.py`: kind `check`, the test line (`repo-checks`), an ESTIMATE and an ACTUAL row each, launch-once / adopt by key. Nothing depends on the local process: the same command picks every job up again.
- Repeat job timeout 3600 s, at most 16 machines; suite shard 2700 s. A part whose worst case is over $0.50 is REFUSED: nothing of it is launched. A part that is refused (the money guard, the off switch, a cap) is NO VERDICT for that part; the other still runs. Jobs launched before a refusal stay known.
- The report prints each part's time, estimate and actual cost and the total (abandoned launches included, as the ledger counts them); `WORK/cloud_gate/<commit>/gate.json` keeps it.
- **`--again`** (once the cause is fixed; then poll without it), only for a job that broke and left no verdict: part d gets NEW jobs, with their own names, for only the files that have no verdict; earlier jobs are never launched again or replaced. After 3 tries it launches nothing more. For the suite, `--again` means what it means in `cloud_checks.py`: after a shard broke, every shard is paid again. `python3 pipeline/paidjob.py status` lists the records.
