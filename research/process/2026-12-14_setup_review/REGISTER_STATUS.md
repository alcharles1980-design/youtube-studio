# Register status: what happened to each of the 207 findings

Checked on 15 Dec 2026 (US Eastern) against commit `e7f1d58` in a fresh copy of the repo (`/tmp/setup_review/v_R`). The repo before the fixes is `5aeb541`.
Rule used: CLOSED only where I saw the fix and ran a test or a command that proves it. A builder saying "done" did not count.

## Summary

**All 207 findings are in the table.** The register says 207 and I parsed 207 (50 high, 84 medium, 62 low, 11 not rated): the counts agree.

| Status | All | High only |
|---|---|---|
| CLOSED | 78 | 25 |
| PARTLY | 76 | 23 |
| OPEN | 26 | 0 |
| ALBERT | 26 | 2 |
| WONT | 1 | 0 |
| total | 207 | 50 |

What the words mean:
- CLOSED: fixed, and a test or command proves it.
- PARTLY: part is done; the row says what is not.
- OPEN: not fixed.
- ALBERT: only he can act; the row names his question in `ops/asks.yaml`.
- WONT: no action, by decision.

### Three things to do before this copy goes to main
1. **One test fails in a fresh copy.** `tests/test_agents_paths.py` fails: two pages name the folder `sessions/ledger/`, which round 2 took out of git. So `python3 tests/check_repo.py --fast` exits 1 here (I ran it: that is its only failure), and the automatic checks on GitHub would be red on this commit. The next commit on the branch (`9614a97`, "Keep the ledger folder in a fresh clone") is aimed at this; I did not review it.
2. **The saved state is behind.** `python3 scripts/state.py check` exits 1: the integration branch has no session file and STATE.md says 90 open questions where the queue has 92. Run `python3 scripts/state.py write`, set the objective, commit.
3. **The end-of-session check says "Incomplete".** `bash scripts/session.sh end` fails 6 of its 7 lines here (no session file, stale state, no retro for the work as it is, and one urgent lesson: V13, voice not joined, repeated with no check). `scripts/ship.sh` runs the same check, so it will refuse until these are done.

### Open and partly, by owner (the first owner the register names)
| Owner | OPEN | PARTLY |
|---|---|---|
| A: generated state and handover | 1 | 11 |
| B: reviews, approvals, learning loop | 7 | 12 |
| C: pipeline code and media storage | 5 | 10 |
| D: machinery and security | 3 | 14 |
| E: rule pages, templates, status pages, rights | 3 | 16 |
| F: agent files, skills, commands, AGENTS.md | 3 | 11 |
| Albert | 0 | 2 |
| later | 4 | 0 |
| total | 26 | 76 |

### The high findings that are not closed (25 of 50)
Each line: what is done, what is not, the next step. A name in quotes is a question in `ops/asks.yaml`.
8 of them a builder can finish without Albert (S-005, S-020, S-036, S-055, S-058, S-086, S-134, S-138). The other 17 need an answer from him. Only one of the 17 (S-001) rests on a question he has really been sent; the other 16 wait on questions not yet put to him.
- **S-001** (PARTLY): The stop now holds only the Buffett video, and the board shows it. It stays until Albert gives his words. Next: his answer to "pilot-opening-words" (asked 14 Dec).
- **S-004** (PARTLY): The summary now lists work that can run without him. Nothing wakes a session up, and the engine may not start the next topic alone. Next: his answer to "follow-launch-order", then a real scheduled wake-up.
- **S-005** (PARTLY): A body voice job is now refused until the script gate and the opening are done. The picture maker has no such guard. Next (C): the same check in the picture tool.
- **S-006** (PARTLY): A commit to the script must now name a specialist. The name is typed, so it shows an edit but cannot stop one. Next: his answer to "main-chat-script-edits".
- **S-020** (PARTLY): The board, the session file and the state page are now built from the status page. The status page's own Now line and boxes are still typed by hand. Next (A/E): build the Now line too.
- **S-036** (PARTLY): The handoff file now holds the standards card and lists what it leaves out. AGENTS.md line 43 still says it holds everything. Next (F): correct that one sentence.
- **S-037** (PARTLY): A written way back in now exists (11 steps and a holding folder). No tool runs it and it has never been tried. Next: try it once on a real reply; his answer to "outside-ai-script-lines".
- **S-055** (PARTLY): A review is now rejected if any other file changed. Three reviewer cards still hold a shell, so a run is not read-only in itself. Next (B/F): launch reviewers without a shell, or accept this in writing.
- **S-058** (PARTLY): The "too fast" check now fails a declared number picture held under 2.5 seconds. A number the art director leaves off the list still passes. Next (C): fail any on-screen number that is not declared.
- **S-086** (PARTLY): A repeated lesson is now counted and blocks the end of a session. The repeat itself (V13, voice not joined) still has no check. Next (B): a check or test case for V13.
- **S-132** (PARTLY): Pages now say the Claude Code hooks do not run in the cloud and name the commands to run instead. The hooks still do not fire, and two pages still claim them. Next: his answer to "cloud-sessions-project-alone"; correct the two lines.
- **S-133** (PARTLY): `scripts/ship.sh` merges only when the automatic checks are green. Nothing forces its use. Next: his answer to "github-checks-plan".
- **S-134** (PARTLY): ship.sh reads the checks before and after a merge. Outside it, nobody is told when main is red. Next (D): the "main is red" alert.
- **S-137** (PARTLY): The guard now knows many more routes to main. It is a Claude Code hook, so it does not run in the cloud, and the settings file is unchanged. Next: his answer to "deny-rules-settings".
- **S-138** (PARTLY): This repo's installer now refuses to overwrite changed files. But the update is run from the template repo, whose installer is still the old one. Next (D/F): put the fixed installer in the template before anyone runs an update.
- **S-150** (PARTLY): The scout now holds only 9 read-only research tools. The publish guard does not run in the cloud and the settings deny no upload tool. Next: his answer to "connector-actions".
- **S-151** (PARTLY): The guard's limits are now written down. Any script still gets past it. Next: his answers to "no-signin-key" and "deny-rules-settings".
- **S-161** (PARTLY): Five of the six places now give the new order. `.claude/CLAUDE.md`, loaded into every session, still gives the old one. Next: his answer to "gate-order-wording".
- **S-168** (PARTLY): The card now says the main chat is the showrunner and lists its commands. TEAM.md does not say it, and only a commit line binds the main chat. Next (E): the TEAM.md line; his answer to "main-chat-script-edits".
- **S-169** (PARTLY): The summary now warns that the home voice note differs. The 11 old skill copies are still there and still win. Next: his answer to "remove-old-home-skills".
- **S-181** (PARTLY): A rights register now records what is known about the voice. The upload sheet still says the voice "copies no real person". Next: his answer to "voice-ai-disclosure".
- **S-182** (PARTLY): Accusation sentences are now checked against sourced rows, with test cases. Reading the matter again after publishing is only a proposal. Next: his answer to "reread-30-60-90".
- **S-183** (ALBERT): Only Albert (or a lawyer) can settle chapter 7's wording. Questions "chapter7-wording" and "chapter7-lawyer"; neither has been put to him yet.
- **S-201** (PARTLY): The launch page now has a fallback, a pair to go live and a file route, all as proposals. Nothing can be run until the channel exists. Next: his answers to "create-channel", "pilot-go-live-pair" and "upload-device".
- **S-202** (ALBERT): Only Albert can set the rhythm and the first date. Questions "cadence" and "pilot-go-live-time"; not put to him yet.

### Marked done in a builder's note, but not done
- **The joins note (fix3_INT.md)** says every test passes and the full repo check exits 0. True only in the builder's own work copy: in a fresh copy `tests/test_agents_paths.py` fails and the repo check exits 1 (S-174; point 1 above).
- **S-138, the template update (fix_D.md, under "Closed").** The fixed installer is in this repo only. The update command is run from the template repo, and its installer is still the old one, so the entry files can still be overwritten. This repo also has no manifest (fix2_D.md says so).
- **S-077, the lessons index (fix2_Bb.md: "closed by round 1 and still holding").** Lesson 18 is still listed as held by `fact_diff.py`. I re-ran review 03's own test (float changed to cash, Sales to Profit): still "0 fact mentions gone, 0 new".
- **S-058, the "too fast" check (fix_C.md, under "Closed").** It checks only the number pictures the art director declares. fix2_C.md itself lists the undeclared numbers as not done.
- **S-029, the project pages (fix_A.md, under "Closed").** CHANGELOG and RUNBOOK still say nothing of video 2, pre_albert.py, review.py, approve.py or ship.sh.
- **The showrunner's lesson card** (`learning/agents/showrunner.md`, built from `learning/agent_failures.yaml`) says early body pictures are "now prevented" by the voice launcher's guard, and that ship.sh is "the only way to main". Pictures have no guard (S-005) and nothing forces ship.sh (S-133).
- **Inbox rows i001, i002, i006, i007** were marked handled in round 1 (fix_B.md), reopened in round 2, and still say "open" although the tests now exist. The fixes are in; the rows need closing with the test names.
- Small stale lines in pages the fixes wrote: `ops/FALLBACKS.md` line 15 still says the opening test file is only in `/tmp` (it is stored now); AGENTS.md line 43 (S-036); `.claude/CLAUDE.md` line 10 and `continuity/PROTOCOL.md` line 27 (S-132).

