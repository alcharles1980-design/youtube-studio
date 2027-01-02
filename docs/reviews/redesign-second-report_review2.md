# Review 2: the fix of the stall finding, and the two thaw notes

Area: ship-checks
REAL findings: 0

Commit read: f06950758ed49c904d52b01eff2990e0b0f11023; the change since 2ff2b5d612245f3b20cb9da4933eb7ebcee26867.

Review 1's stall-1 is fixed at the cause: one rule (`paidjob.waits_for`) decides for both the stall monitor and `paidjob.py reconcile`.

| id | label | file and line | failure path | fix |
|---|---|---|---|---|
| stall-calls | safe-but-noted | pipeline/paidjob.py `waits_for`, called from scripts/stall.py `check_paid` | Each ended, unbooked job asks the hub about its siblings again. By count: 24 ended jobs of 3 commits need 216 calls in one check, against 48 before. If the hub takes over about 0.28 s a call, the source's 60 s limit cuts the check. It fails loudly: what was found stays listed and the source is reported as not read. Hub speed was not measured. | Ask each job's stage once per check and hand the stages to the rule. |
| thaw-old-rows | safe-but-noted | scripts/fix_rounds.py `redesign_problem` | An approval with "REAL findings: 0" whose table still lists an earlier finding with a cell "REAL" (now fixed) is refused, because every such row is counted. It is the same count `review.py save code` prints when saving, and the message says why. The three approvals already in the repo pass. | Say in docs/redesign/README.md: do not label an old, fixed row REAL. |
| thaw-plain-fail | cosmetic | scripts/fix_rounds.py `redesign_problem` | A saved report outside docs/redesign that names the spec and says only "Verdict: FAIL", with no "Redesign verdict:" line, does not block a thaw. The README asks for the "Redesign verdict:" line, so this is outside the stated rule. | None needed. |

## The questions asked

- **Can a stalled or lost job go unseen for ever?** I found no such path. An ended job waits only while the hub itself says another job of that commit is live. If the other job ran past its timeout, that one is reported as stalled. If it never got a job id, is gone from the hub or cannot be read, the ended job is reported and reconcile books it.
- **Are costs still counted once?** Yes: two reconciles in a row wrote one ACTUAL row for each ended job (1, 8 and 24 jobs), and none for a job that waits. The guard's sums were not changed.
- **Is a real approval refused wrongly?** Not in the normal cases: approval after an earlier REJECT, approval after a REJECT saved only in docs/reviews, approval with cosmetic and safe-but-noted rows. The one exception is thaw-old-rows above.
- **Does a saved later REJECT stand?** Yes, both when its file was deleted and when it was saved only in docs/reviews; the message names the next free report number.
- **An unreadable GitHub answer in ship.sh (left open in review 1):** with the runs answer as HTML, empty or a failed call, on a conflicting pull request, and with an unreadable pull request answer while no run exists, ship.sh waited to its time limit and never merged.
- **Docs:** STALLS, CLOUD_CHECKS, QUALITY_SYSTEM and the redesign README match the code.

## What I ran (own copies in /tmp, no paid job)

- Pass on this commit: fix_rounds, stall, cloud_engine, ship_lock (36 of 36), cloud_gate, cloud_locks, cloud_bounds, review_findings, paid_jobs, cloud_told, cloud_job, money_messages, spend_one_source, test_budget. The stall test first failed in my copy, only because its remote was a local folder; with the GitHub address set it passes.
- On the code of 2ff2b5d6 the new stall test and the new thaw test both fail, as they should.
- `fix_rounds.py check` against main: ok. My own probes for the monitor, reconcile, thaw and ship.sh.

Verdict: PASS
