Reviewed: 7d23f82edbe51b181c41dc2a03819d58133c9f6c
Verdict: FIX FIRST
REAL findings: 2
Area: money

Both REAL findings fail closed: no money can leak through them. They are regressions against origin/main: an approval of Albert's that main honours is now refused. Everything that protects money held.

## Findings

finding-1 | REAL | pipeline/voice/launch_job.py:98-104 `approval_howto` (printed by `check_money`, line 114), with pipeline/spend_guard.py `box_cap` | The printed way to get a yes past a video or month budget still records a yes that the guard then refuses. This is round 1's finding-3 with the how-to put back as on main, not fixed.
- Ran, in a scratch copy with the real `approve.py record`: $6.50 logged for the video, a normal voice round (worst case $2.40). `check_money` refused (over $7.50) and printed the box "Albert approves the voice-round spend of up to $2.40 (4 jobs x timeout 90 min)". I put in that box, recorded a yes on it and launched again with the printed `--approval` words.
- Saw: REFUSED, "the row's box text does not lift the video cap: it must say "spend", "up to $X" and "this video" ($8.90 or more)", followed by the same how-to with the same box. Following it loops. On origin/main the same steps give ALLOWED.
- The builder's note calls this "closed, safe". It is safe for money, but it costs an ask of the owner that cannot work. The first refusal ("no approval named") does not say what the box must name either.
- Smallest fix: pass the caps and figures in `need` from `spend_guard.check` to the how-to, and print a box that names them, short and first, e.g. "Albert approves spend on this video, up to $8.90: voice round" (`approve.py:202` stores 90 characters; a longer box that ended ", on this video" lost the cap name and was refused). Test: the printed box, recorded with the real approve.py, lets the launch through for the run, video and month caps.

finding-2 | REAL | pipeline/spend_guard.py:204 (`reach > cap`), with pipeline/voice/launch_job.py `check_money` (each job is judged on the WHOLE round) | A correct approval, for exactly the figure the guard asks for, pays for job 1 of a four-job voice round and then refuses jobs 2 to 4.
- Ran: $6.50 logged, box "Albert approves the voice-round spend on this video, up to $8.90" recorded for real. Job 1: allowed. Then job 1's $0.20 ESTIMATE row was added, as paidjob writes it, and job 2 was checked.
- Saw: REFUSED, "approves up to $8.90 for this video but this launch would take it to $9.10: ask for the larger amount". On origin/main job 2 is ALLOWED.
- Cause: `reach` is the logged spend, which now includes this round's earlier jobs, plus the full round's worst case again. The double count was already on main, but there an approval was compared with the round alone. The round is left half paid and needs a second ask.
- Smallest fix: when judging a later job of a round, do not count that round's own earlier jobs twice (or judge jobs 2 to 4 on the jobs still to launch). If that is too wide for this change, have finding-1's box ask for a figure that lets all four jobs through, and say so. Test: four launches in a row on one yes, and a fifth refused.

finding-3 | safe-but-noted | pipeline/qa/spend_check.py `started`, pipeline/spend_guard.py `recorded_cap` | Round 1's finding-4 is still there. A $3.50 row with an empty utc, with a run yes on record, ends in `OverflowError: date value out of range` (date.min minus one day). It stops the check, it passes nothing. Fix: return None and treat it as no approval.

finding-4 | safe-but-noted | pipeline/spend_guard.py `box_cap` | Naming a cap in the negative lifts it. Box "Albert approves spend on this run up to $12, not this video budget", $7.00 logged, $3.00 job: ALLOWED past the $7.50 video budget. Main allowed it too, and the box text is ours. Fix: refuse a box with "not" before a cap name, or accept one fixed form only.

finding-5 | cosmetic | sessions/active/ops-spend-guard.md (and its .state.json) still says "P132, P133, P134, P136 fixed"; P136 is reopened. pipeline/voice/launch_job.py docstring lines 21-22 still says a box need only name "a spend at or above the worst case"; the cap names are now required. Fix: two lines of text (the task through `state.py objective`).

finding-6 | safe-but-noted | The code and tests cite P132 to P134, but this commit's learning/PROBLEMS.md holds none of P132 to P138 (they are on ops/his-word-2). Nothing here marks the three closed. Merge that branch first, then set their state.

