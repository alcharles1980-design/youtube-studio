Area: status
REAL findings: 0

Reviewed: commit 1de6c01e against 6f2f80eb, confirmation of S1 to S13 by the round 2 reviewer, 24 Dec 2026

Method: the round 2 cases run again on 1de6c01e in a scratch worktree, fake hub and fake GitHub only. No Hugging Face job, no paid call, no `--fix` on real state, no push, no edit of a work copy. A worker restart cut the session once; the one run it killed (the test file and the deliberate break) was run again from the start.
Line numbers are for 1de6c01e; a function name is given where the change spans several lines.

| id | result | kind | file:line | command and output |
|---|---|---|---|---|
| S1 | CLOSED | logic (money) | scripts/stall.py `collect_command` | `suite --shards 4` finished, printed line pasted: jobs 4 -> 4, rc 0, collected (was 4 -> 12). Default suite: 8 -> 8. Cut-off suite (3 of 8 records): no command (was 3 -> 8). New spellings: (1) one shard's record closed: no command. (2) checkout changed since launch: suite 4 -> 4, tests 1 -> 1, pictures 1 -> 1, each REFUSED with rc 2. (3) other kinds: tail, voice, wan, a pre-review and a one-job suite get no command; tests and pictures unchanged: 1 -> 1, collected. |
| S2 | CLOSED | two parts disagree | scripts/stall.py `collect`, `watch_loop`; ops/stall_limits.yaml | Real limits, `gh` and hub both hung, dead ship planted: the check ended by itself in 212 s (limit 330). The report starts "STALLED NEW ship-queue ... is DEAD"; then "paid jobs: no answer in 60 s" and "github: no answer in 150 s". Was: only "did not end within 240 s". |
| S3 | CLOSED | fails open | scripts/stall.py `code` | 21 pull requests and one run, all HTTP 502: 22 unknown, schedule exit 2, plain exit 2 (schedule was 0). |
| S4 | CLOSED | failure path | scripts/step_beat.py:66 `say` | Output to `/dev/full`: rc 0 and the command finished (was rc 1, killed). Reader gone (`head -1`): finished. Exit code 7 passed on. Silent past the limit: still rc 124. One leftover spelling: N1. |
| S5 | CLOSED (documented) | stale view | docs/STALLS.md | Behaviour as before (2-day-old conflict, main moved 5 min ago: exit 1). The page now says so. |
| S6 | CLOSED (documented) | logic | docs/STALLS.md, "Not covered" | Behaviour as before (first ask 16 min after main moved: STALLED). The page now says so. |
| S7 | CLOSED (crash fixed, rest documented) | failure path | scripts/stall.py `check_leases`; docs/STALLS.md | Two agents after a reboot, one heartbeat 1 h ahead: both leases and the restart are listed (was one TypeError). Still true and now documented: a /tmp folder that vanishes mid-walk turns the disk stall into UNKNOWN, exit 2, never green. |
| S8 | CLOSED | failure path | scripts/stall.py `check_paid` | `created` set to an empty string, null, "yesterday" and 5: the bad record is named as damaged and the later record is still reported, all four times. |
| S9 | CLOSED | stale view | scripts/stall.py `watch_loop` | Script changed after 1.5 s: loop ended at 1.6 s. Script removed: 1.5 s. The first line of the report names the script. |
| S10 | CLOSED | guard dodged | scripts/stall.py `start_watch` | Clone in /tmp with the temp folder set to a subfolder: "not started here" (was: would start). |
| S11 | CLOSED | logic (money) | scripts/stall.py `collect_command` | Tail: no command, "collect with the SAME command you launched". |
| S12 | CLOSED | failure path | scripts/step_beat.py:63, :92 | Step file `[]`: the command runs, rc 0. nohup then hang-up signal: rc 0, the command finished (was rc 129, stopped). |
| S13 | CLOSED | test that cannot fail | tests/test_stall.py `test_an_uninspectable_process_makes_the_list_unsure_but_init_does_not` | Unbroken: "stall test: all good". Detection line removed: this test fails (it was green in round 2). |
| N1 | safe-but-noted (older than this fix) | failure path | scripts/step_beat.py:66-76 `say` | With standard output closed (`>&-`), Python has no stdout object, `say` raises AttributeError and the command is stopped: rc 1, not finished. The same in 6f2f80eb. I know of no caller that does this. With the patch below: rc 0, finished. |
| N2 | safe-but-noted (older than this fix) | logic (money) | scripts/stall.py:161 `queued` | The line for a queued GitHub job prints `cloud_checks.py suite --commit SHA`. It is meant to launch, but does not say so, and it ignores a suite already open for that commit. Commit with an open 4-job suite, line pasted: jobs 4 -> 12. Not counted as REAL because launching is its stated purpose; the commit message "a printed command cannot launch" is too wide. |
| N3 | safe-but-noted | logic (money) | scripts/stall.py `collect_command` | The command is safe when printed, not for ever. Printed, collected by someone else, then the job program (run_check.py) changed in that work copy, then pasted from an old report: jobs 4 -> 8. Pasted again without that change: 4 -> 4. A `--collect-only` switch in cloud_checks.py would end this class; I would not hold the merge for it. |

Smallest patches I would accept for the two easy notes (N1 was tried in scratch; N2 was not run):
```diff
--- a/scripts/step_beat.py
+++ b/scripts/step_beat.py
@@ def say(data):
-    except (OSError, ValueError): pass
+    except (OSError, ValueError, AttributeError): pass      # AttributeError: started with its output closed, so there is no stdout
--- a/scripts/stall.py
+++ b/scripts/stall.py
@@ def one_run(r):
-        queued = f'use the Hugging Face suite: python3 pipeline/cloud_checks.py suite --commit {like(SHA, r["head_sha"])}'
+        queued = f'if no suite runs for this commit yet (python3 pipeline/paidjob.py status), this LAUNCHES paid jobs: python3 pipeline/cloud_checks.py suite --commit {like(SHA, r["head_sha"])}'
```

Read once for anything new, only the code these findings touch: `collect_command`, `check_paid`, `collect`, `code`, `main`, `show`, the new-stall memory, `latest`, `watch_loop`, `start_watch`, and all of the step_beat.py change. Nothing new that is REAL.

NOT CHECKED: the picture cache and pm.py parts of the diff (they came with the merge of main); the whole suite (the commit log says 196 of 196 on 24a01033; I did not verify it); whether 60 s is enough for the hub on a loaded evening with many open records (too short shows as UNKNOWN, not green); the workflow on GitHub with its own token; real `--fix`; the A and B findings of round 1; the builder's two later commits.

Scratch: worktree /tmp/stall3s-repo removed with `git worktree remove --force`, /tmp/stall3s-w deleted by exact path.

Verdict: PASS