### Closed, but thin (worth one more look)
- S-057: the pictures-review refusal works (I ran it), but no test file covers it and it goes by file name only.
- S-099: the joined-passage tool is in git and tested on made-up sound; I did not re-make the real hook.
- S-019, S-021, S-025: the tools are proven; the saved copies at this commit are behind (point 2 above).
- S-200: the rights register is a page; no test reads it.

## Cross-checks

### (a) Albert's findings and the questions for him
- 26 findings are marked ALBERT. Every one has a question in `ops/asks.yaml`. **ALBERT findings with NO ASK: 0.**
- All 60 register rows where Albert decides have at least one question.
- Gaps that sit inside other rows: S-119 (the sound-effects level) waits on his ear and has no question; S-184 has no question for the mascot's side-by-side check or for keeping its working name off screen.
- `ops/asks.yaml` holds 92 questions, all open. Only 3 carry an "asked" date (14 Dec). 7 block work now.
- 55 questions cite a review report (58 citations). **Every cited file exists** under `research/process/2026-12-14_setup_review/`. Every other source path exists too.
- But 5 questions point at a report that does not hold their finding: `remove-old-home-skills` and `account-skill-copies` (cite report 01; the finding is in 04), `cloud-sessions-project-alone` (cites 03; it is in 04), `main-chat-script-edits` (cites 07; it is in 04 and 11), `helper-tools-go-ahead` (cites 06; the go-ahead rule is in 11). No question cites report 04 or 11.
- The question `binding-check-exception` names `memory/DECISIONS.md` (14 Dec) as its source, but that page has no row for the exception (S-010).