## 1. Round 1's three REAL findings
- finding-1 (any figure on the quoted line) and finding-2 (another video's words): GONE. `_on_record` is nowhere in the repo (only an unrelated test helper, `red_on_record`). scripts/engine.py and ops/ have no diff against main. No code reads a dollar figure out of memory/DECISIONS.md.
- finding-3 (how-to gives a refused yes): NOT GONE. The long box is no longer printed, but the printed box is now always refused past a video or month cap (finding-1 above). The 90-character cut at scripts/approve.py:202 remains, as on main.
- Can words still raise a limit? `engine._ticked` raises a video's budget from a ticked box "on this video, up to $X", but only with an approvals row holding the same words, date and figure. `budget_entry` still takes any source text (P136, open, pre-existing).

## 2. What counts as his approval (tried in a scratch copy, this commit and origin/main)
For a spend: a yes row of memory/APPROVALS.md for this video, dated today or yesterday (US Eastern), not taken back, whose box says "spend", "up to $X" and names each cap passed, X at or above what the launch reaches, and whose words are somewhere on that video's status.md with the same date.

| Try | This commit | origin/main |
|---|---|---|
| Spend: his word copied on the page onto the spend box | refused | refused |
| Spend: another video's yes | refused | refused |
| Spend: a yes three days old | refused | refused |
| Spend: a row typed by hand into the ledger, using words he said today on a title box | ALLOWED | ALLOWED |
| Body voice: bare tick, typed word, another video's word, wrong date | refused (4 of 4) | ALLOWED (4 of 4) |
| Body voice: his word from the title box copied onto the opening box | ALLOWED | ALLOWED |
| Body voice: the same with an older date | ALLOWED | ALLOWED |

The ALLOWED rows were already so on main: pre-existing, listed below. P134 as registered ("no word of his") is closed; a copied word is not.

## 3. Fail-first
tests/test_spend_guard_holes.py: 9 of 9 pass on this commit. On origin/main's sources (a git archive under /tmp, only the test file copied in, removed after) 8 of 9 fail; the ninth is the positive control (`the_right_yes_still_lets_the_job_start`) and should pass. All 8 guard tests fail first.

## 4. Getting past the guards
- Worst case None, NaN, -1, "x", True, infinity: refused. 0, $2.999 and $3.00: allowed. $3.01: refused.
- Video $4.50 + $3.00 = $7.50: allowed; one cent more: refused. Month $37.00 + $3.00 = $40.00: allowed; one cent more: refused.
- Run, video and month limits of 0, -1, "x", null and NaN: refused (15 of 15). Broken ops/engine.json and a missing ledger: refused.
- A run yes with the video or the month also over: refused, naming the missing cap.
- Call sites: every `run_job` in pipeline/ and research/ goes through `paidjob.start`, or `cloud_render.guard` for the render. The code that catches a refusal reports it; none launches after it (read, not run). The only other unguarded route is pipeline/kie_client.py (P139). .github/workflows/claude-review.yml is manual only and has no key.

## 5. Edited tests and engine.py
No assertion was weakened. Lines that changed what they cover:
- test_pipeline_launch.py "(box A)": `rc == 0` became `rc != 0 and 'does not lift the video cap' in out` (stricter; a new box V holds the positive case). Four dry runs gained `--hook-only`.
- test_r18_spend_check.py: `assert not s.analyse(... approved_by='Albert')[0]` became `assert s.analyse(...)[0]` (stricter). `assert s.albert_spend_cap(box) == 8.5` went with its function; the $8.50 cap is still tested.
- test_not_yet.py: the page-reader test became the same test on `recorded_cap`; the calls name `need=dict(video=5)`.
- test_pipeline_voice.py and test_review_1217_gates.py: `--hook-only` added to dry runs. test_paid_jobs.py and test_test_budget.py: fixtures hold a recorded word or name the cap.
- All seven edited test files pass here. spend_check passes on the three real videos ($1.97, $1.89, $13.78 of $16).
- scripts/engine.py has no remaining diff. No limit's value changed.

## Pre-existing (not counted)
- `approve.row_problem` accepts a row when its words are anywhere on that video's page, and `engine.ledger_row_for` ignores the box: the two copied-word cases above. ops/his-word-2 is the registered change for which box a word counts on; I did not test whether it closes these two.
- One run yes can be used for any number of launches for two days; the video and month caps still bound the total.
- A limit key deleted from ops/engine.json reads as the built-in figure. A missing ops/engine.json does too, but there the off switch then refuses the launch.
- P136 (`budget_entry`) and P139 (`kie_client.create`) as registered.
