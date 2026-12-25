# The cloud gate: one verdict for a pushed commit

Albert, 24 Dec 2026: offload as much as we can to Hugging Face; no change goes to attackers or a counted review without a green gate (builder rule 54).

```
python3 pipeline/cloud_gate.py <commit>        --wait S (default 480)   --flavor F (default cpu-upgrade)   --guard-flavor F (default cpu-basic)   --again
python3 pipeline/cloud_gate.py <commit> --plan        what the first run would launch and cost; launches and writes nothing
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

**The run record.** The first run of a commit writes `ys_gate_runs/<commit>.json` in the git folder (shared by every worktree): everything that decides a launch (base, edits, CI setup, job program with its sha256, machine types, image, boot line, and every job with its rows or files, timeout, price and key). Every later run uses it, so a merge to main or a later edit of the program or its limits launches and pays for nothing again. It also holds what has FAILED: a red suite, a removal that stayed green, an escape, a red or slow run. **A red run stays red**: no `--again` and no later result takes it away (a new commit does). To judge the commit afresh delete the file: the failures are forgotten and the jobs whose keys changed are paid again. A fresh clone has no record: it plans anew, adopts the jobs whose keys match, and reads the newest job of a key by the job's own creation time.

## The guard-removal table (part b)
- **Made from the diff, never by hand** (`pipeline/guard_edits.py`). Every statement and clause whose own header holds an added or changed line, in every Python file under `pipeline/` and `scripts/`, ends in exactly one of: a **decision row** (`if` / `while` / match guard forced False and, in a second edit, True; a returned or assigned decision both ways; `except` made to catch nothing, a bare `except:` too; `assert`, `raise` removed; a decorator, parameter default or base class dropped); a **removal row** (the statement becomes `pass`, a value becomes None with the same shape, a loop runs over nothing, a `with` keeps its body and loses its context, an import binds None); a **NOT COVERED row** (no edit keeps the program valid and every name bound), which FAILS the gate until excused; or it has nothing to take out (docstring, `pass`, `global`, `try:`, a def or class with no decorator, default or base). The table's header counts all four, and the count is checked against one made on its own: a statement lost is NO VERDICT.
- Extra rows inside expressions: each member of an `or` / `and`, each bound of `a < b < c`, a compare, `suppress(X)`, a filter, a default of `.get` / `getattr`, each operand of `min` / `max`, `.strip()` and its like.
- **No edit changes a name binding**: a condition holding `:=` becomes `((C) and False)` / `((C) or True)`.
- **The tests**: those that import the file's module or name the file (none: those that hold its name as a word), the commit's own first, then the quickest by `pipeline/guard_times.json` (measured by the cloud suite); at most 8, and the table notes how many more cover the file.
- **RED is real** only when the test is green on the unedited commit before the first row AND after the last, and goes red twice with the edit. Every run is in its own clean copy with its own HOME and TMPDIR; the job checks after each run that the cloned copy is untouched.
- **RED** = caught. **NOT HELD** = every test of the row ran the edit, passed, and is green unedited both times: the gate FAILS. A module no test names is NOT HELD without a job. **EDIT INVALID** = the edit itself broke the program (a name the statement binds went missing): a fault of the generator, the gate FAILS.
- **No verdict** rows: NO VERDICT (a test of the row is not green on the unedited commit, or was red once and green once with the same edit), RUNNER ERROR, UNKNOWN (98), NOT RUN. Nothing is dropped in silence. In part d a run cut by the job's end is no run; a red run counts however few runs there are.
- **Excused**: a row NOT HELD or NOT COVERED that changes nothing a test could see is written into `tests/guard_excused.json` of the commit, `[{"file", "kind", "was", "line", "why"}]`, with the reason in a sentence (under 20 characters is refused). ONE entry excuses ONE row: with several rows of the same file, kind, text and line, add `"n": 2` and so on (the table says when). It is in the diff, so the reviewer reads it.
- **ESCAPE**: the listing of `/` changed during a row. The job stops and the gate fails.
- Table: `WORK/cloud_gate/<commit>/guards.md`. Not covered in version 1: shell files and Python outside `pipeline/` and `scripts/` (both named in the table's notes), deleted lines, the single members of a list of allowed values (`x in ('a', 'b')`, `isinstance(x, (A, B))`, `startswith((a, b))`, `case 'a' | 'b'`). Part d repeats `tests/test_*.py` only; a changed shell test or a test file in a sub-folder is named NOT COVERED on its line, and a test file that would run nothing (test_ functions, no `__main__` runner) FAILS.

## Money and running it again
- Every job goes through `cloud_checks.launch_job`, so through `pipeline/paidjob.py`: kind `check`, the test line (`repo-checks`), an ESTIMATE and an ACTUAL row each, launch-once / adopt by key. Nothing depends on the local process: this workspace may shut down and the same command picks every job up again.
- **Rows are packed into jobs by estimated seconds**, not by count: at most 40 jobs on `cpu-basic` (a row runs one test at a time), each with a timeout sized to its rows (1440 s to 4 h). A row whose tests cannot fit one job is split over jobs; what cannot fit at all, or a part whose worst case is $0.50 or more, is NOT FITTING / REFUSED: no verdict, nothing launched. Repeat job timeout 3600 s, suite shard 2700 s. A part that is refused (the money guard, the off switch, a cap) is NO VERDICT for that part; the others still run. Jobs launched before a refusal stay known.
- The report prints each part's time, estimate and actual cost and the total (abandoned launches included, as the ledger counts them); `WORK/cloud_gate/<commit>/gate.json` keeps it.
- **`--again`** (once the cause is fixed; then poll without it): parts b and d get NEW jobs, with their own names, for only the rows and files that have no verdict; earlier jobs are never launched again or replaced, and each such job is long enough for the worst case. After 3 tries it launches nothing more. For the suite, `--again` means what it means in `cloud_checks.py`: after a shard broke, every shard is paid again. `python3 pipeline/paidjob.py status` lists the records.

## Left for version 2
Parts c, e and f (a part is one function added to `PARTS`); shell guards; `scripts/gate.sh` and wiring into `ship.sh`; one hub question per round instead of one per job.
