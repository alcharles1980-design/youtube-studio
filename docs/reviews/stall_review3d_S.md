Area: status
REAL findings: 0
Reviewed: commit 42181b59 against 4aa29396, ops/stall-monitor, round 3d (fresh read of the delta), 24 Dec 2026

Scope: agents, step files, the paid path. The heavy lock, the ship lock and the redesign page belong to the other reviewer. Fake hub and fake GitHub only; the real run records were read, not changed.

| id | label | kind | file:line | exact case and what was seen |
|---|---|---|---|---|
| D-1 | safe-but-noted | tests that cannot fail | tests/test_stall.py | 20 new guard clauses broken one at a time: 12 caught, 8 not (the 8 re-run on the whole test file). Two of the 8 change nothing, because the next clause or the `except` refuses the same input: "items is a list" and "item is text" in `suite_instead`. **Six have no test:** `other_boot` in `fresh_worker`; an empty record boot id in `other_boot`; in `check_steps`, an empty boot id, this machine's own boot id unreadable, and an empty `pstart`; `kind` as text in `check_paid`. The first is one of the two headline fixes (an unreadable boot id named a restart): the test only uses agents silent for 1 minute, so that line is never reached. I ran it at 31 minutes: the code is right (unknown, no restart named). |
| D-2 | safe-but-noted | failure path | scripts/stall.py `check_paid` | The brief says odd `items` are now refused in both readers. Only `suite_instead` does it. In `check_paid`, `items: 5`, `items: {"a": 1}` and `job_id: ["x"]` still raise, and a good uncollected record after it is not judged. It shows as UNKNOWN, never as fine. This is S3-6 of round 3, still open. Patch: apply the `items` test of `suite_instead`, and a text-or-null test on `job_id`, in the first loop. |
| D-3 | safe-but-noted | refusal with no way forward | scripts/stall.py `check_paid`, unbooked line | A closed record with `actual_written: "false"` is now reported as not booked, with the advice `paidjob.py reconcile`. Run on the fake hub: reconcile printed nothing, rc 0, and the field stayed "false", because paidjob reads any text as true. The line would repeat at every check. Needs a hand-edited record; none of the real ones is like that. |
| D-4 | safe-but-noted | two parts disagree | scripts/stall.py `check_paid` against pipeline/paidjob.py `records` | For the same damaged record the monitor says "so it is kept", while `paidjob.py status` says "Look at the Hugging Face jobs, then delete the file" and refuses, as does every step that reads the records. The monitor's line gives no way to finish. Suggested: "once no job of it runs, follow what `paidjob.py status` says". |
| D-5 | safe-but-noted | logic, older than this delta | scripts/stall.py `check_steps` | A step that recorded the boot id as the word `unknown` (what `watchdog.boot_id()` returns when it cannot read it) is still said to have DIED while it lives, once the id can be read. The new code allows for `unknown` on this machine's side, not on the record's. Not seen in practice. |

## (a) Does a real stall go unreported as "unknown"?
No. Seen:
- Agents with boot id missing, empty, a number, or this machine's unreadable: not stalled at 1 minute, STALLED at 31 minutes by their own silence. A readable, different boot id is still named at once, with the restart line. The cost is up to 30 minutes of delay, only when the id cannot be read.
- Steps with no boot id: a gone pid or a reused pid still says DIED at once; with no boot id and no `pstart`, silence past the step's limit is still STALLED.

## (b) The money path
The literal printed line, run by `bash -c`:

| case | suite (4 shards) | tests | pictures |
|---|---|---|---|
| same checkout | 0 new jobs, collected, rc 0 | 0, collected, rc 0 | 0, collected, rc 0 |
| checkout changed | 0, REFUSED (still open) | 0, REFUSED | 0, REFUSED |
| records lost | 0, collected, rc 0 | 0, collected, rc 0 | 0, collected, rc 0 |
| one job ERROR | 0, rc 0 | 0, rc 0 | 0, rc 0 |
| extra: records lost + checkout changed | 0, REFUSED (off switch) | 0, REFUSED | 0, REFUSED |
| extra: ERROR + changed + `reconcile` | 0, REFUSED (off switch) | 0, REFUSED | 0, REFUSED |

**New jobs: 0 in all 12 asked for and in the 6 extra.** Control: the last row with the prefix removed launched 1 new job in each mode. In the ERROR column the fake hub still holds a passing result, so rc 0 there says nothing about a real failed job.

Real records: 715 in this workspace now (the builder counted 707). **All 715 pass the new checks**; I found none that fails. `actual_written` is a true boolean in every one, 57 are open. `suite_instead` on the real folder still gives its normal line, and `check_paid` calls none damaged.

## NOT CHECKED
- The heavy lock, the ship lock and the redesign page (the other reviewer's).
- The real hub or GitHub, a real `check` or loop, and GitHub's run of this commit (local only).
- The whole test file was run only in copies, where the control fails in `test_context_takes_the_repo_given_or_from_git` alone, a side effect of the copies seen in every round.

Scratch removed: /tmp/stall3S-3d (worktree), /tmp/stall3S-probe.

Verdict: PASS
