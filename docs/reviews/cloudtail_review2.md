Area: cloud-render
# Fresh-context review 2 (narrow): ops/cloud-tail, the fix for review 1 T1

Reviewed commit: cdba288439c17255a001f2698442f69b8a0bb08d
Base of the fix: e096ea65 (review 1 FAIL, T1)
Verdict: PASS
REAL findings: 0

Headline: the T1 fix works end to end with the REAL paidjob text. I ran the real paidjob.start: two tail jobs ended ERROR, then a third call went through render_step. The message reads "...read the job log, fix the cause, then run the same cloud render command again with YS_TAIL_AGAIN=1 in front (render_video.py has no --again flag). Nothing was launched.", followed by "retry in the cloud: <CLOUD_CMD>". Nothing was launched (2 jobs). With YS_TAIL_AGAIN=1 the next call launched job 3. The new test fails on e096ea65 and passes on cdba2884. Only the 4 expected files changed.

## Findings
| id | label | finding | where | fix / note |
|---|---|---|---|---|
| V1 | safe-but-noted | The rewrite matches on the substring 'add --again' in paidjob's wording. The new test does not use the real refusal: it raises a hand-written string that mixes the two paidjob wordings ("fix the cause; to pay for it again on purpose add --again"). If paidjob's wording changed (e.g. "use --again"), the test would still pass while the real message regressed. Today both real wordings contain 'add --again' ("then add --again." at paidjob.py:307, "on purpose add --again." at :305), and my end-to-end run with the real paidjob.start confirms the rewrite. | tests/test_cloud_tail.py test_a_twice_failed_tail_names_the_switch_render_video_reads; cloud_tail.py:219-221 | Optional: drive the real paidjob.start, using World(fail=True, stage='ERROR') run twice, then assert on the third message. Or match '--again' more loosely. |
| V2 | safe-but-noted | Coverage. The 'done already' refusal (paidjob.py:305) cannot be reached on the tail path, because cloud_tail does not pass block_done, so it defaults to False. The rewrite would cover it anyway. No other paidjob.Stop on the tail path mentions --again: the lock wait, clash/abandon, hub refused, require_on and money() do not. wait(), fetch(), records() and render_video.py raise no --again text. The only other --again strings are in other tools (cloud_checks, gpu_images, depth_motion, voice, approve), which have that flag. | pipeline/paidjob.py 280-326; cloud_tail.py | none |
| V3 | safe-but-noted | Type and exit. The fix re-raises paidjob.Stop, a SystemExit subclass, with a str code, which is the same type and code kind as before. render_step catches (Exception, SystemExit) and still sys.exits with a str, so the exit is 1, as before (review 1 T18). The heavy lock is still released by `finally`, since except comes before finally. `from None` drops only the chained traceback. The message text is all the user needs, and render_step flattens it to a line anyway. | cloud_tail.py:217-222, 268-274 | none |
| V4 | cosmetic | The final line now says "fix the cause, then run the same cloud render command again with YS_TAIL_AGAIN=1 in front ...". render_step then appends "Fix the cause, then retry in the cloud: CMD", so the cause and the command are said twice, and the command it prints has no YS_TAIL_AGAIN=1 prefix. It is still clear and correct. The rewritten text still contains "--again" (inside "has no --again flag"). | render_step message | Optional: put the env prefix in front of retry_cmd when the refusal is the twice-failed one. |
| V5 | safe-but-noted | Review 1 T14 (test_the_launch_waits_for_a_heavy_job_that_got_in_first) did NOT fail in my full-file run of test_cloud_render.py: rc 0, "all good". It is flaky, not "fails every time" as review 1 said. It was pre-existing, and this branch does not change it. | tests/test_cloud_render.py | Keep the separate item. |

## Checked and holding
- (1) Coverage: see V2. Both paidjob wordings with --again contain the exact substring 'add --again'.
- (2) Type and exit: see V3.
- (3) The new test, put on a clone at e096ea65 (git clone --shared to /tmp/rv2old), FAILS: "REFUSED: ... add --again". At cdba2884 it passes. End to end with the real paidjob, see the headline.
- (4) ops/fix_rounds.csv: the new row `2026-12-23,cloud-render,review,1,T1,docs/reviews/cloudtail_review1.md,44a59b8c...` matches the report (1 REAL, T1). Its sha256 equals sha256 of docs/reviews/cloudtail_review1.md, which is byte-identical to /home/claude/cloudtail_review1.md. `git diff e096ea65 HEAD --name-only` lists only docs/reviews/cloudtail_review1.md, ops/fix_rounds.csv, pipeline/render/cloud_tail.py and tests/test_cloud_tail.py.
- Tests with YS_HEAVY_LOCK=/tmp/rv2tail.lock: test_cloud_tail all good (rc 0, including the new test); test_cloud_render all good (rc 0); test_paid_jobs all good; test_cloud_switch_on all good. `python3 scripts/fix_rounds.py check --base origin/main`: "fix rounds: ok". `python3 scripts/handoff_check.py --before-push`: HANDOFF-READY, nothing uncommitted.

Reviewed commit: cdba288439c17255a001f2698442f69b8a0bb08d
REAL findings: 0
Verdict: PASS
