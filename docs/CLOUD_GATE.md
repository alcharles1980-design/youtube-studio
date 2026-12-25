# The cloud gate: one verdict for a pushed commit

Albert, 24 Dec 2026: offload as much as we can to Hugging Face; no change goes to attackers or a counted review without a green gate (builder rule 54).

```
python3 pipeline/cloud_gate.py <commit>        --wait S (default 480)   --flavor F (default cpu-upgrade)
```
Exit codes, as `cloud_checks.py`: **0** passed · **1** failed · **2** no verdict · **3** still running: run the SAME command again. It only polls; nothing is launched twice.

## What it runs (version 1), on many small machines side by side
| part | what | fails when |
|---|---|---|
| a | the full test suite: `cloud_checks.py`'s own suite in shards (same jobs, same records) | the suite fails |
| b | the guard-removal table | a removal survives: no test goes red with the decision taken out |
| d | every test file the diff adds or changes, 10 times each | a run fails some of the time (FLAKY) or always (FAILS), or one run takes over 300 s (SLOW) |
| c, e, f | forced failures of outside calls, fresh clone, static rules | **not built: version 2** |

The diff is the commit against the place it left origin's `main` (for a commit already on main: its first parent).

## The guard-removal table (part b)
- **Made from the diff, never by hand.** For every Python file under `pipeline/` and `scripts/` that the diff adds or changes, each decision that starts on an added or changed line gets one edit that takes it out (`mutants_of` in `pipeline/cloud_gate.py` lists the kinds: an `if` test becomes False, each condition of an `or` / `and`, a filter, an `except`, a `raise`, a compare, a default, a `.strip()`, a returned value).
- **The tests that should catch it**: the test files naming the module (`git grep -w` of its file name without `.py`), the commit's own new or changed tests first; at most 8. Each edit is applied on the job's machine, the tests run until one goes red, the file is put back.
- **RED** = caught. **NOT HELD** = no test went red: the gate FAILS. A module no test names is NOT HELD without a job.
- **Excused**: an edit that changes nothing a test could see is written into `tests/guard_excused.json` of the commit, `[{"file", "kind", "was", "why"}]`, with the reason in a sentence (under 20 characters is refused). It is in the diff, so the reviewer reads it. It excuses only a row that stayed green.
- **No verdict** rows: RUNNER ERROR (the edit does not compile, or none of its tests passes on the unchanged commit), UNKNOWN (98) (the test could not be started, or the listing of `/` could not be made: not an escape, the result is unknown), NOT RUN (the job ran out of time).
- **ESCAPE**: the listing of `/` changed during a row. The job stops and the gate fails.
- After every run the job kills what the test left running and collects dead processes (the 24 Dec 2026 loss of 99 rows to a full process table), removes compiled files and puts the tree back.
- Table: `WORK/cloud_gate/<commit>/guards.md`. Not covered in version 1: shell files (named in the table's notes), deleted lines, anything outside `pipeline/` and `scripts/`.

## Money and running it again
- Every job goes through `cloud_checks.launch_job`, so through `pipeline/paidjob.py`: kind `check`, the test line (`repo-checks`), an ESTIMATE and an ACTUAL row each, launch-once / adopt by key. Nothing depends on the local process: this workspace may shut down and the same command picks every job up again from its record, or from Hugging Face by its key in a fresh clone.
- Timeouts: suite shard 2700 s, guards job 2700 s, repeat job 3600 s. Each part's worst case must be under $0.50 and it may use at most 16 machines, checked before its first launch. A part that is refused (the money guard, the off switch, a cap) is NO VERDICT for that part; the others still run.
- The report prints each part's time, estimate and actual cost and the total; `WORK/cloud_gate/<commit>/gate.json` keeps it.
- A job that broke: read its line in the report, fix the cause; `python3 pipeline/paidjob.py status` lists the records.

## Left for version 2
Parts c, e and f (a part is one function added to `PARTS`); shell guards; `scripts/gate.sh` and wiring into `ship.sh`; one launch per poll instead of one hub question per job per round; choosing tests by their measured time.
