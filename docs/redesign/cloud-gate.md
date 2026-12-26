# Redesign: the cloud gate's core (area `cloud-gate`; change request 175)

Frozen after review passes 1 to 3. Base: 93a3e8a5. Files: `pipeline/cloud_gate.py`, `pipeline/cloud_checks.py`, `pipeline/cloudjobs/run_check.py`, their tests; `paidjob.py` is used, not redesigned.

## Goal
One verdict for one pushed commit from cloud jobs. It never says PASS without proof, never loses a red it has seen, never pays twice without being told to (on one machine at a time per commit).

## Non-goals
- Gate parts b, c, e, f. Part b later adds slots (below) and nothing else.
- Counting which tests ran in part a (the suite). The count is for part d and the `tests` command.
- Proof that a test asserts anything. A test that is entered and then skips counts as run.
- Guarding against a test that forges the job program's own log lines on purpose.

## What kept failing, and why patches did not hold
1. **An answer lost behind an error.** Reading a job, buying a job, bookkeeping and reporting share one call chain. Any raise (price, ledger, lock, hub) drops what was already read. Each patch added one more place that "remembers" the red (`remember`, `conclude`, `known_reds`, `finally`).
2. **Absence read as evidence.** No red line, a quiet log, a missing state, a count not reached: each was taken as "fine". Each patch added one more guess (two equal reads, a text rule for test files).
3. **A price or limit asked at the wrong moment.** Planning, polling, reading and buying each asked for prices, so a price change could hide a result or freeze a stale figure.

## The design
### R1. One plan, never changed
Two records, two names. The **commit record** (`ys_gate_runs`; only the gate writes it) holds a fixed list of **slots** (check name, key, job spec, the list of step names the job must report, compared with counts) and the commit's reds. A **paidjob record** is per job. The standalone `suite`, `tests` and `pictures` work their slots out from their arguments, make no commit record, and keep a red and an accepted loss in the job's paidjob record, which `observe` always reads.

The suite's shards and part d's groups are slots of the same kind; "part a/d" is a label for printing and for the cap. No later run adds, renames or removes a slot. `--again` buys another job of the SAME slot (same key). At most 4 jobs a slot.

Part d: `min(16, files)` groups, one file each up to 16 files. Above 16, a group can be cut by the job's time limit; it ends UNPROVEN and prints "cut by the job's time: split the change".

**A commit seen before that cannot be read in full is never PASS and buys nothing; the next step is a new commit.** Two cases, one rule:
- no commit record: every gate job carries the hub label `ys_gate=<commit>`. The commit record is written only after the hub was asked for the commit's `ys_gate` jobs and every one listed has a key that is a slot of the plan. Otherwise no record is written and nothing is bought, so the next run asks again. Hub could not be asked: next step, the same command. A foreign key (main moved, the job program changed): next step, a new commit. The listed jobs are then read like any job. This also covers a record a person deleted as damaged;
- a commit record of the old format (no slots): its `failed` entries are reds (FAIL), else NO VERDICT. It is not "damaged" and is not to be deleted.

### R2. Observe: read everything first, never raise
`observe(slot)` reads every job of the slot's key that the paidjob records or the hub know: stage, the result under the job's OWN tag, and, unless that result is green, the log. It needs no price and no record. It never raises (`paidjob.Stop`, a `SystemExit`, included): a failed read IS a fact and is printed. A red it sees is written to the job's paidjob record, and by the gate also to the commit record, before the next job is read. The set of reds only grows. Booking a cost, closing a record, fetching the log file or picture pack happen AFTER the facts are taken and cannot remove them; after booking, the reds seen are written to the paidjob record again (booking a found job writes a new record).

### R3. A job's state: the first line that fits
A NEVER_LAUNCHED record, and an open record with no job id and no `launching` mark, is not a job: it counts neither here nor towards the 4.

