Area: cloud-gate
Reviewer: fresh reviewer agent, core spec review 3, 26 Dec 2026
Spec sha256: 03c84cc422d097dbb215f3ddf70601f5027f9dd2b7d5b5b863394cbb7a4da471
REAL findings: 0
Reviewed: a37e908e4ed54f655c21655d95772d711112b436

Scripts used (no paid job, nothing written in the work copy): /home/claude/scratch_core_spec/m/m3.py; the builder's model3.py, read and re-run.

| id | label | what | how shown | spec section | wording fix |
|---|---|---|---|---|---|
| U1 | safe-but-noted | The failure case "Jobs launched by the program on main today: no result: UNPROVEN" contradicts proof (d): such a program never uploads `began/<tag>`, so the marker is known missing and (d) says BROKEN. It would lose a red if such a job were ever read. It cannot be: the slot's key holds the job program's text (`launch_job` and `job_of`), so a job of another program is under another key, and an old-format commit record buys nothing. | m3.py last line: BROKEN; keys read in cloud_checks.py and cloud_gate.py | R3 (d); failure cases, last row | Last row: "their key differs (the program is in it), so they are never read as a slot's job". Or in (d): "the job's program is one that uploads the marker". |
| U2 | safe-but-noted | (d) is safe only if the marker and the result are read AFTER the hub said "ended". Read the other way round, a job that began and died between the two reads would look as if it never began. R2 lists the stage first, but does not say the order matters. | walked by hand; the present code also asks the stage first (`wait`, then `collect`) | R2, R3 (d) | "The stage is read first; the result and `began/<tag>` after it said ended." The build step's stub should check this order. |
| U3 | safe-but-noted | Marker missing while the log holds test output can happen only if the upload assumption fails, or if a cancelled container runs on for some seconds after the hub says CANCELED. Printed reds still win (row 1), and every later observe reads the marker again, so it corrects itself; a test that began without printing a red does not veto (d). | m3.py: 48 combinations of where a job died and which reads fail: never BROKEN over a begun test while the marker rule holds | R3 (d) | Optional: the job prints `YS-BEGAN <tag>` after the hub's answer, and such a line in the log rules (d) out. |
| U4 | safe-but-noted | A job restarted by the hub under the same id is not covered: a second attempt's own result could hide the first one's red. It does not happen as designed: `run_job` has `attempts`, default 1, and the launcher does not set it. | huggingface_hub 2.8.0, `run_job`; cloud_checks `create` | Assumptions | add "jobs are launched with one attempt" |
| U5 | cosmetic | "Nothing in the repo deletes from the dataset today" is not exact: `scripts/media_prune.py apply` does, but only files that a video's media.json lists, under that video's folder. `began/` is never touched. | read `plan` in media_prune.py | Assumptions | "nothing in the repo deletes files outside a video's media folder" |
| U6 | cosmetic | A `began/<tag>` read that fails has no line of its own: with a readable log and no end line the job is UNPROVEN, so the word can be given during a short outage. The state is defined, and row 6 says to run again first. | model3.py: `ended, absent, noend, unread` gives UNPROVEN | R3 rows 4, 6 | print "the start marker could not be read: run again first" |

T1 closed: the record is written only after a complete listing with no foreign key, so a second run asks again; an outage leads to the same command, a foreign key to a new commit.
T2 closed: at least one top-level function, and `main` where there is one, must be entered. The five files with a `main` and no `test*` function all call it.
The marker, attacked:
- Upload answered but not yet visible: an assumption, stated in the spec; the job must also have ended before the read counts.
- Retry of an upload whose answer was lost: safe. The same file again is an empty commit, which the library answers as success. If no answer ever comes, the marker may exist and no test ran: at worst UNPROVEN.
- Restart under the same id: U4. Two jobs with one tag: tags carry a time and a random part, and the launch request is sent once, not retried.
- `pictures` and `tests`: every check in run_check.py starts through `Run.step`; the other commands are setup, git and version calls. In both, the upload library is installed before the first step.
- Token problem: a private repo that cannot be read answers repo-not-found, which the spec excludes by name.
- Marker missing while the log holds test output: U3.
Model: 1680 combinations, one state each, 0 faults; the ordered list in the code matches the text. The common case (a hang in setup) is now abandon, then `--again`, with no word needed.
Nothing else in the edits contradicts the rest. This approves the design only: the invariants, and U1 and U2, are for the build step's tests to show.

Redesign verdict: APPROVE
Verdict: PASS
