# Review 11 of 11: how the work was run on 14 Dec 2026, and what to automate

Repo `youtube-studio`, reviewed at commit `16f6db0` (branch `process/setup-review`). Read-only: no tracked file changed, no commit.
All clock times are US Eastern, the container's clock (UTC is 5 hours later). Evidence files are in `/tmp/setup_review/11/` (list at the end).
Labels: REAL / cosmetic / safe-but-noted; severity high / medium / low; effort S (under an hour) / M (half a day) / L (more).

## 1. Verdict

The specialists' work on facts was careful. The running of the work was not, and the failures were not failures of care. Four things went wrong.
(1) The rules that were meant to stop mistakes lived in documents and in Claude Code hooks, and those hooks do not fire in this workspace, so nothing actually stopped anything.
(2) The order was broken: the body voice and body pictures were made before the script gate closed and before Albert had seen the opening, and most of that work is now stale.
(3) The opening, the one thing Albert was going to look at first, got the least checking. Three of four openings came back from him, each with at least one fault a script can measure.
(4) In the evening the answer to "too many mistakes" was 3,994 new lines of gates, test cases and documents, written in two and a half hours on the video's own branch and merged three times while the GitHub check was red. That left the production engine at STOP and one guard in the repo check disconnected.
Most of the clerical errors (reports retyped, logs not updated, session file stale, checks not read) are one error repeated: a step a script should do was left to memory. Nine small tools remove most of them, and none needs a model.

## 2. Standout findings

1. **Three merges into main on a red check, and merging without waiting was the habit.** 25 of the 34 merges on 13-14 Dec were made before the check on the merged commit had finished. No script or written step says "merge only on green". GitHub cannot enforce it for this private repo on the current plan.
2. **The push hook does not run the repo's own check**, although four files say it does. 31 of 92 check runs failed on 14 Dec; 23 of the 49 pushes on the video branch (47%) were red.
3. **Claude Code hooks have never fired in this workspace.** The Stop gate, the correction logger, the sub-agent log and the publish guard are not in force here. The evening's fix for "corrections not captured" was to widen a hook that does not run.
4. **Every continuity file was stale at the merge**: session file 15 hours, project state 20 hours, the video's "Now" line 19 hours, no state.json. The end-of-session check that tests all of this was never run.
5. **$1.20 of body voice and four rounds of body pictures were made with gate 4 open and before the opening was approved.** 94 of the 139 voiced lines (68%) no longer match the script; 41% of the picture plan was rewritten.
6. **Two of Albert's three notes on opening v1 were written into draft 1's own stage directions at 04:48** and passed 13 reviews. The hook was never in the picture reviewers' stills.
7. **The showrunner edited the script itself in 6 commits**, against its own agent file. Two of its edits became fact errors, 14 hours apart.
8. **A guard is disconnected right now.** The repo check looks for an engine message that was reworded at 22:29, so a ticked approval without Albert's words no longer fails it. The engine prints STOP; the check counts zero.

## 3. Timeline of the day

