# Reviewer 01: cold start (a new AI arriving with shell access)
Repo /home/claude/youtube-studio, branch process/setup-review, HEAD 16f6db0 (= local video/nvidia-jensen-huang; merged into origin/main as f3af9a8, PR #105). Read-only; scratch runs in /tmp/setup_review/clone_01.

## Verdict
**Fix first.** A newcomer following AGENTS.md gets the rules and the project right but gets the *current state* wrong. Every hand-kept state file for video 2 was frozen at about 07:38 ET while ~50 commits followed. It would report "script next" or "pictures review round 2" when the truth is "draft 5d passed gate 4; opening v4 is with Albert". The one file that would show the truth (the engine's board) is not on the reading path. The stop hook lets a session end with a retro alone, never checking that the session file or state.json changed. The session.sh end checks use file mtimes, so they pass on a 15-hour-old file in any fresh clone. The artefact Albert is judging (opening v4) exists only in /tmp. A second live workstream (structure-study-A worktree plus a scheduled task) is invisible from the main folder and missing from ops/SCHEDULES.md. The "about 5 minutes" reading order is about 15k words (~1 h). With the content cards that are also marked "read first", it is ~37k words (~2.6 h). The handoff bundle is 62k words and leaves out the video's status.md. Fix: generate layer 1/2 state from `engine.py` + git instead of hand-keeping it, and gate the stop hook on it.

## Reading log (AGENTS.md order, as a newcomer)
| # | File | lines | words | last commit (ET) |
|---|---|---|---|---|
| 0 | .agent-team.yaml | 4 | ~40 | (no session_start/end mapped) |
| - | AGENTS.md | 58 | 902 | 14 Dec 20:53 |
| 1 | continuity/PROTOCOL.md | 42 | 526 | 11 Dec |
| 2 | sessions/active/<branch>.md: none for process-setup-review; read main.md (271) and video-nvidia-jensen-huang.md (338) | 16+25 | 609 | 14 Dec 01:43 / **07:38** |
| 3 | projects/youtube-studio/PROJECT.md, STATE.md | 46+151 | 543+2391 | 00:44 / **02:40** |
| 4 | memory/MEMORY.md, DECISIONS.md | 149+89 | 3770+4714 | 22:39 / 21:24 |
| 5 | integrations/REGISTRY.md, data/CATALOG.md | 23+22 | 586+273 | |
| 6 | .claude/skills/INDEX.md | 32 | 510 | 13 Dec |
| 7 | learning/QUEUE.md | 20 | 263 | generated |
| | **Reading order total** | | **~15,100 words ≈ 63 min at 240 wpm** (promise: 5 min) | |
| + | "read first" content cards named in AGENTS.md lines 6-17: AGENT_STANDARDS 1299, QUALITY_STANDARD 2779, RULES 1841, SCRIPT_FLAWS 6053, CHECKLIST 1852, BENCHMARK 1062, FIRST_CUT 1044, PILOT_LESSONS 3550, PRODUCTION_PROCESS 2485 | | 21,965 | |
| | **Total before any content work** | | **~37,000 words ≈ 2.6 h (~50k tokens)** | |

## Cold answers (from those files alone, written before checking)
- (a) Objective: build the faceless channel Capital Unwrapped; video 2 = NVIDIA, "Jensen Huang's Three Bets".
- (b) Current task: contradictory. The session file says on line 2 "gates 1 and 1b done; the script is next (gates 2-3)" and on line 21 "art-director fixes pictures review round 2". main.state.json says the structure study.
- (c) Exact next step as a command: **none for video 2** (prose only). main.state.json gives `watch_notes.py run ...`; STATE.md gives `engine.py next`.
- (d) Waiting on Albert: opening test **v1**, his read of the script, end card, title fallback. The session file's blockers also list "the angle and title A", which is already answered. Then main.state.json's 6 items and STATE.md's list (thumbnail A, LAUNCH, "which topic is video 2", which is already answered).
- (e) In flight: the structure study "in main" (notes/A); pictures round 2. Nothing names a running job, a schedule or another worktree.
- (f) Must not touch: uploads/publishing, Albert's boxes, the locked look, the voice pin, decided things, the cycles bot.

## Truth (git log -40, BOARD, status.md, engine board/next/check, audits)
- Video 2 is at **4b opening**. Draft 5d scored 87 with facts PASS and viewer PASS (3f2ccd2, 22:12). **Opening v4** has been sent to Albert, and `next` = WAIT (pilot STOP, known).
- Since the session file was written, the following happened and none of it appears there: pictures rounds 2-4; voice assembled; openings v1 to v4; Albert's notes on v1/v2/v3; the logo decision; drafts 5 to 5d; a process round; pre_albert.py; AGENT_STANDARDS; the merge to origin/main via PRs 101-105 (remote branch deleted).
- Mismatches: listed as R1-R6 and R11 below.

## Findings
| id | label | sev | where | evidence | smallest fix | effort | Albert decides |
|---|---|---|---|---|---|---|---|
| R1 | REAL | high | sessions/active/video-nvidia-jensen-huang.md | Last commit d30ce02 07:38 ET; ~50 commits follow. The file contradicts itself: line 2 "script is next" vs line 20 "opening test v1"; line 24 blocker "angle and title A" vs line 15 "Albert's yes on angle (a) and title A". No command in Next step. Empty bullets at lines 17 and 25. | Generate it (see "Minimum changes"); meanwhile rewrite it to: 4b opening v4 with Albert; `engine.py next` | S | no |
| R2 | REAL | high | .claude/hooks/stop.sh:17-31 | The gate passes when the newest retro's fingerprint matches; it never checks that the session file or state.json changed. Retros were written at 08:49 and 22:36 (ab85786, 427264e), so the hook was satisfied while the session file stayed stale all day. | The stop gate also requires the session file and state.json content to have changed since the start fingerprint (or to have been regenerated) when work changed | S | no |
| R3 | REAL | high | scripts/session.sh:20,23 | "updated in last 60 min" and "retro (30 min)" use `find -mmin`. In my fresh clone they printed ✓ for a session file last edited 15 h earlier (stat 22:54 = clone time). | Compare the commit time (`git log -1 --format=%ct -- FILE`) or a content hash against HEAD, not mtime | S | no |
| R4 | REAL | high | no session file or state.json for process/setup-review or for video-nvidia-jensen-huang | `session.sh end` → ✗ state.json exists (both branches); ✗ session file (setup-review). PROTOCOL's "handoff complete" list fails items 1, 2, 4 (see below) and 7 (no hash in the session file). | Generated state (below) | M | no |
| R5 | REAL | high | content/2026-12-14-nvidia-jensen-huang/status.md:3,58; media.json | "opening test v4 sent", but v4 exists only as `/tmp/NVIDIA opening v4.mp4` (6.1 MB, 22:12) and /tmp/v3render/. renders/ is empty; media.json `files: {}`. voice/body.wav, hook.wav, hook_mix.wav and trial_joined/ are git-ignored and not listed on HF. A workspace reset loses what Albert is reviewing, and a newcomer cannot find it. | Upload every file sent to Albert to HF `videos/<folder>/previews/` and list it in media.json before asking; pre_albert.py fails if the sent file is not in media.json | S | no |
| R6 | REAL | medium | projects/youtube-studio/STATE.md (header line 1, line 123-133, 55-58) | "updated ... early morning". The Next step still says the engine ASKs which topic (answered). It does not mention video 2's stage. It says the transcript allowance returns 17 Dec while line 59 says the watch route runs now. The session-start hook shows only its first 60 lines (session-start.sh:17), so the Next step at line 123 is never shown. | Make STATE.md's first 20 lines a generated "Now" block; keep history below | S | no |
| R7 | REAL | medium | sessions/active/main.state.json | Fails continuity/state.schema.json: `'in_progress' is not one of [...]` (jsonschema run). Its status disagrees with main.md ("done"). Its current_task points at a study that is not on main (research/structure/notes/A does not exist on HEAD; 14 notes sit only in the worktree). last_commit a19a436 is stale. Nothing validates state files (only tests/test_hooks.sh mentions the schema). | Validate every sessions/active/*.state.json in check_repo.py; generate them | S | no |
| R8 | REAL | medium | worktree /home/claude/youtube-studio-structure-study-A | Invisible from the main folder: session.sh status and session-start list only main/sessions/active (main, video-nvidia). `git worktree list` is used nowhere in hooks. The branch is 76 commits behind and not merged. It has 3 uncommitted files, including MEMORY.md +2 lines (main is at 149/150, so the merge will break the line budget). Its main.state.json still asks Albert for the angle. Albert said on 14 Dec "We have enough research on structure to proceed" (DECISIONS:86), but the nightly study carries on and nobody has recorded whether it is still wanted. | session-start and `status` list `git worktree list` with each worktree's session file and last commit; ask Albert whether study A continues | S | yes (keep the study?) |
| R9 | REAL | medium | ops/SCHEDULES.md; RUNBOOK.md:24-27 | The 08:10 UTC scheduled task (per caller) is in neither file. RUNBOOK says "(none yet)". SCHEDULES' rule line 3: "A job not listed here does not officially exist". It also reads the stale video session file in the main folder (not verified: definition not found on disk). | Add the row (where, schedule in ET 03:10, reads/writes, alert); point it at its own worktree's session file | S | no |
| R10 | REAL | medium | memory/DECISIONS.md | Present: logo (line 89), Albert's v1-v3 opening notes (in MEMORY and status). Missing: the process changes "opening test straight after gate 4" (659f0bd) and "one form for Albert's word **Albert (D Mon YYYY):**" (b54e38f, now enforced by engine as a STOP). Also missing: "brief promise 3 reworded" (3f2ccd2; recorded only in brief.md as the showrunner's reading) and the joined-voice trial V13 (835646b; "becomes standard only on his word", status.md:53). The last two need Albert, but no needs_albert list carries them, and the board does not either. | Add four dated DECISIONS rows (two as "ours, on trial"); add V13 and promise 3 to needs_albert | S | yes (V13, promise 3) |
| R11 | REAL | medium | status.md:58 and :88 | Two "Albert approved the opening" boxes: §4b says v4, §9 says v1 and is tied to an agent's render command. `engine.py board` lists both under "Waiting on Albert", including the render command. One "yes" needs two ticks, and the versions disagree. | Mark :88 `[~]` "moved to 4b" or delete it; keep the render command as an agent box | S | no |
| R12 | REAL | medium | scripts/handoff.sh:22-24,35 | For a branch with no session file it dumps all session files, which here means the stale ones, as "complete state". It never includes the video's status.md or `engine.py next/board` output beyond BOARD.md. channel/POLICY.md is listed twice (both copies in the bundle at 1313 and 2947). The bundle is 62,466 words (~85k tokens), too large for many chats. `head -n 400` truncates silently. | Bundle = generated Now block + engine next + each live status.md + rules; card files by link; drop the duplicate; mark truncation | S | no |
| R13 | REAL | medium | projects/youtube-studio/CHANGELOG.md, ROADMAP.md, RUNBOOK.md | Last commits 02:04 / 01:43 / 01:43 on 14 Dec. Nothing on video 2, the process round (0d0f3ec), pre_albert.py, AGENT_STANDARDS or pace_check. The archivist step 3 ("Add a CHANGELOG entry if anything shipped") was not done. | Generate CHANGELOG lines from merged PR titles; one entry now | S | no |
| R14 | REAL | low | local main / origin refs | Local `main` = efc94a4 and local `origin/main` = ef186cc. The remote is f3af9a8 (`git ls-remote`). A newcomer who checks out main in this folder sees state from ~03:00. process/setup-review is not on the remote. | session start runs `git fetch` and warns when local main is behind | S | no |
| R15 | REAL | low | scripts/session.sh:29, session-start.sh:39 | `ledger` writes to the tracked sessions/ledger/<slug>.csv on every start/end. After `end` in my clone, `git status` showed ` M sessions/ledger/video-nvidia-jensen-huang.csv`, so the next `end` fails "nothing uncommitted". | git-ignore the ledger, or append it only in the commit step | S | no |
| R16 | cosmetic | low | MEMORY.md, retros | Retro and memory lines are stamped in UTC (`2026-12-15 · Albert on NVIDIA openings ... (14 Dec 2026)`), while everything else uses ET dates. A newcomer sees events "from tomorrow". | retro.py stamps ET (or `UTC` suffix) | S | no |
| R17 | cosmetic | low | AGENTS.md:29 | It promises "about 5 minutes"; the real figure is ~1 h, or ~2.6 h with the cards it also calls "read first". It also carries trading vocabulary (ADV lists, cycles bot, A-E) that it then says does not apply. | Say "~10 min for the Now block; the cards before content work"; move trading lines to a footnote | S | no |
| R18 | cosmetic | low | content/2026-12-14-nvidia-jensen-huang/README.md:3 | The template placeholder `<one line: format, length>` was left in. | Fill it | S | no |
| R19 | safe-but-noted | low | .claude/CLAUDE.md:41 vs AGENTS.md:55 | "Claude merges its own PRs into main" exists only in the Claude file. AGENTS.md (read by GPT/Gemini via GEMINI.md) says "commit to the working branch (never to main)", so a non-Claude agent would not know it may merge. They do not conflict, but they are not the same rule. | One line in AGENTS.md | S | no |
| R20 | safe-but-noted | low | .agent-team.yaml | No `session_start` / `session_end` commands are mapped, so the start hook never runs `engine.py check/next`. The live truth (BOARD/next) is never in a newcomer's context. | `session_start: python3 scripts/engine.py next; python3 scripts/state.py --check` | S | no |

PROTOCOL "handoff complete" for the video branch: (1) session file Status/Done/Next/Blockers: present but stale, no command → ✗. (2) state.json valid: missing → ✗. (3) grades A-E with evidence: n/a for content. (4) DECISIONS: partly (R10) → ✗. (5) MEMORY gotchas: ✓ (22:39). (6) retro + learn, no urgent: ✓ (427264e; QUEUE urgent none). (7) committed + hash in handoff: committed ✓, hash in session file ✗.

session.sh in the clone: `start` worked (it turned on hooks, said "No session file for this branch yet", printed the first 60 lines of STATE.md). `status` showed 2 sessions; the objectives are identical and say nothing; the worktree is missing. `end` on setup-review: 5 ✗, exit 1. `end` on video branch: only ✗ is state.json; the 60-min and 30-min checks ✓ on stale files (R3). The SLUG for a slash branch is correct (`tr '/ ' '--'` → process-setup-review).

Commands: resume/handover/status/new-session/handoff-bundle/archivist all point at files that exist (sessions/_template.md, skills/handover, BACKLOG.md, BOOTSTRAP_PROMPT.md, check_feeds.py). Their steps would have kept state current, but nothing forces them to run: /handover is manual and the stop hook accepts a retro alone (R2). /status reads only main-folder sessions (R8).

## Resume test result
- **Right:** the channel and the niche; no channel exists yet; the pilot v6 is the benchmark and the pilot's thumbnail A is pending; video 2 = NVIDIA with angle A and title A approved (from DECISIONS); the hard rules; how to run the engine.
- **Wrong:** video 2's stage (script or pictures round 2, when it is actually 4b opening v4); the opening version (v1, actually v4); the open blockers (angle/title are already answered; "which topic is video 2" is already answered); that the structure study runs in main (it runs in another worktree, unmerged); main's status (done vs in_progress).
- **Cannot know:** where opening v4 is (/tmp only); that this branch has already been merged to origin/main (PRs 101-105) and local main is stale; that the structure-study worktree and its 08:10 UTC task exist; that body voice and pictures are stale by design pending the opening; which trial items wait on Albert (V13 joined voice, promise 3, the one-form rule).

## Minimum changes so any AI resumes in five minutes and is right
1. `scripts/state.py write`: builds `sessions/active/<slug>.md` header + `<slug>.state.json` from `engine.py next --json` (stage, agent, waiting-on-Albert), each live video's status.md "Now" line, `git log -1`, `git worktree list` and ops/SCHEDULES. Keep the hand-written part only under a "Notes" heading. Validate against the schema.
2. Run it from the stop hook (and the pre-commit hook). Fail `session.sh end` when the generated block's commit ≠ HEAD (replaces the mtime checks R3).
3. Put a generated 15-line "NOW" block at the top of STATE.md, and make AGENTS.md step 1 "run `python3 scripts/state.py show` (all worktrees, all videos, Albert's queue)". The reading order then becomes the background.
4. pre_albert.py refuses unless the file sent to Albert is on HF and in media.json (R5).
5. Register every scheduled task in ops/SCHEDULES.md; check_repo fails on a worktree or schedule without a session file.
6. handoff.sh = the NOW block + engine next + live status.md + links; no duplicate cards.

## What is already good
- The engine (`board`, `next`, `check`) is generated from status.md and was the most accurate source I found. Its STOP on the pilot shows the new Albert's-word rule working.
- status.md's "Now" line for video 2 is current.
- DECISIONS has Albert's words, verbatim and dated.
- MEMORY is under budget.
- The retro/learn loop runs (no urgent items).
- GEMINI.md correctly defers to AGENTS.md.
- handoff.sh has a secret-pattern abort.
- The slug handling of slash branches is right.

## What I did not check
- The scheduled task's actual definition (not found under ~/.claude).
- HF dataset contents (no token use).
- CI and tests/check_repo.py (another reviewer).
- Content quality of the script and pictures.
- integrations/*.md cards beyond the registry line counts.
- .claude/skills/handover/SKILL.md contents.
- The remote PR bodies.
