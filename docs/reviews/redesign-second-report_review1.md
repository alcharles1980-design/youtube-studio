# Review 1: a later design report thaws; ship.sh stops on a conflicting pull request; cost rows written once

Area: ship-checks
REAL findings: 1

Commit read: 2ff2b5d612245f3b20cb9da4933eb7ebcee26867, against origin/main 6ea804c1.

| id | label | file and line | failure path | fix |
|---|---|---|---|---|
| stall-1 | REAL | scripts/stall.py:433-435 (caller missed by the change in pipeline/cloud_checks.py `book`, hold) | The stall monitor calls any ended paid job without an ACTUAL row "COMPLETED but its cost is not booked", stalled at once (limit 0 s), and tells the reader to run `paidjob.py reconcile`. Ended jobs are now left unbooked on purpose until the last job of the commit ends. Shown with a suite of 8 shards, 7 ended and 1 running, after one collect: old code 0 stalled items, new code 7. So a healthy suite makes `stall.py check` exit 1, and the 5-minute watch puts the line into `state.py show` and the engine board. Following its advice wrote 7 rows into `sessions/costs.csv` while the job still ran: the unclean tree this change is meant to end. No money is lost. | In `check_paid`, do not call an unbooked ended job stalled while another open record of the same commit still has a live job (say "booked when the last job of the commit ends"); stalled again once none is live. Add a test with one shard running and the rest ended, and update the paid-jobs row of docs/STALLS.md. |
| thaw-1 | safe-but-noted | scripts/fix_rounds.py `redesign_problem` | A saved REJECT of the current spec is ignored when its file is not in docs/redesign: deleted after saving, or saved only from docs/reviews. An earlier APPROVE then thaws and the log check says ok, though the log and docs/reviews still hold the REJECT. main does the same, so this is not new, and a deletion shows in the diff; but docs/redesign/README.md now says a later REJECT beats an earlier APPROVE. | Also read the saved copies named by the area's review rows: a saved report naming this spec that does not approve and is newer than the approval refuses. |
| thaw-2 | safe-but-noted | scripts/fix_rounds.py `approves` | A report with "REAL findings: 2" and "Redesign verdict: APPROVE" thaws. The README and docs/QUALITY_SYSTEM.md ask for 0 REAL. Same rule on main (it never read the count). | Require a count of 0 from `from_report`. |
| thaw-3 | cosmetic | docs/QUALITY_SYSTEM.md:31 | The freeze rule still names only `<area>.review.md` as the approval. | Add "or a later `<area>.review<N>.md`; the newest on this spec decides". |
| cost-1 | safe-but-noted | pipeline/cloud_checks.py `run` | Only `suite` and the gate look at the commit's other jobs. A `tests`, `pictures` or `listen` command of the same commit still books its own ended job while a suite runs (read, not run). A job found on the hub with its run record lost is also booked at once (run: 7 rows while one job ran). Each job is booked once; only "written once at the end" is not fully true. | Say so in the comment, or pass `busy` from the commit's open records. |
| cost-2 | safe-but-noted | pipeline/paidjob.py `write_actual` | A kill between writing the ACTUAL row and saving the record writes a second ACTUAL row on the next run. Same on main (run on both). | None needed for this change. |
| cost-3 | cosmetic | docs/CLOUD_CHECKS.md:52, 94 | The page does not say that ACTUAL rows wait until no job of the commit runs, or that a wait never resumed leaves the ended jobs at their worst case until the same command or `paidjob.py reconcile` is run. | Add one sentence. |

## What held

- Thaw refused: an approval of an old spec; a report saved for another area; a REJECT changed to APPROVE after saving; an unsaved report; a later REJECT still in docs/redesign, also with bold labels, an upper-case sha or only "Verdict: FAIL" beside the spec line. A normal second-report approval thaws.
- Log check: no case found that main stopped and this commit wrongly passes. `fix_rounds.py check` is ok on this branch's own log.
- ship.sh: a conflict with no run stops without a merge and frees the queue. Unknown mergeable with no run, or a failed run after the wait: no merge. A queued run keeps waiting even when the pull request conflicts.
- Cost: with one job still running, 7 ended jobs add their worst case to the guard ($0.0945 above their estimates); after the last one, one ESTIMATE and one ACTUAL row each and $0 extra. Also right after: `--again` while another shard runs (failed job, and completed job with no verdict), a hub that could not give the stage, lost records, and a reconcile in the middle. No path lost a cost or let a launch count less than before.

## What I ran (own copies in /tmp, no paid job)

- 12 test files on the commit, all pass: fix_rounds, cloud_engine, ship_lock (36 of 36), review_findings, cloud_gate, cloud_exact, cloud_locks, cloud_bounds, cloud_outcome, cloud_proof, cloud_checks, cloud_told.
- The new tests on main's code: the cost-row test fails and the conflict test fails (35 of 36), as they should. The other two new ship tests pass on main too: they guard behaviour that was already right. tests/test_fix_rounds.py also fails there: the second-report approval is refused.
- My own probes for thaw, cost and the stall monitor on both versions, and for ship.sh on this one. Not finished: my ship.sh probe for an unreadable answer from GitHub (an error in the probe); by reading, it keeps waiting.

Verdict: FAIL
