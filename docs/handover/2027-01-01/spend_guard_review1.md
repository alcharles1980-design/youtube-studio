Reviewed: b7253766ef0cb3aaf0b7b0b1e944dbdf3008b9ea
Verdict: FIX FIRST
REAL findings: 3
Area: money

## Findings

finding-1 | REAL | scripts/engine.py `_on_record` (figure test), called from `budget_entry` | P136 is not closed: the entry's figure may be ANY dollar sum on the quoted line.
- Ran: `engine.video_budget` on the repo's real memory/DECISIONS.md with the real SpaceX source text ("Increase budget to 16") and only `usd` changed.
- Saw: usd 40 gives $40.00 and usd 35 gives $35.00. The same line says "$40 a month" and "near $35". His word was 16.
- End to end: with usd 40, `paidjob.guard(3.0, SpaceX)` with $37.00 logged for the video answered ALLOWED, "$40.00 a video".
- Same hole in the approvals branch: a yes on the box "Albert approves the title about a $39 company" backs a $39 budget (P132's "any dollar sign counts" again).
- Smallest fix: the figure must be in his quoted words (16 or $16), or stand in the line's own "budget is $X" form. For an approvals row use `spend_guard.box_cap` (or VIDEO_TICK), must name "this video". Test with a line that also names the month budget.

finding-2 | REAL | scripts/engine.py `_on_record` (DECISIONS branch) | One video's words raise another video's budget. `name` is not used in the DECISIONS branch.
- Ran: the same real line and source, entry under 2026-12-14-nvidia-jensen-huang, usd 16.
- Saw: budget $16.00, and `paidjob.guard(3.0, nvidia)` with $13.00 logged answered ALLOWED. The line says "the SpaceX v5 video's budget ... this video only". usd 40 also passes (with finding-1).
- The new test hides it: its DECISIONS line (`real_line`) says "this video only" and names no video.
- Smallest fix: the line must name the video (the folder name, or a slug word matched without case; the SpaceX line has "SpaceX"). Add the other-video case to the test.

finding-3 | REAL | pipeline/voice/launch_job.py `approval_howto` and scripts/approve.py:202 (box text cut at 90 characters) | The printed way to get a yes past a video or month budget records a yes that the guard then refuses. It fails closed, so no money is at risk; the cost is a wasted ask and a stuck voice round.
- The box the how-to prints is already 79 characters with a $12.40 figure; its last line says to add "this video" / "this month". approve.py stores only the first 90.
- Ran in a scratch repo: `approve.py record` on that box plus ", on this video" (94 characters), exit 0. The ledger holds "... timeout 90 min), on this v". The guard: REFUSED, "does not lift the video cap". The 116 and 130 character forms fail the same way.
- On main a yes on such a box was accepted, so this change brings it in. A second, lower "up to $Y" after character 90 is also lost, and `box_cap`'s "lowest figure" rule then cannot see it.
- Smallest fix: have check_money pass the caps being passed to the how-to, and print a short box with them first ("Albert approves spend on this video, up to $12.40: voice round"); or have approve.py refuse to record a spend box whose cut text loses a cap name or a figure. Test through the real `approve.py record`.

finding-4 | safe-but-noted | pipeline/qa/spend_check.py `started` with pipeline/spend_guard.py `recorded_cap` | `started` returns `date.min` for a row with no readable stamp; `recorded_cap` then computes `day - 1 day`.
- Saw: `OverflowError: date value out of range` for a $3.50 row with an empty utc when a run yes exists. The comment promises "no approval can be matched". It stops the check, so it does not pass a cost.
- Smallest fix: return None and treat it as "no approval".

finding-5 | safe-but-noted | pipeline/spend_guard.py `box_cap` | One box holds one usable figure. To pass the video budget at $12 and a $3.50 run he must say "this run and this video, up to $12", which also lifts the run limit to $12. Two figures in one box use the lower for both. Say so in the question put to him, or read one figure per cap later.

finding-6 | safe-but-noted | The code and tests cite P132 to P136, but learning/PROBLEMS.md of this commit has no P132 to P138 rows; they are on ops/his-word-2. Merge that branch first, or carry the rows and mark the four fixed.

finding-7 | safe-but-noted | The request says a "stale cost estimate is refused". Nothing in the diff is about stale estimates. Estimates are type-checked by `paidjob.launch_problem`, which was already on main.

## What was checked and held
- Fail-first: on this commit 10 of 10 pass. On origin/main (d47bd85b, scratch worktree, only the test file copied in) 9 fail and 1 passes (the positive control). Claim holds.
- P132 and P133: run, video and month yes each lift only what they name; a typed page figure and "Albert" in approved_by lift nothing. P134: a bare tick, a typed word and a ledger row alone are each refused; NVIDIA and SpaceX still pass, Buffett is refused for its unapproved opening.
- Worst case None, -1, NaN, "x", True: refused. 0 and "3": allowed as amounts. $3.00 allowed, $3.01 refused. $7.50 and $40.00 reached exactly: allowed; one cent over: refused. Limits of 0, -1, NaN, a word or null, and a broken ops/engine.json: refused.
- Call sites: 8 files go through `paidjob.start` (6 in pipeline/, 2 one-off launchers in research/), and the render through `cloud_render.guard`. All are guarded. No path catches a refusal and carries on. One more paid route is listed under pre-existing.
- spend_check on the three real videos: same totals and verdicts as main.
- scripts/engine.py changes no limit's value. Its new check only tightens, but not enough (finding-1, finding-2).
- All seven edited tests pass, and nine neighbouring money tests pass.

## Edited tests: was anything weakened?
No assertion was loosened to let a worse result pass. Lines that changed coverage:
- test_r18_spend_check.py removed `assert s.albert_spend_cap(box) == 8.5` (the function is gone; the $8.50 cap is still tested by the message). Its new `_recorded` helper sets `approve.row_problem = lambda r: None`; the real check is covered in test_not_yet.py.
- test_r18_spend_check.py turned `assert not s.analyse(... approved_by='Albert')[0]` into `assert s.analyse(...)[0]`: stricter.
- test_pipeline_launch.py turned the "box A" case from `rc == 0` to `rc != 0`: stricter.
- test_pipeline_launch.py, test_pipeline_voice.py and test_review_1217_gates.py add `--hook-only` to dry runs, because a body voice now needs his word. The money lines asserted are the same.
- test_not_yet.py and test_test_budget.py only name the cap in the fixture.

## Pre-existing (not counted)
- pipeline/kie_client.py:7 `create` starts a paid Kie.ai task with no guard, no estimate row and no off switch. No code calls it, but its command line works and pipeline/PIPELINE.md row 6 names it. This is the "ninth" route: guard it or retire it.
- A missing ops/engine.json, or a missing limit key, reads as the built-in $3 / $5 / $40 in `spend_guard.check` (allowed in my run). `paidjob.start` still refuses when the file is missing, because the off switch reads as OFF.
- `paidjob.launch_problem` accepts a price of 0 (read, not run), which makes the worst case $0. No launcher passes 0.
