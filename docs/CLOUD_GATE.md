# The cloud gate: one verdict for a pushed commit

Albert, 24 Dec 2026: offload as much as we can to Hugging Face. Design, approved by review: `docs/redesign/cloud-gate.md`. The guard-removal table is its own change (change request 173).

```
python3 pipeline/cloud_gate.py <commit>        --wait S (default 480)   --again   --accept-lost TAG "why" (may be repeated)   --no-image (install in the jobs: docs/CLOUD_CHECKS.md)
```
Exit: **0** PASS · **1** FAIL (a red, for good) · **2** NO VERDICT · **3** RUNNING.

## What it runs
| part | what | fails when |
|---|---|---|
| a | the full test suite in 10 jobs (CI's other steps, 9 test shards); every test file must have run in exactly one shard | a red step |
| d | every test file the diff adds or changes, 10 times, `min(16, files)` jobs | a run fails some of the time (FLAKY) or always (FAILS), or takes over 300 s (SLOW) |
| b, c, e, f | guard table, forced failures, fresh clone, static rules | **not built: PASS says nothing about them** |

Part d takes `tests/test_*.py` only; a changed shell test, a test in a sub-folder and `tests/test_cloud_states.py` (991 s a run) are named NOT COVERED. Above 16 files a job holds several; a job cut by its time limit ends UNPROVEN: split the change.

**What a file ran is counted in the job** (`run_check.RAN`): every function it defines, at any depth, whose name starts with `test` (or `runTest`) must be entered, told apart by name and first line; A lambda or a name made while running (setattr, globals(), type(), a loop or `with` target) is **not an accepted form** and may go uncounted: write every test as `def` (a lambda bound straight to a `test` name is refused, as a courtesy, not a guarantee). A file with none needs a statement of its own, every `check*` function it defines entered, one top-level function entered if it has any, and `main` if it has one. Else the run is red (`NOTHING RAN`).

## What you see, what you do next
One **slot** is one job spec. A slot's state is the first of these that any of its jobs has.

| you see | it means | what you do next |
|---|---|---|
| RED / FAIL | a red step was seen: in a result, a job log or a record. It stays | fix it in a **new commit** (`--again` buys nothing) |
| RUNNING | the hub says a job has not ended | the same command; a hung job: `python3 pipeline/paidjob.py abandon TAG` |
| GREEN | its own result is whole: every expected step, `reds=0 open=0` | nothing |
| PENDING | something could not be read, or a launch got no reply | the same command; a lost launch: `abandon TAG`; a read that keeps failing: a new commit |
| UNPROVEN | it may have been red (no result and no end line, or a step began and never finished) | the same command later; then `--accept-lost TAG "why"` |
| BROKEN | proven no red (setup failed, no test began, or your recorded word) | `--again` (at most 4 jobs a slot), else a new commit |
| ABSENT | the hub was asked and has no job | the same command once the printed reason is gone (price list, cap, money guard, off switch) |
| "the start marker could not be read" | `began/<tag>` could not be asked for | run again first, before any `--accept-lost` |
| test files do not add up | a file ran in no shard or in two | a new commit; this commit gets no verdict |
| "cannot be read in full" (other jobs of this commit on the hub, or an old record) | main moved or the job program changed | a new commit |
| damaged record | a person must look | read the Hugging Face jobs, then delete the named file |

## The two records
- **Commit record** `ys_gate_runs/<commit>.json` (git folder, shared by all worktrees): the slots, written once and never changed, and the commit's reds, which only grow. Written only after the hub was asked for this commit's jobs (label `ys_gate`) and every one is a slot of it. A fresh clone reads the jobs by key and buys nothing that exists.
- **A red written down is in every later verdict** of the commit, for the gate and for `suite | tests | pictures`, whatever the hub lists: one place (`cloud_checks.gather`) reads the commit record, the reds file beside it (`<commit>.reds`, written when there is no commit record) and every paid-job record of the commit. A red of a job that is no slot of the gate's plan: the gate buys nothing; next step a new commit.
- **Every check job of a commit** (gate, `suite`, `tests`; not `pictures`) carries the Hub label `ys_commit=<commit>` (27 Dec 2026). The gate and `suite` list the commit's jobs by it, and by the run records here, so a red bought by any of them reaches both, also on a fresh clone. Such a job that is no slot of the command counts only when red, while it runs (RUNNING) or cannot be read (PENDING), or when it may have been red (UNPROVEN: no PASS until `--accept-lost TAG "why"`), and its cost while running counts towards the cap; green or broken (also a hung job cancelled before it began) it changes nothing. `pictures` carries no label: a red of a check job reaches it only once a command on this machine has written it down, so on a fresh clone, or before that, its answer can differ. If the list cannot be read: no PASS, nothing bought, run again. Only a red holds a commit for good (also one from an outside cause): the next step is a new commit. Jobs bought before this carry no such label.
- `tests` takes `tests/test_*.py` only.
- **Paid-job record** per job (`pipeline/paidjob.py`): its cost, its reds, the accepted-lost word. `cloud_checks.py suite | tests | pictures` use these only, and the same engine.

## Money
- A price is asked, and the $0.50 limit applied, only when a job is about to be bought: the hub's own price list (no fallback). The limit counts what is bought now plus the worst case of the same part's jobs still running (red or not), unreadable or pending. Two commands of one commit started at the same moment can together pass the $0.50 cap, because each counts only the jobs it saw (shown: $0.585); the run limit and the month guards still hold.
- A job's time limit in seconds: an unsplit suite 5400, every job of a split suite 2700, tests 1200, pictures 3600, repeat 3600. Its ESTIMATE row assumes 60, 18, 4, 20 and 8 minutes (never more than the limit); its worst case is the price times the whole limit, to 4 decimals.
- Each command reads every job first, buys once, then only polls. Under the paid-job lock the slot's jobs are listed again before it buys.
- One machine at a time per commit. Two machines within the hub's listing lag can each buy a slot (cents).
- Money guard and off switch are `pipeline/paidjob.py`'s. The report prints actual cost from the ledger; `WORK/cloud_gate/<commit>/` holds `gate.json` and `repeat.txt`.
- A job found on the hub with no record here is booked as itself: its machine, time limit, mode and branch are the job's own, never this command's `--flavor`, `--timeout` or branch. A job whose machine or limit cannot be read is not booked, and the report says so.
- A job is launched with one attempt (the hub does not restart it under the same id).

## What the job leaves behind
Dataset (since 28 Dec 2026 a suite, tests or repeat job puts its result in its job log, `docs/CLOUD_CHECKS.md`, and commits only `began/<tag>`; `runs/` is for pictures and older jobs): `runs/<tag>.json`, `runs/<tag>.log.txt`, `began/<tag>` (uploaded before the first test; without the hub's answer no test runs), `checks/<commit>/<check>/log.txt` and `pack/` for people. The log's last line: `YS-END <tag> reds=N open=M`. Nothing deletes `began/`.

Two limits of this: jobs launched by the program before this one have other keys, so they are never read as a slot's job (their reds are not carried over). `began/` is kept because nothing in the repo deletes dataset files outside a video's media folder (`scripts/media_prune.py` deletes only those).