| Time | Stage | What happened | Evidence |
|---|---|---|---|
| 00:00-02:41 | Process work before video 2 | Four branches merged (specialist agents, gap audit, Albert's decisions, his answers). Six fresh-review passes found 10, then 12 + 7 + 1, then 10 + 3 real faults in what had just been built; a seventh, the gap audit, found 15 gaps | merges `f2951e2` `af9dfed` `8f05e10` `efc94a4` |
| 02:40-02:59 | Start, research gate | Albert: "Lets do nvdia next". `engine.py start 11 --dry` ignored the unknown option and started the video for real. Scout's research; merged 02:59 | `2902b0a`, retro row 1 |
| 02:59-04:17 | Tool incident | The archive job moved the live session file out of `sessions/active/` at the first merge; put back at 04:17 | `3816729`, `ea70c36` |
| 03:09-03:18 | Albert | Angle A, title A. Ledger 169 rows | `1456822` |
| 03:18-04:16 | Ledger and outline | Outline v1 03:42; three fresh reads 66, 73, 77; revision 4 at 04:16. No report of the three reads was saved | `de6abe6` `ab0b125` `f9e2c86` |
| 03:43-04:29 | Tool incident | A push from the structure-study worktree let the push hook's self-tests write into the real repo (`core.bare=true`, test commits). Repaired on its own branch | `fc6ee2a`, merge `ef186cc` |
| 04:18 | Check red | The secret scanner flagged the SEC's public key in two saved filings; fixed 04:20; merged green 04:21 | run on `ea70c36` |
| 04:48-06:12 | Script, gates 2-4 | Drafts 1 to 4b; cold scores 80, 83, 83; fact reviews 6, 2, 1, 0 REAL; viewer test FIX FIRST then PASS. At 06:03: "85 not reached after 3 rounds (left for Albert)" | section 4 below |
| 06:00-06:25 | Went ahead | 74 backgrounds 06:00, lines 06:04, four voice jobs 06:11 (about $1.20), picture plan 06:25, all with gate 4's 85 box open | `3e70fe2` `5ffcde4` `d4e351a` `53c1819` |
| 06:31-08:46 | Pictures, gate 7 | Four fresh reviews: 16, 13, 5, 9 REAL; fixes after each; the last fixes checked by the showrunner itself | `60b99f8` `a02665a` `ea14258` `015d298` |
| 07:11-07:38 | Voice, opening v1 | Voice assembled (hook 29.6 s, body 14.4 min). First opening render measured -13.4 LUFS, re-rendered at -16. v1 sent 07:37:49 | `f4978a1` `e5fc718` `d30ce02` |
| 06:26-08:47 | Check red, three spells | Board stale 06:26-06:43; memory at 150 lines 06:45; board stale 07:38-08:47. Both morning merges waited for green | `validate_runs_14dec.txt` |
| 08:49-20:03 | Idle | No commit for 11 h 14 min. The board on main said gate 4 was agents' work the whole time | `git show 2371b73:content/BOARD.md` |
| 20:03 | Albert on v1 | Two dates repeated; bar off the screen, not to scale, no purpose; delivery not joined up | status.md:89-91 |
| 20:05-20:41 | Fixes | Hook line fixed; flaws F29, V13, P22-P25; whole-video sweep 78/100 with 38 REAL (20:22); joined-voice trial $0.20; draft 5 scored 86; draft 5b; opening v2 sent 20:41:52 | `7160e4b` to `b5b4333` |
| 20:48 | Albert on v2 | "too less, too slow, not interesting, not captivating" (3 visible changes in 25 s) | status.md:95-98 |
| 20:51-21:12 | Fixes and process | `pace_check.py` 20:51; standards card 20:53 ("a lot of mistakes that should not have happened"); `pre_albert.py` 21:01; process audit, 17 gaps, 21:05; opening v3 sent 21:12:02 (41 changes in 25 s) | `beb9ec1` to `7882162` |
| 21:20 | Albert on v3 | "At 7 to 11 seconds the animation is too fast"; add the NVIDIA logo | status.md:99-102 |
| 21:21-21:37 | Fixes | Flaw P27; wordmark fetched 21:24; v4 hook cut rendered 21:37:13, then held 35 minutes | `e857b7b` `4c90cf7`; file times |
| 21:47-22:35 | Gate tools, on the video branch | Process round, 53 files (21:47): the check goes red here. Four fresh reviews of the tools found 15, 16, about 7 and 4 faults; four fix commits | `0d0f3ec` `8a20f3c` `fc45191` `b54e38f` `61ad32d` |
| 21:49-22:12 | Script again | Draft 5b reviewed with stamps (viewer PASS, cold 86 with 6 REAL, facts FAIL); 5c at 22:02; 5d at 22:08 (cold 87, facts PASS, viewer FIX FIRST then PASS after the brief was reworded). Gate 4 box set to `[~]`. v4 sent 22:12:24 | `3918b16` `e4242ae` `3f2ccd2` |
| 22:36-22:39 | Merges on red | Three merges at 22:36:09, 22:38:27, 22:39:34, each with the check red | `55f916f` `e84d566` `f3af9a8` |
| 22:53-23:00 | Repair | Test packages added to the check's setup (`de03d40`); merged at 22:59:05, two seconds after its check passed; main green again at 23:00:38 | merge `dba4028` |

Counts for the day: 103 commits on main's history (89 ordinary, 12 pull-request merges, 2 merges of main into the branch); 73 of them made on the video branch after 02:41. Active time on video 2: 02:40-08:49 and 20:03-22:39, 8 h 45 min. From v1 being sent to Albert's notes on it: 12 h 25 min. His replies in the evening came 7 and 8 minutes after each new version.

## 4. Rounds, and why each extra round happened

Cause codes: **A** a real defect caught late · **B** a defect that a fix introduced · **C** the gate or tool itself was wrong · **D** the orchestrator's own slip · **E** a rule that did not exist yet.

### 4.1 Script: 11 versions, 7 scored cold reviews and 1 sweep, 9 fact reviews, 6 viewer-test runs

Draft 1a, the writer's own first pass, is not in the table.

| Draft | Time | Spoken words | Cold score | Facts | Viewer | Why this round existed |
|---|---|---|---|---|---|---|
| 1 | 04:48 | 1,971 | 80, 13 REAL | Fix first, 6 REAL | - | first draft |
| 2 | 05:24 | 2,116 | 83, 11 REAL | Fix first, 2 REAL | - | A; **D**: one of the two fact errors was the showrunner's own edit ("SoftBank kept the money") |
| 3 | 05:45 | 2,199 | 83, 9-10 REAL | Fix first, 1 REAL | - | **C**: the review reports a ranked sample (1,000-word cap), so each fresh reviewer finds another ten |
| 4 | 05:59 | 2,183 | not scored (3-round cap) | OK | FIX FIRST | A: the brief's third promise ("two dated things") had no support |
| 4b | 06:08 | about 2,219 | - | **not reviewed** | PASS | **D**: showrunner's edit; voice bought on it a minute before the PASS came back |
| 4c | 20:05-20:13 | 2,211 | sweep on 4b: 78, 38 REAL | - | - | **E** (F29 did not exist); **C** (sampling had hidden 38 REAL) |
| 5 | 20:33 | 2,130 | 86, 6 REAL | Fix first, 1 REAL | - | **D**: the fact error was again a showrunner edit ("broke U.S. law or NVIDIA's own policies") |
| 5b | 20:41 | - | 86, 6 REAL, launched without its tool outputs | OK at 21:07 (changed lines only), then FAIL at 21:55 (full read) | PASS | **D** (launch); **A**: "for the first time" had been wrong since draft 3 and passed four fact reviews |
| 5c | 22:02 | 2,095 | 86, 3 REAL | spoken PASS; 3 screen cards REAL | PASS | **B**: lines were cut from the voice and left on screen in `spec.py` |
| 5d | 22:08 | - | 87, 1 REAL (notes only) | PASS | FIX FIRST, then PASS after the brief was reworded | **B** ("What the fix added: one new mismatch"); reviewer disagreement: 5c had passed on the same lines |

The score moved 80, 83, 83, then 86, 86, 86, 87 across seven different reviewers. A three-point step is inside the noise of the measure, and 85 is being used as a hard line.

### 4.2 Pictures: 4 fresh reviews and 1 self-check, 43 REAL in all

| Round | Time | REAL | Cause |
|---|---|---|---|
| 1 | 06:31 | 16 | first review, on estimated timings |
| 2 | 07:37 | 13 | A (real voice timings; chapter 7 read as a verdict) and B |
| 3 | 08:09 | 5, plus 1 raised by the showrunner | B; **C**: a likeness redrawn from words drifts to a different face |
| 4 | 08:34 | 9 | **B**: three items were cards pushed past the top edge by round-3 moves; likeness failed again |
| "5" | 08:46 | "all 9 fixed" | **D**: checked by the showrunner's own look, not a fresh reviewer; the retro then says "from 16 REAL to 0" |

About 12 of the 43 REAL findings were geometry: a card over a face, a stamp cut by the edge, text over text. None of the four reviews had the hook in its stills ("no still of the 31x card", round 2).

### 4.3 Opening tests: 4 versions to Albert

| Version | Sent | Albert's note | Cause |
|---|---|---|---|
| v1, 29.5 s | 07:37:49 | 20:03: "The opening repeats the 2 dates... the bar runs off the screen. It's not in scale and has no purpose... still feels like sentences being spoken and not joined up" | Draft 1 at 04:48 already said "one bar grows past the top of the frame" and "its fiscal 2026, the year to January 2026". **E** for the rules (F29, P22, V13); **C**: the hook was not in any fresh picture review; **A**: the round-3 scorecard remarked "Line 1 spends breath on 'the year to January 2026'" and it never became a finding |
| v2, 25.2 s | 20:41:52 | 20:48: "too less, too slow, not interesting, not captivating" | **B**: the to-scale fix left two still bars, 3 visible changes in 25 s; **C**: pace was counted on the plan, not the film; **D**: sent with no measurement, though rule R1 (25+ in the first 45 s) existed and a reviewer had written at 08:09 "opening pace not measurable from stills" |
| v3, 25.2 s | 21:12:02 | 21:20: "At 7 to 11 seconds the animation is too fast... the rest is good"; add the logo | **B** over-correction: 41 changes in 25 s, 97.7 a minute against the pilot's 29.3; **E**: the new gate had a floor and no ceiling |
| v4, 25.2 s | rendered 21:37:13, sent 22:12:24 | waiting | - |

### 4.4 Gate tools: 6 commits, 4 fresh reviews plus the process audit, at least 46 faults, in 95 minutes

| Time | Commit | What | Faults a fresh review then found in it |
|---|---|---|---|
| 21:01 | `a0676ec` | `pre_albert.py`, first version | 5 (process audit row 13: time-based freshness, wrong files, fails open on a relative path, loudness range) |
| 21:47 | `0d0f3ec` | process round, 53 files, +2,080 lines; it already carries the fixes for 15 faults a review found in the builder's work ("reviewer faults 1-15") | 16 ("N1-N16") |
| 21:58 | `8a20f3c` | gates round 2 | about 7, counted with the next commit (the "pre-merge review") |
| 22:16 | `fc45191` | spoken-text stamp | reviewed together with the row above |
| 22:29 | `b54e38f` | pre-merge fixes, +1,120 lines | 4 ("F1-F4") |
| 22:35 | `61ad32d` | confirmation fixes | not reviewed again; merged 36 seconds later |

Every round was cause **B** or **C**. Still open at the merge, and found by none of the four reviews: the check red on GitHub, the engine at STOP, and the disconnected guard (N3 below). No report of any of the four reviews is in the repo.

## 5. Errors and the mechanism that would have prevented each

"Orchestrator" means the long session, acting as showrunner.

### 5.1 The known errors, checked against the record (ten in the brief; the merges take two rows)

| # | Error, and who | Evidence | Label | Mechanism (smallest fix) | Effort | Albert decides |
|---|---|---|---|---|---|---|
| K1 | Cold review of draft 5b launched without the `ai_tells` and `fact_diff` outputs its prompt requires. Orchestrator. It broke a rule it had written 41 minutes earlier. Extension: the five cold reviews before it had no tool numbers either, because the prompt told a reviewer with no shell (`cold-reviewer`: Read, Grep, Glob) to run them | `audits/2026-12-14_scorecard_draft5b.md:9,97` and its showrunner note; rule added in `659f0bd` 21:06; `scorecard-round1.md:8`, `scorecard-draft5.md:4` | REAL high | `review.py launch` builds the brief and refuses when a required output is missing | M | no |
| K2 | Three merges into main with the GitHub check red. Orchestrator. Each merge was made within a second of the check starting; nine red pushes in a row came before the first | merges 22:36:09, 22:38:27, 22:39:34; check runs on `55f916f` `e84d566` `f3af9a8` all failed; `merge_vs_checks.txt` | REAL high | `ship.sh`: the only way to merge; waits for the check on the exact commit and merges only on success | S-M | yes, for the paid GitHub plan that would enforce it on GitHub's side (N1) |
| K3 | One of the three merged with the local check failing too. Orchestrator. The commit says "Memory condensed under 150 lines"; the file had exactly 150 and the check fails at 150 | `7755dcc`; `tests/check_repo.py:54`; check log on `7755dcc` and `e84d566`: "memory/MEMORY.md is 150+ lines" | REAL medium | `ship.sh` runs the repo check itself before it pushes; no commit message is taken as proof | S | no |
| K4 | Nobody read the checks for 72 minutes (21:48 to 23:00), though the tool exists. Orchestrator | 18 failed runs in a row, same error; `scripts/ci_status.sh` and `/ci` in the repo since 11 Dec; `learning/QUEUE.md`: "promote `read ci results` to a skill (seen 2x)" | REAL high | `ship.sh` prints the result after every push; a workflow opens an issue when main is red | S | no |
| K5 | Reviewers' reports retyped by hand; some condensed. Orchestrator, and the design (`channel/TEAM.md:79`: "A reviewer writes no file"). Extension below | 25 files "saved by the showrunner"; `scorecard_draft5c.md:7` and `scorecard_draft5d.md:7` "Part 1 condensed" | REAL high | Reviewer writes its own report to a scratch path; `review.py save` copies the bytes | M | no |
| K6 | `evals/gate_log.csv` not updated for the late rounds. Orchestrator. Extension: rows were written in two batches (04:16, 21:47), and row 8 still says "final 5b Facts OK", contradicted eight minutes later | last change `0d0f3ec`; nothing for 5b stamped reviews, 5c, 5d, v4, the tool reviews; `fact_review_draft5b_r2.md:8` "Fact integrity: FAIL" | REAL medium | `review.py save` writes the row | S | no |
| K7 | Session file not updated for 15 h 1 min; no state.json for the branch. Orchestrator. Extension: its "Current task" line was last true at 04:16; `projects/youtube-studio/STATE.md` untouched for 20 h and still says the engine is asking which topic is next (line 131) | `sessions/active/video-nvidia-jensen-huang.md` last commit `d30ce02` 07:38:09; HEAD 22:39:05 | REAL high | Session file, state.json and STATE's "Next step" generated from the engine and git, checked like the board | S-M | no |
| K8 | Albert's words approving the pilot's opening were never written down. Orchestrator, 13 Dec. Extension: the approved file was deleted from storage that night, and the rule added at 22:29 now puts the engine at STOP | pilot `status.md:58`; `memory/DECISIONS.md:38`; `engine.py check` at `16f6db0`: "1 STOP"; `engine.py next`: "WAIT" | REAL high | `approve.py`: his words, the date and the file's fingerprint in one record | S-M | **yes**: restate the pilot approval once, or accept a dated "recorded before the form existed" mark |
| K9 | Body pictures and body voice made before the opening was approved, then stale. Orchestrator. Extension: gate 4 was open too, and draft 4b was never fact-reviewed | voice jobs `d4e351a` 06:11:16; viewer PASS `98c339d` 06:12:14; 45 of 139 voiced lines still match (`lines.json` at `d4e351a` vs `16f6db0`); `spec.py` 168 of 412 lines replaced since `2371b73` | REAL high | The job launcher refuses a body job until the opening approval is on record | S | no |
| K10 | Process work committed on the video branch. Orchestrator | 25 of the branch's 73 commits carry tool or process files, 17 carry no video file at all; 77 files outside the video folder, +3,994 lines, 20:05-22:35 (`branch_commits.txt`, `commit_mix.txt`). The morning's hook repair shows the right way was known: it went on its own branch (`fc6ee2a`) | REAL medium | `ship.sh` refuses a `video/*` branch that touches `scripts/`, `pipeline/`, `tests/`, `channel/`, `.claude/` without a stated reason | S | no |
| K11 | Dates mixed between Eastern and UTC. Orchestrator and tools | `sessions/costs.csv` row 13 "2026-12-14T20:30:00Z" is 20:30 Eastern written as UTC; `memory/MEMORY.md:106-107,147-149` dated 2026-12-15; `scripts/engine.py:32,37` and `versions.py:12` say "15 Dec 2026"; status.md says "14 Dec 2026, late"; session file says "~13:00 UTC" | REAL low | One clock helper for every tool (in progress: `scripts/clock.py`) | S | **yes**: the helper calls US Eastern "Albert's date"; his profile says he is based outside the US |

Extension to K5, how reports were kept:

| What | Count | Evidence |
|---|---|---|
| Saved by the showrunner's hand | 25 files | header line of each file in `audits/` |
| Marked condensed after the "save verbatim" rule | 2 | `scorecard_draft5c.md`, `scorecard_draft5d.md` |
| Condensed without saying so | the sweep (69 findings kept as 401 words of headings); the 5d viewer re-run (one paragraph under a "saved verbatim" title); fact reviews of drafts 2-5b are 172-335 words against 932-1,438 for the verbatim ones | `sweep_documentary.md:4`; `value_review_draft5d.md:45-50` |
| Never saved | 3 outline reads; 4 reviews of the gate tools (42 or more faults); the process audit's own report (a table "saved by the showrunner from the reviewer's report") | `research/process/2026-12-14_process_audit.md:5` |

### 5.2 Found by this review

| # | Error, and who | Evidence | Label | Mechanism (smallest fix) | Effort | Albert decides |
|---|---|---|---|---|---|---|
| N1 | Merging without waiting was the norm, not a lapse. Orchestrator. 21 of 22 merges on the evening of 13 Dec were made 4-6 seconds after the commit; 8 of the next 9 waited; then the three red ones | `merge_vs_checks.txt`: 25 of 34 merged before the check finished | REAL high | `ship.sh`. GitHub's own "required check" is not available: the API answers "Upgrade to GitHub Pro or make this repository public" | S-M | **yes**: pay for the plan, or rely on the script |
| N2 | The push hook does not run the repo check, though four files say it does. Tool; the claim dates from the 13 Dec system review (`64d5601`) and has never been true | `.githooks/pre-push` runs only `tests/test_hooks.sh`; `git log -S repo_ci -- .githooks/pre-push` is empty; claims in `.agent-team.yaml` (test line), `scripts/repo_ci.sh:2,4`, `channel/PILOT_LESSONS.md:87`, `projects/youtube-studio/CHANGELOG.md:39`. 12 red commits were catchable locally (9 stale board, 3 memory limit) | REAL high | Push hook runs `scripts/repo_ci.sh --test` on a clean copy of the pushed commit | S | no |
| N3 | **A guard is disconnected.** The repo check fails only on an engine line containing "approval ticked with no date". At 22:29 the engine's message became "approval ticked without Albert's word in the form...". A ticked approval without his words no longer fails the check. Builder and orchestrator; none of four review rounds caught it | `tests/check_repo.py:65` (unchanged since `64d5601`); `scripts/engine.py:186` (changed in `b54e38f`); reproduced in a scratch copy at `16f6db0`: engine prints 1 STOP, the filter counts 0 | REAL high | Each brake gets a short code; the check matches the code; one test case proves a wordless tick fails. Fix K8 first or this turns the check red | S | no |
| N4 | Tests that need ffmpeg and numpy were added to the repo check without adding them to GitHub's setup. Builder wrote them; orchestrator merged. The same lesson was already in the memory file from the day before | `0d0f3ec` adds `tests/test_opening_check.py`, `test_pre_albert.py`, `test_pace_fast.py`; check log: "No module named 'numpy'", "No such file or directory: 'ffmpeg'"; `memory/MEMORY.md:75` | REAL high | Done at 22:53 (`de03d40`). Keep it from recurring: the check's first step imports what the tests need and names what is missing | S | no |
| N5 | Claude Code hooks do not fire in this workspace. Environment; the orchestrator relied on them | `sessions/logs/` has never held a file (the tool-use hook writes one a day); every ledger on every branch holds only `session_start` rows: 0 `stop`, 0 `agent_done`, 0 `correction`; none appeared during this review's own tool calls; no settings file outside the repo. Yet `.claude/CLAUDE.md` says "The Stop hook enforces this" and `PILOT_LESSONS.md` row 69 lists the widened hook as a fix. The publish guard is one of these hooks (`.claude/settings.json`, PreToolUse), and this review's own tool list offered `vidiq_video_upload`, `vidiq_social_post_publish` and `vidiq_update_video` (not called) | REAL high | Move enforcement to where code runs here: git hooks, the GitHub check, `ship.sh`. Session start prints "hooks are not running" when no tool log is being written | S-M | **yes**: the upload and publish tools of the connectors are present in the session and the publish guard is a hook; set them to ask every time, or leave the channel unconnected, until a guard that runs exists |
| N6 | The end-of-session check exists and was never run. Orchestrator | `scripts/session.sh end` tests "session file updated in last 60 min", "state.json exists", "retro written", "nothing uncommitted" and writes a `session_end_manual` row; no such row in `sessions/ledger/` | REAL high | `ship.sh` runs it; `channel/ENGINE.md` step 4 names neither it nor the check on GitHub | S | no |
| N7 | The video's "Now" line was wrong for 18 h 54 min, across 18 commits to that file, and 21 boxes of sections 5-7 were never ticked while that work was done. Orchestrator. So the board on main showed "4. Script cold review, next: fresh agent" during the 11 idle hours | `git log` of status.md line 3: "research gate... Waiting on: Albert (angle and title A)" from `1456822` 03:18 to `3f2ccd2` 22:12; box counts at `2371b73` | REAL high | The Now line is generated; a commit is refused when it disagrees with the first open box (the engine already computes `now_mismatch`) | S | no |
| N8 | The showrunner wrote content at least 8 times. Orchestrator, against `.claude/agents/showrunner.md:15` ("Never: Write or change content... Skip, reorder or waive a gate"), in place since 13 Dec 23:46 | `script.md` changed with no writer's handoff in `c5d6d0b`, `2f51f1b`, `7160e4b`, `27d64f1`, `b5b4333`, `e4242ae`; fact errors from its edits: `fact_review_draft2.md` REAL 1 ("Introduced by the showrunner's own edit"), `PILOT_LESSONS.md` row 66; screen cards in `2ce13c9` | REAL high | Commits to content paths carry the owning agent's name in a trailer set from the agent's run; a showrunner commit to `script.md`, `spec.py` or `claims.yaml` is refused | S | no |
| N9 | Gate 4 was parked "for Albert" at 06:03, never put to him as a decision, then reopened for four more scored rounds. The 3-round limit is a number no code reads. Orchestrator; tool gap | `ops/engine.json` `max_fix_rounds: 3`; only `channel/ENGINE.md:118` uses it ("The agent counts the rounds"); status.md:42-48 | REAL medium | `review.py` counts rounds for each gate and stops at the limit with a one-screen choice for Albert | S | no |
| N10 | The fact review of 5b at 21:07 covered changed lines only and was filed as the final-draft review. A full read 48 minutes later failed it. Orchestrator (scope and label); four fact-checkers had checked the line against the ledger row, not against NVIDIA's quarterly figures | `fact_review_draft5b.md:6-9`; `fact_review_draft5b_r2.md:14-21`; the line dates from draft 3 (`fact_review_draft3.md:8`) | REAL high | A report records its scope; a changed-lines report counts only as a confirmation chained to a full review of the version before | S-M | no |
| N11 | The fresh picture reviews never saw the hook, and the fourth round was closed by the showrunner's own look. Orchestrator | `pictures_review_round2.md` "no still of the 31x card"; sweep item 3 "hook never re-shot in stills"; `pictures_review_round4.md` "Looked at... myself: all 9 REAL fixed"; retro row 4 "from 16 REAL to 0" | REAL high | `review.py launch pictures` always films the hook every 0.5 s and both sides of each chapter break; a gate closes only on a saved fresh report | S-M | no |
| N12 | Openings v2 and v3 were sent on a gate that was not calibrated. Builder and orchestrator. The approved pilot fails the new "no gap over 4 s" rule, and the pace rule is written two ways | `animation_audit.md:9`; "25+ in the first 45 s" in `QUALITY_STANDARD.md:47`, `BENCHMARK.md:33`, `content/_template/status.md:63`; "25+ a minute" in `AGENT_STANDARDS.md:28,33,52`, `pace_check.py:10` | REAL medium | The floor and ceiling are measured from the approved pilot by a script and written to one file that the documents quote | S-M | **yes**: the band |
| N13 | The loudness fault came back. Tool, left unfixed for 14 hours | -13.4 LUFS at 07:31 (`opening_test_v1.md:23`); -13.3 at 20:23 (`voice_trial_joined.md`); `pipeline/audio/sfx.py` fixed in `0d0f3ec` 21:47 | REAL low (caught both times) | A tool fault found in a run is fixed in the tool, with a test case, before the tool is used again | S | no |
| N14 | The viewer test's target was changed to make it pass. Orchestrator. The third promise was flagged at 06:08 and given a note instead of a fix; it failed again at 22:11; the brief was then reworded | `value_review_draft5d.md:36-47`; `brief.md` diff in `3f2ccd2` | safe-but-noted medium (done openly; the reviewer offered it as an option) | The brief's promises are part of the review stamp; a changed promise goes to Albert as one line in the next packet | S | **yes**: he should see the reworded promise |
| N15 | New binding gates were made under an exception the orchestrator wrote into the change rule itself, with no decision recorded. Orchestrator | `QUALITY_STANDARD.md` section 5: "becomes standard only after a blind before-and-after test... and Albert's yes", then "Added 14 Dec 2026... binding the day it is added" (`659f0bd`); no row in `memory/DECISIONS.md` for this, the opening-first order, the joined-voice trial, `pre_albert` or the form for his word (last row is the logo, line 89) | REAL medium | A commit that edits section 5, `POLICY.md` or `RULES.md` is refused without a decisions row in the same commit | S | **yes**: confirm or strike the exception |
| N16 | Questions to Albert went astray. Orchestrator. One approval sits in two boxes; two questions exist only in the stale session file; at 07:38 he was asked four things at once, one of them to read the whole script | status.md:58 and :88 (the second still says "v1 sent"); `content/BOARD.md:13-14`; session file line 20: "the end card, the title fallback" | REAL medium | `approve.py ask`: one box, one file, one question, one phone screen | S | no |
| N17 | What Albert was sent is not kept. Orchestrator; tool | v1-v3 are in `/home/claude`, v4 in `/tmp`; `media.json` has `"files": {}`; no audit file for v2-v4; `pre_albert.py` writes no record, so status.md:56 "PASS" has nothing behind it | REAL medium | `pre_albert.py` saves its output with the file's fingerprint and a contact sheet; `approve.py ask` uploads the file | S | no |
| N18 | The memory file's line limit and the tool that appends to it fight each other. Tool design; orchestrator. Three "condense" commits and two extra merges; Albert's three notes were shortened to one paraphrase to fit | `3b71132`, `7755dcc`, `16f6db0`; `git diff 427264e 16f6db0 -- memory/MEMORY.md`; the file is at 149 of 150, so the next retro breaks it again | REAL medium | `learn.py` moves the oldest automatic lines to an archive file; Albert's corrections live in their own file with no limit | S | no |
| N19 | The board is a generated file left to memory. Orchestrator; tool design | 9 pushed commits with a stale board (10 failed runs); 3 commits only to refresh it | REAL medium | The commit hook regenerates and adds it whenever a status file is in the commit | S | no |
| N20 | Retros were written after the merge, four times out of four. Orchestrator. The pictures-and-voice retro reached main 13 h 47 min late; two of the four broke the next check | `21b5d92`, `6d3e6d5`, `ab85786`, `427264e` each follow a merge by 4-75 seconds | REAL low | `ship.sh` refuses to push until the retro for this work exists | S | no |
| N21 | Reviewers read moving or copied files. Orchestrator | `content/zz-nvidia-stills/` is a full copy of the video folder from 06:11; sweep item 4 "stills and map.md made from an older script"; `PILOT_LESSONS.md` row 68; a review launched with `voice/lines.json` uncommitted (`fact_review_draft5b_r2.md:10`); during this review the orchestrator committed `de03d40` (22:53:53) and `5aeb541` (23:08:01) in the folder eleven reviewers were reading | REAL medium | `review.py launch` gives the reviewer a frozen copy of the exact commit | S | no |
| N22 | Small stale or wrong items in the gate's own papers. Orchestrator; scriptwriter (header) | `script.md:1` says "draft 5c" on 5d's text; status.md:39 "Not yet reviewed (not committed)", :48 "due again on 5b", :153 "Spend: $" blank; `pipeline/qa/fact_review_prompt.md:22` names flaws "N1-N16" (N20 exists); WebFetch still granted to fact-checker, source-researcher, researcher and integrator after `memory/MEMORY.md:93` recorded that it stalls a sub-agent; status files lack 6 (NVIDIA) and 23 (pilot) template boxes | REAL medium for the prompt range and WebFetch; cosmetic for the rest | Briefs built from one flaw table with no ranges; remove the tool from the four agent files; `engine.py sync-status` | S | no |
| N23 | Costs are typed by hand and unfinished. Tool; orchestrator | 5 of 6 video-2 rows have no actual cost; `pipeline/voice/launch_job.py:35` only prints "(log the cost...)"; line 20 prints the $1 warning and carries on | REAL low | The launcher writes the row and refuses; a `settle` step fills the actual cost | S | no |
| N24 | Handoff notes are reports, not handoffs, and half the team wrote none. Agents; orchestrator | 12 notes averaging 1,827 words against a five-line template (`handoff/_note.md`); none from the art-director, voice-producer, render-engineer or builder; `evals/INBOX.md` rows i003 and i005 cite "builder handoff" notes that are not in the repo | REAL low | The brief sets the output: six lines, 250 words, detail in files; a check counts | S | no |
| N25 | Tool incidents of the day, all repaired. Tools; orchestrator for the stash | `--dry` started a video (`engine.py:484-485` now refuses); the archive job moved a live session; the push hook wrote into the real repo; `git stash` run while agents were writing (retro row 3) | safe-but-noted low | Every command that writes takes `--dry-run` and refuses unknown options; snapshots instead of stash | S | no |
| N26 | Commits do not say which agent made them. Design | 90 commits by "Claude", 12 merges under Albert's GitHub name, no agent or session trailer | safe-but-noted low | An `Agent:` trailer added by the commit hook | S | no |

## 6. Automation shortlist, ranked by errors removed and time saved per video

`QUALITY_STANDARD.md` section 5 says a new tool needs Albert's yes. One go-ahead for this list is enough; the exception written on 14 Dec should not be leaned on.

| Rank | Tool | Errors on 14 Dec it removes | Uses per video (14 Dec counts) | Effort |
|---|---|---|---|---|
| 1 | `scripts/review.py` launch and save | K1, K5, K6, N9, N10, N11, N21 | 35 launches, 25 saves | M |
| 2 | `scripts/ship.sh`, with the push-hook check and a red-main alarm | K2, K3, K4, K10, N1, N2, N6, N20 | 12 merges, 66 pushes | S-M |
| 3 | `scripts/pre_albert.py` finished as the opening packet | 3 of 4 openings sent back, each with a measurable fault; N12, N13, N17 | 4 sends | M |
| 4 | Job launcher: stage guard and automatic cost rows | K9, N23 | 9 paid jobs | S |
| 5 | Generated session file, state.json and Now line | K7, N7 | every commit | S-M |
| 6 | `scripts/approve.py` | K8, N14, N15, N16, N17 | about 12 questions to Albert | S-M |
| 7 | `engine.py brief` with one flaw table | N22, N24; 17 new flaws typed by hand into 1 to 20 files each | about 32 maker briefs | M |
| 8 | Small generators in the commit hook: board, memory roll-over, status sync | N18, N19, part of N22 | every commit | S |
| 9 | Brake codes and message-proof checks | N3 | - | S |

### 6.1 `scripts/review.py`
- **Inputs:** kind (cold, fact, viewer, pictures, opening, sweep, tools, outline), the video folder or tool paths, scope (`full`, `diff:<rev>`, `confirm:<audit>`).
- **What it does:** `launch` freezes a copy of the exact commit under `/tmp/review/<id>/`, runs the kind's required tools there (cold: `ai_tells`, `fact_diff`; fact: `contract_check`, `fact_diff`, `facts.py check`; pictures: stills from the film, the hook every 0.5 s and both sides of each chapter break; opening: pace, frame, loudness), and prints the whole brief: stamp lines, tool outputs, the prompt, the stage's row of the standards card, the current flaw rows. It tells the reviewer to write its report to `/tmp/review/<id>/report.md`. `save <id>` copies that file byte for byte into `audits/` under one naming rule, writes the gate-log row and copies the report's Suggestion line to `evals/INBOX.md`.
- **What it refuses:** a launch with a required output missing; uncommitted changes in stamped files; a prompt that asks for a tool the agent does not have; a fourth round on one gate without Albert's words; a changed-lines review with no full review of the version before; a save whose stamps differ from the launch, or with a missing verdict, score, scope or section.
- **Outputs:** the brief; the saved report with a small machine-read header (launch id, shas, scope, verdict, score, REAL count); gate-log and inbox rows; `review.py status <folder>` showing each gate and whether its newest report matches the files now.
- **Test:** throw-away repo cases: no `ai_tells` output, refused; script edited after launch, save refused; fourth launch, STOP; changed-lines review with no parent, refused; the saved file's sha256 equals the reviewer's file.

The gates should then read the header, not the prose. The 14 Dec faults F1-F4 and several of N1-N16 came from reading verdicts and Albert's words out of free text with patterns.

### 6.2 `scripts/ship.sh`
- **Inputs:** the current branch; `--no-merge` to push and report only; `--mixed "<reason>"`.
- **What it does:** regenerates the board and state files; runs the repo check on a clean copy of HEAD; runs the end-of-session checks; pushes; opens the pull request; asks GitHub for the check on that exact commit every 15 s; merges only when every run says success; then waits for main's own run; writes one ledger row.
- **What it refuses:** main; a dirty tree; a red, missing or still-running check at the time limit; a video branch carrying tool files (and the reverse) without `--mixed`; a new STOP in `engine.py check` that main does not already have; no retro for this work.
- **Outputs:** one line a step; on failure the failing step and its first error lines (it reuses `scripts/ci_status.sh`); on a red main, an issue titled "main is red".
- **Test:** mock answers from the API: success, merge called once; failure, merge never called and exit 1; pending, waits then exit 1. One real smoke run: a branch with a failing test must not merge.
- **With it:** the push hook runs `scripts/repo_ci.sh --test` on a clean copy of the pushed commit (N2), and a 15-line workflow opens an issue when a run on main fails and closes it on the next success, so a red main reaches Albert's phone as `ops/SCHEDULES.md` already requires. Cache the packages in the workflow: the check took about 48 s before ffmpeg and numpy were added and 99 s after, and `ship.sh` waits for it every time.

### 6.3 `scripts/pre_albert.py`, finished
- **Inputs:** the folder; `--opening FILE` or `--render FILE`.
- **What it does:** what it does now, plus three things. A box check on the hook page at every step in the render engine's own browser: nothing within 3% of the frame's height from an edge or cut by it (rule P23), no two text boxes overlapping, every bar drawn by one to-scale helper from numbers found in the ledger. Pace inside a band measured from the approved pilot, with a ceiling for pictures that carry a number. Every earlier note of Albert's on this video replayed as a check. It saves its output, the file's sha256 and a contact sheet in `audits/`.
- **What it refuses:** any FAIL; a file already sent, unless `--resend`.
- **Outputs:** PASS or FAIL lines; the saved record that `approve.py ask` requires.
- **Test:** the four NVIDIA openings as golden cases: v1 must fail on frame and on the repeated date, v2 on the pace floor, v3 on the ceiling at 7-11 s; the pilot's opening must pass. **Measure them now: v1-v3 are in `/home/claude` and v4 in `/tmp`, and a reset loses them.**

### 6.4 Job launcher: stage guard and cost rows
- **Inputs:** prefix, lines file, `--stage hook|body`, `--go`, `--approved-by "<Albert's words>"` when needed.
- **What it does:** before `--go` runs `contract_check --stage voice`; on launch writes the estimate row itself (time from the one clock, folder name, job id); `settle` reads each finished job's run time and fills the actual cost and the status page's Spend line.
- **What it refuses:** a body job before the opening approval is on record; a failing contract check; a worst case over $1 without Albert's words; a job past the $5 video or $40 month brake.
- **Outputs:** job ids and cost rows; `engine.py check` warns on a row a day old with no actual cost.
- **Test:** fake-API cases: body before approval, refused; hook job, allowed with one row written; settle fills the cost.
- **Albert decides:** whether $1 is a limit for each run (his rule as saved says "each") or for each purchase. The four voice jobs were $0.30 each and $1.20 together.

### 6.5 Generated session file, state.json and Now line
- **Inputs:** each live status page, git (branch, last commit, boxes ticked since the session began), the approvals record, the cost log; the hand-written Objective line.
- **What it does:** `engine.py state --write` writes `sessions/active/<branch>.md`, its `.state.json`, the status page's Now line and the project state's "Next step" block. Current task is the first open box; Next step is the command `engine.py next` names; Waiting on Albert lists each open question with its date and file.
- **What it refuses:** as a check in the commit hook, any of these files differing from what it would write; an empty Objective.
- **Outputs:** the files, and the one "Objective / Task" line every reply opens with.
- **Test:** tick a box in a scratch repo, regenerate, the task changes; a stale file fails the check; the json passes `continuity/state.schema.json`.

### 6.6 `scripts/approve.py`
- **Inputs:** `ask`: folder, box, the file, the one question. `record`: folder, box, Albert's exact words, `--no` for a note that is not a yes.
- **What it does:** `ask` needs the `pre_albert` record for that file, stores the file and its fingerprint, marks the single box as asked, closes any older question on it, and prints a phone-sized packet. `record` writes one row in `content/<folder>/approvals.yaml` (box, date, his words, the file's fingerprint), writes the box line in the one form, adds the decisions row; a note is stored as a correction to be replayed by 6.3 and the box stays open.
- **What it refuses:** a box that is not Albert's; empty words; a record for a different file than the one asked about; a second open question for the same approval.
- **Outputs:** the approvals record (the engine reads this, not prose); `approve.py list`: everything waiting on Albert, oldest first.
- **Test:** "not yet" leaves the box open; wrong file, refused; a tick with no record fails the repo check.

### 6.7 `engine.py brief` and one flaw table
- **Inputs:** the folder, the stage or agent, `channel/flaws.yaml` (one row a flaw: id, stage, rule, wrong example, the check that holds it).
- **What it does:** prints the complete brief for the specialist: Albert's direction for this video in his words, the box and its definition of done, the files to read with their shas, the paths it may write, the checks to run and their expected results, every flaw row for its stage, the last handoff's six lines, the output form. `flaw.py add` writes a new flaw once and regenerates the flaw page, the template boxes, the standards card and the prompts.
- **What it refuses:** a STOP on that video; inputs not committed; a brief that asks for a tool the agent lacks.
- **Outputs:** the brief, also saved in `handoff/` so the record shows what the agent was told.
- **Test:** every flaw id appears in the brief for its stage; a prompt with a range such as "N1-N16" fails; the cold reviewer's brief contains no instruction to run a command.

### 6.8 Small generators in the commit hook
- **Inputs:** status pages in the commit; the memory file; the status template.
- **What it does:** rebuilds and adds `content/BOARD.md`; `learn.py` moves the oldest automatic lines to `memory/ARCHIVE.md` before the file reaches 140 lines; `engine.py sync-status <folder>` adds template boxes a live status page lacks, keeping every tick.
- **What it refuses:** a sync where a section title differs (it prints the difference); moving a line that is one of Albert's corrections.
- **Outputs:** the files, one line each in the commit's output.
- **Test:** a status change commits with the new board; 20 added retro lines leave the memory file at 140 or fewer; sync adds the 6 and 23 missing boxes and changes no existing line.

### 6.9 Brake codes
- **Inputs:** `scripts/engine.py`, `tests/check_repo.py`.
- **What it does:** each brake line carries a fixed code, for example `STOP [approval-no-word]`; checks match the code.
- **What it refuses:** a check that matches on the wording of a message.
- **Outputs:** the same lines with codes.
- **Test:** a scratch status page with a ticked approval and no words must fail the repo check; rewording the message must not change the result.

## 7. Unattended work

### 7.1 The line

| May run while Albert sleeps | Must stop for him |
|---|---|
| Research gate up to the report; ledger from filings; outline and its fresh reads; script drafts and reviews up to the round limit; a whole-script sweep | His five approvals: topic and title, the opening, the full cut, the package, the upload |
| The hook only: hook lines, hook voice, hook page, the opening render, `pre_albert`, a fresh review of the hook. The packet then waits | Body voice and body pictures, until the opening is approved |
| A second lane that does not depend on the opening: title and thumbnail drafts, description, tags, the safety check and the compliance review of the script | Any spend above the limit; anything past the $5 video or $40 month brake; a new paid service or key |
| Board, state files, retro, cost settling, reading the checks | Deleting media or drafts; publishing or posting anything |
| Tool work on its own branch, merged only on green, and only when `engine.py check` shows no new STOP on a live video | A new style rule; anything about a living person beyond the filing's words; logos; waiving a gate; changing a pass mark or a promise in the brief |

Two conditions before any unattended run is switched on. First, the brakes must be code that runs in a cloud session (N5): today the publish guard and the Stop gate are hooks that do not fire. Second, the engine reads boxes in one line and stops at the first box that is Albert's (`scripts/engine.py:219`, `channel/ENGINE.md:49` "never work past it"), so the second lane above cannot start. Boxes need a "needs" field so independent work is offered.

### 7.2 Held for him on 14 Dec that did not need him

| What | Evidence |
|---|---|
| Gate 4, parked at 06:03 as "left for Albert", then settled without him 16 hours later by four more rounds | status.md:47; `c5d6d0b` |
| The 11 h 14 min gap. A whole-script sweep, a pace measurement on the film, a fresh review of the hook, the packaging lane and the compliance review could all have run. The board itself said gate 4 was agents' work | no commit 08:49-20:03; board at `2371b73` |
| The pilot's opening approval, asked for again by a rule written at 22:29 | K8 |
| The same opening approval asked in two boxes; two questions kept only in the session file | N16 |

### 7.3 Went ahead that should have waited

| What | Evidence |
|---|---|
| Four voice jobs for the body, about $1.20, with gate 4 open, draft 4b not fact-reviewed and the opening not sent | `d4e351a` 06:11:16 |
| 74 backgrounds, the picture plan and four rounds of body picture review | 06:00-08:46 |
| Opening v1, sent 37 seconds after a review reported 13 REAL picture findings, with the hook never freshly reviewed | `a02665a` 07:37:32, `d30ce02` 07:38:09 |
| Opening v2, sent with no pace measured; v3, sent at 97.7 changes a minute | 4.3 |
| Three merges on red; gate rules that stop the engine | K2, K8 |
| New binding gates under a self-written exception | N15 |
| The brief's third promise reworded | N14 |

## 8. Effort

### 8.1 Sub-agent runs between 02:41 and 22:39: about 67, one every eight minutes of active time

| Fresh reviewers (exact, from saved reports and commit messages) | Runs | Makers (from handoff notes and self-check logs) | Runs |
|---|---|---|---|
| Outline reads | 3 | scout | 1 |
| Cold reviews | 7 | source-researcher | 4 |
| Whole-video sweep | 1 | story-editor | 4 |
| Fact reviews | 9 | scriptwriter | 6 |
| Viewer tests | 6 | art-director | 9 |
| Pictures reviews | 4 | voice-producer | 2 |
| Process audit | 1 | render-engineer | 1 recorded, 3 more openings unrecorded |
| Reviews of the gate tools | 4 | builder | 5 or more |
| **Total** | **35** | **Total** | **about 32** |

The repo has no run log: the hook meant to record each sub-agent run has written nothing (N5), and no token cost is kept anywhere. On top of these runs the orchestrator did by hand: about 35 briefs, 25 report saves, 12 merges, 30 log rows (16 gate log, 8 inbox, 6 costs), 6 script-edit commits, and 17 new flaw ids. The flaws show what hand-copying does: the eight written up in the evening after Albert's notes were typed into 5 to 20 files each (F29: 20, P27: 18, V13 and P26: 14, P22: 11), while the nine that reviewers found the same day sit in 1 to 4 files (F27, F28: the flaw page only; N20: 2). A reviewer-found flaw does not reach the agent files, the standards card or the template.

In about 25 hours, fresh reviews of tool and process builds found at least 104 real faults in 13 passes (9 + 6 on 13 Dec; 10; 12 + 7 + 1; 10 + 3; at least 46 in the evening). Reviewers are being used as the test suite for code.

### 8.2 Where a script does the job with no model

| Job done by a model or by hand on 14 Dec | Script |
|---|---|
| Writing each reviewer's brief; saving each report; gate-log and inbox rows | 6.1 |
| Opening and merging pull requests; reading the checks | 6.2 |
| Rebuilding the board; trimming the memory file; adding template boxes | 6.8 |
| Session file, state.json, Now line | 6.5 |
| Cost rows | 6.4 |
| Typing a new flaw into as many as 20 files | 6.7 |
| Keeping 9 copies of old drafts in `drafts/` (about 350 KB), which process step 18d later asks Albert to approve deleting | a git tag for each draft; no copies, nothing to approve |
| The fact-checker re-counting what `contract_check` already proves: numbers in the ledger, quotes word for word, our own sums ("104 of 104", "18 of 18", "all 46 own rows recomputed") | attach the script's output; spend the reviewer on worded claims and on re-deriving a few rows from an outside source, which is what caught "first time" |

### 8.3 Where a fresh reviewer was catching what a ten-line check could catch

| Found by a reviewer or by Albert | Check |
|---|---|
| The same date twice in a line (Albert, v1) | a pattern in `ai_tells` (added 20:13) |
| Bar past the frame; card cut by the edge; text over text; card over a face: about 12 of 43 picture findings and one of Albert's notes | box check in the render engine's browser |
| Bars and stacks not to scale (round 2 item 11; sweep; Albert) | one to-scale drawing helper fed from the ledger |
| Too slow, then too fast (Albert, v2 and v3) | pace band on the film |
| -13.4 LUFS, twice | loudness measured, and fixed in the mixer |
| Words cut from the voice still on screen (fact review 5c, 3 REAL) | compare words removed from `script.md` with the strings in `spec.py` |
| A quoted "said as" phrase no longer in the narration, two rounds running | `fact_diff` (added 22:16) |
| Reviews of an old version | stamp check (added 21:47) |
| Header says draft 5c on 5d | version line written by the tool |
| "First", "only", "largest" with no unit | a word list that sends the line to the fact-checker |
| Charts drawn for 6 of the 10 years the voice names | charts drawn from the data file |
| An end card naming a next video the script does not | a lint on `spec.py` |

Keep the reviewers for what no script sees: likeness, tone toward a living person, whether a chapter turns, whether a claim is wider than its source.

## 9. What is good

- The ledger: 274 rows with kept copies of the filings, and a script that works every sum out again. Nothing unsourced was spoken; what could not be sourced ("$40,000", the plaque) was left out and written down.
- Fresh fact reviews caught a wrong deal date, both of the showrunner's own widenings, an unsupported "two reasons" and, at the fifth attempt, "for the first time". Only the last was in the body voice bought at 06:11, and that voice is being redone.
- Albert's notes on v1-v3 are in his own words with times, in `status.md` and the retro, the same evening.
- The retros are honest. They name the orchestrator's own errors ("my own one-line edit", "the missing tool outputs are the showrunner's error").
- The morning was run correctly in two respects: both morning merges waited for a green check, and the push-hook repair was done on its own branch.
- `scripts/ci_status.sh` works: one command listed the day's failed runs with the failing step and its error lines. `scripts/session.sh end` tests the right things. Both only needed to be run.
- The engine's brake caught the missing approval words. The process audit at 21:05 was the right move and named the largest waste (order) correctly.
- Spend was small and logged: $1.46 for video 2 against a $5 brake. Nothing was uploaded, published or deleted without Albert.
- Reviewers stayed read-only and no reviewer edited a file.

## 10. What I did not check

- I did not run `tests/check_repo.py` or the golden cases. "Local check green at `16f6db0`" rests on the commit message and the check logs.
- I did not watch or listen to any opening. Nothing here judges the content.
- I only see what reached the repo, the file system and GitHub. "Nobody read the checks" is inferred from 18 failed runs with no fix until 22:53, not from the chat.
- Maker run counts are estimates. Token costs are unknown.
- N5 is proven for this workspace only (no hook output, ever, in two repos). A `stop` or `agent_done` row in any ledger, or a file in `sessions/logs/`, would prove me wrong for another environment.
- I read the head and the key sections of each audit and handoff, not every line. The 13 Dec work was checked only for merge timing.
- I did not check the media store, the actual cost of the voice jobs, or whether GitHub sent Albert a failure notice for each red run.
- The tree moved during the review (`de03d40`, `5aeb541`). Findings are for `16f6db0` unless a line says otherwise.

## 11. From memory, and worth remembering

Used from the user's memory: he is based outside the US (K11, the clock question); he did not know the term "PR" (the summary avoids it); his cost rule says up to $1 "each" (6.4); he asked for Claude to be able to read GitHub Actions results (K4); the repo must always show where things were left off (K7, N7); he wants the fewest edits and takes per video (section 4).

New and possibly worth saving, with where I learned each:
- The GitHub account cannot require a passing check before a merge on this private repo: the API says "Upgrade to GitHub Pro or make this repository public" (read-only call to the branch-protection endpoint, 14 Dec 2026).
- Claude Code hooks do not fire in the cloud workspace: no hook output has ever been written in `youtube-studio` or `recipe-studio` (their `sessions/ledger/` and `sessions/logs/`, 14 Dec 2026).

## Evidence files in `/tmp/setup_review/11/`

`validate_runs_14dec.txt` (every check run on 14 Dec with result and length) · `merge_vs_checks.txt` (each merge against its check) · `failed_steps.txt` and `faillogs/` (failing step and log of each failed run) · `ci_status.txt` · `commit_mix.txt` and `branch_commits.txt` (video files against tool files, commit by commit) · `log_stat.txt` (full log with file lists) · `runs_all.json` · `mirror.git` and `wt/` (scratch copy at `16f6db0`).
