Area: cloud tail first look (change request 152, parts 1 and 2), first fresh review
REAL findings: 1
Reviewed: 706002e063ad69e74f40a5bb5c5e9f29b2d60595 (change = `git diff origin/main...HEAD`, origin/main f38878cb)

| id | label | finding | proof |
|---|---|---|---|
| F1 | REAL | A hub outage now stops the waiting render about twice as early as on main. `wait()` (pipeline/render/cloud_tail.py) gives up after 5 failed asks in a row; the longest gap went from 60 s to 30 s (`min(30 if watch else 60, gap * 2)`) but the count stayed 5. After the first look is shown (the whole upload encode, about 14 min) nothing else slows the loop. Result: a 3 to 5 minute hub fault that main rides out now ends the render with an error exit. No money is lost: the job runs on, its record stays open, and the same command adopts it for $0. An unattended render does stop. | /tmp/flrev/sim_outage.py, real `wait()` and watcher on a virtual clock, first look already shown. main: outages of 180, 240 and 280 s survived, gives up at 317 s. HEAD: 160 s survived; 180, 240 and 280 s all raise ConnectError at 166 s. Before the first look is shown HEAD gives up at 290 s (assumes 23 s of the hub library's own retries). Fix idea, tried on a scratch copy only: keep the 60 s gap while asks are failing (`30 if watch and not fails else 60`) |
| F2 | safe-but-noted | The look is downloaded inside the wait loop, so a slow phone-copy download delays noticing that the job ended, and the line can then still say "the upload copy is still being made". The result is unchanged. | /tmp/flrev/slow.py: 400 s download, no delay to the end; 2000 s download, job over at 1800 s, wait returned at 2995 s, with that line printed |
| F3 | safe-but-noted | After a pace or number-hold FAIL the line says FAIL, but the final_check.md beside it does not hold the reason (it prints with the job log at the end). Someone who opens only the report could read a pass. | render_tail.py: the pace result is only printed; the authors' notes say the same |
| F4 | safe-but-noted | A first look that keeps failing its comparison is downloaded again at every poll (30 s) until the job ends; only the first failure is said. | watcher(): `failed` only silences the line |
| F5 | cosmetic | `finish(step=...)` is called in four places but no caller passes it, so the job log says only "still in the tail step". | render_tail.py; no `step=` in cloud_tail.py or render_video.py |
| F6 | cosmetic | No test covers the hub failing for several minutes during the wait (F1). | tests/test_cloud_first_look.py |

What held, by running it on the tests' stand-in hub with small films (/tmp/flrev/sims.py):
- Verdict word against exit code, final_check.py and opening_check.py forced to exit 0: all pass = PASS, 0; pace FAIL = FAIL, 1; pace not run = NOT RUN, 3. The fixture's own number-hold FAIL = FAIL, 1.
- Job dies after its first look: look handed over, same stop as before, 1 ESTIMATE and 1 ACTUAL row. Second job of the same inputs: job 1's first.json is ignored, the phone copy is kept, the new look is shown, 2 and 2 rows, both records closed.
- Client killed after the look, then restarted: job adopted, 1 launch, 1 ESTIMATE, 1 ACTUAL, same result; a third run fetches for $0 and no old look is left.
- Every hub call of the look fails: one line, same result and rows. Half-written, wrong-bytes, short-film, other-key and other-run looks are refused (the branch's tests).
- Hub calls: at most 9 in any minute in a 30 minute job (limit 30). No thread left in the client. The wait does not poll after the job ended. fetch_job_logs in the installed library (2.8.0) does not follow by default and stops on a 5 s silence.
- Not a delivery: pre_albert.py on a first_look file exits 1 (FAIL MADE-FROM: no phone-720p.mp4.inputs.json; FAIL MEDIA: not in media.json).
- Reorder: no script or check outside the renderer reads the upload copy before the checks (searched). Local tail and cloud tail still agree on verdict, frames and check lines (test_cloud_tail). The draft path returns before the changed part (read, not run).

Tests, one by one, exit 0 each: test_cloud_first_look (29 s), test_cloud_tail (33 s), test_cloud_render (9 s), test_render_path_switch, test_pace_not_run, test_cloud_states (448 s, 1463 scenarios).

Not reached: the real hub and a real job (no cloud jobs allowed); a real-length film, so the 14 minute gain and disk use in the job are not measured; a full `render_video.py --path local` or `--draft` run; a real 429 answer (a connection error stood in for it); the client-side scenarios were not run side by side on main, except the outage one. sessions/costs.csv had uncommitted lines before I started; I did not touch it. One record that pre_albert.py wrote into content/2026-12-17-spacex-filings-story/audits/ during my check was removed.

Verdict: FAIL