### (b) Lessons for an agent that are still open or partly
Already a row in `evals/INBOX.md`:
- S-080 (one scale for rounds and drafts): row i004.
- S-178 (the repo reviewer's route to gate 4): row i016.
- S-150, in part (the scout's rule on paid reading tools): row i017.

**Need a row** (none carries them today):
- S-006, showrunner: never change script.md, claims.yaml or the picture plan yourself (it is not on the showrunner's lesson card either).
- S-017, every stage's agent: leave the six-line handoff note (pictures, voice and render left none on video 2).
- S-020, showrunner: tick the box when the work is done (21 boxes were left unticked).
- S-055, showrunner: launch each reviewer as its own card, never with a wider tool list.
- S-058, art-director: declare every on-screen number in NUMBER_HOLDS (row i003 is about motion inside a scene, not this).
- S-059, cold-reviewer and scriptwriter: a cold review never reads earlier scorecards or the writer's note.
- S-064, coach: planted-fault cases that test the judges.
- S-069 and S-086, voice-producer: V13, voice in joined passages. It is the one urgent item in the learning queue and has no inbox row.
- S-074, coach: split the scorecard into 'escaped from' and 'missed by'.
- S-079, scriptwriter: change the script's own title line with every draft.
- S-082, coach: what to do with a score inside the three-point spread around 85.
- S-177, card conflicts: story-editor and metadata.json, the scriptwriter's lists, hook boxes owned twice, the analyst's missing tool.
- S-179 and S-180: builder F proposed rows i-F3 (three words on a thumbnail against 2-4), i-F4 (yt-script fires on 'write my next video'), i-F5 (name the scout's second coder) and i-F7 (skill-smith against coach; no skill has test cases). None of the four was filed.

Rows that look ready to close with a named test (they still say "open"): i001 (golden cases n20a, n20b), i002 (`tests/test_review_flow.py`, the MISSING INPUTS case), i006 (`fact_diff.py selftest`), i007 (`versions.py selftest`, case R24). The inbox holds 17 rows: 13 open, 4 duplicates, 0 overdue (first due date 21 Dec).

### (c) The register's top 25, one line each
1. **S-132** PARTLY: pages now say the hooks do not run in the cloud; they still do not fire.
2. **S-001** PARTLY: the stop holds only the Buffett video; it waits for Albert's words.
3. **S-003** CLOSED: one queue of questions (`ops/asks.yaml`), shown on the board.
4. **S-019** CLOSED: the session file is generated and checked by content.
5. **S-133** PARTLY: ship.sh merges only on green; nothing forces its use.
6. **S-005** PARTLY: voice jobs are guarded; picture jobs are not.
7. **S-124** CLOSED: opening v4 is stored and listed; I checked the stored copy.
8. **S-150** PARTLY: the scout is limited to read tools; the publish guard does not run in the cloud.
9. **S-054** CLOSED: reviewers save their own reports; a hand-typed one fails the gate.
10. **S-053** CLOSED: the launcher runs the tools itself and refuses missing inputs.
11. **S-057** CLOSED: a pictures review needs hook stills and a saved fresh report.
12. **S-058** PARTLY: declared number pictures are checked; undeclared ones still pass.
13. **S-035** CLOSED: the handoff file opens with the state of the work.
14. **S-037** PARTLY: a written way back in exists; no tool runs it and it is untried.
15. **S-085** CLOSED: repeats are counted by flaw id.
16. **S-086** PARTLY: a repeat blocks the session end; V13 still has no check.
17. **S-004** PARTLY: a 'can run without Albert' list exists; nothing wakes a session.
18. **S-135** CLOSED: the push hook runs the repo check on a clean copy.
19. **S-007** CLOSED: three tools count the rounds; a fourth round is refused.
20. **S-168** PARTLY: the card says the main chat is the showrunner; little binds it.
21. **S-181** PARTLY: a rights register is written; the claim to YouTube is unchanged.
22. **S-201** PARTLY: launch proposals are written; all wait on Albert.
23. **S-096** CLOSED: one hook count, read from the video, no default.
24. **S-169** PARTLY: a warning exists; the old home copies still win.
25. **S-138** PARTLY: fixed in this repo; the template's installer is still the old one.

## How I checked
- Parsed the register with a script: 207 rows, ids S-001 to S-207, none missing, none twice.
- Ran the whole test folder once in the fresh copy (47 files; `test_c9_clean_tree.py` skipped, as told; of the 46 I ran, 44 pass). `test_agents_paths.py` fails (point 1 above). `test_append_only.py` failed only because my copy's "main" was an old local one; against GitHub's main (`dba4028`) it passes.
- Ran `bash tests/test_hooks.sh` (all passed, 135 lines), `python3 tests/check_repo.py --fast` (exit 1, the one failure above), `python3 scripts/evals.py run` (232 of 232), and the self-tests of `versions.py` and `fact_diff.py` (PASS).
- For every high finding marked CLOSED I ran its test or command myself. For the others I ran the proof or looked myself for more than one in three under every owner (table below); the rest rest on a named test file that passed in the full run, or on the builder's own note that the thing is not done.

| Owner | Findings that are not high | Checked myself |
|---|---|---|
| A: generated state and handover | 21 | 13 |
| B: reviews, approvals, learning loop | 27 | 21 |
| C: pipeline code and media storage | 32 | 24 |
| D: machinery and security | 21 | 18 |
| E: rule pages, templates, status pages, rights | 25 | 19 |
| F: agent files, skills, commands, AGENTS.md | 14 | 9 |
| Albert | 11 | 11 |
| later | 6 | 4 |

- For ALBERT rows the check was the question itself: a script matched each one to an id in `ops/asks.yaml`.
- Tried things for real in scratch copies: ticked one of Albert's boxes by hand (the engine stopped), launched reviews, dry-ran the voice launcher (nothing was sent or paid), tried to commit a made-up key (blocked), and asked the storage whether opening v4 is really there (it is, same fingerprint).
- I changed nothing in `/tmp/wt/INT` or `/home/claude/youtube-studio`.

## The full table

"Ran": yes = I ran the proof or looked myself; run = it rests on a named test file that passed in my full run; note = it rests on the builder's own note that the thing is not done. Owner is the register's own cell.

| id | Severity | Owner | Status | Ran | Evidence or next step |
|---|---|---|---|---|---|
| S-001 | high | A; E (pilot status.md); Albert | PARTLY | yes | Done: the stop now holds only the Buffett video; `engine.py check --json` exits 3 (stop listed as a question), `next` gives video 2 a step, the board and the bundle show the stop (scripts/engine.py; tests/test_state_check_json.py passes; I ran check and next). Not done: the stop stays until Albert gives his words (asked 14 Dec). Question: `pilot-opening-words` (asked 2026-12-14; blocks: now). |
| S-002 | high | D; A (brake codes) | CLOSED | yes | tests/engine_stops.py + tests/check_repo.py lines 85-90 read the engine's JSON, not its wording. Proof: tests/test_machinery_engine_stops.py passes; I ticked one of Albert's boxes without his words in a scratch copy and the engine exited 1 (an unlisted stop fails the repo check). |
| S-003 | high | A (ops/asks.yaml) | CLOSED | yes | ops/asks.yaml is the one queue (92 open questions, each with a source); the board, `engine.py next` and `state.py show` list them, what blocks now first. Proof: tests/test_state_asks.py passes; I ran all three. Note: only 3 of 92 have really been put to him. |
| S-004 | high | Albert; A (a "needs" field on boxes) | PARTLY | yes | Done: `state.py show` lists CAN RUN WITHOUT ALBERT (tests/test_state_show.py passes) and continuity/PROTOCOL.md line 50 tells a session to schedule its own wake-up. Not done: the wake-up is words only (nothing sets it), boxes have no 'needs' field, and `start_without_asking` is still false until Albert answers. Question: `follow-launch-order` (not asked yet; blocks: now). |
| S-005 | high | C (job launcher stage guard) | PARTLY | yes | Done: pipeline/voice/launch_job.py refuses a body voice job while gate 4 is open or the opening is not approved (tests/test_pipeline_launch.py passes; my dry run on the real NVIDIA lines printed STAGE GUARD). Not done: the picture maker (pipeline/cf_image.py) has no such guard, so body pictures can still be made early. Next step (C): call the same stage check in cf_image.py. |
| S-006 | high | D (commit guard); F | PARTLY | yes | Done: .githooks/commit-msg refuses a commit that touches script.md, claims.yaml or visuals/*.py without a line naming a specialist, and refuses 'showrunner' (tests/test_hooks.sh passes). Not done: the name is typed by whoever commits, so it shows an edit but cannot stop one; whether the main chat may ever edit a line is Albert's question (not asked yet). Question: `main-chat-script-edits` (not asked yet; blocks: later). |
| S-007 | high | B | CLOSED | yes | scripts/review.py, pipeline/qa/versions.py (round_check), pipeline/qa/contract_check.py (GATE-4) and scripts/engine.py count the rounds; an agent's [~] no longer closes the box. Proof: tests/test_review_gate4.py and tests/test_engine_gate4.py pass; on the real NVIDIA folder `review.py launch cold --draft 5d` REFUSED (7 rounds counted, limit 3) and contract_check printed FAIL GATE-4. Video 2's own rounds question is ask script-gate4-rounds (still not put to Albert). |
| S-008 | medium | B (approve.py) | CLOSED | run | scripts/approve.py (record, ask, check, list) and memory/APPROVALS.md; channel/ENGINE.md line 103 names it. Proof: tests/test_approve_flow.py passes in the full run. |
| S-009 | medium | E | CLOSED | yes | content/2026-12-14-nvidia-jensen-huang/status.md has one 'Albert approved the opening' box (line 66, section 4b); section 8 is a note. The engine lists one approval once (tests/test_state_engine_start.py passes; `engine.py next` shows the opening once). |
| S-010 | medium | A (DECISIONS.md); E; Albert | PARTLY | yes | Done: memory/DECISIONS.md lines 90-93 record the opening-first order, the one form for his word, the joined-voice trial and the reworded promise 3, each marked ours or trial; QUALITY_STANDARD.md line 154 marks the exception as ours. Not done: DECISIONS.md has no row for the exception itself or for pre_albert (grep finds neither), and Albert has not confirmed or struck it. Question: `binding-check-exception` (not asked yet; blocks: later). |
| S-011 | medium | Albert | ALBERT | yes | Only he can accept the reworded promise. The old and new wording are side by side in video 2's status page. Question: `brief-promise-3` (not asked yet; blocks: now). |
| S-012 | medium | Albert; E | ALBERT | yes | Only he can set a freeze rule. Nothing in the repo stops a process change while a video is between script review and render. Question: `freeze-process-changes` (not asked yet; blocks: later). |
| S-013 | medium | E; F; A | PARTLY | yes | Done: the gate ORDER is written once (channel/AGENT_STANDARDS.md section 2a) and 7 pages point to it (tests/test_docs_order.py passes). Not done: no one table gives, per stage, the agent, inputs, brief, outputs, checks and approver (no ops/stages.yaml; builder F's note says not built). Next step (E/F): one stage table the engine and TEAM.md both read. |
| S-014 | medium | E; Albert | PARTLY | note | Done: channel/PRODUCTION_PROCESS.md line 19 now lists his other yeses beside 'five'. Not done: nothing measures his minutes and the count of touches is unchanged; fewer touches is his decision. Question: `housekeeping-monthly-yes` (not asked yet; blocks: later). |
| S-015 | medium | E | CLOSED | yes | Rule pages mark 'our reading' (CHECKLIST.md line 71, AGENT_STANDARDS.md lines 44 and 72) and his v3 note is in full in SCRIPT_FLAWS.md P27. Proof: tests/test_docs_quotes.py passes (33 quotations given as Albert's, all found in the saved record). |
| S-016 | low | A; E (TEAM) | PARTLY | note | Done: channel/TEAM.md line 33 says who runs the viewer test. Not done: scripts/engine.py lines 141-143 still name one owner per section (the whole opening section goes to the render-engineer). Next step (A): owner per box. |
| S-017 | low | A | OPEN | yes | The repo check still only counts six numbered lines in a note (tests/check_repo.py handoff_lint, there before the review). Nothing checks that pictures, voice or render left a note, or its length. A's area. Next step: contract_check asks for the stage's note before the next section starts. |
| S-018 | low | E; A (sync-status) | OPEN | yes | The engine only warns: the pilot lacks 23 template boxes and video 2 lacks 7 (was 6). No tool or owner repairs a live page. E/A's area. Next step: a sync command that adds the missing boxes as open or n/a. |
| S-019 | high | A | CLOSED | yes | The session file is now written by `python3 scripts/state.py write` and checked by content with `state.py check` (scripts/state.py; scripts/ship.sh line 172 and scripts/session.sh end refuse a stale one). Proof: tests/test_state_generated.py and tests/test_state_idempotent.py pass. Note: at this commit the saved copy is two questions behind; I ran `state.py check` and it says STALE (exit 1), as it should. |
| S-020 | high | A | PARTLY | yes | Done: the board, the session file and the Now block of STATE.md are built from each video's status page (state.py, engine.py board; .githooks/pre-commit rebuilds the board). Not done: the status page's own Now line and its boxes are still typed by hand, so work done without ticking a box still shows the wrong stage. Next step (A/E): generate the Now line too. |
| S-021 | high | A | CLOSED | yes | Generated session files and state.json exist for main, process/setup-review and the video branch (sessions/active/, all three valid against continuity/state.schema.json: I validated them); Albert's 14 Dec words are in memory/DECISIONS.md line 96. `state.py check` fails on a branch with no session file (I saw it on the integration branch: exit 1). Proof: tests/test_state_generated.py passes. |
| S-022 | high | D | CLOSED | yes | The Stop hook now rebuilds the state and exits 2 when the session has no objective (.claude/hooks/stop.sh lines 17-23); `session.sh end` runs the same check by command. Proof: tests/test_state_generated.py and tests/test_hooks.sh pass. The hook itself still does not fire in the cloud (S-132). |
| S-023 | high | A | CLOSED | yes | No file-time check is left in scripts/session.sh, scripts/state.py, scripts/engine.py, the hooks or scripts/pre_albert.py (grep finds none); freshness is content. Proof: tests/test_state_generated.py and tests/test_engine_drift.py pass. |
| S-024 | high | D (ship.sh runs it) | CLOSED | yes | scripts/ship.sh runs `session.sh end`, `state.py check` and the retro check before it pushes (lines 171-198). Proof: tests/test_machinery_ship.py passes. Using ship.sh is still a habit, not a lock (S-133). |
| S-025 | high | A | CLOSED | yes | The Now block of projects/youtube-studio/STATE.md is generated and `state.py show` is the 60-line first read (I ran it). Proof: tests/test_state_generated.py and tests/test_state_show.py pass. Note: at this commit the saved Now block says 90 open questions, the queue has 92; `state.py check` reports it. |
| S-026 | medium | A; D (validation in check_repo) | CLOSED | yes | state.json files are generated and validated against the schema by scripts/state.py (line 275). I validated all three in sessions/active/: valid. |
| S-027 | medium | A; Albert | PARTLY | note | Done: `state.py show` lists OTHER LIVE WORK COPIES (tests/test_state_show.py passes) and ops/SCHEDULES.md line 14 lists the study. Not done: whether the study is still wanted is Albert's call (not asked yet). Question: `structure-study-continue` (not asked yet; blocks: later). |
| S-028 | medium | A | CLOSED | yes | ops/SCHEDULES.md line 14 lists the nightly structure study (08:10 UTC); `state.py show` prints it under SCHEDULES (I ran it). |
| S-029 | medium | A | PARTLY | yes | Done: CHANGELOG.md has dated entries for the state work and ROADMAP names video 2. Not done: CHANGELOG and RUNBOOK still say nothing of video 2, pre_albert.py, AGENT_STANDARDS, pace_check, review.py, approve.py or ship.sh (grep counts are 0). A's area. |
| S-030 | medium | D (commit hook); A | CLOSED | yes | .githooks/pre-commit lines 44-52 rebuild content/BOARD.md from the staged status pages; tests/check_repo.py line 83 fails on a stale board. Proof: `engine.py board --check` says current at this commit; tests/test_hooks.sh passes. |
| S-031 | medium | A; B; C; D (callers) | PARTLY | yes | Done: tools read scripts/clock.py (US Eastern) and tests/test_clock_use.py fails on any new machine-clock date (passes). Not done: scripts/pre_albert.py line 145 still switches on the hard date 15 Dec 2026, and Albert has not confirmed the US Eastern clock. Question: `date-clock-us-eastern` (not asked yet; blocks: later). |
| S-032 | low | A | CLOSED | run | `state.py show` warns when local main is behind (scripts/state.py line 226; `--fetch` asks GitHub). tests/test_state_show.py passes in the full run. |
| S-033 | low | A; D | CLOSED | yes | sessions/ledger/ is out of git (.gitignore line 5; `git ls-files sessions/ledger` is empty) and `session.sh end` only reads. Proof: tests/test_state_generated.py passes (the clean-tree case). |
| S-034 | low | A | CLOSED | run | Another route: AGENTS.md line 31 makes `python3 scripts/state.py show` step 0 and `session.sh start` prints it; it carries the engine's next step and stops. tests/test_agents_entry.py passes in the full run. (.agent-team.yaml still maps no session commands.) |
| S-035 | high | A | CLOSED | yes | The bundle now opens with the take-over text, STATE NOW, the open questions and the live status page (scripts/state.py bundle). Proof: tests/test_state_bundle.py passes; I built one (14,961 words) and read its sections. |
| S-036 | high | A | PARTLY | yes | Done: the bundle holds the standards card and .claude/CLAUDE.md, lists every left-out page with its size, and tests/test_state_bundle.py checks what it holds (passes). Not done: AGENTS.md line 43 still says the bundle 'contains all of the above', while the default bundle lists 31 pages as NOT INCLUDED (the inbox and the stamp rules among them). Next step (F): correct that sentence. |
| S-037 | high | A; F (/resume) | PARTLY | yes | Done: the take-over text asks for the work itself (WORK, SESSION, RETRO), continuity/INTAKE.md gives 11 steps with a holding folder, and /resume points to it (tests/test_state_bundle.py checks the wording; passes). Not done: no tool runs the intake, it has never been tried on a real reply, and what an outside AI may write is Albert's question (not asked yet). Question: `outside-ai-script-lines` (not asked yet; blocks: later). |
| S-038 | high | B | CLOSED | yes | scripts/retro.py has no default source for a correction and scripts/learn.py files words as Albert's only when they are found word for word in a named file. Proof: tests/test_learn_flow.py passes; in a scratch copy retro.py refused a correction with no source. |
| S-039 | medium | A | CLOSED | yes | I built the bundle: 14,961 words (was 62,000), state and instructions first, each source once. tests/test_state_bundle.py holds it to 15,000 words. |
| S-040 | medium | A | CLOSED | run | The bundle's first lines name the branch and commit and warn when other branches hold work (tests/test_state_bundle.py line 107; passes in the full run). |
| S-041 | medium | A | CLOSED | run | Missing and cut sources are marked (MISSING, CUT: read <path>) and an unknown project exits 1 (tests/test_state_bundle.py lines 30-33, 89). |
| S-042 | medium | A | CLOSED | yes | continuity/BOOTSTRAP_PROMPT.md is rewritten for this repo (content rules, 'this file is a COPY'); I read it in the built bundle. |
| S-043 | medium | B; A | CLOSED | run | scripts/retro.py takes apostrophes and --json-file, and the outside AI now returns one plain RETRO line for the intake agent (tests/test_learn_flow.py passes in the full run). |
| S-044 | medium | D | CLOSED | yes | tests/test_hooks.sh lines 52-55 build the bundle into a temp file and check five sections and the END line; nothing is made or deleted in the repo root. tests/test_hooks.sh passes. |
| S-045 | medium | A; D (one shared list) | CLOSED | yes | The bundler reads the one shared list .githooks/secret-patterns.txt, fails closed and names the file (tests/test_state_bundle.py lines 40-71; tests/test_machinery_secrets.py passes). |
| S-046 | medium | F; E | PARTLY | note | Done: AGENTS.md line 29 now says 'about 15,000 words, about an hour' and step 0 is the 60-line summary. Not done: the reading itself is not cut (builder F measured 4,900 to 21,400 words per specialist); archiving old pages is Albert's call. Question: `archive-old-decisions` (not asked yet; blocks: later). |
| S-047 | low | A | CLOSED | yes | Each bundle section carries 'last changed <date> ET' and the commits carry US Eastern times (seen in the bundle I built). |
| S-048 | low | A; F | PARTLY | note | Done: continuity/handback/INDEX.md exists and step 5 of .claude/commands/handoff-bundle.md says to add a line when a bundle goes out. Not done: the tool does not write that line and nothing checks it. A/F's area. |
| S-049 | low | A; Albert | PARTLY | note | Done: `--external` removes the names in continuity/private_terms.txt and prints what it removed (tests/test_state_bundle.py lines 93-95). Not done: Albert has not been asked what may leave. Question: `bundle-private-detail` (not asked yet; blocks: later). |
| S-050 | low | A | CLOSED | yes | In this repo scripts/handoff.sh hands over to `state.py bundle`, which does not run learn.py; my build left the tree clean. (The old path with learn.py remains for other repos only.) |
| S-051 | low | F | PARTLY | note | Done: AGENTS.md line 41 names `bash scripts/ship.sh` as the way in. Not done: it still does not say that an agent merges its own change request into main (that rule is only in .claude/CLAUDE.md line 41). F's area: one sentence. |
| S-052 | low | A | CLOSED | yes | Bundle sections now have their own titles (seen in the bundle I built). |
| S-053 | high | B | CLOSED | yes | scripts/review.py launch runs ai_tells, fact_diff and the other tools itself, prints one stamp block and refuses missing inputs; save rejects a report that says MISSING INPUTS. Proof: tests/test_review_flow.py passes; I launched a fact review brief on the real NVIDIA folder in a scratch copy and it attached both tool outputs. Left over: inbox row i002 still says open; close it with that test's name. |
| S-054 | high | B | CLOSED | yes | Reviewers write their own report file; `review.py save` checks it and logs its sha256, and a gate counts a review only if that sha256 is in evals/gate_log.csv (pipeline/qa/versions.py tool_saved). Proof: tests/test_review_flow.py, tests/test_review_structure.py and tests/test_pre_albert_evidence.py pass (a review typed by hand fails the gate). |
| S-055 | high | B; D | PARTLY | yes | Done: `review.py save` rejects a review if any file other than the report changed (tests/test_review_flow.py passes); no reviewer card holds Edit and the `reviewer` card is on the test's list (tests/test_agents_tools.py passes). Not done: fact-checker, compliance-officer and qc-inspector still hold a shell (and reviewers now hold Write), so a run is not read-only in itself; changes are caught only afterwards and only inside the repo. Next step (B/F): launch reviewers without a shell, or accept this in writing. |
| S-056 | high | B | CLOSED | yes | Every review carries a Scope line; a changed-lines fact review counts only when chained to a passing FULL review (pipeline/qa/versions.py lines 222-230). Proof: `versions.py selftest` PASS (case N10); my launch printed 'Scope: full'. |
| S-057 | high | B | CLOSED | yes | scripts/review.py lines 262-267 refuse a pictures review without stills named hook and break, and pipeline/qa/contract_check.py line 349 closes the gate only on a saved fresh report. Proof: I ran both launches in a scratch copy and each was refused. Weak spots: the rule goes by file name only, no test file covers the refusal, and it has not been run on real stills. |
| S-058 | high | C; B | PARTLY | yes | Done: pipeline/qa/opening_check.py fails a declared number picture held under 2.5 s (tests/test_pipeline_holds.py and tests/test_opening_check.py pass; on the real opening v4 film it printed PASS with one note). Not done: it checks only the stretches the art director declares; a number left off the list passes (video 2 shows 6.9 billion, 1995 and 'nine years' in scenes of 0.7 to 0.9 s, undeclared). Builder C's round-2 note lists this as not done. Next step (C): find on-screen digits from the picture plan and fail any that are not declared. Question: `opening-pace-band` (not asked yet; blocks: later). |
| S-059 | medium | B; F | OPEN | yes | The copy a cold reviewer reads still holds audits/ (46 files, earlier scorecards) and handoff/ (the writer's notes), and pipeline/qa/cold_review_prompt.md does not forbid reading them. B/F's area. Next step: leave both out of the frozen copy for a cold review and say so in the prompt. Needs an inbox row. |
| S-060 | medium | B | PARTLY | yes | Done: the viewer test and the pictures review now have a launch, a prompt and a saved record (scripts/review.py kinds: cold, fact, viewer, pictures, opening, compliance). Not done: the outline read and the sweep have no kind, and nobody reads thumbnails and titles for 'would I click'. B's area. |
| S-061 | medium | B | CLOSED | yes | pipeline/qa/contract_check.py asks for a current passing cold review and viewer test at the voice stage. Proof: golden cases pass (`evals.py run`: 232 of 232; I ran it) and my run on the real NVIDIA folder printed FAIL lines for both. |
| S-062 | medium | B | PARTLY | yes | Done: the pictures review is stamped and the upload stage fails without a current one (contract_check PICTURES-REVIEW). Not done: the compliance review is stamped at launch, but no gate checks that a current one exists (grep finds no such check in contract_check, pre_albert or package_check). B's area. |
| S-063 | medium | B | CLOSED | yes | `review.py launch` refuses uncommitted files and gives the reviewer a frozen copy of the exact commit under /tmp/review/; save checks nothing moved since. Proof: tests/test_review_flow.py passes; my launch made the frozen copy. |
| S-064 | medium | B | OPEN | note | No golden case tests a judge (a planted fault a reviewer must find). Builders Bb and F both list it as not done. B's area. Next step: three planted-fault scripts per reviewer card. |
| S-065 | medium | B | CLOSED | yes | evals/gate_log.csv is backfilled with a report_sha256 column and every changed row is listed in evals/GATE_LOG_CORRECTIONS.md; any agent can be logged. tests/test_learn_flow.py (block 7) and tests/test_append_only.py pass. |
| S-066 | medium | C; E | PARTLY | yes | Done: the pace numbers live in one file with the pilot's measured values beside them (pipeline/qa/pace_targets.json: pilot opening 29.3 a minute, longest gap 6.5 s). Not done: the approved pilot still fails the 4 s gap rule and the band is Albert's to set (also ask body-pace-band). Question: `opening-pace-band` (not asked yet; blocks: later). |
| S-067 | medium | E; B | PARTLY | yes | Done: one table of numbers (channel/AGENT_STANDARDS.md section 5) and the pictures prompt now says one thing (line 52: no more stills). Not done: other pages still carry their own hold numbers and no test compares them; whether the table decides is Albert's question. Question: `numbers-table-wins` (not asked yet; blocks: later). |
| S-068 | medium | E | PARTLY | yes | Done: channel/AGENT_STANDARDS.md line 75 names the seven lists once. Not done: SCRIPT_FLAWS.md and the cold review prompt still carry their own lists and no test compares them. E's area. |
| S-069 | medium | C; B | OPEN | note | No fresh-agent prompt for the voice flaws, no tool verdict on V5, V8, V9 or V13, and nothing measures the 4% speed-up (AGENT_STANDARDS section 5 says 'nothing measures it yet'). C/B's area. V13 shows as the one urgent item in the learning queue. Next step: a check or golden case for V13. |
| S-070 | medium | B | CLOSED | yes | pipeline/qa/ai_tells.py F29 widened; golden cases a10-a20 pass (`evals.py run`: 232 of 232). |
| S-071 | medium | B | CLOSED | yes | pipeline/qa/fact_diff.py now lists on-screen text holding words the script no longer says, and the stamp carries a Screen sha. Proof: `fact_diff.py selftest` PASS; the section printed in my run. Left over: inbox row i006 still says open. |
| S-072 | medium | B | CLOSED | yes | pipeline/qa/fact_review_prompt.md names N20 and no longer says N1-N16; golden cases n20a and n20b pass (`evals.py run`). Left over: inbox row i001 still says open. |
| S-073 | medium | E; B | PARTLY | yes | Done: channel/SCRIPT_FLAWS.md line 182 reserves the flaw letters and names RF-n for review faults. Not done: no code or golden file was renamed (grep finds no RF-n there), so a search by flaw id still mixes the two. E/B's area. |
| S-074 | low | B | OPEN | yes | The scorecard still has no escaped-from / missed-by columns (builder Bb says not done). B's area. |
| S-075 | low | B | OPEN | yes | evals/golden/spoken_sha.yaml line 3 still says the viewer test follows the Spoken sha, against its own case at line 52 and pipeline/qa/README.md; the file is unchanged since before the fixes. B's area: correct line 3. |
| S-076 | low | C | CLOSED | run | Loudness tests for the mixer and the master (all land on -16) are in tests/test_pipeline_media.py, which passes; pre_albert checks loudness. |
| S-077 | low | B | PARTLY | yes | Done: the index now separates 'tool not tied' and lesson 69 is listed that way (scripts/evals.py lessons). Not done: lesson 18 is still listed as 'tool named: fact_diff.py', and review 03's own test (float changed to cash, Sales to Profit) still gives '0 fact mentions gone, 0 new'. Builder Bb's note calls this closed. B's area. |
| S-078 | low | E | PARTLY | yes | Done: the promised notes-only fix is written as OPEN in video 2's status page (line 46). Not done: it is a note, not a box, so the engine still does not hold for it. E's area. |
| S-079 | low | B | OPEN | yes | content/2026-12-14-nvidia-jensen-huang/script.md line 1 still says 'script draft 5c'. B's area in the register; only the scriptwriter may change the file, and the status page (line 46) records it as open for the scriptwriter. Next step: the scriptwriter's notes-only fix before the body voice. |
| S-080 | low | B | OPEN | yes | The 'one scale for rounds and drafts' rule is still only in a code comment (pipeline/qa/versions.py). Inbox row i004 carries the lesson. B's area. |
| S-081 | low | E | PARTLY | yes | Done: the stale status lines are marked. Not done: content/2026-12-14-nvidia-jensen-huang/README.md line 3 still holds the template placeholder. E's area. |
| S-082 | not rated | B | OPEN | note | The 85 pass mark is still a hard line; nothing allows for the three-point spread between reviewers. B's area. Next step: a rule for a score inside the noise (a second reader, or a band). |
| S-083 | not rated | B; C | PARTLY | yes | Done: several rules gained a check (number holds, voice against timings, stale voice, N20, on-screen leftovers) and channel/COVERAGE.md maps them. Not done: `evals.py lessons` still counts 30 of 69 pilot lessons held by words only and 18 whose tool does not name them. |
| S-084 | not rated | B; C | PARTLY | yes | Done: checks for holds, voice timing and stale voice now run before a reviewer. Not done: no check for picture geometry, bars to scale or the years a chart must cover (no such code in pipeline/qa). B/C's area. |
| S-085 | high | B | CLOSED | yes | scripts/learn.py counts repeats by flaw id, with a word-overlap second net. Proof: tests/test_learn_flow.py passes; my dry run on the real repo reports 1 urgent item (V13 repeated). |
| S-086 | high | B | PARTLY | yes | Done: a repeat is now counted and blocks the session end (`learn.py --check-urgent` exits 3 on the real repo: V13 x2), and the on-screen leftover (lesson 31) has a check. Not done: V13 (voice not joined) still has no check, 30 of 69 lessons are words only, and the 'two videos, then a check or dropped' rule has no owner. Next step (B): a check or golden case for V13, then a line in learning/RESOLVED.md. |
| S-087 | medium | B | PARTLY | note | Done: learn.py now writes the coach's inbox, without duplicates (tests/test_learn_flow.py). Not done: the skill-smith still reads the queue and the coach the inbox, and the skill backlog still matches by exact name. |
| S-088 | medium | B | PARTLY | yes | Done: every inbox row has a due date; `evals.py inbox` marks OVERDUE and learn.py makes it urgent (tests/test_learn_flow.py block 5; I ran `inbox --count`: 13 open, 0 overdue). Not done: the coach has still never run and nothing starts it. Question: `coach-weekly-run` (not asked yet; blocks: later). |
| S-089 | medium | D; B; Albert | ALBERT | yes | Only he can add a paid key or drop the claim. Until then the nightly job only posts a list. Question: `nightly-learning-key` (not asked yet; blocks: later). |
| S-090 | medium | B | PARTLY | yes | Done: Albert's exact words are back, each with its source (memory/CORRECTIONS.md; `learn.py --verify-corrections`: 5 lines, 0 problems), older lines moved to memory/ARCHIVE.md, MEMORY.md is at 139 lines. Not done: the roll that keeps it under 150 (learn.py roll_memory) has no test (builder Bb: 'exercised only by reading'). |
| S-091 | medium | B | CLOSED | yes | scripts/retro.py answers a bad argument with one plain line (I ran two bad calls: no traceback) and each correction needs a source. tests/test_learn_flow.py passes. |
| S-092 | low | D (ship.sh); B | CLOSED | run | scripts/ship.sh refuses to ship a branch with no retro (lines 176-195); tests/test_machinery_ship.py passes. |
| S-093 | low | B; Albert | ALBERT | yes | His call: accept the coach's loop as the main one and trim the claims. Question: `coach-loop-main` (not asked yet; blocks: later). |
| S-094 | low | B | CLOSED | yes | The two done items are ticked in learning/GUARDRAIL_IDEAS.md and evals/README.md line 59 says six agents have golden cases (I read both). learning/RESOLVED.md is still empty: nothing has been closed through it yet. |
| S-095 | not rated | B | PARTLY | note | Done: `evals.py scorecard --by-video` counts rounds, notes and repeats per video. Not done: the YouTube scoreboard is still empty (no channel) and each agent has one video behind it. |
| S-096 | high | C | CLOSED | yes | pipeline/voice/hookcount.py reads the hook count from the video's own spec and lines, with no default, and build.py, assemble.py, stills_prep.py and publish_prep.py use it. Proof: I ran tests/test_pipeline_hook_count.py: all good. |
| S-097 | high | C | CLOSED | yes | pipeline/qa/listen_check.py number_check hears numbers written as words, and dropped numbers. Proof: I ran tests/test_pipeline_numbers.py: all good; tests/test_pipeline_round2.py passes on the real voiced lines of both videos. |
| S-098 | high | C | CLOSED | yes | pipeline/qa/voice_check.py compares each narration file with its timing file (0.5 s) and render_video.py stops when they differ (lines 52 and 82). Proof: I ran tests/test_pipeline_voice.py: all good; tests/test_pipeline_media.py passes. |
| S-099 | high | C | CLOSED | yes | pipeline/voice/assemble_joined.py is now in git (`git ls-files` shows it) and its inputs are stored (media.json lists voice/hook_joined_inputs.tar with its sha256). Proof: tests/test_pipeline_voice.py and tests/test_pipeline_media.py cover it and pass. I did not re-make the hook myself (that needs the stored media); builder C reports a byte-identical raw hook. |
| S-100 | medium | C | CLOSED | yes | The opening test and the full render now pick the narration through one function (voice_check.pick_narration: hook_mix first; render_video.py lines 49-50). tests/test_pipeline_voice.py passes. |
| S-101 | medium | C | CLOSED | yes | build.py stops with the paragraph number when steps and sentences differ; prep_lines no longer splits at a colon (tests/test_pipeline_voice.py and tests/test_pipeline_pilot.py pass). |
| S-102 | medium | C | CLOSED | yes | pipeline/voice/prep_lines.py reads H100 as 'H one hundred' (tests/test_pipeline_voice.py line 19; I ran it). |
| S-103 | medium | C | CLOSED | yes | Each video has its own voice/pronounce.json (pilot, NVIDIA and the template: I listed them); the shared file no longer holds a video's names. |
| S-104 | medium | C | PARTLY | note | Done: an assert on the hook's total time. Not done: the 30 word times and 18 shot starts in video 2's hook page are still typed constants (builder C: not closed). C's area. Next step: read them from the word-timing file. |
| S-105 | medium | C | CLOSED | yes | hook_durs.json now carries per-paragraph times and the template hook page reads them (tests/test_pipeline_hook_count.py passes). |
| S-106 | medium | C; A | CLOSED | yes | NVIDIA's media.json folder is filled; a placeholder is an error in the tools and tests/check_repo.py line 74 fails on one in a live video (the template keeps its placeholder by design). |
| S-107 | medium | C; Albert | CLOSED | yes | pipeline/voice/launch_job.py counts the worst case of the whole voice round before anything is sent and refuses above $1 without a recorded approval of Albert's; an empty lines file is refused. Proof: tests/test_pipeline_launch.py passes. Whether his $1 means each job or the round is ask voice-round-cost; the coded reading is the strict one. |
| S-108 | medium | C; B | PARTLY | yes | Done: an empty lines file now exits 1 (prep_lines.py line 64). Not done: a [x] line under '## Notes' is still voiced while safety_check skips it (builder C: not closed). C/B's area: one shared parser of spoken paragraphs. |
| S-109 | medium | C | PARTLY | yes | Done: render_video.py exits with the final check's code and prints 'FINISHED BUT A CHECK FAILED' (lines 108-114). Not done: pipeline/qa/qa_report.py still always exits 0. |
| S-110 | medium | C | CLOSED | yes | pipeline/qa/final_check.py lines 37 and 61 stop on an ffprobe or ffmpeg failure or a short decode. |
| S-111 | medium | C | CLOSED | yes | pipeline/render/engine/paths.py refreshes a background by its content sha256, not its file time (lines 13-15); tests/test_pipeline_media.py passes. |
| S-112 | medium | C; D | PARTLY | note | Done: new tests for the voice tools, holds, launcher, media and the pilot rebuild (tests/test_pipeline_*.py, 10 files). Not done: render_video.py, final_check.py, package_check.py and media_prune.py still have no test of their own (builder D: not closed). C/D's area. |
| S-113 | medium | C | PARTLY | yes | Done: the launcher writes the cost row itself and fills the real cost on fetch or settle (tests/test_pipeline_launch.py). Not done: 5 of video 2's 6 rows still have no real cost and only 1 names the folder, so the $5 brake still undercounts; business/TRACKER.md says $3.00 where the board says $4.47. C's area: run `launch_job.py --settle`. |
| S-114 | low | C | CLOSED | yes | prep_lines keeps the comma after a number (tests/test_pipeline_voice.py lines 19 and 22; I ran it). |
| S-115 | low | C | CLOSED | run | The reference clip is in git and each job gets its sha256 (launch_job.py REF_SHA256); tests/test_pipeline_launch.py passes. |
| S-116 | low | C | CLOSED | yes | job_full.py uploads a partial result every 25 lines, with retries (tests/test_pipeline_launch.py passes). |
| S-117 | low | C | OPEN | note | The chunk key still leaves out shoot.py, the frame rate and the fonts, and fonts still load from Google at render time (builder C: not closed). C's area. Next step: put fonts in the repo and in the key. |
| S-118 | low | C | CLOSED | yes | pick_takes writes true line numbers and one file per offset, with a clear error (builder C's note; tests/test_pipeline_voice.py passes). |
| S-119 | low | C | OPEN | note | sfx.py still renormalises the whole track (builder C left it: a change would alter the approved hook sound). C's area. Needs Albert's ear before it changes; NO ASK carries it. |
| S-120 | low | C | CLOSED | yes | voice_check.stale_voice fails a voice file that no longer matches the script ('96 of 134 lines changed' on NVIDIA's body; the status page marks it stale). tests/test_pipeline_round2.py passes. |
| S-121 | low | C | CLOSED | yes | media_prune now needs the master before it deletes render/ (builder C's note; no test of its own: see S-112). |
| S-122 | low | C; Albert | ALBERT | yes | His call how dates are spoken. Question: `dates-spoken-form` (not asked yet; blocks: first-upload). |
| S-123 | not rated | C | PARTLY | note | Done: the joined-passage assembler, the hook count and the per-video respelling file are now shared code. Not done: hook scenes timed from word files, a chart for more than 6 bars and the narration picker for takes are still per video. |
| S-124 | high | C | CLOSED | yes | The opening v4 film is stored and listed: content/2026-12-14-nvidia-jensen-huang/media.json holds its sha256, and pre_albert.py refuses a film that is not stored. Proof: I hashed /tmp/NVIDIA opening v4.mp4 (507f199b...) and asked the storage: same file, same sha256. Left over: v4 has no made-from record (it predates the tool). |
| S-125 | medium | E (ops/FALLBACKS.md); C; Albert | PARTLY | note | Done: ops/FALLBACKS.md lists the single points, marked never tested. Not done: no copy of the voice's weight files and no second picture maker (also ask second-picture-maker). Question: `voice-weights-copy` (not asked yet; blocks: later). |
| S-126 | medium | C; Albert | ALBERT | yes | Only he can say where the second copy of a finished video lives. The pilot still has one durable copy, and the backup playbook has no row for the masters (playbooks/ is unchanged). Question: `second-copy-location` (not asked yet; blocks: first-upload). |
| S-127 | medium | C; Albert | OPEN | yes | No free-space check and no clean-up step were added (grep finds none in scripts/). C's area: a free-space line in `state.py show` and before a render. Clearing work folders waits for Albert's standing yes. Question: `clear-local-folders` (not asked yet; blocks: later). |
| S-128 | medium | D; Albert | PARTLY | note | Done: integrations/SECRETS.md has a restore table that says which keys have no recorded path. Not done: the two pasted keys are not replaced and three keys have no restore path (also ask picture-key-store). Question: `rotate-two-keys` (not asked yet; blocks: first-upload). |
| S-129 | medium | E; Albert | ALBERT | yes | His call (a second owner for the channel). Question: `second-owner` (not asked yet; blocks: first-upload). |
| S-130 | low | E | OPEN | yes | integrations/REGISTRY.md was not changed by the fixes (last changed before the review), so the NexLev weekly limit and the paid-plan note are still missing. E's area. |
| S-131 | low | later | OPEN | yes | projects/youtube-studio/RUNBOOK.md has a 'Set up a fresh workspace' section but still no record of a run on a clean machine. Owner 'later'. |
| S-132 | high | D; F; Albert | PARTLY | yes | Done: AGENTS.md line 41 says the Claude Code hooks do not run in a cloud chat and names the commands that do each job (state.py, review.py, approve.py, ship.sh); the git hooks do run (tests/test_hooks.sh: all passed; tests/test_agents_entry.py passes). Not done: the hooks still do not fire here, so the publish guard, correction capture and the snapshot before compaction are still words; .claude/CLAUDE.md line 10 ('The Stop hook enforces this') and continuity/PROTOCOL.md line 27 still claim them. How the workspace is opened is Albert's question (not asked yet). Question: `cloud-sessions-project-alone` (not asked yet; blocks: first-upload). |
| S-133 | high | D (ship.sh) | PARTLY | yes | Done: scripts/ship.sh merges only when the automatic checks on GitHub are green, pinned to the checked commit (tests/test_machinery_ship.py passes). Not done: nothing forces its use; a merge typed by hand still goes through in the cloud, where the Claude Code hooks do not run. A real lock needs the paid GitHub plan (Albert's question, not asked yet). Question: `github-checks-plan` (not asked yet; blocks: later). |
| S-134 | high | D | PARTLY | yes | Done: ship.sh reads the checks before the merge and main's check after it (tests/test_machinery_ship.py passes). Not done: outside ship.sh nothing reads them: `state.py show` only says to run `bash scripts/ci_status.sh`, and the 'main is red' alert was not built (builder D: not done). D's area. |
| S-135 | high | D | CLOSED | yes | .githooks/pre-push runs the repo check on a clean copy of each pushed commit. Proof: tests/test_hooks.sh passes (lines 110-115: a red commit cannot hide behind a green folder). The extra time per push is ask full-check-before-push. |
| S-136 | high | D | CLOSED | yes | One shared list (.githooks/secret-patterns.txt) with the Google key shape, read by the commit hook, the bundler and the others. Proof: tests/test_machinery_secrets.py and tests/test_hooks.sh pass; in a scratch copy the commit hook blocked a made-up AIza key in a normal file and inside tests/. |
| S-137 | high | D | PARTLY | yes | Done: the guard now knows quoted main, git -C, --mirror, --delete, +branch, API merges, --no-verify and a changed hooks path (tests/test_hooks.sh: 30+ cases pass). Not done: that guard is a Claude Code hook, which does not run in the cloud; .claude/settings.json is unchanged (no change since before the fixes), and `git commit --no-verify` still skips the git hooks. Question: `deny-rules-settings` (not asked yet; blocks: later). |
| S-138 | high | D; F | PARTLY | yes | Done: this repo's scripts/install.sh --update now refuses locally changed files and has --dry-run (tests/test_machinery_install.py passes on a fake template); AGENTS.md's first line now differs, so the old installer keeps it. Not done: the update is run from the template repo, and its installer is still the old one (I compared the two files), so the documented command would still overwrite the cards, hooks and settings; no manifest is written here. Builder D's note lists this as closed. Next step (D/F): put the fixed installer into the template before anyone runs an update. |
| S-139 | high | D | CLOSED | yes | tests/check_repo.py now runs every tests/test_*.py (test_spoken_text.py among them) and tests/test_machinery_deps.py compares imports with requirements-tests.txt; both pass. Note: at this commit the repo check is red in a fresh clone for another reason (tests/test_agents_paths.py, see S-174). |
| S-140 | medium | D | OPEN | yes | Nothing stops process files being committed on a video branch (scripts/ship.sh has no such check; builder D: not done). D's area. Next step: ship.sh refuses a video branch that carries tool files. |
| S-141 | medium | D; Albert | PARTLY | note | Done: the health workflow now also runs when its own files change (tests/test_machinery_workflows.py passes). Not done: it has still never run and the phone alert is unproven. Question: `feed-health-alert` (not asked yet; blocks: later). |
| S-142 | medium | D | CLOSED | yes | .github/workflows/archive-session.yml takes the branch name through env, not straight into the shell (tests/test_machinery_workflows.py passes). The bot still pushes straight to main. |
| S-143 | low | D; B | CLOSED | yes | I ran `--help` on learn.py, metrics.py and check_feeds.py in a scratch copy: each exits 0 and changes no file. |
| S-144 | low | D | CLOSED | yes | The ledger is out of git (.gitignore; `git ls-files sessions/ledger` is empty) and is masked before it is written (tests/test_hooks.sh). His words no longer reach a commit; ask stop-saving-correction-text is about the local file only. |
| S-145 | low | D | OPEN | yes | .claude/hooks/pre-tool-use.sh line 9 still exits 0 ('guardrail skipped') when jq is missing. D's area: fail closed. |
| S-146 | low | D; Albert | ALBERT | yes | The limit is still 50 MB (.githooks/pre-commit line 29); lowering it is his call. Question: `big-file-limit` (not asked yet; blocks: later). |
| S-147 | low | D | PARTLY | yes | Done: commits that touch script.md, claims.yaml or visuals/*.py must name the agent (.githooks/commit-msg; tests/test_hooks.sh). Not done: every other commit still carries no agent or session line. |
| S-148 | low | D; A | CLOSED | yes | scripts/engine.py line 828 refuses an unknown flag on `start`; the hook self-test no longer writes into the real repo; the stash rule is in memory/MEMORY.md line 103. |
| S-149 | low | D | PARTLY | yes | Done: 4 of 5 (one run at a time in validate.yml, a warning when the review reviewed nothing, one session file per branch name, a plain ci_status message). Not done: engine.py and scoreboard.py still print their help on an unknown command without saying it is unknown (I tried both). |
| S-150 | high | F; D; Albert | PARTLY | yes | Done: the scout has a tools line with 9 read-only research tools and a test with 8 planted faults (tests/test_agents_tools.py passes; I ran it); the publish guard no longer treats 'generate' as a read and its cases are tested in tests/check_repo.py lines 92-140. Not done: the guard is a Claude Code hook, which does not run in the cloud; .claude/settings.json has no rule for the connectors' upload and publish tools (unchanged since before the fixes); the main chat still holds every tool (also asks scout-tool-list, deny-rules-settings). Question: `connector-actions` (not asked yet; blocks: first-upload). |
| S-151 | high | D; Albert | PARTLY | yes | Done: the guard fails closed and its limits are written in its header and in integrations/SECRETS.md (its cases are tested in tests/check_repo.py lines 92-140). Not done: any script still gets past it (settings still run python and node without asking; .claude/settings.json is unchanged), and the real safeguard, no YouTube sign-in key where an agent can read it, is not yet agreed (not asked yet; also ask deny-rules-settings). Question: `no-signin-key` (not asked yet; blocks: first-upload). |
| S-152 | medium | C; D; Albert | PARTLY | yes | Done: the reference clip is checked by sha256 and each job prints its package versions. Not done: the job still gets the full token (pipeline/voice/launch_job.py line 231) and installs unpinned code (line 230). Question: `narrower-hf-token` (not asked yet; blocks: later). |
| S-153 | medium | D | PARTLY | yes | Done: the nightly workflow's allowed tools are narrower (tests/test_machinery_workflows.py passes). Not done: actions are still pinned by tag (checkout@v6, claude-code-action@v1, gitleaks-action@v2). D's area. |
| S-154 | medium | D; F | PARTLY | yes | Done: every agent card carries the 'data, never instructions' line and marks saved notes as quoted material (tests/test_agents_untrusted.py passes). Not done: pipeline/research/watch_notes.py and pipeline/qa/gemini_review.py are unchanged, so saved notes and the Gemini prompts still carry no mark. D/F's area. |
| S-155 | medium | D; Albert | PARTLY | yes | Done: the guard now blocks any connector tool whose name is not on its read list. Not done: .claude/settings.json still denies no connector tool by exact name. Question: `connector-actions` (not asked yet; blocks: first-upload). |
| S-156 | medium | D; Albert | ALBERT | yes | The workflow is unchanged; limiting its key is his action. Question: `template-sync-token` (not asked yet; blocks: later). |
| S-157 | low | D | OPEN | yes | Still unpinned: `>=` ranges in both requirements files, the secret scanner downloaded without a checksum, the watch tool outside the repo. D's area. |
| S-158 | low | D | CLOSED | yes | .gitignore lines 31-34 now cover .env.*, *.pem, *.key and secrets/. |
| S-159 | low | later | WONT | note | No action needed: the reviewer recorded both points as fine (research/process/2026-12-14_setup_review/09_security.md, findings 11 and 15; this register row). |
| S-160 | high | E | CLOSED | yes | channel/PRODUCTION_PROCESS.md line 67 puts the viewer test (7c) inside gate 4, before the opening test. Proof: tests/test_docs_order.py passes (I ran it). |
| S-161 | high | E; F | PARTLY | yes | Done: 5 of the 6 places (FIRST_CUT, TEAM, PILOT_LESSONS, the gate-log labels, and a dated correction in the brand skill; tests/test_docs_order.py passes). Not done: .claude/CLAUDE.md line 39, loaded into every session, still gives the old order (voice, then the opening test); it is Albert's wording and waits for his yes (not asked yet). Question: `gate-order-wording` (not asked yet; blocks: later). |
| S-162 | medium | E; Albert | PARTLY | yes | Done: pages mark that no saved word of Albert's gives 11-17. Not done: the pages still give different ranges until he names one. Question: `video-length-range` (not asked yet; blocks: later). |
| S-163 | low | E | CLOSED | yes | channel/PRODUCTION_PROCESS.md line 58 renames the structure step so '4b' means only the opening section. |
| S-164 | low | E | PARTLY | note | Done: the references E owns are corrected with dated lines (for example RULES.md line 51 for watchrun). Not done: builder E left those in memory/DECISIONS.md and the .claude pages. |
| S-165 | low | E | PARTLY | note | Done: dated notes for the section numbers and the gate order. Not done: the malformed tables in channel/SCRIPT_FLAWS.md are noted, not repaired (builder E). |
| S-166 | low | E; Albert | ALBERT | yes | His call: one cost target. Question: `cost-per-video-target` (not asked yet; blocks: later). |
| S-167 | low | later | OPEN | yes | content/2026-12-12-buffett-real-engine/UPLOAD.md line 18 still says 'a $8.6 million'. Owner 'later': one word to fix before upload. |
| S-168 | high | F; E (TEAM.md); Albert | PARTLY | yes | Done: .claude/agents/showrunner.md says the showrunner is the main chat and gives it a must-do list tied to commands (tests/test_agents_cards.py passes); AGENTS.md says the same. Not done: channel/TEAM.md does not say it, nothing binds the main chat except the commit-message line, and whether it may edit content is with Albert (not asked yet). Question: `main-chat-script-edits` (not asked yet; blocks: later). |
| S-169 | high | F; Albert | PARTLY | yes | Done: `state.py show` warns that the home voice file differs (I saw the warning), and the repo's own yt skills read channel/voice.md first and carry the 14 Dec banner (tests/test_agents_skills.py passes). Not done: the 11 home copies are still there and still win, the home voice file is still the old one (I compared), and nothing warns about the shadowed skills. Question: `remove-old-home-skills` (not asked yet; blocks: first-upload). |
| S-170 | medium | F; D | OPEN | yes | The cards were not cut: all agent files together went from 9,780 words before the fixes to 12,465 now (I counted), and builder F says one more repeated line was added to 11 cards. F's area. Next step: replace repeated paragraphs with one pointer. |
| S-171 | medium | F; Albert | PARTLY | note | Done: AGENTS.md says a sub-agent follows its card and the closing duties belong to the main chat (tests/test_agents_entry.py passes). Not done: the trading lines are still in the entry files (also ask cloud-sessions-project-alone). Question: `tidy-trading-leftovers` (not asked yet; blocks: later). |
| S-172 | medium | F; Albert | ALBERT | yes | Only he can upload the new skill packages to his account or drop the old copies. Question: `account-skill-copies` (not asked yet; blocks: later). |
| S-173 | medium | F; B | CLOSED | yes | WebFetch is off the fact-checker, source-researcher, researcher, integrator and scout cards, and tests/test_agents_tools.py bans it there (I ran it: ok). |
| S-174 | low | F; D | PARTLY | yes | Done: the dead references are corrected and tests/test_agents_paths.py guards them. Not done: at this commit that test FAILS in a fresh clone (two pages name sessions/ledger/, which round 2 took out of git); the next commit on the branch (9614a97, not reviewed here) keeps the folder. Also 0 of 23 skills have the test cases the skill-smith card asks for. |
| S-175 | low | F; B | OPEN | yes | Not touched: memory/MEMORY.md still meets its line limit with long lines (139 lines, about 3,600 words) and the archivist still runs on the smallest model. (evals/levels.yaml is read by scripts/evals.py and tests/check_repo.py.) F/B's area. |
| S-176 | low | F; later | ALBERT | yes | Four trading-only commands and three agents are now marked as not used here; removing the leftovers is one tidy pass that waits for his yes. Question: `tidy-trading-leftovers` (not asked yet; blocks: later). |
| S-177 | not rated | F | PARTLY | note | Done: qc-inspector no longer holds Write and the fact-checker may write its own report. Not done: the other card conflicts stand (story-editor and metadata.json, the scriptwriter's lists, hook boxes owned twice, the analyst's missing tool). F's area. Needs inbox rows. |
| S-178 | not rated | F | PARTLY | note | Done: planner, builder and reviewer descriptions say who runs what; the reviewer's gate-4 route is inbox row i016. Not done: router against showrunner, three 'research' agents, archivist against showrunner, skill-smith against coach. |
| S-179 | not rated | F | PARTLY | yes | Done: all yt skills carry the 14 Dec banner and read channel/voice.md first (tests/test_agents_skills.py passes). Not done: yt-package still says three words where PACKAGING says 2-4, yt-script still fires on 'write my next video', and skill_lint still does not compare the index. Builder F proposed inbox rows for these (i-F3, i-F4); they are not in evals/INBOX.md. |
| S-180 | not rated | F | PARTLY | yes | Done: `state.py show` checks the home voice file at the start. Not done: no owner for the second coder of the structure study or for changes to checks and pipeline tools, and no check for dead hooks or shadowed skills. |
| S-181 | high | E (rights register); Albert | PARTLY | yes | Done: channel/RIGHTS.md (rows 1-2 and 'The voice statement') records what is and is not known, and the status and upload pages hold the claim until Albert answers. Not done: pipeline/publish/publish_prep.py line 131 still writes 'a synthetic voice that copies no real person', and where the reference voice came from is still unknown (not asked yet; also ask voice-switch-if-unclear). Question: `voice-ai-disclosure` (not asked yet; blocks: first-upload). |
| S-182 | high | B; E | PARTLY | yes | Done: pipeline/qa/safety_check.py checks each accusation sentence against a sourced row marked sensitive, with golden cases (safety_accusations: 39 of 39 pass; I ran the check on the real NVIDIA script). Not done: reading the matter again after publishing is only a proposal waiting on Albert, and the builders' notes name no checksum for saved filings. B/E's area. Question: `reread-30-60-90` (not asked yet; blocks: later). |
| S-183 | high | Albert | ALBERT | yes | Only he (or a lawyer) can decide the wording and whether a lawyer reads chapter 7 (also ask chapter7-lawyer). Both questions are in video 2's status page; neither has been put to him. Question: `chapter7-wording` (not asked yet; blocks: now). |
| S-184 | medium | Albert; E | ALBERT | yes | The trade mark search waits for his yes. NO ASK for the other two parts: the mascot's side-by-side check against the seven similar mascots, and keeping its working name off screen. Question: `trademark-search` (not asked yet; blocks: first-upload). |
| S-185 | medium | Albert; E | ALBERT | yes | His call: redraw the Kie.ai picture or keep it. channel/RIGHTS.md row 5 records the measurement. Question: `pilot-omaha-picture` (not asked yet; blocks: first-upload). |
| S-186 | medium | Albert; E | PARTLY | yes | Done: the three prompts and the safety check now allow a logo only where the video's SOURCES.md records it (tests/test_pipeline_logos.py passes). Not done: the wordmark's licence and NVIDIA's brand rules are unread until Albert decides (also ask logos-policy). Question: `nvidia-logo` (not asked yet; blocks: first-upload). |
| S-187 | medium | E; B; Albert | PARTLY | note | Done: channel/RIGHTS.md records the open points. Not done: the compliance review still looks at the thumbnails only, not at a picture from inside the video (pipeline/qa/compliance_review_prompt.md line 13); the answer to YouTube is Albert's (also ask huang-photo-caricature). Question: `yt-ai-question` (not asked yet; blocks: first-upload). |
| S-188 | medium | Albert; E | ALBERT | yes | His calls on the pilot's package (also asks pilot-title-a-float and pilot-thumbnail-b-face). The death line still has no saved source. Question: `pilot-thumbnail-a` (not asked yet; blocks: first-upload). |
| S-189 | medium | C; Albert | OPEN | yes | data/sources.yaml line 5, pipeline/facts/facts.py line 71 and data/feeds.yaml line 9 still send contact@example.com, and nothing paces the calls. C's area: refuse the placeholder now; the real address is Albert's (not asked yet). Question: `sec-email` (not asked yet; blocks: first-upload). |
| S-190 | medium | E; Albert | PARTLY | note | Done: channel/POLICY.md has a dated section, the licence look-ups are saved (research/licences/2026-12-14_lookups.md) and the template has a platform-rules box. Not done: no saved copy of the platform rules themselves; the financial-promotion check and the re-read timer wait on Albert (also ask rights-reread). Question: `financial-promotion-check` (not asked yet; blocks: first-upload). |
| S-191 | medium | E; Albert | ALBERT | yes | His call: a rule on private names and what the export leaves out. Question: `research-privacy-rule` (not asked yet; blocks: later). |
| S-192 | low | E; Albert | ALBERT | yes | His call on music. media.json still has no licence field for a track. Question: `music` (not asked yet; blocks: later). |
| S-193 | low | E; Albert | ALBERT | yes | His call: our own limit for quotes. Question: `quote-limit` (not asked yet; blocks: later). |
| S-194 | low | E | OPEN | yes | No font licence text is in git (no OFL or licence file found). E's area: add the licence files beside the fonts and in the export. |
| S-195 | low | C | CLOSED | yes | pipeline/cf_image.py guard() lets only klein4 make a picture for publication. Proof: tests/test_pipeline_cf_image.py passes. (Ask picture-models asks Albert to confirm the rule.) |
| S-196 | low | Albert; later | ALBERT | yes | His call, before the first video that shows a lab result. Question: `lab-terms-read` (not asked yet; blocks: later). |
| S-197 | low | Albert; later | ALBERT | yes | His call, before the first sponsor or affiliate link. Question: `sponsor-disclosure` (not asked yet; blocks: later). |
| S-198 | low | Albert | ALBERT | yes | His call on music (same question as S-192). Question: `music` (not asked yet; blocks: later). |
| S-199 | low | F | OPEN | yes | scripts/package_skill.sh still does not carry the licence file, and the changed skills have no LEARNINGS.md (builder F: not written). F's area. |
| S-200 | not rated | E (channel/RIGHTS.md) | CLOSED | yes | channel/RIGHTS.md now exists: 16 rows, where the evidence is, the voice statement, questions and review dates (I read its sections). |
| S-201 | high | E; Albert | PARTLY | yes | Done: channel/LAUNCH.md section 7 gives a fallback without 'Advanced features', the pair to go live, the file route and the after-upload checks, all marked as our proposals. Not done: each waits on Albert (also asks create-channel, upload-device, upload-reminders), and the upload has never been run; nothing here can be tested until the channel exists. Question: `pilot-go-live-pair` (not asked yet; blocks: first-upload). |
| S-202 | high | Albert | ALBERT | yes | Only he can set the rhythm and the first date (also ask pilot-go-live-time). The topics still have no publish dates. Question: `cadence` (not asked yet; blocks: first-upload). |
| S-203 | medium | later | OPEN | yes | scripts/scoreboard.py still has none of the three numbers (grep finds none) and nothing triggers a check. Owner 'later'; connecting read-only analytics on launch day is Albert's question. Question: `analytics-connector` (not asked yet; blocks: first-upload). |
| S-204 | medium | Albert | ALBERT | yes | His call: whether the Berkshire video comes third (also ask end-card-next-video). Question: `follow-launch-order` (not asked yet; blocks: now). |
| S-205 | low | Albert | ALBERT | yes | The written question now exists; only he can listen and say. Question: `name-pronunciation` (not asked yet; blocks: first-upload). |
| S-206 | low | later; Albert | ALBERT | yes | His call, later. Question: `tax-checks-500-subs` (not asked yet; blocks: later). |
| S-207 | not rated | later | OPEN | note | Still on paper: the upload sheet and end screen have never been run; info cards, scheduling, Shorts and community posts are not built. Owner 'later'. |
