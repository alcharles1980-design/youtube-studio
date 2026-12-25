# The cloud gate: one verdict for a pushed commit

Albert, 24 Dec 2026: offload as much as we can to Hugging Face; no change goes to attackers or a counted review without a green gate (builder rule 54).

```
python3 pipeline/cloud_gate.py <commit>        --wait S (default 480)   --flavor F (default cpu-upgrade)   --again
```
Exit codes, as `cloud_checks.py`: **0** passed · **1** failed · **2** no verdict · **3** still running (any job of this commit's parts, also one launched before a refusal): run the same command again, without `--again`. It only polls; nothing is launched twice.

## What it runs (version 1), on many small machines side by side
| part | what | fails when |
|---|---|---|
| a | the full test suite: `cloud_checks.py`'s own suite in shards (same jobs, same records) | the suite fails |
| b | the guard-removal table | a removal survives: no test goes red with the decision taken out |
| d | every test file the diff adds or changes, 10 times each | a run fails some of the time (FLAKY) or always (FAILS), or one run takes over 300 s (SLOW) |
| c, e, f | forced failures of outside calls, fresh clone, static rules | **not built: version 2** |

The diff is the commit against the place it left origin's `main` (for a commit already on main: its first parent).

**The run record.** The first run of a commit writes `ys_gate_runs/<commit>.json` in the git folder (shared by every worktree): the base, the edits, the CI setup and the job program with its sha256. Every later run uses those, so a merge to main or a later edit of the program changes nothing and pays nothing (it says so when the program here differs). To judge the commit with a newer program, delete the file: every guards and repeat job is paid again. A fresh clone has no record. Not recorded: the suite's own split (`cloud_checks.ci_plan`), so a committed change of that would key the suite anew.

## The guard-removal table (part b)
- **Made from the diff, never by hand.** For every Python file under `pipeline/` and `scripts/` that the diff adds or changes, each decision whose own text holds an added or changed line (a test over several lines counts when any of them changed) gets its edits, read from the syntax tree (`mutants_of` in `pipeline/cloud_gate.py` lists the kinds: an `if` / ternary / match guard becomes False and, in a second edit, True; each member of an `or` / `and` at any depth; each type of an `except (A, B)`; each bound of `a < b < c`; an `assert`, a `raise`; `suppress(X)`; a filter, a compare, a default, a `.strip()`, a returned value).
- **The tests that should catch it**: the test files naming the module (`git grep -w` of its file name without `.py`), the commit's own new or changed tests first; at most 8. Each edit is applied on the job's machine, the tests run until one goes red, the file is put back.
- **RED** = caught. **NOT HELD** = no test went red: the gate FAILS. A module no test names is NOT HELD without a job.
- **Excused**: an edit that changes nothing a test could see is written into `tests/guard_excused.json` of the commit, `[{"file", "kind", "was", "line", "why"}]`, with the reason in a sentence (under 20 characters is refused). ONE entry excuses ONE row: with several rows of the same file, kind, text and line, add `"n": 2` and so on (the table says when). It is in the diff, so the reviewer reads it. It excuses only a row that stayed green.
- **No verdict** rows: RUNNER ERROR (the edit does not compile, or none of its tests passes on the unchanged commit), UNKNOWN (98) (a test could not be started, or the listing of `/` could not be made: not an escape, the result is unknown), NOT RUN (the job ran out of time). A row is NOT HELD only when every one of its tests that passes on the commit ran to its end: one that gave no answer (on the unchanged commit or with the edit) makes the row UNKNOWN (98) or NOT RUN unless another test goes red. In part d a run cut by the job's end is no run.
- **ESCAPE**: the listing of `/` changed during a row. The job stops and the gate fails.
- After every run the job kills what the test left running and collects dead processes (the 24 Dec 2026 loss of 99 rows to a full process table), removes compiled files and puts the tree back.
- Table: `WORK/cloud_gate/<commit>/guards.md`. Not covered in version 1: shell files and Python outside `pipeline/` and `scripts/` (both named in the table's notes), deleted lines, the single members of a list of allowed values (`x in ('a', 'b')`, `isinstance(x, (A, B))`, `startswith((a, b))`). Part d repeats `tests/test_*.py` only; a changed shell test or a test file in a sub-folder is named NOT COVERED on its line, and a test file that would run nothing (test_ functions, no `__main__` runner) FAILS.

## Money and running it again
- Every job goes through `cloud_checks.launch_job`, so through `pipeline/paidjob.py`: kind `check`, the test line (`repo-checks`), an ESTIMATE and an ACTUAL row each, launch-once / adopt by key. Nothing depends on the local process: this workspace may shut down and the same command picks every job up again from its record, or from Hugging Face by its key in a fresh clone.
- Timeouts: suite shard 2700 s, guards job 1440 s, repeat job 3600 s. Each part's worst case must be under $0.50 and it may use at most 16 machines (the guard table 40, about 13 edits each), checked before its first launch. A part that is refused (the money guard, the off switch, a cap) is NO VERDICT for that part; the others still run. Jobs launched before a refusal stay known: the part is RUNNING and names them until they end, and the refused job is not asked again within that run. Only jobs that exist (or may: a lost reply) are counted in the cost.
- The report prints each part's time, estimate and actual cost and the total; `WORK/cloud_gate/<commit>/gate.json` keeps it.
- A job that broke (no result, a failed setup, rows or runs it did not get to): read its line in the report, fix the cause, then run ONCE with `--again`, and poll without it. It pays again only for the guards and repeat jobs that ended without a verdict; for the suite, `--again` means what it means in `cloud_checks.py`: after a shard broke, every shard is paid again. `python3 pipeline/paidjob.py status` lists the records.

## Left for version 2
Parts c, e and f (a part is one function added to `PARTS`); shell guards; `scripts/gate.sh` and wiring into `ship.sh`; one hub question per round instead of one per job; choosing tests by their measured time.