| # | State | Fits when | Verdict effect | Next step |
|---|---|---|---|---|
| 1 | RED | a red step in its result, its log, the end line's count, or a record | FAIL, for good | new commit |
| 2 | RUNNING | the hub says it has not ended | exit 3 (unless red) | same command; a hung job: `paidjob.py abandon TAG`, then row 5 or 6 |
| 3 | GREEN | its own whole result: ok, `reds=0 open=0`, EVERY expected step present and green; a shard also needs its own shard report. The log does not matter | towards PASS | none |
| 4 | PENDING | the stage or the result could not be read; or there is no readable result and the log could not be read (not when proof (d) holds); or a launch was asked, the hub lists no job and there is no word | exit 2 | same command; a lost launch: `paidjob.py abandon TAG`; a read that keeps failing: new commit |
| 5 | BROKEN | proof of no red (below) | exit 2 | `--again` (under 4 jobs), else new commit |
| 6 | UNPROVEN | everything else | exit 2 | same command later; then `--accept-lost TAG "why"` |

"Could not be read" is any failure other than 404 / entry-not-found. A result "known absent" is a 404; one that does not parse counts as absent. A log that answers 404 is a log with no end line.

ABSENT (a slot with no job) after `launch()`: the same command, once the printed reason is gone.

**Proof of no red, only one of:** (a) its own readable result with `reds=0 open=0`; (b) with no readable result, the end line `YS-END <tag> reds=0 open=0`; (c) a recorded word: `--accept-lost`, or `paidjob.py abandon` for a launch with no job id, which counts only while the hub, asked now, lists no job with that tag (once listed, the job's own facts decide); (d) no test began: the job has ended, its result is known absent, `began/<tag>` is KNOWN missing (entry-not-found from a readable repo, asked of the hub; an outage, a 403 or repo-not-found is no proof), and no end line says `open` above 0. `open` counts test steps that began and did not reach their own end (cut at the deadline, killed, lost in an exception): they may hold a failure nobody printed. A setup that failed before any test is not open.

**`began/<tag>`** (for jobs that hang or die in setup, about one in ten): before its FIRST test step the job uploads this small file and must have the hub's success answer. No answer, after the retries the result upload has: it runs no test and says so. `Run.step` is the one place a test step starts, so it is the one place this is done. A job killed after the upload and before the first test stays UNPROVEN. About 14 lines: the upload retry made a helper, the hook in `step`, one read in `observe`.

Checked by enumeration (hub 4 x result 7 x log 5 x word 2 x recorded red 2 x began 3 = 1680 combinations): each has exactly one state and a next step; none loses a red; none is BROKEN over an open step or an unread result without the word.

**A slot's state** is the first of RED, RUNNING, PENDING, UNPROVEN, GREEN, BROKEN that any of its jobs has, else ABSENT. No "newest job wins". ABSENT is a positive fact: the hub was asked and listed none. If it could not be asked, the slot is PENDING.

### R4. One verdict function
`verdict(slot states, reds, coverage faults)`, pure, no I/O:
1. any red: **FAIL** (1);
2. else any slot RUNNING: **RUNNING** (3);
3. else the commit is readable in full (R1), every slot GREEN and no coverage fault (`merge()`: every test file ran in exactly one shard): **PASS** (0);
4. else **NO VERDICT** (2).

Errors are not inputs. They reach the function only as slot states and are printed beside it. A coverage fault with every slot GREEN, like a fourth BROKEN job, prints as next step: fix the cause in a new commit; this commit gets no verdict. A crash outside `observe` prints the reds in memory and in the record and exits 1 if there are any, else 2. The report cannot change the exit code: a cost line that cannot be computed prints "cost not known".

### R5. Read, then buy, once a command
Order: observe all slots; one `launch()`; then poll, which only observes. `launch()` takes the ABSENT slots, plus BROKEN ones with `--again`. It is the ONLY place a price is asked and a limit applied:
- price from the hub's list, asked there; no fallback table; no price, nothing is bought;
- cap: price x timeout of what it is about to buy, plus the recorded worst case of jobs of the same part still RUNNING or PENDING, at most $0.50; such a job with nothing booked is booked first, else nothing is bought (the money guard must see it too);
- for each slot it takes the paid-job lock, lists the slot's jobs again (records and hub) and buys only if the set of run tags is the one that was observed; the lock is held until `start()` returns. Else it buys nothing for that slot and the poll observes it;
- with a red known: ABSENT slots are still bought on a run without `--again` (all reds at once); `--again` buys nothing;
- money guard and off switch stay paidjob's; a refusal is printed and nothing remembers it.

A price to buy, and a limit, are asked only inside `launch()`. Booking a job found on the hub may ask a price and can refuse nothing; if it cannot be read, booking waits and the job is still read.

### R6. The explicit word
`--accept-lost TAG "why"` only on a job that is UNPROVEN now; stored in its paidjob record with stage, hub message, time and reason; printed in every later report. It may be given several times in one call and is applied before the gate observes, so `--accept-lost TAG why --again` is one command. It turns UNPROVEN into BROKEN. It never touches a red.

### R7. How the count of tests really run is obtained
As 93a3e8a5 does it (`RAN` in `run_check.py`): the test file is run as `__main__` under `sys.monitoring`; every function or method named `test*` or `runTest` that the file defines must be ENTERED in that process, and a function is told apart by name AND first line (so a `test*` hidden by a later one of the same name is `NOTHING RAN`). A file with no `test*` function must hold, at top level, a statement other than an import, a definition, a docstring, `pass` or a constant assignment, and every `check*` function it defines must be entered; and if it defines functions at top level, at least one must be entered, and `main` too when it defines one. A test skipped by a decorator is not entered: red. The green proof file is written only at the runner's own end. Else the step is red: `NOTHING RAN`. A call made only in a child process does not count. No exemption list: a file that trips it is changed. By reading (26 Dec), the last two rules change no existing test file: of 119 files with no `test*` function none is import-and-constants only, the 11 with a `check*` function all call it, and the one that calls none of its functions by name (test_depth_no_numpy.py, `imp`, installed as `__import__`) is entered by its imports; the build step runs it to confirm. The static guess in `cloud_checks.plan()` (`__main__` in the text) is deleted.

**Settled by running it** (26 Dec 2026, e7c49de9, all 210 `tests/test_*.py`, 12 cloud jobs, $0.052). Five files trip it; 204 pass; one failed for another reason before it was counted.
| File | Never entered | Why | Change in the build step |
|---|---|---|---|
| test_r18_motion_check.py | `test_parallax_window_...` | defined AFTER the `__main__` runner: it has never run anywhere (passes when called) | move the runner to the end |
| test_r18_text_fit.py | `test_sliding_band_...` | the same (passes when called) | move the runner to the end |
| test_docs_order.py | `test_docs_order` | pytest wrapper; the runner repeats its body | the runner calls it, or the wrapper goes |
| test_docs_quotes.py | `test_docs_quotes` | the same | the same |
| test_cloud_states.py | `test_state_machine_quick` | pytest wrapper of `main(quick=True)`; area `cloud-render`, not frozen | delete the wrapper |

The other failure: `test_not_run_callers.py`, `test_a_reused_pid_is_not_the_holder`: in `tests` and repeat jobs the test's parent is pid 1 (the job program), which the test does not expect. Not the count. The build step starts each test one process below pid 1, or part d will call that file red when it changes.

## Invariants (each gets one table test)
1. Adding any error, at any call, to any history never turns FAIL into something else and never makes PASS.
2. Removing any one fact that a PASS rests on (each GREEN job's own result, its steps, the shard reports) gives not-PASS.
3. A price to buy and a limit are asked only inside `launch()`, and only for slots it is about to buy.
4. No job is bought for a slot that is RED, RUNNING, PENDING, UNPROVEN or GREEN, or has 4 jobs.
5. Reds only grow; the commit record's slots never change.
6. Every combination of R3's facts has exactly one state and a next step.

Also tested: two gates buying at once, a killed shard, a job killed before and after `began/<tag>`, the same first run repeated on a fresh clone with a foreign key, an old-format commit record, a fresh clone after a merge to main.

## Failure cases
| Case | Result |
|---|---|
| Killed at any point | run again: the commit record fixes the slots, observe finds the jobs by key, nothing is bought twice |
| Two first runs at once | one record wins (`os.link`) |
| Two buys at once | R5: listed again inside the lock |
| Commit record damaged | NO VERDICT; a person deletes it; then R1, "no commit record" |
| Fresh clone, or old-format record | R1: read in full, or never PASS and nothing bought |
| Jobs launched by the program on main today (no own copy, end line without a count) | no result: UNPROVEN; needs the recorded word |

## What 93a3e8a5 already does right
Red first in `verdict`; reds stored add-only in the record; record linked into place; existing jobs read before new ones are priced (`launch_jobs`); end line, UNPROVEN and `--accept-lost`; the run's own result copy `runs/<tag>.json`; `_missing` and `_is_404` decided by type and status; `RAN`.

## What must change
- `cloud_checks.py` gets the one engine: `observe`, `job_state`, `slot_state`, `verdict`, `launch`. The gate, `suite`, `tests` and `pictures` all use it, so standalone `--again` follows the same table (today it re-buys green and red jobs).
- `run_check.py`: result and end line carry `reds` and `open`; gate jobs get the label `ys_gate`; `began/<tag>` before the first step; result and log are uploaded under `runs/<tag>` (and `log.txt` pointer for people) only; a named check tool that is missing is a red-free failed step, not a note; tests run one process below pid 1.
- Part d's GREEN is "all `file #1..#10` present and green"; SLOW, FLAKY and the times are wording only.

## What is removed
- `cloud_gate.py`: the text-scraping suite wrapper (`suite_once`, `part_suite`, redirected stdout, `o.outcomes/refused/no/why`), `note_reds`, `gather`, `run_jobs`, `launch`, `live`, `mine`, the ledger regex in `money` (cost = the jobs observed), round jobs `r1-...`, `retry`, `waiting`, `drop`, `file_results`, `PARTS` machinery, `conclude`/`known_reds` doubles.
- `cloud_checks.py`: `Pending`/`Lost` exceptions as control flow, `outcome`+`judge`, `job_there`, `launch_jobs`, `launch_shards`, the second loop in `suite_in_shards`, the `--again` dance in `main`, `PRICE_MIN`, the "newest job" sort, the shared `result.json` read and `own_result`'s two steps, the "unclear log" wording, the suite announcement's price, the static `quiet` rule.

Estimate, not measured: cloud_gate.py 435 to about 250 lines, cloud_checks.py 610 to about 540, run_check.py +25. Net about -230 lines: still smaller than what it replaces.

**Not worth its complexity:** re-splitting only the left-over files on `--again` (saves a fraction of a cent, needed rounds, a mutable record and three guards): cut. Everything else in the gate is kept.

## Proof against history: every REAL finding of passes 1 to 3
| Finding | What happened | Ruled out by |
|---|---|---|
| 1a-C1 | `--again` paid for jobs whose result could not be downloaded | R3: PENDING comes before BROKEN; R5 buys only ABSENT/BROKEN |
| 1a-C2 | fresh clone reported $0 actual for good | cost is read per observed job from the ledger; another plan: R1, never PASS |
| 1b-H1 | a red lost when the result was never sent | R3 log reds, `reds` and `open`, UNPROVEN; R1 |
| 1c-CC1 | a shard's setup failure became a permanent FAIL | R3 RED needs a red STEP; setup is BROKEN (`setup_only`, kept) |
| 1c-CC2 | `--again` paid again for jobs that finished well | R3 PENDING, GREEN never bought (invariant 4); R5 listed again in the lock |
| 2a-A1 | price frozen at planning | R5 |
| 2a-A2, 2c-C3 | "404" in a 503's words booked a running job dead | status code only (kept); R3 an unread job is PENDING |
| 2a-A3, 2c-C1 | abandoned lost launch stuck for good | R3 abandon is a recorded word: BROKEN, only while the hub lists no job |
| 2b-B1, 3b-B1 | a file that runs no test was green ten times | R7 |
| 2b-B2 | 4 of 10 runs gave PASS | R3 GREEN: every expected step |
| 2b-B3 | a renamed test dropped, PASS | list changed files by excluding deletions only (`--diff-filter=d`) |
| 2b-B4 | a cut step could be PASS | R3 GREEN: every expected step present and green |
| 2c-C2, 3a-A2 | cut or stalled log taken as whole | R3 only the end line proves |
| 3a-A1 | existing suite jobs priced again, gate refused | R5 |
| 3a-A3 | nothing tested that the hub is asked for the price | invariant 3; no fallback to hide behind |
| 3a-A4 | cap wrong when only some jobs exist | R5 one cap line; table test over absent/running mixes |
| 3b-B2 | a recorded red shown as NO VERDICT after an error | R2 + R4 (invariant 1) |
| 3b-B3 | swapped arguments on a money line, hidden by the fallback | R5: one price call, no fallback |

## Every branch of 93a3e8a5 against the three classes
L = answer lost behind an error, A = absence read as evidence, P = price or limit at the wrong moment. Grouped by function; "ok" covers all its other branches (argument refusals before any job, formatting).

| Where | Branches | Today |
|---|---|---|
| gate `base_of`, `diff_files`, `plan_of`, `read_record`, `record_of` | refusals before any launch; damaged record | ok; diff lists kinds to keep, not to drop (A, narrow) |
| gate `update`, `add_reds`, `remember` | lock or write fails | ok (memory holds the red) |
| gate `job_of`, `repeat_jobs`, `unrepeated` | grouping, not covered | ok |
| gate `launch` | refusal remembered; refused second try dropped via `mine` | **L**: a raise here comes before `gather`, existing results unread |
| gate `note_reds`, `gather` | pending, unproven, error, none; broad `except` | ok per job; goes with the engine |
| gate `run_jobs` | launch before read; `--again` rounds | **L**: same as `launch` |
| gate `money`, `report` | ledger rows, owed | **L**: a raise here loses the printed verdict (exit falls back to the record's reds, so PASS becomes 2) |
| gate `live` | hub cannot be asked: "running" | **A**: unknown read as running |
| gate `part_suite`, `suite_once` | stdout scraping, stale `suite/result.json` | **L**: an unreadable file fails the whole part |
| gate `judge_repeat`, `file_results`, `part_repeat` | label, try merging, no tests in diff | ok |
| gate `run_part`, `verdict`, `conclude`, `known_reds`, `main` | catch-all per part | ok for reds; **L** by structure: the part's other facts are dropped |
| checks `ci_plan`, `pushed_commit`, `origin_heads_with`, `shard_jobs`, `files_at` | refusals before any job | ok |
| checks `plan` | `quiet` text rule | **A** |
| checks `price_min`, `cost_of` | swallowed error, fallback table | **L, P** |
| checks `launch_job` | `--again` skips adopting ended jobs; newest job wins | **A/L**: an older job's red of the same key is not read |
| checks `job_there` | price asked for an existing job, `or 0` | **P, A** |
| checks `launch_jobs` | refused, cap counts ENDED jobs' worst case | **P** |
| checks `launch_shards`, `launch` | announcement asks a price, `or 0` | **P** (harmless) |
| checks `suite_in_shards` | `--again` buys green and red shards; running beats red (exit 3); `cost or 0` | **L, A** |
| checks `merge` | missing shard, files not adding up | ok |
| checks `wait`, `_missing` | | ok |
| checks `reds_of`, `log_reds`, `outcome` | the table | ok, except: a result naming no red is trusted only for red steps present; GREEN does not require expected steps (**A**) |
| checks `job_log` | no job id returns a made-up end line | **A** (the recorded `abandon` is the real evidence; R3 says so) |
| checks `accept_lost` | only UNPROVEN | ok |
| checks `judge`, `collect` | `paidjob.done` or the pack download raises after `result.json` was read | **L**: result and its reds dropped this call |
| checks `actual_of`, `booked`, `report`, `red_line`, `lost_line` | unreadable ledger adds nothing | **A** (report only) |
| checks `main` | `--again` once more after reading; buys green or red | **A/L** as `suite_in_shards` |
| run_check `Run.sh`, `must`, `step`, `setup_only`, `tail`, `repo_failures` | stopped, killed, setup, red | ok |
| run_check `run_file`, `run_tests`, `run_repeat`, `RAN` | count; deadline stops early | ok (missing runs are caught by expected steps) |
| run_check `ci_setup`, `as_runner`, `run_suite`, `run_shard`, `report_of`, `versions` | setup errors, no shard report | ok (`merge` catches a missing report) |
| run_check `clip_setup`, `run_pictures`, `map_failures` | missing tool noted, no `map.md` passes over | **A** (pictures only) |
| run_check `main`, `upload` | 8 refusals; end line always | ok |
| paidjob `_is_404`, `inspect_stage`, `refused`, `_resolve`, `refresh`, `write_actual`, `adopt`, `start`, `abandon` | unknown stays unknown; unknown time charged at worst | ok |

## Older tests 93a3e8a5 rewrote (against 68eac564)
| Test | Verdict on the new expectation |
|---|---|
| checks `test_result_parsing` (accept-lost instead of a second read) | right |
| gate `test_ten_runs_of_a_test_are_judged`, `test_one_command_one_verdict`, `test_the_first_failure_is_the_one_kept`, `test_the_gate_names_what_it_saw_red` (FAIL before RUNNING, new wording) | right |
| gate Hub stub: a "broken" job now comes with an end line | right: broken must prove no red |
| gate `test_changed_shell_tests_are_named` lost its file-runs-nothing case | right, but the gate no longer has an end-to-end test of it |
| gate `test_jobs_launched_before_a_refusal_stay_known` ("asked once" became "asked every poll, told it is refused") | **bent**: asserts what the stub is handed, not that nothing is launched |
| gate `test_again_of_the_suite_is_narrow_and_once` (`len(calls) == 1` became `calls`) | **bent**: the "once" is gone |
| gate `test_the_job_program_is_fixed_once_a_run`, `test_refusals_and_limits`, `test_refusals_keep_their_words`, `test_the_api_handed_in_is_used`, `test_the_price_is_read_when_a_job_is_launched`, `test_the_waits_between_polls`, `test_a_refusal_keeps_its_reason_over_polls`; checks and outcome launch tests (`NOHUB`, `H.api`) | plumbing: right |
| gate `test_two_runs_add_the_same_second_try_once` (patches `repeat_jobs`, `afford` is gone) | plumbing: right |
| gate `test_only_this_jobs_own_record_counts_as_existing` (other-check, other-commit cases dropped) | right: the key holds both |
| gate `test_the_launcher_uses_what_was_recorded` | right |
| gate `test_the_suite_is_paid_again_only_when_asked_and_broken` | right (adds unproven) |
| gate removed: `test_a_job_that_exists_is_never_priced_again` | right: replaced in test_cloud_proof.py |
| gate removed: `test_a_file_that_runs_nothing_is_never_green`, `test_which_file_runs_no_test`, `test_again_with_no_job_at_all_launches_nothing` | right: the text guess is gone |
| job `test_the_job_keeps_and_marks_the_right_runs` (`pass` became `print(1)`) | right under R7 |
| outcome `test_the_table` (unreadable and empty logs: UNPROVEN), `test_a_result_that_cannot_be_fetched_...`, `test_every_state_of_a_run_has_one_answer` (deleted job is not re-bought) | right |
| outcome `test_a_log_counts_only_when_it_is_whole` became `test_no_end_line_is_never_proof` | right |
| outcome `test_a_red_run_seen_in_a_job_log_stays`, `test_the_limits_...`, `..._edges`, `..._small_parts_...`, `test_the_suite_is_announced_once` | right |

The build step rewrites the two bent ones against the invariants.

## Assumptions (not proven)
- The hub lists a commit's ended jobs by label for as long as its gate is of use. Within its listing lag, a second machine can buy a slot again (cents; both jobs are read).
- The gate is not on main: jobs of the program before this change carry no `ys_gate` label, and the commits it gated are all superseded by the build step's head.
- A file uploaded with a success answer is seen by the next read, and nothing deletes files under `began/` (nothing in the repo deletes from the dataset today).
- A log that holds the end line holds the lines before it (needed only for the wording; the counts carry the verdict).
- `sys.monitoring` sees every entry of a test function, including ones run on threads.
