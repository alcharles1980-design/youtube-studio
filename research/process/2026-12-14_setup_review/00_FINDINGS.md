# 00 Findings: the eleven reviews of youtube-studio merged into one register

Merged on 14 Dec 2026 (US Eastern) from reports 01 to 11 in `/tmp/setup_review/`. All were written against commit `16f6db0` (branch `process/setup-review`). Nothing here is new: every row points at the reviewers' own findings.

How to read it:
- **Evidence** gives the report number and the reviewer's own finding id. Reports 02, 03, 05, 06, 07 and 09 number their findings, written here as `#n`. Reports 04 and 10 both use F-ids, so the report number always comes first. `§` or a section name means the point is in the report's text with no id of its own.
- **Severity** is the highest any reviewer gave; where reviewers differ, or one gave a range, the cell says so. `not rated` = the reviewer gave no severity.
- **Label** is the reviewers' own (REAL / cosmetic / safe-but-noted); `not labelled` = from a report's text, with no label given.
- **Owner**: the first letter is the builder whose files hold the fix (A to F as in the brief); `Albert` = only he can act; `later` = nobody's files tonight.

## Verdict

1. **Fix first; no rebuild needed.** The making side is real. What fails is enforcement, hand-kept state, and the path to Albert and to another AI.
2. **Strong:** the facts work (a sourced ledger, saved filings, fresh fact reviews that caught real errors); the engine that reads the status boxes; version stamps, contract checks, `pre_albert` and 180 golden cases; a finished, approved pilot made for about $2.40 and stored; no secret anywhere in the history; Albert's notes written down the same day.
3. **Weak:** nothing actually stops a wrong step; the state pages were 15 to 20 hours stale; the engine is at STOP by its own new rule; the shipping side is paper (no channel, no date, the first upload cannot run as written); a handoff to another AI fails in both directions; the team learns only while pushed; the rights paper trail is thin (voice, name, logo).
4. **Root cause 1: rules live in words.** Enforcement sits in documents and in Claude Code hooks that do not fire in the cloud workspace; local guards can be skipped and several tools pass on failure (S-132, S-133, S-135, S-002, S-109).
5. **Root cause 2: state and copies are kept by hand.** Session file, STATE, board, gate log, reviewers' reports, costs and Albert's approvals are typed by a person or a model, and the same rule, owner map or flaw sits in 5 to 20 places, so they go stale and contradict each other (S-019, S-054, S-065, S-013, S-170).
6. **Root cause 3: the path to and from Albert is unmanaged.** About 30 asks in twelve places, his approvals not recorded in one form, 11 idle hours waiting for him while body work ran ahead of his opening approval, and the process changed under a live video (S-003, S-001, S-004, S-005, S-012).
7. **Already fixed tonight:** the red check on GitHub (change request 106; S-139) and one clock in US Eastern (`scripts/clock.py`; S-031, its callers still to be wired).
8. **Scale:** 207 distinct findings from 249 reviewer finding ids: 50 high, 84 medium, 62 low, 11 not rated; 54 were found by two or more reviews; 60 need a word from Albert (`00_ALBERT.md`).

## Top 25, ranked by damage to the goal (ships good videos, learns, can be handed to another AI)

