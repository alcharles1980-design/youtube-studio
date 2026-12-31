# The team: one specialist for every stage, and what each hands the next

On trial since 13 Dec 2026 (Albert: "an agent developed for each segment of the process... the first person to handle
that aspect, and that we will develop and train and upskill over time"). It becomes standard when he says so
(QUALITY_STANDARD section 5). This page **changes no gate and no rule**: the gates are `channel/QUALITY_STANDARD.md`,
the steps `channel/PRODUCTION_PROCESS.md`, the engine `channel/ENGINE.md`. It says **who is first to handle each
stage, what they may touch, and what must be true when they hand over**. How they are trained: `evals/README.md`.
The research behind it: `research/2026-12-13_agents-and-tools.md`.

## 1. The roster (`.claude/agents/<name>.md`; `python3 scripts/engine.py next` names the one to use)
| Stage (status.md section) | First to handle | Writes | Checked by (fresh context) | Its numbers |
|---|---|---|---|---|
| The pass itself; 0 Start | **showrunner** | Now line, handoff notes, gate log | Albert | brake breaches 0 |
| 1 Topic and research | **scout** | `research/`, `packaging.md`, `brief.md` | Albert (approval 1) | proposals accepted first time |
| 1 The facts | **source-researcher** | `claims.yaml`, Sources | fact-checker | rows on primary sources |
| 2 Story outline | **story-editor** | `outline.md` | a fresh outline read | outlines passing first time |
| 3 Script | **scriptwriter** | `script.md`, `drafts/` | cold-reviewer, fact-checker | cold score in round 1; rounds |
| 4 Script review | **cold-reviewer**, **fact-checker** | a review each (read-only) | Albert's own reading | agreement with Albert; facts escaped 0 |
| 5 Lines, 7 Voice | **voice-producer** | `voice/` | qc-inspector | lines voiced again |
| 6 Pictures | **art-director** | `visuals/` | a fresh picture review | REAL findings in round 1 |
| 8 Opening test, 9 Render, 11 Store | **render-engineer** | renders, `media.json` | qc-inspector | full re-renders |
| 9 Checks | **qc-inspector** | `audits/` (the QA report) | Albert's watch (approval 3) | problems Albert finds that it missed |
| 10 Package | **packager** | `metadata.json`, `UPLOAD.md`, `thumbnail/` | compliance-officer | A/B results; package findings |
| 10 Safety and policy | **compliance-officer** | a review (read-only) | Albert (approval 4) | policy problems after publishing 0 |
| 12 Publish and learn | **analyst** (Albert uploads) | scoreboard, retention reading, lesson proposals | coach | lessons accepted |
| All of them, over time | **coach** | `evals/`, agent and skill changes through the test loop | Albert monthly; CI | golden pass rate; lessons held by words only |
| The whole operation, across videos (added 17 Dec 2026) | **project-manager** | nothing tracked: the report (`python3 scripts/pm.py report`), INBOX rows as proposals, a handoff note | Albert; `tests/test_pm.py` | REAL findings open 0; asks open over 7 days 0; branches unmerged over 7 days 0 |

The general agents stay for everything that is not a production stage: **researcher**, **builder**, **verifier**,
**reviewer** (repo and tool work), **archivist** (handover), **security-reviewer**, **integrator**, **skill-smith**
(the coach uses its procedure for skills), **router** (it sends "run the engine" to the showrunner).

Stage order: written once, in `channel/AGENT_STANDARDS.md` section 2a (the sections of `content/_template/status.md`). [stage-order: 4 > 4b > 5 > 6 > 7 > 9]
In the roster above, "8 Opening test" means status section 4b (the opening is no longer section 8); "9 Render" is still section 9. The viewer test (gate 4, `pipeline/qa/value_review_prompt.md`) has no row of its own: a fresh agent runs it, and it is part of stage 4 (Script review) (added 14 Dec 2026, setup review).
(Dated lines, 17 Dec 2026, agent audit (Albert, 03:47 ET: "ensure that all the various separate agents we have are up to date"). They correct the roster above where it differs:
- Section 4b (the opening) is shared by three cards, the one shared section: **voice-producer** (hook lines, hook voice), **art-director** (`visuals/hook_page.py`), then **render-engineer** (the opening render, the opening review, the pre-Albert boxes). `scripts/engine.py` names the one agent for each 4b box. This replaces "8 Opening test" in the render-engineer row: section 8 has held no box since 14 Dec 2026. The render-engineer also owns process step 18d (tidy GitHub, status section 11); step 15 is the qc-inspector's.
- Every other section has exactly one primary owner card (its **Owns:** line says `status.md section N`); a card that owns part of a section says so ("the claims box of status.md section 1", "the fact half", "the safety boxes"). `tests/test_card_ownership.py` checks this, and that every tool the template and `channel/CHECKLIST.md` cite is named on a card.
- Row "4 Script review" and row "10 Safety and policy": "a review each (read-only)" now means: cold-reviewer, fact-checker and compliance-officer have Write and write ONLY the one report path their brief gives (`scripts/review.py save` rejects the review if any other file changed); the qc-inspector writes no file (its tools write into `audits/`).)

(Dated lines, 17 Dec 2026, orchestration and project management (Albert, 04:38 ET: "Do we have an orchestration agent and a project manager designated agent to separately oversee and coordinate..."). They add to the roster above and change no gate:
- **The orchestration agent is the showrunner** (the main chat's role, `.claude/agents/showrunner.md`): it runs the engine pass for each video, hands each step to the specialist `engine.py next` names, and stops at every brake and every approval of Albert's. The **router** is its helper: it only chooses the next agent for a request and returns `NEXT / WHY / APPROVAL NEEDED`.
- **The project manager is new** (`.claude/agents/project-manager.md`; before this nobody owned the view across videos). It owns the cross-video plan, the hygiene of Albert's queue (`ops/asks.yaml`: open too long, answered but still open, duplicates, blocking asks never put to him), deadlines and overdue items, `ops/SCHEDULES.md`, spend against the budgets, unmerged branches and work copies, the risks register and a weekly coherence sweep. Its tool is `scripts/pm.py` (`report`, `risks`, `plan`, `check`, `sweep`): it reads the engine, `state.py` and `evals.py`, recounts nothing and writes no tracked file.
- **Limits:** the project manager reports and proposes; it makes no content, ticks no box, writes on none of Albert's boxes (the main chat asks with `scripts/approve.py ask`), changes no agent card (the coach does) and no rule (Albert decides), and starts, merges or deletes nothing. The showrunner runs `python3 scripts/pm.py check` at the start of a session and hands queue, schedule, spend and risk work to it. `pm.py check` exits 1 on a REAL finding: an answered ask still open, an engine STOP no open ask lists, an overdue INBOX row, a branch on origin unmerged for more than 7 days (thresholds ours, 17 Dec 2026, awaiting Albert), or `state.py` crashing; the budgets are the engine's own STOPs, which an open ask with `stop: "month-budget"` (or `video-budget`, `wip-limit`) lists. The 3-day and 7-day figures for asks and branches are ours as well, awaiting Albert.)
- (Added 17 Dec 2026, structure review.) The project manager **audits** `ops/SCHEDULES.md`; it does not own it (the archivist or the main chat writes a row it proposes). It writes INBOX rows (`python3 scripts/evals.py inbox ...`) and a handoff note; `pm.py` itself writes no tracked file. The 16th specialist (the project manager) was added on Albert's request of 17 Dec 2026, 04:38 ET, which is the measured reason section 2's "do not add a sixteenth" asks for. Section 12's box "Lessons written back ..." is the showrunner's, not the analyst's.

## 2. What makes this work (and what would break it)
- **Few and narrow.** Our stages run one after another, so a specialist earns its place by focus, limits and a number
  it owns, not by speed. Several agents cost several times the tokens of one; do not add a sixteenth without a
  measured reason (evals/README.md, "split or merge").
  (Added 19 Dec 2026, Albert: "optimize them starting from now"; `channel/ENGINE.md` section 10.) Where stages do not depend on each other they now
  run side by side: picture parts by several art-directors at once (one card, several runs; `scripts/spec_join.py`), the body voice beside the
  pictures, the fact and pictures reviews together. No new agent was added; the parallel runs share the folder, so each writes only its own files
  and runs no git command that writes, and the showrunner commits each hand-back (`step_done.sh --add ... --agent ...`).
- **Least privilege, set in the agent file.** The three reviewers (cold-reviewer, fact-checker, compliance-officer)
  and the qc-inspector have no Write or Edit tool: they return a review and the caller saves it in `audits/`. The
  cold-reviewer can only read. The other three keep a shell, because they must run the checks; their files tell them
  to change nothing, and the repo check fails if a Write or Edit tool is ever added to any of the four. A specialist never changes its own file or a
  skill it uses: a change to a specialist's file goes through the coach and the test loop (`evals/README.md`). Skills
  keep their existing route as well (`learning/LOOP.md`, the skill-smith); for a production skill that route now ends
  in the same test loop. Nobody uploads, posts or deletes: that is Albert's (`.claude/hooks/publish_guard.py` backs it).
  One specialist, the scout, has no tool list and so inherits every tool: that is what lets it use the research
  connectors. The "Never" list in its file and the publish guard are what hold it.

  (Corrected 17 Dec 2026, agent audit: replaces "The three reviewers (cold-reviewer, fact-checker, compliance-officer) and the qc-inspector have no Write or Edit tool ... The cold-reviewer can only read" and "the repo check fails if a Write or Edit tool is ever added to any of the four". Since 15 Dec 2026 the three reviewers hold Write and write only their one report path (`review.py save` rejects any other change); none of the four holds Edit, and the repo check fails if one ever does; the qc-inspector holds no Write.)

  (Dated lines, 14 Dec 2026 ET (setup review). The hooks did not fire in the cloud session of 14 Dec, so "`publish_guard.py` backs it" is not a guarantee. What is real: no command in the repo uploads, and `bash scripts/ship.sh "<title>"` is the only way work reaches main. The scout no longer inherits every tool: `.claude/agents/scout.md` now lists its tools (reading and writing files, search and fetch, and the seven NexLev research tools), so the two lines above are out of date on that point.)

- **Same-day pointers (added 14 Dec 2026, self-improvement loop; on trial):** when a new correction or flaw turns up, the
  showrunner may add a same-day POINTER only (the flaw ID and one line) to `channel/AGENT_STANDARDS.md` section 3 and to the
  agent files it touches, so no agent repeats it before the coach has worked on it. The coach must lock the pointer with a
  check or a golden case within 7 days, or it is dropped. Any new style rule needs Albert's yes (QUALITY_STANDARD section 5).
  The showrunner changes nothing else in an agent file.
- **Albert's notes into the rule pages the same day (gate 13; added 17 Dec 2026, agent audit):** the **showrunner** writes the `channel/PILOT_LESSONS.md` / `channel/SCRIPT_FLAWS.md` rows, the checklist and template lines and the pointers the same day; the **coach** locks each lesson with a check or a test and is the one who changes card text; the **analyst** only proposes (retro, handoff line 6).
- **Every maker ends every task the same way (added 17 Dec 2026, agent audit):** a `handoff/NN-<from>-to-<to>.md` note with all six lines (section 4), the boxes done listed with their evidence, check reports saved in `audits/`, and a reply of at most 10 lines with the path. A stage is not done until its note exists; the main chat ticks the boxes from it as the work happens (on video 2, sections 5-9 stayed unticked while the video was rendered twice). Sub-agents never send anything to Albert: a cut reaches him only through `python3 scripts/deliver.py` (Hugging Face, `media.json`, `scripts/pre_albert.py`; it refuses on a FAIL).
- **A reviewer is always a fresh context.** It sees the work and its sources, never the writer's reasoning. The writer
  never reviews its own work; a reviewer never edits.
- **The engine decides the order, not an agent.** The showrunner reads `scripts/engine.py`; it cannot skip, reorder or
  waive a gate, and it stops at Albert's five approvals at every level.
- **Things that are better as skills than as agents:** search wording, chapters, captions, comment drafts, sound
  effects, thumbnails in code, working a number out again. They are steps inside one owner's job.

## 3. The contracts: what one stage must hand the next (`python3 pipeline/qa/contract_check.py content/<folder>`)
Most of what Albert found by eye in the pilot was a broken handoff. These are checked by code before money is spent.
| Before | Must be true | Check |
|---|---|---|
| the script is reviewed | every number spoken has a row in `claims.yaml` with a dated source; our own arithmetic is worked out again; no new name the voice has not said | `--stage script` |
| a voice job is paid for | the lines still say what the script says; the video carries what is ours (three "after watching" lines, a sum of our own, data we pulled and kept) and every sourced row can be checked again (`channel/VALUE.md`, 14 Dec 2026) | `--stage voice` |
| a render starts | one picture entry per paragraph; no step that is never shown; every number drawn is in the script or ledger; the timings match the lines | (the default) |
| the package goes to Albert | `package_check.py`, `safety_check.py`, the compliance review | gate 11 and 11b |
| Albert uploads | no figure is past its re-check date | `--stage upload` |
The **claims ledger** (`claims.yaml`, format in `content/_template/claims.yaml`, worked example in the pilot's folder)
is the centre of it: **nothing is said in a script that has no row in the ledger**, and the row comes first. A row is
primary, secondary, our own arithmetic (worked out again by the check) or a made-up example used to explain (said as
an example). Words in quotation marks are the source's exact words.

## 4. The handoff note (`content/<folder>/handoff/NN-<from>-to-<to>.md`; template in `content/_template/handoff/`)
Five lines (six from 15 Dec 2026), so the next agent (or another AI, or a new chat) starts from facts and not from a conversation:
1. **Done:** what was made or changed, and the files.
2. **Checks run:** each command and its result.
3. **Open doubts:** anything unsure, with the line or file.
4. **For the next stage:** what it needs to know that the files do not say.
5. **Definition of done met:** yes or no (if no, why it is being handed over anyway).
6. **Suggestion:** <one change to a rule, check, prompt, agent or skill, with its flaw ID or NEW, and the evidence; or "none"> (from 15 Dec 2026; the coach reads these weekly, `evals/INBOX.md`, `learning/LOOP.md` section 6)
A reviewer writes no file: it ends its report with these lines, and the showrunner saves the report in `audits/`,
files the note and marks the boxes from it.

(Correction, 14 Dec 2026 ET (setup review): the note has six lines; line 6 is the suggestion. The date "15 Dec 2026" above is 14 Dec 2026 ET.)
(Correction, 17 Dec 2026, agent audit: replaces "A reviewer writes no file". The cold-reviewer, fact-checker and compliance-officer write their full report to the one path their brief gives and end it with these six lines; the showrunner runs `review.py save`, files the note and marks the boxes from it. The qc-inspector writes no file and ends its reply with the six lines.)

## 5. Getting it right the first time (the order of checks)
Catch it on the cheapest thing that shows it: the outline before the script, the script before the lines, stills
before voice, the 45-second opening before the full render. A problem found in a render costs an hour; the same
problem found in the ledger costs a minute. Each agent's file lists the checks it must pass before it hands off.
Still a human's call: tone and taste, whether a caricature is fair, how the hook's key lines sound, pace. That is
why Albert's opening test and full watch stay. The **review pack** (`pipeline/qa/review_pack.py`, process step 15b)
puts the riskiest moments of a cut in front of him first, in about three minutes: the opening, one clip from every
chapter (chapter starts, numbers on screen, people named or quoted, lines the checks flagged), and the end card. It is
an addition to the full watch; only Albert can make it a replacement.

(Added 30 Dec 2026, ours.) **One exception to "the source-researcher writes the ledger":** `scripts/ledger_apply.py`, run by the scriptwriter, writes `says` alone, and only where the row's own fields already hold every figure, date, name and quotation in the new wording; the commit-msg hook re-checks the staged file. Everything else goes back to the source-researcher. Before the script, the outline passes `pipeline/qa/outline_check.py` and one fresh read (`channel/ENGINE.md`).