| # | id | Severity | The finding in plain words | Found by |
|---|---|---|---|---|
| 1 | S-132 | high | The Claude Code hooks do not fire in the cloud workspace, so the publish guard, the retro gate, correction capture and the snapshot before compaction are words only. | 03, 04, 06, 11 |
| 2 | S-001 | high | The engine is at STOP by its own new rule (the pilot's old approval wording): `next` says WAIT, `start` refuses, and the repo check stays green (S-002). | 02, 04, 05, 08, 11 |
| 3 | S-003 | high | There is no single page of what only Albert can do: about 30 asks in twelve places, two of them stale. | 08, 11 |
| 4 | S-019 | high | The session file for video 2 was 15 hours stale and contradicts itself, so a newcomer gets the current task wrong (also S-020, S-021, S-025). | 01, 08, 11 |
| 5 | S-133 | high | Change requests were merged into main on a red check, or before the check had started; nothing stops it. | 06, 09, 11 |
| 6 | S-005 | high | Body voice and four rounds of body pictures were made before the script gate closed and before Albert approved the opening; most of it is now stale. | 08, 11 |
| 7 | S-124 | high | The opening Albert is judging exists only in `/tmp`; a workspace reset loses it. | 01, 08, 11 |
| 8 | S-150 | high | Publishing and paid tools are protected by prose only, and the scout holds every connected tool (the guard itself can be bypassed: S-151). | 04 (09 for S-151) |
| 9 | S-054 | high | Reviewers' reports are retyped by the showrunner, some condensed, several never saved. | 04, 11 |
| 10 | S-053 | high | Cold reviews were launched without the tool outputs their prompt requires, and the prompts contradict themselves. | 03, 07, 11 |
| 11 | S-057 | high | The fresh picture reviews never had the hook in their stills; the opening got the least checking and three of four came back from Albert. | 11 |
| 12 | S-058 | high | The "too fast" check (P27) does not catch the case Albert complained about. | 03, 07 |
| 13 | S-035 | high | The handoff bundle leaves out the state of the work (and the page every agent reads first: S-036). | 01, 02, 04 |
| 14 | S-037 | high | There is no safe way for another AI's work to come back in (and its retro line lands in memory as a correction from Albert: S-038). | 02 |
| 15 | S-085 | high | `learn.py` cannot see a repeated correction unless the wording is identical. | 03 |
| 16 | S-086 | high | Three pilot lessons held by words only came back on video 2, and nothing counts them. | 03 |
| 17 | S-004 | high | The machine waits when Albert is away: about 11 idle hours on 14 Dec. | 08, 11 |
| 18 | S-135 | high | The push hook does not run the repo check, although four files say it does. | 06, 11 |
| 19 | S-007 | high | The three-round limit on the script gate is counted by no tool, and an agent closed the gate itself. | 04, 07, 11 |
| 20 | S-168 | high | The showrunner cannot work as written: the main chat acts as showrunner, bound by nothing, and edited the script itself (S-006). | 04 (11 for S-006) |
| 21 | S-181 | high | The channel voice's rights and origin are not evidenced, yet YouTube is told it "copies no real person". | 09, 10 |
| 22 | S-201 | high | The first upload cannot run as written. | 08 |
| 23 | S-096 | high | A wrong hook count builds a wrong body with no error (with S-097 to S-099, the faults that wait for video 3). | 05 |
| 24 | S-169 | high | Old copies of the yt skills and a stale voice note in the home folder win over the repo's. | 04 |
| 25 | S-138 | high | One documented command, the template update, would overwrite the channel's entry files. | 04 |

## The full register

| id | Severity | Label | Area | The finding in one sentence | Evidence | Owner | Albert decides |
|---|---|---|---|---|---|---|---|
| S-001 | high (02, 05: medium) | REAL | Engine and Albert | The engine is stopped by its own new rule: the pilot's 13 Dec opening approval is not in the one written form added at 22:29 on 14 Dec, so `engine.py check` prints 1 STOP, `next` answers WAIT and `start` refuses; neither the board nor the bundle shows the STOP. | 02 #5; 04 F3; 05 #27; 08 G3; 11 K8 | A; E (pilot status.md); Albert | yes (02, 05, 08, 11) / no (04) |
| S-002 | high | REAL | Engine and Albert | The repo check's guard is disconnected: `tests/check_repo.py:65` still looks for "approval ticked with no date", which the engine no longer prints, so a ticked approval without Albert's words passes and the check is green with a STOP on. | 04 F3; 11 N3 | D; A (brake codes) | no |
| S-003 | high (11: medium) | REAL | Engine and Albert | There is no single page of what only Albert can do: about 30 open asks sit in at least twelve places (two of them stale), the board shows five, two questions exist only in the stale session file, and at 07:38 he was asked four things at once. | 08 G1; 11 N16 | A (ops/asks.yaml) | no |
| S-004 | high | REAL (08) / not labelled (11) | Engine and Albert | The machine waits when Albert is away: `start_without_asking` is false although the launch order is his, the engine stops at the first box that is his so independent work is never offered, and no commit was made for 11 h 16 min (08) / 11 h 14 min (11) on 14 Dec. | 08 G4; 11 §7.1-7.2 | Albert; A (a "needs" field on boxes) | yes |
| S-005 | high | REAL (11) / not labelled (08) | Engine and Albert | Body voice (about $1.20) and four rounds of body pictures were made with gate 4 open, draft 4b never fact-reviewed and the opening not yet approved; 94 of 139 voiced lines (68%) no longer match the script and 41% of the picture plan was rewritten. | 08 §2; 11 K9 | C (job launcher stage guard) | no |
| S-006 | high | REAL | Engine and Albert | The showrunner (the main chat) changed content itself at least 8 times (6 commits to `script.md`), against its own card; two of its edits became fact errors. | 11 N8 | D (commit guard); F | no |
| S-007 | high (11: medium; 04: low to medium) | REAL | Engine and Albert | Gate 4's "at most three rounds, then Albert decides" is counted by no tool: video 2 had 3 failed rounds and then 4 more scorecards, the question was parked "for Albert" at 06:03 and never put to him, and an agent closed the box with `[~]` and its own reason, which `contract_check` accepts. | 04 F17; 07 #3; 11 N9 | B | yes (07) / no (04, 11) |
| S-008 | medium | REAL | Engine and Albert | No owner and no tool records Albert's approval: every card says "never tick it", the written form is explained only in the template header and `pipeline/qa/README.md:34`, and `ENGINE.md:122` still gives the old rule. | 04 F16 | B (approve.py) | no |
| S-009 | medium (02, 07: low) | REAL | Engine and Albert | Video 2's status page has two open "Albert approved the opening" boxes (4b for v4; the old section 8, which 01 calls §9, for v1), so one yes needs two ticks and the engine lists the opening twice (see also S-003). | 01 R11; 02 #17; 07 #18 | E | no |
| S-010 | medium | REAL | Engine and Albert | New binding gates were made on 14 Dec under an exception the orchestrator wrote into the change rule itself ("binding the day it is added"), and DECISIONS.md has no row for it, the opening-first order, the one written form for Albert's word, `pre_albert`, the joined-voice trial (V13) or the reworded promise 3. | 01 R10; 11 N15 | A (DECISIONS.md); E; Albert | yes |
| S-011 | medium | safe-but-noted | Engine and Albert | The viewer test's target was changed to make it pass: the brief's third promise failed at 06:08 and again at 22:11 and was then reworded (done openly; the reviewer had offered it as an option). | 11 N14 | Albert | yes |
| S-012 | medium | REAL | Engine and Albert | The process changed while a video was in it: four process commits landed between 21:06 and 22:35 on 14 Dec with video 2 between its script review and its opening approval. | 08 G6 | Albert; E | yes |
| S-013 | medium | REAL (04) / not labelled (07) | Engine and Albert | The stage-to-owner map and the gate order are kept in about ten places (04) / twelve sources (07) and have drifted; no one place gives, per stage, the agent, inputs, brief, outputs, checks and approver. | 04 F13, §9; 07 §4 | E; F; A | no |
| S-014 | medium (07: low) | REAL (08) / safe-but-noted (07) | Engine and Albert | Albert's touches per video are about 13, not "five": 08 counts 9 boxes of his in the template plus numbers three times and the A/B result; 07 counts 8 bold Albert boxes plus the round-3 decision and V13; most are by hand on a phone and his minutes are not measured. | 07 #20; 08 G7 | E; Albert | yes (08) / no (07) |
| S-015 | medium | REAL | Engine and Albert | Our readings are shown as Albert's words (2.5 s for a number picture, "a fast montage", joined passages that are still on trial, "11-17" minutes), and his v3 note is cut after "the rest is good" with no ellipsis in four pages. | 07 #13 | E | no |
| S-016 | low | REAL | Engine and Albert | The engine names one owner per section, not per box: all 4b boxes go to the render-engineer (two are voice, one pictures, two the showrunner's), the viewer test goes to the cold-reviewer or fact-checker, and TEAM's roster has no viewer-test row (see also S-013). | 07 #17 | A; E (TEAM) | no |
| S-017 | low (04: low to medium) | REAL | Engine and Albert | Handoff notes are not checked or counted: video 2 has 12 notes, all from the script loop and averaging 1,827 words against a five-line template; none from pictures, voice, render or the builder. | 04 F17; 07 #23; 11 N24 | A | no |
| S-018 | low | cosmetic (11) / not labelled (04) | Engine and Albert | Live status pages are behind the template (video 2 lacks 6 boxes and keeps one the template dropped; the pilot lacks 23), and nobody owns repairing a live video when the template changes. | 04 §4 Jobs table; 11 N22 | E; A (sync-status) | no |
| S-019 | high (08: low) | REAL | State | Video 2's session file was last written at 07:38 ET, about 50 commits and 15 hours behind; it contradicts itself ("script is next" against "opening test v1"), lists blockers that are already answered and gives no command as the next step. | 01 R1; 08 S3; 11 K7 | A | no |
| S-020 | high | REAL | State | The video's "Now" line was wrong for 18 h 54 min across 18 commits to that file, and 21 boxes of sections 5-7 were never ticked while that work was done, so the board on main showed the wrong stage through the idle hours. | 11 N7 | A | no |
| S-021 | high | REAL (01) / not labelled (02) | State | No session file or state.json exists for `process/setup-review` and no state.json for the video branch, so the protocol's own "handoff complete" list fails on items 1, 2, 4 and 7; Albert's 14 Dec words behind this review are in no file. | 01 R4; 02 Steps 2-3 | A | no |
| S-022 | high | REAL | State | The stop gate passes on a retro alone: it never checks that the session file or state.json changed, so it was satisfied all day while the session file stayed stale. | 01 R2 | D | no |
| S-023 | high | REAL | State | `session.sh end` judges "updated in the last 60 min" and "retro in 30 min" by file modification time: 01 saw it pass a 15-hour-old file in a fresh clone; 06 says it fails 61 minutes after a save with no new work (and that a fresh clone fails it); the engine's drift warning, also by file time, can never fire in a fresh clone (06). | 01 R3; 06 #9 | A | no |
| S-024 | high | REAL | State | The end-of-session check (`scripts/session.sh end`) exists and was never run on 14 Dec; `/handover` is manual and nothing forces it. | 11 N6 | D (ship.sh runs it) | no |
| S-025 | high (01: medium; 08: low) | REAL | State | STATE.md was 20 hours behind: its Next step still says the engine asks which topic is video 2, and the session-start hook shows only its first 60 lines, so the Next step at line 123 is never shown. | 01 R6; 08 S3; 11 K7 | A | no |
| S-026 | medium (04: low) | REAL (01) / safe-but-noted (04) | State | `main.state.json` fails its own schema ('in_progress'), disagrees with `main.md` ("done"), points at a study that is not on main, and nothing validates state files. | 01 R7; 04 F20 | A; D (validation in check_repo) | no |
| S-027 | medium | REAL | State | A second live workstream is invisible from the main folder: the structure-study-A worktree (76 commits behind, unmerged, 3 uncommitted files) is listed by no hook or status command, and nobody recorded whether the study is still wanted after Albert's "We have enough research on structure to proceed". | 01 R8 | A; Albert | yes |
| S-028 | medium | REAL | State | The 08:10 UTC scheduled task is in neither `ops/SCHEDULES.md` nor the RUNBOOK ("none yet"), against the rule that an unlisted job does not officially exist. | 01 R9 | A | no |
| S-029 | medium | REAL | State | CHANGELOG, ROADMAP and RUNBOOK were last changed early on 14 Dec and say nothing of video 2, the process round, `pre_albert.py`, AGENT_STANDARDS or `pace_check`. | 01 R13 | A | no |
| S-030 | medium | REAL | State | The board is a generated file left to memory: 9 pushed commits had a stale board (10 failed runs) and 3 commits existed only to refresh it. | 11 N19 | D (commit hook); A | no |
| S-031 | medium (01, 03, 04, 11: low) | REAL (02, 06, 07, 11) / cosmetic (01, 03) / safe-but-noted (04) | State | Dates run on mixed clocks: work done on 14 Dec US Eastern is stamped 15 Dec in about 25 places, two rules switch on the hard date 2026-12-15, tools use the local date while logs and GitHub use UTC, and an approval box dated 15 Dec set a STOP at 23:08 ET. Partly fixed tonight: `scripts/clock.py` (one clock, US Eastern) exists, but nothing called it yet at review time. | 01 R16; 02 #13; 03 #16; 04 F20; 06 #9; 07 #12; 11 K11 | A; B; C; D (callers) | yes (06, 07, 11) / no (02) |
| S-032 | low | REAL | State | Local `main` and `origin/main` are stale (efc94a4 and ef186cc against f3af9a8 on the remote); session start neither fetches nor warns. | 01 R14 | A | no |
| S-033 | low | REAL | State | Every session start and end appends to the tracked ledger file, so the next `end` fails its own "nothing uncommitted" check. | 01 R15 | A; D | no |
| S-034 | low | safe-but-noted | State | `.agent-team.yaml` maps no session-start or session-end commands, so the engine's live answer (`check`, `next`) is never put in a newcomer's context. | 01 R20 | A | no |
| S-035 | high (01: medium) | REAL | Bundle | The handoff bundle leaves out the state of the work: no video status page and no `engine.py check` or `next` output; the stale session file is presented as the state, so the bundle-only reader got the current task right only by cross-reading. | 01 R12; 02 #1; 04 F7 | A | no |
| S-036 | high | REAL | Bundle | The bundle leaves out the page every agent reads first (AGENT_STANDARDS) and also the coach inbox, the stamp rules, `.claude/CLAUDE.md` and `main.state.json`, though AGENTS.md says it "contains all of the above"; no test checks what the bundle holds. | 02 #2 | A | no |
| S-037 | high | REAL | Bundle | There is no safe way back in from another AI: the prompt asks for a session block and a retro line but nothing for the work itself, and the only return steps are five generic lines in a playbook that nothing links to. | 02 #3 | A; F (/resume) | yes |
| S-038 | high | REAL | Bundle | One pasted retro line from an outside model put its words into MEMORY.md under "Corrections from Albert (auto)" and "Learnings (auto)", made a skill LEARNINGS file and an Urgent queue item, and set its own model, branch and date. | 02 #4 | B | no |
| S-039 | medium | REAL | Bundle | The bundle is 62,464 words (02, 04) / 62,466 (01) and 384 KB; 71% is standards text, what is true now is about 1,000 words, the instructions come last and POLICY.md is in twice, so a cut paste loses the important parts unnoticed. | 01 R12; 02 #7; 04 F7 | A | no |
| S-040 | medium | REAL | Bundle | The bundle depends on the checked-out branch and does not say so: built on main it has 0 lines about opening v4 or draft 5d and no warning that a video branch holds unmerged work. | 02 #6 | A | no |
| S-041 | medium | REAL (latent) | Bundle | `handoff.sh` skips a missing source and cuts long files with no mark, and an unknown or misspelt project name exits 0 with three project pages gone. | 02 #11 | A | no |
| S-042 | medium | REAL | Bundle | The take-over prompt's rules line is the template's trading line, it names no content rule and calls the bundle "the complete state"; the five handoff files are unchanged since 11 Dec. | 02 #9 | A | no |
| S-043 | medium | REAL | Bundle | The bundle's retro command breaks on an apostrophe, and "the human runs" it though Albert has no shell on a phone. | 02 #10 | B; A | no |
| S-044 | medium | REAL | Bundle | The pre-push self-test builds a bundle in the real repo root and then deletes HANDOFF_BUNDLE.md, and it asserts only the words "RULES" and "Decisions", which is why none of the bundle gaps fails a test. | 02 #12 | D | no |
| S-045 | medium | REAL | Bundle | The bundle's key scan is the narrowest of five in the repo: it missed 9 of 12 made-up key shapes and does not name the file on a hit. | 02 #14 | A; D (one shared list) | no |
| S-046 | medium (01: low) | cosmetic (01) / safe-but-noted (07) / not labelled (04, 08) | Bundle | The reading load is far above the "about 5 minutes" AGENTS.md promises: about 15,100 words, or 37,000 with the read-first cards (01); about 29,000 words over 13 pages before any stage (07); about 56,000 words on the pages AGENTS.md names (08); 13,800 to 29,200 words per specialist (04); pages Albert reads also carry jargon. | 01 R17; 04 §5; 07 #28; 08 Verdict | F; E | yes (07: archive) / no (01) |
| S-047 | low | REAL | Bundle | Bundle sections carry no dates and "Recent commits" no times, so the protocol's "most recent dated file wins" cannot be applied. | 02 #15 | A | no |
| S-048 | low | REAL | Bundle | Nothing tracked records that a bundle went out: when, at which commit, to which AI, or what return is expected. | 02 #21 | A; F | no |
| S-049 | low | safe-but-noted | Bundle | A bundle carries Albert's first name, the private repo and storage names, four artifact links, the note that two pasted keys are not yet rotated and his other projects' skill names; nobody is asked. | 02 #16 | A; Albert | yes |
| S-050 | low | safe-but-noted | Bundle | Building a bundle runs `learn.py`, which can change tracked files, with its output hidden. | 02 #20 | A | no |
| S-051 | low | safe-but-noted | Bundle | "Claude merges its own change requests into main" is written only in `.claude/CLAUDE.md`; AGENTS.md, which other AIs read, says never commit to main. | 01 R19 | F | no |
| S-052 | low | cosmetic | Bundle | All 21 pages in the bundle's loop are titled "Content standard…", the live board included. | 02 #19 | A | no |
| S-053 | high (03, 07: medium) | REAL | Reviews | Cold reviews went out without the `ai_tells` and `fact_diff` outputs the prompt requires (draft 5b, and the five before it): the prompt tells a reviewer with no shell to run them, says "four" stamp lines in one place and "five" in another, and lets the reviewer carry on after saying inputs are missing (inbox item i002 is not closed). | 03 #9; 07 #4; 11 K1 | B | no |
| S-054 | high | REAL (11) / not labelled (04) | Reviews | Reviewers' reports are retyped by the showrunner: 25 files "saved by the showrunner", 2 marked condensed, others condensed without saying so, and 3 outline reads, 4 reviews of the gate tools and the process audit's own report never saved. | 04 §8; 11 K5 | B | no |
| S-055 | high (04: medium to high) | REAL | Reviews | "Read-only reviewer" is a line in a file, not a property of a run: a reviewer launched read-only held Write, Edit and a shell, three of the four listed reviewer cards keep a shell, and the `reviewer` agent is in no read-only list. | 04 F8 | B; D | no |
| S-056 | high | REAL | Reviews | The 21:07 fact review of draft 5b covered changed lines only but was filed as the final-draft review; a full read 48 minutes later failed it ("for the first time" had been wrong since draft 3 and passed four fact reviews). | 11 N10 | B | no |
| S-057 | high | REAL | Reviews | The fresh picture reviews never had the hook in their stills, and the fourth round was closed by the showrunner's own look. | 11 N11 | B | no |
| S-058 | high (07: medium) | REAL | Reviews | The P27 check misses Albert's own case: `pace_check` only warns on changes 0.8 s apart or less lasting 3 s or more, so opening v3's number pictures about every 1.3 s pass, while the rule says a picture with a number holds about 2.5 s. | 03 #1; 07 #7 | C; B | no |
| S-059 | medium | REAL | Reviews | The writer's handoff note is addressed to the reviewers and carries the writer's reasoning, and a "cold" round (draft 5d) read the earlier scorecard before giving a new score. | 04 F9 | B; F | no |
| S-060 | medium | REAL | Reviews | Four kinds of review have no owner card, prompt or saved record (outline read, viewer test, pictures review, sweep), and thumbnails and titles are read for policy only, never for "would I click". | 04 F10 | B | no |
| S-061 | medium | REAL | Reviews | `contract_check --stage voice` passes with the cold review and viewer test stale (it checks only the fact review), so only `pre_albert.py` would catch it, after the voice job is paid for; the gate-4 waiver does not name the version it was given for. | 02 #8 | B | no |
| S-062 | medium | REAL | Reviews | Nothing checks that the pictures review and the compliance review read the current version: neither prompt asks for a stamp and `pre_albert` checks only the fact review, scorecard and viewer test. | 07 #6 | B | no |
| S-063 | medium | REAL | Reviews | Reviewers read moving or copied files: a full copy of the video folder from 06:11, stills made from an older script, a review launched with `lines.json` uncommitted, and commits made in the folder while eleven reviewers were reading. | 11 N21 | B | no |
| S-064 | medium | REAL | Reviews | Nothing tests the judges: all 180 golden cases test tools, 9 of 15 specialists have no case, and three cold rounds scored 80, 83, 83 before a sweep found 38 REAL. | 03 #20; 04 F19 | B | no |
| S-065 | medium | REAL | Reviews | The gate log is incomplete and partly wrong: drafts 5c and 5d, opening v4 and the tool-review rounds are missing; 4 of the 12 evening rows (5, 6, 8, 13) misstate round counts or verdicts and row 3 matches no recorded count; `builder` and `reviewer` cannot be logged. | 03 #12; 07 #11; 11 K6 | B | no |
| S-066 | medium (07: low) | REAL | Reviews | Openings v2 and v3 went to Albert on a pace gate that was not calibrated: a floor with no ceiling, the rule written two ways ("25+ in the first 45 s" and "25+ a minute"), and the approved pilot itself fails the new "no gap over 4 s" rule (`pace_check` says 6.2 s; BENCHMARK says "not measured"). | 07 #8; 11 N12 | C; E | yes (11: the band) |
| S-067 | medium | REAL | Reviews | The hold limit has six different values across pages and tools, and the pictures prompt contradicts itself on whether the reviewer may ask for more stills. | 07 #5 | E; B | no |
| S-068 | medium | REAL | Reviews | The list of `ai_tells` checks that must come back empty differs in six places. | 07 #14 | E | no |
| S-069 | medium | REAL | Reviews | The voice flaws (section D) have no fresh-agent review prompt; no tool gives a verdict on V5, V8, V9 or V13, and nothing checks R13's "speed-up at most 4%". | 07 #15 | C; B | no |
| S-070 | medium | REAL | Reviews | The F29 check ("same date twice") is narrow: only 1 of 4 paraphrase variants was flagged. | 03 #11 | B | no |
| S-071 | medium | REAL | Reviews | "Cut words still on screen" (inbox item i006, a repeat of pilot lesson 31) has no check: `contract_check` accepts an on-screen number that is in the script or the ledger and does not compare on-screen words at all. | 03 #10 | B | no |
| S-072 | medium | REAL | Reviews | N20 ("first" claims) is marked "pointer" in the inbox but no pointer exists in any agent file or prompt; the fact-review prompt still names flaws "N1-N16". | 03 #8; 11 N22 | B | no |
| S-073 | medium | REAL | Reviews | Flaw IDs clash with review-fault numbers: code and golden files use F1-F4, N1, N4, N6-N8 and N16 for something else, so a search or a lessons index by flaw ID gives the wrong picture. | 07 #10 | E; B | no |
| S-074 | low | REAL | Reviews | The scorecard charges the sweep's 38 REAL script problems to the cold-reviewer as escapes while the scriptwriter shows 1. | 03 #13 | B | no |
| S-075 | low | REAL | Reviews | A golden-file header (`spoken_sha.yaml:3`) contradicts its own case and the README on what the viewer test follows. | 07 #22 | B | no |
| S-076 | low | REAL | Reviews | The loudness fault came back: -13.4 LUFS at 07:31 and -13.3 at 20:23, with the mixer fixed only at 21:47. | 11 N13 | C | no |
| S-077 | low | REAL | Reviews | The lessons index overstates "tool named": lesson 18 is listed as held by `fact_diff`, which cannot see it (lesson 69 is listed as held by a hook that does not fire: S-132). | 03 #14 | B | no |
| S-078 | low | REAL | Reviews | A promised fix is not a box: the one finding left on draft 5d (a Sources note quoting the 5c wording) is due "before the body voice", but after Albert's yes the engine goes straight to stage 5. | 02 #22 | E | no |
| S-079 | low | REAL (02) / cosmetic (11) | Reviews | `script.md`'s own title says "draft 5c" on draft 5d's text, so an outside AI would quote the wrong base. | 02 #18; 11 N22 | B | no |
| S-080 | low | safe-but-noted | Reviews | Some rules are stated only in code comments, for example "name rounds and drafts on one scale" (`versions.py:93-94`; also inbox item i004). | 07 #25 | B | no |
| S-081 | low | cosmetic | Reviews | Small stale items in video 2's papers: status.md:39 "Not yet reviewed (not committed)", :48 "due again on 5b", :153 "Spend: $" blank; README.md:3 still has the template placeholder. | 01 R18; 11 N22 | E | no |
| S-082 | not rated | not labelled | Reviews | The 85 pass mark is used as a hard line although seven different reviewers scored 80, 83, 83, 86, 86, 86, 87 (a three-point step is inside the noise), and the cold review reports a ranked sample, so each fresh reviewer finds another ten. | 11 §4.1 | B | no |
| S-083 | not rated | not labelled | Reviews | Of 126 rules and flaw IDs, 52 (41%) rest only on a reviewer's or agent's memory and 11 more catch only an exact earlier wording; flaw-level golden cases exist for one flaw (F29). | 07 §3 | B; C | no |
| S-084 | not rated | not labelled | Reviews | Fresh reviewers and Albert were catching what a ten-line check could catch (about 12 of 43 picture findings were geometry; bars not to scale; charts for 6 of the 10 years the voice names), and the fact-checker re-counts what `contract_check` already proves. | 11 §8.2-8.3 | B; C | no |
| S-085 | high | REAL | Learning | Repeated corrections are invisible to `learn.py`: it matches exact text, so the report says "14 corrections (0 repeated)" although slow or flat openings and "not joined" were each corrected on 13 Dec and again on 14 Dec. | 03 #3 | B | no |
| S-086 | high | REAL | Learning | Three pilot lessons held by words only came back on video 2 (23 as P26, 24 as V13, 31 as i006); the rule "words only after two videos: a check or dropped" has no owner and no counter, and 32 of 69 lessons are words only. | 03 #2 | B | no |
| S-087 | medium | REAL | Learning | Two learning loops never meet: the skill-smith reads `learning/QUEUE.md`, the coach reads `evals/INBOX.md`, `learn.py` never writes the inbox, the skill backlog matches procedures by exact name (33 of 34 candidates at "1×"), and retros have no field for how an agent did. | 03 #6; 04 F12 | B | no |
| S-088 | medium | REAL | Learning | The 7-day pointer rule has no clock and the coach has never run: no script reads the inbox, its "seen" column is empty on all 8 rows, and an unlocked pointer is dropped silently (see also S-087). | 03 #7 | B | no |
| S-089 | medium | REAL | Learning | The nightly learning job does nothing that acts: with no API key it only comments the queue on issue 44, which nobody reads. | 03 #5 | D; B; Albert | yes |
| S-090 | medium (03: low) | REAL (11) / safe-but-noted (03) | Learning | MEMORY.md's 150-line limit fights the tool that appends to it: the file is at 149, one new retro breaks the check, three "condense" commits were needed, and Albert's verbatim notes were cut to a paraphrase to turn the check green. | 03 #15; 11 N18 | B | no |
| S-091 | medium (03: low) | REAL (06) / cosmetic (03) | Learning | `retro.py` dies with a 30-line traceback when `--outcome` is given a sentence (also on bad `--json` or `--skill`), hiding the real instruction, and its "corrections" field also carries non-corrections that inflate the counts. | 03 #16; 06 #6 | B | no |
| S-092 | low | REAL (11) / not labelled (03) | Learning | Retros were written after the merge four times out of four, and Albert's notes reached a retro 5 to 8 hours late. | 03 Loop map; 11 N20 | D (ship.sh); B | no |
| S-093 | low | safe-but-noted | Learning | The skill loop is starved: 2 LEARNINGS files and 15 skill feedback entries ever; production lessons go to agents and prompts, which that loop never sees. | 03 #18 | B; Albert | yes |
| S-094 | low | cosmetic | Learning | Stale queue items are never closed (two done items still open; RESOLVED.md empty), and `evals/README` still says three agents have golden cases (now six). | 03 #19 | B | no |
| S-095 | not rated | not labelled | Learning | Nobody is counting "better": the YouTube scoreboard is empty, `metrics.py` reads an empty ledger and the gate-log scorecard holds one video (n=1 per agent). | 03 Measurement | B | no |
| S-096 | high | REAL | Pipeline | The hook paragraph count is set in three places (two default to the pilot's 9); when they differ `build.py` still builds a wrong body with no error. | 05 #1 | C | no |
| S-097 | high | REAL | Pipeline | `listen_check`'s number gate misses a wrong number that Whisper writes as a word, and a number dropped altogether. | 05 #2 | C | no |
| S-098 | high | REAL | Pipeline | Nothing checks the narration file against its timing file: the pilot's local body.wav is 14.4 s shorter than its sentences.json, and the render pads the audio so the sync check cannot see it. | 05 #3 | C | no |
| S-099 | high | REAL | Pipeline | The joined-passage hook assembler, used for the NVIDIA hook Albert is reviewing, exists only in a git-ignored folder: it is in no clone and cannot be reproduced. | 05 #9 | C | no |
| S-100 | medium | REAL | Pipeline | The opening test and the full render take narration from different places; the full render never reads `hook_mix`, so an approved opening with effects can ship as plain hook audio or with a stale body.wav. | 05 #4 | C | no |
| S-101 | medium | REAL | Pipeline | `build.py` quietly blanks or drops picture steps when a paragraph's sentence count differs from its steps (5 NVIDIA paragraphs, 2 pilot), and the splitter also splits at ":" before a capital or a quote mark. | 05 #5 | C | no |
| S-102 | medium | REAL | Pipeline | `prep_lines` puts "a" before a number inside a word ("H100" becomes "Ha hundred"); every product code breaks the same way and is patched one word at a time. | 05 #6 | C | no |
| S-103 | medium | REAL | Pipeline | Video-specific respellings live in shared code, so each new video edits the shared file and can change another video's re-voice. | 05 #8 | C | no |
| S-104 | medium | REAL | Pipeline | The NVIDIA hook page hard-codes 30 spoken-word times and 18 shot starts taken from one take; a re-voiced hook drifts with no error. | 05 #10 | C | no |
| S-105 | medium | REAL | Pipeline | Hook durations are written one per sentence but the template hook page asserts one per paragraph, so a hook paragraph with two sentences breaks it with a misleading message. | 05 #11 | C | no |
| S-106 | medium | REAL | Pipeline | `engine.py start` never fills `media.json`'s folder (NVIDIA still holds the placeholder), so the render's Hugging Face fallback, the export and the prune all point at a path that does not exist. | 05 #12 | C; A | no |
| S-107 | medium | REAL (05) / safe-but-noted (07) / not labelled (11) | Pipeline | The $1 rule is only printed: `launch_job --go` still launches above $1 and on an empty lines file, and the voice step runs as four jobs (about $1.20 together per 08 and 11; "about $1.40" as four $0.35 jobs per 07; $2.40 worst case per 05), so it never reaches the approval point. | 05 #13; 07 #21; 11 §6.4 | C; Albert | yes |
| S-108 | medium | REAL | Pipeline | `prep_lines` voices any `[x]` line, including one under "## Notes", which `safety_check` skips; a script with no sections and an empty lines file both exit 0. | 05 #16 | C; B | no |
| S-109 | medium | REAL | Pipeline | `render_video.py` ignores `final_check`'s exit code and prints "done:" with CRITICAL or HIGH findings; `qa_report` always exits 0. | 05 #17 | C | no |
| S-110 | medium | REAL | Pipeline | `final_check` ignores ffmpeg's return code, so a decode that fails partway passes. | 05 #18 | C | no |
| S-111 | medium | REAL | Pipeline | Backgrounds are refreshed by modification time and the chunk cache key hashes the source image, so a replaced background with an older date is filmed stale and cached for good. | 05 #19 | C | no |
| S-112 | medium | REAL (06) / not labelled (11) | Pipeline | Test coverage is thin where it matters: `render_video.py`, `assemble.py`, `final_check.py`, `package_check.py`, `media_prune.py` and others have no test, a disabled `opening_check` command line is not caught, and fresh reviewers are being used as the test suite for code (at least 104 real faults in 13 passes). | 06 #10; 11 §8.1 | C; D | no |
| S-113 | medium (11: low) | REAL | Pipeline | Costs are typed by hand and unfinished: 5 of 6 video-2 rows have no actual cost, the per-video brake counts 1 row of 6 ($0.20 of $1.46; 03 gives $1.53), and TRACKER says $3.40 where the board says $4.47. | 08 G10; 11 N23 | C | no |
| S-114 | low | REAL | Pipeline | `prep_lines` drops the comma after every number, so the voice loses the pause. | 05 #7 | C | no |
| S-115 | low | REAL | Pipeline | The voice job's reference clip is not pinned: every launch uploads the local clip to the dataset root and every job downloads the latest copy. | 05 #14 | C | no |
| S-116 | low | REAL | Pipeline | `job_full` uploads results only at the end, so a job that times out near the end bills the full time and returns nothing. | 05 #15 | C | no |
| S-117 | low | REAL (05) / safe-but-noted (08) | Pipeline | The chunk key leaves out `shoot.py`, the frame rate and the fonts; pages load Anton and Inter from Google at render time (no copy in git) and `charts.py` uses machine-specific font paths. | 05 #20; 08 §4 | C | no |
| S-118 | low | REAL | Pipeline | `pick_takes` with an offset writes slice-relative line numbers, both halves overwrite one `takes.json`, and a line with no takes crashes with a bare error. | 05 #21 | C | no |
| S-119 | low | REAL | Pipeline | `sfx.py` cancels each effect's own gain by renormalising the whole track, and adding one effect changes every later effect's sound. | 05 #22 | C | no |
| S-120 | low | safe-but-noted | Pipeline | The NVIDIA voice files in git do not match the script (139 rows and 77 body paragraphs against 121 and 73) and carry no marker that they are stale. | 05 #23 | C | no |
| S-121 | low | safe-but-noted | Pipeline | `media_prune` deletes `render/` whenever `final/upload*` exists without checking that the master exists (it is dry-run by default). | 05 #25 | C | no |
| S-122 | low | cosmetic | Pipeline | `prep_lines` reads dates as "on five March two thousand" where a narrator would say "the fifth of March". | 05 #24 | C; Albert | yes |
| S-123 | not rated | not labelled | Pipeline | Each video still needs hand-written pieces that belong in the shared engine: hook scenes timed from word files, a chart kind for more than 6 bars, the narration picker, the background prompt builder, a per-video respelling file and one spoken-paragraph parser. | 05 Reuse test | C | no |
| S-124 | high (08, 11: medium) | REAL | Media | The file Albert is judging (opening v4) exists only in `/tmp`; v1-v3 are in the home folder, `media.json` lists nothing, the mixed narration is git-ignored, v2-v4 have no audit file and `pre_albert.py` keeps no record, so a workspace reset loses what he is reviewing. | 01 R5; 08 S1; 11 N17 | C | no |
| S-125 | medium (08: high over ten videos) | REAL | Media | The voice and the picture maker each hang on one thing: Chatterbox is archived by its maker with no copy of our own of the five weight files (3.2 GB) and a fallback that is a different voice; the picture maker is one worker, one model and one key with "fallback not set up". | 08 G8 | E (ops/FALLBACKS.md); C; Albert | yes |
| S-126 | medium | REAL | Media | The finished pilot has one durable copy (Hugging Face, history squashed), and the backup playbook has no row for the channel's masters. | 08 S2 | C; Albert | yes |
| S-127 | medium | REAL | Media | Nothing watches the disk: it was down to 2.0 GB free (98% used) at 22:55 ET with a render work folder of 8 to 9 GB; there is no free-space check and no clean-up step. | 08 G9 | C; Albert | yes |
| S-128 | medium (09: low) | REAL (08) / safe-but-noted (09) | Media | Keys exist only in this workspace: SECRETS.md says they live in Supabase but most are in `~/.config` files, "move to Supabase" is not done for three keys, there is no fresh-workspace restore for the Kie, Gemini, Cloudflare or YouTube keys, and two keys pasted in chat are not yet rotated. | 08 §4; 09 #12 | D; Albert | yes (08: rotate and store) / no (09) |
| S-129 | medium | safe-but-noted | Media | The Google / YouTube account will be a single point: no second owner, no Brand Account choice and no line on what happens if the channel is suspended. | 08 §4 | E; Albert | yes |
| S-130 | low | cosmetic | Media | The registry misses the limit that actually stopped research (NexLev 50 calls a week) and calls the picture maker a "free allowance" where a research note says the account is on the paid plan. | 08 S8 | E | no |
| S-131 | low | safe-but-noted | Media | The fresh-workspace setup has no record of a run on a clean machine, and several tools are set up by hand (watch tool, Kokoro files, Chromium). | 08 §4 | later | no |
| S-132 | high | REAL | Shipping | The Claude Code hooks do not fire in the cloud workspace: the publish guard, the retro gate, the correction logger, the pre-compact snapshot and the agent ledger are words only here (one `session_start` row all day; `metrics.py` shows zeros), yet several pages say they enforce the rules. | 03 #4; 04 F1; 06 #3; 11 N5 | D; F; Albert | yes (03, 04, 11) / no (06) |
| S-133 | high | REAL | Shipping | Change requests were merged into main on a red check or before the check had even started: three on the evening of 14 Dec (one also failing the local check), and 25 of 34 merges on 13-14 Dec before the check finished; nothing stops it, and GitHub's own lock is not available on this plan. | 06 #1; 09 #2; 11 K2, K3, N1 | D (ship.sh) | yes |
| S-134 | high | REAL (11) / not labelled (06) | Shipping | Nobody read the checks while they were red: 72 minutes and 18 failed runs in a row (11); about 70 minutes on the branch with 12 red pushes and about 23 minutes on main (06), though `ci_status.sh` and `/ci` exist. | 06 §3; 11 K4 | D | no |
| S-135 | high | REAL | Shipping | The push hook runs only `test_hooks.sh`, not the repo check, although four files say it does; 12 red commits were catchable locally. | 06 #2; 11 N2 | D | yes (06) / no (11) |
| S-136 | high | REAL | Shipping | A Google / YouTube API key shape (`AIza…`) passes the commit guard and the push hook and was pushed in a test; a key inside `tests/` passes by design. | 06 #5 | D | no |
| S-137 | high (06: medium) | REAL | Shipping | The local guards miss many routes to main: quoted "main", `git -C`, `--mirror`, `--delete main`, `+branch`, merges and ref changes through the GitHub API, `--no-verify` and a changed hooks path; settings ask only on `git push` and do not list `gh`. | 06 #8; 09 #2 | D | no (06); 09's yes is for the paid plan (S-133) |
| S-138 | high | REAL | Shipping | One documented command, the template update, would overwrite the channel's entry files, routes and integration pages (AGENTS.md, `.claude/CLAUDE.md`, settings, LOOP.md, `handoff.sh` and more); only the settings loss would be caught. | 04 F6 | D; F | no |
| S-139 | high | REAL (fixed tonight) | Shipping | The check on GitHub was red because tests needing ffmpeg, numpy and soundfile were added without setting up the runner; fixed tonight (change request 106). Still open: `tests/test_spoken_text.py` (needs num2words) is run by nothing, and the check does not name a missing package up front. | 06 #4; 11 N4 | D | no |
| S-140 | medium | REAL | Shipping | Process work was committed on the video branch: 25 of its 73 commits carry tool or process files (77 files, +3,994 lines), 17 of them with no video file at all. | 11 K10 | D | no |
| S-141 | medium | REAL | Shipping | The feed-health workflow has never run (0 runs) though scheduled on weekdays, and the learning workflow fires hours off its schedule, so the "alert reaches Albert's phone" promise is untested. | 06 #7 | D; Albert | yes |
| S-142 | medium (06: low) | REAL (09) / safe-but-noted (06) | Shipping | `archive-session.yml` puts the branch name straight into a shell in a job that can write to main, so a crafted branch name runs code; the bot also pushes straight to main. | 06 #12; 09 #3 | D | no |
| S-143 | low | REAL | Shipping | `--help` runs `learn.py`, `metrics.py` and `check_feeds.py` for real (files rewritten, live network calls). | 06 #13 | D; B | no |
| S-144 | low | safe-but-noted (06) / cosmetic (09) | Shipping | The tracked ledger stores the first 160 characters of Albert's correcting prompts (06) and up to 200 characters of blocked commands (09), so his words, or a pasted key, end up in commits. | 06 #15; 09 #9 | D | yes (06) / no (09) |
| S-145 | low | safe-but-noted | Shipping | Hooks fail open when `jq` is missing (it is present in the cloud). | 06 #16 | D | no |
| S-146 | low | safe-but-noted | Shipping | A 30 MB binary passes the 50 MB guard and stays in history for good; there is no repo size budget (.git is 343 MB). | 06 #18 | D; Albert | yes |
| S-147 | low | safe-but-noted | Shipping | Commits do not say which agent made them (90 by "Claude", 12 merges under Albert's GitHub name, no agent or session trailer). | 11 N26 | D | no |
| S-148 | low | safe-but-noted | Shipping | Tool incidents of 14 Dec, all repaired: `--dry` started a video for real, the archive job moved a live session file, the push hook's self-tests wrote into the real repo, and `git stash` was run while agents were writing. | 11 N25 | D; A | no |
| S-149 | low | cosmetic | Shipping | Five small machinery items: the check runs twice per change-request commit with no concurrency group (#11); `claude-review` shows green when it reviewed nothing (#14); branches `a/b` and `a-b` share one session file (#17); `ci_status.sh` with no arguments builds a wrong repo name (#19); three scripts exit on an unknown command without saying so (#20). | 06 #11, #14, #17, #19, #20 | D | no |
| S-150 | high | REAL | Security | Publishing and paid tools are protected by prose only: the scout, which reads untrusted YouTube text, has no tools line and inherits every connector (database writes, uploads, publishing, paid generation), and the publish guard exempts whole servers and counts `generate` as a read. | 04 F2 | F; D; Albert | yes |
| S-151 | high | REAL | Security | The publish guard matches names and patterns only and any script gets past it (settings auto-run `python:*` and `node:*`); the real blocker is only that no YouTube sign-in key is in the workspace. | 09 #1 | D; Albert | yes |
| S-152 | medium | REAL | Security | Voice and video jobs get the full local Hugging Face token and then run code that is not pinned, including a job script downloaded from the dataset at run time. | 09 #4 | C; D; Albert | yes |
| S-153 | medium | REAL | Security | The nightly learning workflow runs an AI action with broad shell and write permissions over files that agents write from research, and the review workflow reads change-request content under a "do not push" that is text only; actions are pinned by tag, not by commit. | 09 #5 | D | no |
| S-154 | medium | REAL | Security | Fetched text is not marked as data where it is stored: `watch_notes.py` notes, saved source files, `researcher.md`, the Gemini prompts and `gemini_review.py` lack the "data, never instructions" mark. | 09 #6 | D; F | no |
| S-155 | medium | safe-but-noted | Security | The connector-tool guard judges by words in the tool name, and the connectors' write tools (vidIQ, NexLev) are not denied by exact name in settings. | 09 #7 | D; Albert | yes |
| S-156 | medium | safe-but-noted | Security | `sync-to-projects.yml` uses a token of unknown scope to run this repo's installer into other repos; a bad commit here could weaken their guardrails (the commented-out AQA target is the higher risk). | 09 #8 | D; Albert | yes |
| S-157 | low | safe-but-noted (09) / not labelled (06) | Security | Other third-party code runs unreviewed and unpinned: the watch tool outside the repo (it receives the Gemini key), `>=` requirement ranges, and a secret scanner downloaded without a checksum. | 06 §3; 09 #14 | D | no |
| S-158 | low | cosmetic | Security | `.gitignore` does not cover `.env.*`, `*.pem`, `*.key` or `secrets/` (the commit hook blocks them only when hooks are on). | 09 #10 | D | no |
| S-159 | low | safe-but-noted | Security | Noted as fine, no action: key handling in the client scripts is clean (#11); `validate.yml` has read-only permissions and no risky trigger (#15). | 09 #11, #15 | later | no |
| S-160 | high | REAL | Rule pages | PRODUCTION_PROCESS puts the viewer test (step 7c) after the opening test, while every other source puts it in gate 4 and `pre_albert.py --opening` requires a passed viewer test first. | 07 #1 | E | no |
| S-161 | high | REAL | Rule pages | The 14 Dec move of the opening test is missing from six places (FIRST_CUT, TEAM, `.claude/CLAUDE.md`, the brand skill, PILOT_LESSONS, the gate-log labels), which still put it after the body voice or point at the now-empty section 8. | 07 #2 | E; F | no |
| S-162 | medium | REAL | Rule pages | Video length has five ranges across pages (07 lists 11-17, 12-16, 12-18 and 9-16 minutes), and "11-17" is credited to Albert with no quote behind it. | 07 #9 | E; Albert | yes |
| S-163 | low | REAL | Rule pages | "4b" means two things: the structure-choices step in PRODUCTION_PROCESS and the opening section in the status page. | 07 #16 | E | no |
| S-164 | low | safe-but-noted | Rule pages | Nine dead or old references in the rule pages (for example `watchrun.py`, "gate 2a", "section 8", a preview path that is only on Hugging Face). | 07 #27 | E | no |
| S-165 | low | cosmetic | Rule pages | Three small rule-page items: the template says "sections 5-7" in one place and "6-7" in another (#19); the gate order puts 11b after 11, whose done-when ends "Albert approves" (#24); SCRIPT_FLAWS tables are malformed (#26). | 07 #19, #24, #26 | E | no |
| S-166 | low | cosmetic | Rule pages | A video has three cost targets: $20, the $5 brake and $1-2. | 08 S9 | E; Albert | yes |
| S-167 | low | cosmetic | Rule pages | The pilot's public description says "a $8.6 million" where the script says "an 8.6 million dollar deal". | 08 S5 | later | no |
| S-168 | high | REAL | Team | The showrunner cannot work as written: it is a subagent told to hand steps to other agents, which a subagent cannot do, so the real showrunner is the main chat, bound by no card or check; its card also contradicts itself and the standards card on whether it may edit content. | 04 F5 | F; E (TEAM.md); Albert | yes |
| S-169 | high | REAL | Team | In this workspace the 11 yt-* skills load from the home folder, not the repo, and the home voice file is stale ("calm, clear AI voice", "6-10 minutes"), so the 14 Dec banner never reaches the packager or the analyst. | 04 F4 | F; Albert | yes |
| S-170 | medium | REAL (04) / not labelled (11) | Team | The agent cards grew 40% in one day (5,086 to 7,142 words), 24% of their text is repeated word for word, and the repo check itself forces flaw IDs to be copied into them; flaws Albert raised were typed into 5 to 20 files each while reviewer-found flaws sit in 1 to 4. | 04 F11; 11 §8.1 | F; D | no |
| S-171 | medium | REAL | Team | Every agent starts with rules for another business (11 instruction files from 4 repos; about 27 of 122 entry-file lines are trading or template only), and the entry file gives read-only subagents the main chat's closing duties (retro, session file, commit). | 04 F14 | F; Albert | yes |
| S-172 | medium | REAL | Team | The account-level copies of the channel's own skills are stale (brand skill 1.3.0 against 1.14.0) and show up beside the repo's; a phone chat has only the old copies. | 04 F15 | F; Albert | yes |
| S-173 | medium | REAL | Team | WebFetch is still granted to the fact-checker, source-researcher, researcher and integrator after MEMORY recorded that it stalls a sub-agent. | 11 N22 | F; B | no |
| S-174 | low | REAL | Team | Agents are pointed at things that are not there: a `--integrations` flag that does not exist (13 integrations have no health check), `kb/learnings.md`, `lib/clients/`, `sessions/logs/screens/`, `wrangler.toml`; 0 of 23 skills have the test cases the skill-smith card requires, and 5 INDEX rows disagree with their skill. | 04 F18 | F; D | no |
| S-175 | low | safe-but-noted | Team | Smaller points: line budgets are met with long lines (MEMORY.md: 149 lines, 3,770 words); the archivist runs on the smallest model yet condenses memory and records decisions; `evals/levels.yaml` is read by no tool. | 04 F20 | F; B | no |
| S-176 | low | cosmetic (01, 03, 05, 08) / not labelled (04) | Team | Template and trading leftovers in a content repo: trading rules and vocabulary in the entry files, agents and commands with no job here (08: four agents, five commands; 04: three agents, four commands), trading rows in the skill backlog, market-data rules, a weekday health job with trading secrets, the template's own README half, and `cost_per_share_round_trip` in every manifest. | 01 R17; 03 #17; 04 §4 Trading-only agents, §6; 05 #26; 08 §6 | F; later | yes (08) |
| S-177 | not rated | not labelled | Team | Card-level conflicts in the 15 specialist cards: the story-editor "writes outline.md only" yet copies into `metadata.json`; the scriptwriter's card and the standards row differ on which lists must be empty; the fact-checker has "no Write" yet re-runs a study; the voice-producer owns hook boxes the engine gives to the render-engineer; the analyst has no read-only analytics tool. | 04 §3a | F | no |
| S-178 | not rated | not labelled | Team | Template cards overlap or mislead here: router and showrunner both pick the next step; the planner claims "content job"; there are three "research" agents; the builder is kept as fallback content writer in ENGINE.md; `reviewer.md:10` is a second route to gate 4 past the cold-reviewer's limits; archivist and showrunner both own the closing duties, so neither is triggered; skill-smith and coach change the same files with different bars. | 04 §3b, §4 Overlaps | F | no |
| S-179 | not rated | not labelled | Team | Skills against channel rules: yt-package says three words on a thumbnail where PACKAGING says 2-4 (and `title.py` allows four while its message says three); yt-script fires on "write my next video", which should go to the scriptwriter and the gates; seven yt skills lack the 14 Dec banner; `skill_lint` passes all 23 skills without comparing INDEX, paths or test cases. | 04 §7 | F | no |
| S-180 | not rated | not labelled | Team | Jobs with no owner today: the second coder for the structure study, changes to checks and pipeline tools (not in TEAM.md), and the environment check at session start (hooks alive, shadowed skills, stale home voice file). | 04 §4 Jobs table | F | no |
| S-181 | high (09: low) | REAL (10) / safe-but-noted (09) | Rights | The channel voice's rights and origin are not evidenced: it is shaped on a 12-second clip of Kokoro's preset voice `am_fenrir`; no licence for Kokoro, no origin for that voice and no saved proof of the Chatterbox licence are recorded, yet a fixed line tells YouTube the voice "copies no real person". | 09 #13; 10 F1 | E (rights register); Albert | yes |
| S-182 | high | REAL | Rights | The checks around the NVIDIA chapter 7 are weaker than the chapter: the accusation word list does not see it (17 of 20 plain test sentences missed), no golden case covers accusations, "sensitive: true" is read by no tool, the stale date runs once and only at upload, nothing looks again after publishing, and saved filings have no checksum. | 10 F2 | B; E | no |
| S-183 | high (10: "high stakes") | safe-but-noted | Rights | Chapter 7 departs from the filing's own words in four places ("broke U.S. law", "Government bodies are also investigating", the board's stated satisfaction left out, a card dressed as the 10-Q carrying our words), and nothing provides a legal read before publishing. | 10 F3 | Albert | yes |
| S-184 | medium | REAL | Rights | "Capital Unwrapped" has had no trade mark search, the mascot has no saved side-by-side check against the seven similar channel mascots, and nothing keeps its working name (a job title) off screen. | 10 F4 | Albert; E | yes |
| S-185 | medium | REAL | Rights | One picture in the pilot's opening (`omaha_street.jpg`) was made by Kie.ai, not the recorded model; Kie's terms are recorded nowhere and six early pictures have no maker on file, one of them the style reference for every later picture. | 10 F5 | Albert; E | yes |
| S-186 | medium | REAL | Rights | The NVIDIA wordmark came from Wikimedia Commons with no licence note, no brand rules read and no checksum; it is shown colour-inverted (and possibly cut from a wider drawing) as the first image, and three prompts and one check still say "no logos". | 10 F6 | Albert; E | yes |
| S-187 | medium | REAL | Rights | Likeness: how the three Huang reference drawings were made and who approved them is not recorded, the compliance officer sees no picture from inside the video, and the answer to YouTube's AI question comes from one fixed line of code that says nothing about AI drawings of real people. | 10 F7 | E; B; Albert | yes (the answer to YouTube) / no (the rest) |
| S-188 | medium (08: low) | REAL (10) / safe-but-noted (08) | Rights | The pilot's package has open rights points: thumbnail A puts Berkshire's $176 billion beside Buffett's name (open since 13 Dec), title A has the same shape, thumbnail B shows a smiling caricature of a man who died two weeks ago, the death line has no saved source, and the ledger has no re-check dates and covers the hook only. | 08 S6; 10 F8 | Albert; E | yes |
| S-189 | medium (05: low) | REAL (10) / safe-but-noted (05) | Rights | SEC requests carry a placeholder contact (`contact@example.com`, also the built-in fallback), nothing paces the calls, and about 45 filings were fetched by hand with no record of the header used. | 05 #28; 10 F9 | C; Albert | yes |
| S-190 | medium | REAL | Rights | Platform rules are kept as links and read dates with no saved copy and one soft 60-day timer (next read about 11 Feb 2027, after the 1 Feb change); nothing times the non-YouTube licences; the local financial-promotion check sits under "Later" although its own text says "before launching". | 10 F10 | E; Albert | yes (the financial-promotion check) / no (the filing) |
| S-191 | medium (10: low to medium) | safe-but-noted | Rights | Research material and private names sit in git and in the export: rival thumbnails, other channels' titles naming two people beside unproven claims, the customer's name in the ledger; YouTube's terms on automated reading are not recorded and POLICY has no rule on private people. | 10 F12 | E; Albert | yes |
| S-192 | low (10: medium the day a track is added) | REAL | Rights | Music has a rule but nowhere to keep the proof: `media.json` has no licence field, the template has no box, and the upload sheet says "no AI music" from a fixed line whatever the video holds. | 10 F11 | E; Albert | yes |
| S-193 | low | safe-but-noted | Rights | "Short" quotes are not defined, and only filings have a recorded basis for reuse. | 10 F13 | E; Albert | yes |
| S-194 | low | safe-but-noted | Rights | The font licences are not in the repo, and the export copies Inter's font files without the licence text. | 10 F14 | E | no |
| S-195 | low | safe-but-noted | Rights | The image tool still offers a non-commercial model (`klein9`) and three others by name; only `klein4` has a recorded licence. | 10 F15 | C | no |
| S-196 | low (10: medium before the first lab-result video) | safe-but-noted | Rights | The market-data vendors' terms (Alpaca, Polygon) have not been read first-hand. | 10 F17 | Albert; later | yes |
| S-197 | low | safe-but-noted | Rights | Not recorded yet and needed later: a disclosure rule for sponsors and affiliate links, who owns AI-made pictures and voice, and who the publisher is and in which country. | 10 F18 | Albert; later | yes |
| S-198 | low | cosmetic | Rights | "No music until Albert picks a licensed track": there is no record that he was offered tracks, and he approved v6 without music. | 08 S7 | Albert | yes |
| S-199 | low | cosmetic | Rights | The third-party skills' licence file stays behind when one skill is packaged, and four changed skills lack the LEARNINGS.md the index asks for. | 10 F16 | F | no |
| S-200 | not rated | not labelled | Rights | There is no rights register: of 16 asset rows, one has its licence text saved and two more have a read date; the rest rest on a one-line claim or on nothing. | 10 §1 | E (channel/RIGHTS.md) | no |
| S-201 | high | REAL | Launch | The first upload cannot run as written: the A/B test and pinned comment need "Advanced features" with no fallback for upload day, the upload step pairs title A with thumbnail A (which our own lint calls a duplicate), the route for the 388 MB file to Albert's device is untried, and nothing triggers the 48-hour, 7-day and 28-day checks. | 08 G2 | E; Albert | yes |
| S-202 | high | REAL | Launch | There is no calendar and no cadence: 35 topics with 35 blank publish dates and "Cadence: TBD", while Buffett searches fade, 22 NVIDIA facts need re-reading after 28 Dec 2026 and the earning bar rises on 1 Feb 2027. | 08 G5 | Albert | yes |
| S-203 | medium | REAL | Launch | The scoreboard lacks the three numbers the growth page says matter (viewers at 0:30, end-screen click rate, returning viewers); every number is typed from Albert's screenshots, there is no target for videos 1-10 and nothing triggers a check. | 08 G10, §5 | later | no |
| S-204 | medium | safe-but-noted | Launch | The pilot's end card promises a Berkshire video that is sixth in the launch order. | 08 S4 | Albert | yes |
| S-205 | low | safe-but-noted | Launch | No written ask exists on how video 2's new names should sound, and the respelling table has only the pilot's names. | 08 S10 | Albert | yes |
| S-206 | low | safe-but-noted | Launch | Earning is one line under "Later"; nothing on how long account and tax checks take for a creator outside the US. | 08 S11 | later; Albert | yes |
| S-207 | not rated | not labelled | Launch | Shipping-side steps exist only on paper or are missing: the upload sheet and end screen have never been run, and info cards, scheduling, Shorts (on hold), community posts (deferred), the retention-map script and a dated plan for earning are missing. | 08 §1 | later | no |

## Disagreements between reviewers

### A. The same thing judged differently

| # | Topic | What each review says | Row |
|---|---|---|---|
| 1 | Does the engine's STOP hold video 2? | 02 #5: no ("It does not hold video 2": with his yes recorded, `next` offers stage 5). 08 G3: yes ("it blocks every engine-run step, video 2 included"). Who clears it: 04 F3 says no decision is needed (the engine accepts the old wording on boxes dated before 15 Dec); 02, 05, 08 and 11 say Albert restates the approval or accepts an exemption. Severity: medium (02, 05) against high (04, 08, 11). | S-001 |
| 2 | Is "about 2.5 s for a picture with a number" Albert's rule? | 03 #1: yes, "the rule is already his", so no decision. 07 #13: it is our reading, shown as his (RULES.md marks it "our reading"). 11 N12: the band is his to decide. | S-058, S-015, S-066 |
| 3 | Hooks: who acts? | 06 #3: no decision for Albert (stop claiming them; run the checks by hand). 03 #4, 04 F1, 11 N5: he decides how the workspace is opened and how the connected tools are set. 06 allows that the session-start hook ran once; 11 says the hooks have never fired here. | S-132 |
| 4 | Is publishing "guarded"? | 08 (What is good): yes, from reading the guard's code without running it; 06 calls it "wired", with 54 cases. 04 F1-F2, 09 #1 and 11 N5 show that the guard does not run in this workspace and that any script gets past it. | S-132, S-150, S-151 |
| 5 | Did the morning merges wait for green? | 11: both did. 06 §3: change request 101 (14 Dec 11:45 UTC) followed "the same pattern" as the red merges (its run had failed at 11:40:59). | S-133 |
| 6 | Push hook runs the full check: Albert's call? | 06 #2: yes (about 40 s more per push). 11 N2: no decision needed. | S-135 |
| 7 | Dates on mixed clocks | 01 R16, 03 #16: cosmetic, low. 02 #13, 06 #9, 07 #12, 11 K11: REAL (medium in 02 and 06). Albert decides: no for 02 (the new clock already chose US Eastern); yes for 06, 07 and 11 (11 adds that he is based outside the US). | S-031 |
| 8 | Does a new tool need Albert's yes? | 11 §6: the quality standard's section 5 requires it (one go-ahead for the whole list). The other reviewers mark their tool fixes "Albert decides: no". | S-010 |
| 9 | More checks, or the first upload? | 08 §2 (marked as judgement): the gates do not predict Albert's notes, and more checking before the first upload buys less than the first retention graph. 03, 07 and 11 ask for more automatic checks (11: each returned opening had a fault a script can measure). | S-083, S-084 |
| 10 | Template leftovers: when, and how many? | 08 §6: cosmetic, one tidy pass after the first upload. 04 F14: REAL, medium, a content-only entry file now. 08 counts four agents with no job here (security-reviewer among them) and five commands; 04 counts three (security-reviewer "has one real use") and four. | S-176, S-171 |
| 11 | The nightly learning job | 03 #5: add the key, or drop the claim. 09 #5: keep the key unset until the workflow's permissions are tightened. | S-089, S-153 |
| 12 | The three-round limit | 07 #3: high, Albert decides. 11 N9: medium, no decision. 04 F17: low to medium. | S-007 |
| 13 | Voice clip | 09 #13: safe-but-noted, low ("confirm provenance"). 10 F1: REAL, high, first of the rights findings. | S-181 |
| 14 | SEC contact address | 05 #28: safe-but-noted, low. 10 F9: REAL, medium. | S-189 |
| 15 | Pilot ledger without re-check dates | 08 S6: safe-but-noted, low, "the upload-day check has nothing to check". 10 F8: part of a REAL, medium finding, "the upload-stage check cannot pass". | S-188 |
| 16 | Stale state files | 08 S3: low. 01 R1 and 11 K7: high. | S-019, S-025 |
| 17 | The bundle without the state | 01 R12: medium. 02 #1 and 04 F7: high. | S-035 |
| 18 | Reviews launched without tool outputs | 11 K1: high. 03 #9 and 07 #4: medium. | S-053 |
| 19 | The P27 check | 03 #1: high. 07 #7: medium. | S-058 |
| 20 | Two approval boxes for one opening | 01 R11 and 11 N16: medium. 02 #17 and 07 #18: low. | S-009 |
| 21 | Albert's touches per video | 08 G7: REAL, medium, his decision. 07 #20: safe-but-noted, low, no decision. | S-014 |
| 22 | The $1 rule and the voice step | 05 #13: REAL, medium. 07 #21: safe-but-noted. | S-107 |
| 23 | MEMORY's line limit | 03 #15: safe-but-noted, low. 11 N18: REAL, medium. | S-090 |
| 24 | `retro.py` traceback | 03 #16: cosmetic, low. 06 #6: REAL, medium. | S-091 |
| 25 | Branch name in the archive workflow | 06 #12: safe-but-noted, low. 09 #3: REAL, medium. | S-142 |
| 26 | Gaps in the local guards | 06 #8: medium. 09 #2: high. | S-137 |
| 27 | Albert's words in the tracked ledger | 06 #15: safe-but-noted, his decision. 09 #9: cosmetic, no decision. | S-144 |
| 28 | Keys only in this workspace | 08 §4: REAL, medium. 09 #12: safe-but-noted, low. | S-128 |
| 29 | Smaller differences of label or severity | `main.md` against `main.state.json`: REAL (01 R7), safe-but-noted (04 F20), S-026. "draft 5c" title: REAL (02 #18), cosmetic (11 N22), S-079. Fonts fetched at render time: REAL (05 #20), safe-but-noted (08 §4), S-117. Reading load: cosmetic (01 R17), safe-but-noted (07 #28), S-046. Costs by hand: medium (08 G10), low (11 N23), S-113. Opening v4 in `/tmp`: high (01 R5), medium (08 S1, 11 N17), S-124. Albert's page: high (08 G1), medium (11 N16), S-003. Pace gate: medium (11 N12), low (07 #8), S-066. Handoff notes: low (07 #23, 11 N24), low to medium (04 F17), S-017. | as listed |
| 30 | Praise that another review qualifies | 04 calls the contract checks "solid"; 02 #8, 03 #10 and 07 #3 each found a hole in `contract_check` (S-061, S-071, S-007). 08 found the board true to the engine at review time; 11 N19 found 9 pushed commits with a stale board (S-030). 01 calls DECISIONS "verbatim"; 07 #13 found one quote possibly tidied and Albert's v3 note cut short in four pages (S-015). 01 says the retro and learn loop "runs"; 03 finds it runs only while someone pushes it (S-085 to S-089). | as listed |
| 31 | `session.sh end` in a fresh clone | 01 R3 (tested): it passes, because the clone time counts as the save time. 06 §6: "a fresh clone fails it". Both agree the check must not use file times. | S-023 |

### B. Different numbers for the same thing (both given, with sources)

| What | Numbers |
|---|---|
| Size of the handoff bundle | 62,466 words, about 85k tokens (01 R12) · 62,464 words, about 81,200 tokens, or about 96,000 at 4 bytes a token (02) · 62,464 words (04 F7) |
| Idle gap on 14 Dec | 11 h 16 min, 08:49-20:05 (08; its G4 also writes 08:50-20:04) · 11 h 14 min, 08:49-20:03 (11) |
| Commits on 14 Dec with no hook events | 99 (03 #4) · about 30 over about 20 hours (06 #3). 11 counts 103 commits on main's history that day, 73 of them on the video branch |
| The red period on GitHub | About 70 minutes on the branch with 12 red pushes, about 23 minutes on main (06 §3) · 72 minutes, 18 failed runs in a row, nine red pushes before the first red merge (11 K4, K2) |
| Albert's boxes in the status template | 9 (08 G7) · 8 (07 #20) |
| Cost of video 2 so far | $1.46 (08, 11) · $1.53 (03) |
| Cost of the body voice step | About $1.20, four jobs at about $0.30 (08, 11) · "about $1.40", four jobs at $0.35 (07 #21, from the rule pages) · $2.40 worst case, four at about $0.60 (05 #13) |
| Fresh reviews on video 2 | 28, with 4 viewer tests (08) · 35 runs, with 6 viewer-test runs, the process audit and 4 reviews of the gate tools (11). Both count 7 scored cold reviews and 9 fact reviews; the gate log says 4 and 6 (07 #11) |
| Reading before any work | About 15,100 words, or 37,000 with the read-first cards (01) · about 29,000 (07) · about 56,000 (08) · 13,800 to 29,200 per specialist (04). They count different sets of pages |
| Ledger rows for video 2 | 274 (11) · 271 in status.md (07, which also notes that the gate log's 248 matches no recorded count) |
| The second approval box | "§9" (01 R11) · "section 8" (02 #17, 07 #18). All point at status.md:88 |
| Time for the repo check | 38.7 s locally (06) · about 48 s on GitHub before ffmpeg and numpy were added, 99 s after (11) |
| Leftover agents and commands | Four agents, five commands (08 §6) · three agents, four commands (04) |

## Counts

207 distinct findings, merged from 249 reviewer finding ids (every id is cited in at least one row) plus passages with no id. 54 rows were found by two or more reviews.

**By severity** (the highest any reviewer gave)

| high | medium | low | not rated | total |
|---|---|---|---|---|
| 50 | 84 | 62 | 11 | 207 |

Reviewers gave different severities in 25 rows; one reviewer gave a range in 6 more. Fixed tonight: S-139 (the red check); partly fixed: S-031 (one clock).

**By label** (the first label in the cell)

| REAL | safe-but-noted | cosmetic | not labelled | total |
|---|---|---|---|---|
| 149 | 32 | 15 | 11 | 207 |

In 15 rows two reviewers gave different labels (S-014, S-026, S-031, S-046, S-079, S-090, S-091, S-107, S-117, S-128, S-142, S-144, S-181, S-188, S-189); in 12 more a labelled finding is joined by a passage with no label.

**By owner** (the first owner named in the cell)

| Owner | high | medium | low | not rated | total | named anywhere in the cell |
|---|---|---|---|---|---|---|
| A: generated state and handover | 10 | 11 | 10 | 0 | 31 | 39 |
| B: reviews, approvals, learning loop | 10 | 16 | 7 | 4 | 37 | 49 |
| C: pipeline code and media storage | 7 | 20 | 11 | 1 | 39 | 43 |
| D: machinery and security | 13 | 11 | 10 | 0 | 34 | 44 |
| E: rule pages, templates, status pages, rights | 4 | 13 | 11 | 1 | 29 | 41 |
| F: agent files, skills, commands, AGENTS.md | 3 | 5 | 5 | 4 | 17 | 26 |
| Albert | 3 | 7 | 4 | 0 | 14 | 51 |
| later | 0 | 1 | 4 | 1 | 6 | 9 |
| total | 50 | 84 | 62 | 11 | 207 | |

**Albert decides**: yes in 49 rows; reviewers split in 9 (S-001, S-007, S-014, S-031, S-046, S-128, S-132, S-135, S-144); yes for one part only in 2 (S-187, S-190); no in 147. The 60 rows with a yes become 82 questions in `00_ALBERT.md`, together with the asks reviewer 08 drafted for his page.

**By area**

| Area | high | medium | low | not rated | total |
|---|---|---|---|---|---|
| Engine and Albert | 7 | 8 | 3 | 0 | 18 |
| State | 7 | 6 | 3 | 0 | 16 |
| Bundle | 4 | 8 | 6 | 0 | 18 |
| Reviews | 6 | 15 | 8 | 3 | 32 |
| Learning | 2 | 5 | 3 | 1 | 11 |
| Pipeline | 4 | 14 | 9 | 1 | 28 |
| Media | 1 | 5 | 2 | 0 | 8 |
| Shipping | 8 | 3 | 7 | 0 | 18 |
| Security | 2 | 5 | 3 | 0 | 10 |
| Rule pages | 2 | 1 | 5 | 0 | 8 |
| Team | 2 | 4 | 3 | 4 | 13 |
| Rights | 3 | 8 | 8 | 1 | 20 |
| Launch | 2 | 2 | 2 | 1 | 7 |

**By report**

| Report | The reviewer's own finding ids | Register rows that cite the report |
|---|---|---|
| 01 cold start | 20 (R1-R20) | 22 |
| 02 bundle handoff | 22 (#1-#22) | 23 |
| 03 learning loop | 20 (#1-#20) | 23 |
| 04 agent team | 20 (F1-F20) | 33 |
| 05 pipeline code | 28 (#1-#28) | 29 |
| 06 machinery | 20 (#1-#20) | 19 |
| 07 rules and docs | 28 (#1-#28) | 28 |
| 08 channel operation | 21 (G1-G10, S1-S11) | 31 |
| 09 security | 15 (#1-#15) | 15 |
| 10 rights and policy | 18 (F1-F18) | 19 |
| 11 post-mortem and automation | 37 (K1-K11, N1-N26) | 46 |
| total | 249 | 207 rows (a row citing three reports counts once for each) |

A report's row count can be above its id count (one id split over two rows, or a passage with no id) or below it (cosmetic ids grouped into one row: S-149, S-159, S-165).

