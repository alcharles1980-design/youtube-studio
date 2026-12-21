# Review 04: the team's design (agent files, roles, tools, reading load, orchestration)

Reviewer 04 of 11, independent, read-only. Repo `youtube-studio`, branch `process/setup-review`, commit `16f6db0`
(the repo moved to `de03d40` and `5aeb541` while I worked; anything run against the live folder says "live repo").
Date 14 Dec 2026 (ET). I did not read the other reviewers' reports.

How the evidence was gathered: every file named in the brief was read; tools were run only in a scratch copy
(`/tmp/setup_review/clone_04`); my own small scripts are in `/tmp/setup_review/04_work/` (`paths.py`, `paths2.py`,
`fm.py`, `load.py`, `dup.py`, `skillver.py`). `tests/check_repo.py` was read, not run. No connector tool was called.

## 1. Verdict

**The team is well drawn on paper and only partly real in the place where the work runs.** The 15 specialist cards
are consistent, every path in them exists (245 backticked path-like words tested; the six flagged are outputs
still to be written, a generated file or not paths), the
engine, the version stamps, the contract checks and 180 golden cases are solid. But five things undercut it:
(1) none of the nine Claude Code hooks fires in the cloud workspace, so the publish guard, the retro gate, the
correction detector and the "who ran" ledger are words only there; (2) the showrunner is written as a subagent
that starts other agents, which a subagent cannot do, so the real showrunner is the main chat, bound by nothing;
(3) "read-only reviewer" is a line in a file that a launch does not have to honour (I was launched read-only
holding Write, Edit and a shell); (4) the same stage-to-owner map and the same checks live in about ten places
and have already drifted, and the agent cards grew 40% in one day; (5) the engine is stopped today by its own
last change while the repo check stays green. On "ready to connect to another AI": the bundle is 62,000 words
and leaves out the state of the video in work, and one template update would overwrite the channel's entry files.
None of this needs a rebuild. Most fixes are small scripts and deletions.

## 2. Findings (most serious first)

Labels: REAL / cosmetic / safe-but-noted. Effort S (under an hour), M (half a day), L (more).

| # | Label, severity | Finding | Evidence | Smallest fix | Effort | Albert decides |
|---|---|---|---|---|---|---|
| F1 | REAL, high | **The Claude Code hooks do not run where the work is done.** Publish guard, retro gate, correction detector, objective line, agent ledger: all off in the cloud workspace. Git hooks do run. | Probe: a shell line containing `pg_sleep` ran (exit 0); `.claude/hooks/pre-tool-use.sh:33` blocks it when the hook is live. About 70 shell calls and one Skill call by me inside the repo left `sessions/logs/` with only `.gitkeep` and no ledger file (`post-tool-use.sh:14,18-20` write both). In the whole git history the ledger holds one event: `session_start` (01b5724). `python3 scripts/metrics.py` (clone): "ended 0 · stop wrap-ups 0 · guardrail blocks 0 · corrections 0", no "agents used" line, though retros record 14 corrections. Claude's own store is `/root/.claude/projects/-home-claude`: the session's project folder is `/home/claude`, not the repo, so the repo's `.claude/settings.json` is not the session's settings. `evals/LESSONS_INDEX.md` counts lesson 69 as held by "tool named: user-prompt-submit.sh", a hook that did not fire. | Treat "no hooks" as the normal case: what must hold moves into scripts and git hooks (F2, F8, F16). `scripts/session.sh start` and `engine.py check` print "HOOKS: not running" when a heartbeat file written by a hook is missing, and list what is off. Then choose: open the channel as its own cloud environment (project folder = the repo), or add hooks at workspace level. | S (banner), M | yes (how the workspace is opened) |
| F2 | REAL, high | **Publishing and paid tools are protected by prose only, and the scout, which reads untrusted YouTube text, holds every connector tool.** | `scout.md:1-5` has no `tools:` line (inherits all); `TEAM.md:43-44` and `scout.md:13` say so. A subagent with no tool list in this session (me) is offered `mcp__Supabase__execute_sql`, `apply_migration`, `mcp__Cf_new__execute`, Netlify deploy updaters, `mcp__claude-code-remote__create_trigger`, `mcp__vidIQ__vidiq_video_upload`, `vidiq_update_video`, `vidiq_social_post_publish`, `vidiq_generate_video` (paid credits). `publish_guard.py:26` exempts servers named claude, supabase, cf_, netlify from any check, and `generate` counts as a read (`:21`). `.claude/CLAUDE.md:45`: keys live in Supabase `app_config`. Albert, 14 Dec: "our own tools first" (`yt-video-research/SKILL.md:21`), so the reason for inheriting everything is gone. And F1: the guard is not running. | Give the scout a tool line: `Read, Grep, Glob, Bash, Write, Edit, WebSearch, WebFetch` plus the few read-only research connector tools Albert names. Repo check: every specialist has a tools line; no agent that reads the web holds a connector write tool. In claude.ai, set the vidIQ and NexLev write tools (upload, update, publish, reply, remove) to ask or off: the only guard that works without hooks. | S | yes (which connector tools; connector settings) |
| F3 | REAL, high | **The engine is stopped by its own last change, and the repo check cannot see it.** `next` says WAIT; no new topic can be put to Albert through the engine. | Live repo: `python3 scripts/engine.py check` prints `STOP 2026-12-12-buffett-real-engine: approval ticked without Albert's word in the form **Albert (D Mon YYYY):** "his words"`, exit 1; `next`: "NEXT: WAIT ... a STOP brake is on". The box is the pilot's 13 Dec approval (`status.md:58`), written the old way; the new form came in b54e38f (14 Dec 22:29). `tests/check_repo.py:65` still looks for the old text `'approval ticked with no date'`, which `engine.py:186` no longer prints, so 16f6db0 is "repo check green" with a STOP on. In my scratch copy, rewriting that one line gives 0 STOP and `NEXT: ASK topic 31`. An agent may not rewrite Albert's box, so the engine cannot clear this itself. | `check_repo.py:65`: match `'approval ticked'` (better: call `engine.brakes()` and fail on any file-fault STOP). `engine.py`: accept the old wording on boxes dated before 15 Dec 2026, or name the pilot's box as accepted. `ENGINE.md:122` and section 1: state the one written form. | S | no |
| F4 | REAL, high | **In this workspace the 11 yt-* skills load from the home folder, not the repo, and the home voice file is stale.** The 14 Dec banner ("read AGENT_STANDARDS; our rules win") never reaches the packager or the analyst here. | `Skill(yt-seo)` returned "Base directory for this skill: /root/.claude/skills/yt-seo", with no Capital Unwrapped banner and no "Gotchas (youtube-studio)". All 11 home copies (11 Dec 22:12) differ from the repo's. `/root/.claude/youtube/voice.md` exists and still says "calm, clear AI voice", "Short sentences. One idea at a time", "Long videos: 6-10 minutes"; `channel/voice.md` says lively but natural (R13), ideas linked (R10), 12-16 minutes. Step 1 of six yt skills reads the home file first (`yt-script/SKILL.md:28`). `packager.md:12` uses yt-package, yt-seo, yt-chapters; `analyst.md:12` uses yt-retention, yt-comment. | Remove `~/.claude/skills/yt-*` and `~/.claude/youtube/voice.md` from the workspace setup (or rename the repo's skills with a `cu-` prefix). In the repo copies change step 1 to `channel/voice.md`. `session.sh start` warns when a home skill has the name of a repo skill. | S | yes (his workspace) |
| F5 | REAL, high | **The showrunner cannot work as written.** It is a subagent told to hand steps to other agents; a subagent cannot start agents and its tool list has no agent tool. The real showrunner is the main chat, which no card, tool list or check binds. Its card also contradicts itself and the standards card. | `showrunner.md:4` tools `Read, Grep, Glob, Bash, Write, Edit`, `:5` model sonnet, `:9` "hand each step to the agent it names"; `router.md:37` "Subagents cannot start other subagents"; `commands/engine.md:5` "the **showrunner** agent runs it". The main chat acted as showrunner on 14 Dec: `audits/2026-12-14_scorecard_draft5c.md:7` "saved by the showrunner, Part 1 condensed"; gate log: "draft 5 REAL was a showrunner edit widening a source"; INBOX i002. `showrunner.md:15` "Never: Write or change content" against `AGENT_STANDARDS.md:35` "a showrunner edit goes through fact_diff..."; `showrunner.md:11` (add corrections to "the standards card, the flaw list, the rules, the checklist, the template and the agent files") against `:12` ("a same-day POINTER only"). | Say it in TEAM.md and the card: the showrunner is the main chat's role. Turn its hand jobs into commands (section 8 and 9: `review.py launch/save`, `engine.py brief/done/approve`). One rule on whether it may ever change a script line; delete the other. | M | yes (may the main chat edit content: one answer) |
| F6 | REAL, high | **One documented command, the template update, would overwrite the channel's entry files, routes and integration pages.** | `scripts/install.sh:24-31` lists `.claude/agents`, `.claude/hooks`, `.claude/CLAUDE.md`, `.claude/settings.json`, `learning/LOOP.md`, `scripts/handoff.sh` as shared; `:96-99` copies them over on `--update`, and `integrations/` too; `:63` replaces AGENTS.md when its first line is the template's (it is). Files here that differ from `/home/claude/agent-team-template` (both 5.2.0): AGENTS.md (+25 lines, the whole content section), `.claude/CLAUDE.md` (+3: content quality, engine, own merges), `.claude/settings.json` (+9: the publish guard), `learning/LOOP.md` (+7), `router.md` (+3), `reviewer.md` (+1), `user-prompt-submit.sh`, `integrations/REGISTRY.md`, `others.md`, `SECRETS.md`, `scripts/handoff.sh`, `check_feeds.py`, `archive-session.yml`. Only the settings loss would be caught (`check_repo.py:71`). | Change line 1 of AGENTS.md (the installer then keeps the file). Put the content rules in a root `CLAUDE.md` (`install.sh:11` never touches it). Send the general edits upstream to the template, or add a `keep:` list to `.agent-team.yaml` that the installer honours. Repo check: AGENTS.md names AGENT_STANDARDS.md and QUALITY_STANDARD.md. | S to M | no |
| F7 | REAL, high | **The bundle for "another AI with no repo access" is 62,000 words and leaves out the state of the work.** | Scratch copy: `bash scripts/handoff.sh youtube-studio` wrote 3,580 lines, 62,464 words, 384 KB. It carries 20 pages in full, up to 400 lines each (POLICY.md twice: `handoff.sh:35` lists it at both ends), but not `channel/AGENT_STANDARDS.md`, no video's `status.md`, no handoff note, no `engine.py next` output. `continuity/BOOTSTRAP_PROMPT.md:4` calls it "the complete state"; `:6` gives the trading rules as the non-negotiables. `projects/youtube-studio/STATE.md` "Next step" still says the engine asks which topic is video 2. | `handoff.sh <project> --video <folder>`: the content part of AGENTS.md, AGENT_STANDARDS, `engine.py check` and `next`, that video's status.md and last handoff note, the next stage's card and the pages its row names. Aim under 900 lines. Remove the duplicate. A check that the bundle builds and holds those parts. | M | no |
| F8 | REAL, medium to high | **"Read-only reviewer" is a line in a file, not a property of a run.** | I was launched "read-only" with Write, Edit and Bash in my tool list. `check_repo.py:132,144` checks four names for Write and Edit only; three of the four keep a shell (`fact-checker.md:4`, `compliance-officer.md:4`, `qc-inspector.md:4`); the fact-checker has web tools and a shell together. `qc-inspector.md:13` says its tools write into `audits/` while `:17` says it changes no file. The `reviewer` agent (the "fresh agent" for the outline read, pictures review, viewer test, sweep, confirmation) is in no read-only list and has a shell. `AGENT_STANDARDS.md:35` has every brief start "read ... your agent file first", which is only needed when the card is not the agent's own instructions. | Section 8: the launcher runs the tools, reviewers get Read, Grep, Glob and one write path outside the repo, and a before-and-after comparison of the working tree proves nothing changed. Works without hooks. | M | no |
| F9 | REAL, medium | **The writer's handoff note is addressed to the reviewers and carries the writer's reasoning; a "cold" round read the previous scorecard.** | `handoff/12-scriptwriter-to-reviewers.md` ("scriptwriter to cold-reviewer and fact-checker") lists each old and new line with the finding it answers, and "Open doubts". `cold-reviewer.md:12,14`: "Not the outline, the drafts or the writer's notes", "Never: Read the writer's reasoning". `scriptwriter.md:17` hands off to the reviewers "with a handoff note". `scorecard_draft5d.md:9`: read "the 5c scorecard", then gave a new score (87). | The writer's note goes to the showrunner. The reviewer's brief lists the only files it may open and names `handoff/`, `drafts/`, `outline.md` and earlier audits as closed. A confirmation round confirms fixes and gives no new score. | S | no |
| F10 | REAL, medium | **Four kinds of review have no owner card, no prompt or no saved record.** | Outline read: no prompt in `pipeline/qa/` (only cold, fact, value, visual, compliance, benchmark); scores "66, 73, 77" exist only in `evals/gate_log.csv`; none of the 46 files in the video's `audits/` is an outline read. Viewer test: one sentence inside `cold-reviewer.md:20` ("a second fresh context runs..."). Pictures review: "a fresh agent" (`art-director.md:18`). Sweep: `handoff/10-sweep-to-scriptwriter.md`, no such agent. Thumbnails and titles: read for policy only (`compliance-officer.md:12`), never for "would I click, can I read it at phone size". | One table of review kinds (prompt, inputs, pass rule, file name, box) and two new prompts (outline, package). All go through the same launcher. | M | no |
| F11 | REAL, medium | **The agent cards grew 40% in one day, and the repo check itself forces flaw IDs to be copied into them.** | Words in the 15 specialist files at 3f2cdae (13 Dec 23:46) against now: 5,086 to 7,142 (+40%); source-researcher +75%, fact-checker +69%, showrunner +54%. 24% of all specialist text is sentences repeated word for word in two or more cards (`dup.py`). 25 flaw-ID mentions sit in cards, 21 of them also in AGENT_STANDARDS. `check_repo.py:265` fails when an ID "is named in no file of .claude/agents/". Against `coach.md:9` ("without making its instructions longer") and `evals/README.md:13` ("Words are the last resort"). | Cards hold the job, the limits and the handoff. Stage rows, flaw IDs and dated paragraphs move to a generated per-stage card (section 5). Lint: 450 words a card at most; no dated paragraph older than 7 days; replace the "ID must be in an agent file" rule with "ID has an owner stage in one table". | M | no |
| F12 | REAL, medium | **Two learning loops, two inboxes, no trigger, and the "done twice, make it a skill" counter cannot count.** | `learning/LOOP.md` sections 1-5 (retro, `learn.py`, QUEUE, skill-smith) and section 6 with `evals/INBOX.md` (coach). `skill-smith.md` never names the coach or evals, though `TEAM.md:40-42` says a production skill's route ends in the test loop. INBOX: 8 rows, `seen` blank on all; no script reads INBOX.md, so "locked within 7 days or dropped" has no clock. Coach: "manual, no cron" (`ops/SCHEDULES.md`), 0 gates on the scorecard. The nightly job takes its no-key path (issue 44, updated 15 Dec 03:46 UTC): nothing is applied. `.claude/skills/BACKLOG.md`: 34 candidates, 33 at "1×", "Done" empty; `learn.py:98-131` matches procedures by exact name, so "Script review", "Scorecard review round...", "Visual review", "pictures", "picture review loop" never add up. Retros have no field for how an agent did (`retro.schema.json`). | One inbox: `learn.py` builds INBOX rows from retros and handoff line 6; QUEUE becomes a view of it. `evals.py inbox` lists unseen rows and pointers past 7 days; `engine.py check` warns. `retro.py` takes a procedure name from the existing list (or `--new`). skill-smith card: production skills and prompts go through the coach's loop. | M | no |
| F13 | REAL, medium | **The stage-to-owner map lives in about ten places and has drifted; the engine names one owner per section, not per box.** | `TEAM.md:21` and `render-engineer.md:10` own "section 8"; the template has none since 14 Dec (it is 4b). Video 2's status.md has both 4b and 8, so `next` lists the same approval twice ("opening test v4 sent", "v1 sent"). `engine.py:66-69` gives "render-engineer" for all seven boxes of 4b; two are voice, one is pictures, two are the showrunner's. `ENGINE.md:72-75` still maps stages to researcher, builder, verifier. PRODUCTION_PROCESS says "Claude" and "a fresh agent". `.claude/CLAUDE.md:21-33` lists none of the 15 specialists. `README.md:37-41` counts 13 agents, 10 skills, 20 commands (now 28, 23, 22). Other copies: AGENT_STANDARDS section 2, `check_repo.py:130-132`, `evals/levels.yaml`, each card's "Owns" line. | `ops/stages.yaml`: box, owner, inputs, outputs, checks, approver. Generate TEAM section 1, AGENT_STANDARDS section 2, the engine's two maps and the template's owner tags from it. Engine warning for a box the template no longer has. | M to L | no |
| F14 | REAL, medium | **Every agent starts with rules for another business, and the entry file gives subagents the main chat's closing duties.** | My start-up context held 11 instruction files from 4 repos: 983 lines, 14,604 words; this repo's own are 164 lines, 2,293 words (the quant lab's CLAUDE.md alone is 473 lines, 7,935 words). Inside this repo's two entry files (122 lines; under the 200 budget) about 27 lines are trading or template only. `AGENTS.md:53-55` ("After every task: write a retro", "Before you stop: update the session file, STATE.md, MEMORY and DECISIONS, and commit") is "for every model" and reaches read-only reviewers. `.claude/CLAUDE.md:17`: read the objective from `sessions/active/<branch>.md`; none exists for this branch. | Section 6. One line: subagents follow their card; retro, session file and commits belong to the main chat. Reviewers start without the entry files (an agent-file setting; test on one first). Work on the channel in a session opened on this repo alone. | S to M | yes (workspace) |
| F15 | REAL, medium | **The account-level copies of the channel's own skills are stale and show up beside the repo's.** | Synced `capital-unwrapped-brand`: version 1.3.0 (12 Dec); repo: 1.14.0 (120 changed lines, no standards banner). Synced `yt-video-research` lacks the banner. Both names appear twice in this session's skill list. `dist/` holds one 12 Dec package and is git-ignored. `INDEX.md:25` says 1.13.0. A phone chat has only the old copies. | After a version change of these two skills: `package_skill.sh`, then a line under "Waiting on Albert" to upload it (only he can). Or drop the account copies and say so in INDEX. | S | yes |
| F16 | REAL, medium | **No owner and no tool records Albert's approval; every card says "never tick it".** | Last line of all 15 cards; `showrunner.md:10` "(never Albert's)". The written form is explained only in the template header and `pipeline/qa/README.md:34`; `ENGINE.md:122` gives the old rule. The hook that could keep his words is off (F1). QUEUE idea: "Provenance for Albert's word". | `python3 scripts/engine.py approve <folder> "<box>" --words "<his words>"`: refuses a box that is not his or not yet asked, writes the form with the date, ticks it, copies the quote to `memory/DECISIONS.md`, commits. Cards: only the showrunner, with this command, the moment he answers. | S to M | no |
| F17 | REAL, low to medium | **The round limit and the handoff notes are rules nobody counts.** | `ops/engine.json` max_fix_rounds 3; `ENGINE.md:118` "no tool counts them"; gate log rounds: scriptwriter 6, fact-checker 6, story-editor 4, art-director 4, cold-reviewer 4. `handoff/`: 12 notes, all from the script loop; none from voice, pictures or render, though 4b has six ticked boxes and four opening tests went to Albert. | Rounds come from the review log (section 8); `engine.py check` stops at the limit until Albert's word. `engine.py done` writes the handoff note's skeleton. | S to M | no |
| F18 | REAL, low | **Agents are pointed at things that are not there or do nothing.** | `check_feeds.py --integrations` (`integrator.md:10`, `integrations/REGISTRY.md:4`): the flag is not in the script; it runs the 2 feeds, so 13 integrations have no health check. `kb/learnings.md` (`researcher.md:9`); `lib/clients/` (`integrator.md:9`); `sessions/logs/screens/` (`ui-tester.md:11`); `wrangler.toml` and `get_advisors` with no connector tool (`security-reviewer.md:8-9`); `visuals/refs/` (`art-director.md:11`) is not in the template. 0 of 23 skills have `tests/cases.md` (`skill-smith.md:12`). 5 INDEX rows disagree with their skill: 4 versions, 1 date (`skillver.py`). The repo check tests paths in channel pages, not in `.claude/agents/` or `.claude/commands/`. | Add both folders to the path check. Write or remove the flag. `refs/.keep` in the template. skill_lint compares INDEX with each skill. | S | no |
| F19 | REAL, medium | **Nothing tests the judges.** The reviewers are the team's main quality gate, and the only measure of them is what Albert finds later. | 180 golden cases pass (clone); all four sets test tools (ai_tells 9, contract_check 122, safety_check 32, spoken_sha 17). 9 of 15 agents have no case and by `evals/README.md:54` cannot leave L0. Three cold rounds scored 80, 83, 83; a sweep then found 38 REAL. Pictures: 16, 13, 5, 9 REAL over four rounds, 2 more from Albert; lessons 60, 61, 64, 65, 67 are "words only". | Planted-fault tests: take a passed script, plant five known flaws (a fact said twice, a number that differs from the ledger, an advice line, an unsourced claim, a date said twice), run the reviewer, score what it finds. Run on every prompt change and monthly. The same for stills. | M | no |
| F20 | safe-but-noted, low | Smaller points. | Line budgets are met with long lines: MEMORY.md 149 lines, 3,770 words, +46% in a day, condensed three times on 14 Dec. `engine.py:44` compares dates with the machine's clock (`scripts/clock.py` arrived in 5aeb541 during this review; not yet used by the engine). The archivist runs on the smallest model yet condenses memory and records decisions. `evals/levels.yaml` is read by no tool. `.github/workflows/sync-to-projects.yml` and the lower half of README.md are template leftovers. `sessions/active/main.md` says "Status: done" while `main.state.json` says "in_progress". The research scripts are kept in two places, `pipeline/research/` and the skill (checked equal by the repo check: good). | Budgets in words. Engine imports the clock. Archivist on the middle model. | S | no |

## 3. Each agent (28 files)

All 28 front matters parse; every `name` equals its file name; every file has a description and a model; 27 have
a tools line (the scout has none). Two generations: 15 specialist cards with the same 11 parts (Job, Owns, First,
Reads, Writes, Never, Before you hand off, Done when, Hand off to, Checked by, Your numbers) and 13 short template
cards. "Missing" = named in the card and absent from the repo.

### 3a. The 15 Capital Unwrapped cards

| Agent (model) | Tools: fit? | Input, output, done, handoff | Missing | Conflicts, copies | Fix |
|---|---|---|---|---|---|
| showrunner (sonnet) | Wrong shape: no agent tool, and a subagent cannot start agents (F5) | Clear, but "Done when ... Albert has one message" and the pass itself are the main chat's | none | Lines 11 and 12 disagree on what it may edit the same day; line 15 against AGENT_STANDARDS:35. Its card does not say: stamp at launch, attach tool outputs, save word for word | Make it the main chat's role card; commands for the hand jobs |
| scout (sonnet) | Far too wide: no tools line, every connector (F2) | Complete. Done-when needs the showrunner (send to Albert) | none | Its "Before you hand off" checks also stand in the standards row, the research skill, the template, CHECKLIST and FIRST_CUT. "coded by two agents separately" names no second agent | Tool line; point to the row |
| source-researcher (opus) | Web, shell and write together; needed for pulls, so run it without connectors | Clear owner of `claims.yaml`; good checks | none | Longest card (629 words, +75%). Lines 20-21 copy `data/SOURCES.md`; the same sentence is in `fact-checker.md:20` | Shrink to pointers |
| story-editor (opus) | Right (no shell) | Clear | none | Line 13 "Writes: `outline.md` only" against line 20 "copy it to `metadata.json`" (the packager owns that file). No tool or prompt checks the outline (F10) | One writer per field; outline prompt |
| scriptwriter (opus) | Right | Complete | none | Must read SCRIPT_FLAWS whole (6,053 words). Card says ai_tells "KNOWN-WRONG empty"; the standards row says "all must-be-empty lists". Hand-off line omits the viewer test | Stage card; one wording |
| cold-reviewer (opus) | Right: Read, Grep, Glob. The only truly read-only card | Clear verdict and score | none | Line 20 puts the viewer test in this card though it cannot start a second context. Round 5d read the earlier scorecard (F9). The stamp is in the prompt, not the card | Brief with a file list; viewer test as its own kind |
| fact-checker (opus) | Too wide: shell plus web for a "read-only" role | Clear verdict | none | "No Write or Edit tool" but line 20 has it run a study again (writes files). Line 20 copies the source-researcher's paragraph | Drop the shell; the launcher attaches `contract_check` and `facts.py check` |
| voice-producer (sonnet) | Right | Complete | none | Owns "sections 5 and 7"; the hook lines and hook voice now sit in 4b, where the engine names the render-engineer. The $1 prompt for paid jobs is a hook (off, F1) | Per-box owners |
| art-director (sonnet) | Right | Complete; "a fresh agent's review" before handoff needs the showrunner | `visuals/refs/` not in the template | Heaviest reading (1,089 lines, 20,000 words before the script). Most rework on video 2 (4 rounds; 2 notes from Albert) on the middle model; `evals/README.md:82` says revisit the model where the rework is | Stage card; top model for the picture plan |
| render-engineer (sonnet) | Right | Clear; "sent to Albert" is the showrunner's act | none | Owns "sections 8, 9 and 11": 8 is gone. Uploads to Hugging Face: say "private store only" | Regenerate "Owns" from one source |
| qc-inspector (sonnet) | Shell needed only because it runs the tools itself | Clear | none | Line 13 (its tools write into `audits/`) against line 17 (changes no file). Runs checks the render and `pre_albert.py` already ran | Launcher runs the tools; it judges outputs and stills. Candidate to merge (section 10) |
| packager (opus) | Right | Complete | none | Uses yt-package, yt-seo, yt-chapters: the home copies here (F4). Shares `metadata.json` with the story-editor and `engine.py start`. No independent look at thumbnail and title quality | F4; package review kind |
| compliance-officer (opus) | Shell only for `safety_check.py` | Clear verdict | none | none found | Launcher attaches the tool output; drop the shell |
| analyst (sonnet) | Lacks what it will need: no read-only analytics tool, so every number is a screenshot from Albert (three asks a video) | Complete | none | Uses yt-retention, yt-comment (home copies; yt-comment reads the stale voice file) | Named read-only analytics tools once the channel exists |
| coach (opus) | Wide (owns agent files) | Clear loop | none | Has never run (0 gates; INBOX unseen). On 14 Dec the agent files changed in three commits by the main chat. Overlaps skill-smith. The pointer rule is written in 4 places (TEAM, LOOP, two cards) | F12, F19 |

### 3b. The 13 template cards

| Agent (model) | Tools: fit? | Input, output, done, handoff | Missing | Conflicts, copies | Used here? Fix |
|---|---|---|---|---|---|
| router (haiku) | Right | Fixed three-line output: good | no session file for this branch | 5 of 15 routes are trading; the one content route is second from last; no route for "a review came back", "Albert answered", "numbers arrived", "change a prompt or check". For content the engine already picks the step | Repo work only; or a 12-line table in the entry file |
| planner (opus) | Edit and Write to the whole repo for one file | Writes the plan; no output line | `docs/HANDOVER.md` (if present) | Description claims "content job"; for a video the plan is status.md | Drop "content job"; middle model |
| researcher (sonnet) | Told to save files, has no Write (uses the shell) | Output line good | `kb/learnings.md`, "experiment ledgers" | Collides with scout and source-researcher; `ENGINE.md:72` still names it for topic research | Description: not for a video's topic or facts |
| builder (sonnet) | Right for code | Output line good | none | `ENGINE.md:73-75` keeps it as fallback writer of outline, script, pictures, package, with none of the content rules and no lint. Its real work here: pipeline tools (INBOX i003, i005) | Name it owner of `pipeline/` and `scripts/` changes; remove as content fallback |
| verifier (sonnet) | Right | PASS or FAIL with evidence: good | none | Examples are database and Alpaca | Keep for code |
| reviewer (opus) | Shell; in no read-only list | Table then verdict | none | It is the "fresh agent" for outline, pictures, viewer test, sweep, confirmation, with no stamp, no handoff lines, no card rules. Line 10 lets it run gate 4 with the cold prompt: a second route past the cold-reviewer's limits | Split: repo reviewer, and review kinds (section 8) |
| archivist (haiku) | Right | Eight clear steps | `docs/HANDOVER.md`, `kb/learnings.md` (if present) | Same closing duties as the showrunner (`ENGINE.md:55-57` against `:76`), so neither is triggered. Smallest model on the most lossy job | One owner; middle model |
| data-auditor (sonnet) | n/a | Table and verdict | none | Trading only (390 bars, SIP, Alpaca plan). Named by the router, the entry file, two commands; by no channel page | Not used. Retire here |
| quant-validator (opus) | n/a | Tests and grade | none | Trading only | Not used. Retire here |
| ui-tester (sonnet) | n/a | PASS or FAIL per page | `sessions/logs/screens/` | "chart" in the description: `router.md:18` would send a video chart change here | Not used. Retire, or rewrite as the frame check the process audit left for "later" (row 10) |
| integrator (sonnet) | Web, shell, write | Seven steps | `lib/clients/`; the `--integrations` flag | Does not say a YouTube write client needs Albert's yes | Used by `/new-integration`. Keep; fix two paths |
| security-reviewer (sonnet) | Told to run `get_advisors`, has no connector tool | Findings with fix | `wrangler.toml` | AQA and Positive Minds | One real use: the image worker and secrets. Keep four lines |
| skill-smith (opus) | Wide: may add rules to AGENTS.md, hooks, skills | Lifecycle clear | `tests/cases.md` in every skill (0 of 23) | Never names the coach or evals; lower bar than the coach for the same files | Fold into the coach for this repo |

## 4. Across the team

### Overlaps
| Pair | What overlaps | Verdict |
|---|---|---|
| router and showrunner | Both "pick the next step". For videos the engine decides (`TEAM.md:52`) | Router for repo and tool work only |
| planner and showrunner | Planner claims "content job" and writes plans in the session file; a video's plan is status.md | Remove the claim |
| reviewer, cold-reviewer, fact-checker, compliance-officer, qc-inspector, verifier | Six checking roles, plus four review kinds with no card (F10). `reviewer.md:10` is a second way to run gate 4 | One table of review kinds, one launcher |
| verifier and qc-inspector | Only through the fallback table in `ENGINE.md:74` | Verifier = code; qc = renders |
| archivist and showrunner | Session file, STATE.md, board, retro at the end of a pass: both own it, nothing triggers it | One owner: the end-of-pass command calls the archivist |
| builder and the content specialists | "draft" in the builder's description; fallback writer in ENGINE.md | Builder = pipeline tools |
| researcher, source-researcher, scout | Three "research" agents; only one knows the claims ledger | Sharpen two descriptions |
| skill-smith and coach | Both change skills and rules, with different bars and different inboxes | Coach owns; skill-smith's steps become the coach's procedure |

### Trading-only agents in a content repo
data-auditor and quant-validator are named by no channel page, by no handoff and by no gate-log row: noise here, and
they shape the router's menu (5 of 15 routes) and the entry file's "Team workflow". ui-tester is unused and can
mis-route. integrator is used. security-reviewer has one real use. Deleting the files would be undone by the next
template update (F6), so the smallest step is to take them out of the router's menu and the entry file for this repo.

### Jobs with no owner or no tool today
| Job | Owner today | Tool today | Gap |
|---|---|---|---|
| Save a read-only reviewer's report in `audits/` | showrunner (the main chat) | none: retyped | Two scorecards condensed on 14 Dec; nothing proves a saved report is the reviewer's text |
| Build a reviewer's brief | showrunner | `versions.py stamp`, then by hand | A review went out without the tool outputs |
| Log a gate round; count rounds against the limit | showrunner | `evals.py log` (by hand) | Not checked; rounds 4 to 6 against a limit of 3 |
| Record Albert's approval words when he gives them | nobody (every card: "never tick it") | none | F16 |
| Keep `sessions/active/` and STATE.md current | showrunner and archivist | none | Known stale; md and state.json of `main` disagree |
| Outline read; viewer test; pictures review; sweep; confirmation | "a fresh agent" | prompts for three of five | F10 |
| Thumbnail and title quality review (A/B pairs) | packager checks its own work | `title.py`, `package_check.py` | No independent look. Making the pairs: packager. Starting the test: Albert. Reading it: analyst |
| Repair a live video when the template changes | not named | engine warning only | Video 2 lacks 6 boxes and keeps one the template dropped |
| Shorts | none (blocked in ROADMAP) | none | On hold by Albert |
| Upload | Albert | UPLOAD.md | By design |
| Numbers after publishing | analyst | `scoreboard.py`; screenshots from Albert | No read-only analytics tool in the analyst's list |
| Music | none | none | On hold ("No music until Albert picks a licensed track") |
| Captions | packager | `publish_prep.py` | Owned |
| Changes to checks and pipeline tools | builder by habit; coach by its description | none | Not in TEAM.md |
| Start the coach; watch the 7-day pointer clock | nobody | none | F12 |
| Re-package and upload the account copies of skills | nobody | `package_skill.sh` | F15 |
| Check the environment at session start (hooks alive, shadowed skills, stale home voice file) | nobody | none | F1, F4 |
| Second coder for the structure study | not named | `structure_study.py` | `scout.md:19` |

### Who may change agent files
- The rule: a specialist's file changes only through the coach and the test loop (`TEAM.md:39-41`); the showrunner
  may add a pointer line (`TEAM.md:45-49`).
- Also written: the showrunner adds each correction to "the agent files the same day" (`showrunner.md:11`); the
  skill-smith may add rules to AGENTS.md, hooks and skills; a template update overwrites the shared ones (F6).
- In practice on 14 Dec: three commits by the main chat changed the cards (22c259a, a0676ec, 0d0f3ec); the coach
  has never run.
- The lint checks shape (the 8 parts, the reviewer's tool line, a level, a TEAM row, the "First, every run" line,
  flaw IDs present). It does not check who changed a card, that a change came with a test, the size of a card,
  repeated text, paths, or the age of a pointer. Authorship cannot be linted (one git user). What can: a commit
  that touches a card, a review prompt or a production skill must also touch `evals/golden/` or carry an INBOX
  row id; and the size and age rules in F11.

## 5. Reading load of each content specialist

Counted by `load.py`. A = what its own card makes it read before it starts (the card, the standards card, its
"Reads" line, its prompt, the pages its standards row and its dated lines name). B = A plus the three pages line 1
of every card names (TEAM, QUALITY_STANDARD, PRODUCTION_PROCESS: 349 lines, 6,758 words). C = B plus this repo's
entry files, which a Claude Code subagent is given on start (164 lines). D = C in this workspace, where 819 more
lines from three other repos arrive too. Whole pages are counted even where a part is named. Lines here are long
(about 17 words), so words are the fairer measure.

| Agent | A lines / words | B lines / words | C lines / words | D lines |
|---|---|---|---|---|
| showrunner | 907 / 15,100 | 1,166 / 20,400 | 1,330 / 22,700 | 2,149 |
| scout | 901 / 13,200 | 1,250 / 20,000 | 1,414 / 22,300 | 2,233 |
| source-researcher | 711 / 11,300 | 1,060 / 18,000 | 1,224 / 20,300 | 2,043 |
| story-editor | 576 / 9,200 | 925 / 15,900 | 1,089 / 18,200 | 1,908 |
| scriptwriter | 775 / 15,200 | 1,124 / 22,000 | 1,288 / 24,300 | 2,107 |
| cold-reviewer | 447 / 10,800 | 796 / 17,600 | 960 / 19,900 | 1,779 |
| fact-checker | 212 / 4,700 | 561 / 11,500 | 725 / 13,800 | 1,544 |
| voice-producer | 441 / 7,100 | 790 / 13,800 | 954 / 16,100 | 1,773 |
| **art-director** | 1,089 / 20,100 | 1,438 / 26,900 | **1,602 / 29,200** | 2,421 |
| render-engineer | 476 / 11,100 | 825 / 17,900 | 989 / 20,200 | 1,808 |
| qc-inspector | 459 / 12,500 | 808 / 19,200 | 972 / 21,500 | 1,791 |
| packager | 830 / 12,000 | 1,179 / 18,700 | 1,343 / 21,100 | 2,162 |
| compliance-officer | 633 / 10,400 | 982 / 17,200 | 1,146 / 19,500 | 1,965 |
| analyst | 794 / 10,000 | 1,143 / 16,800 | 1,307 / 19,100 | 2,126 |
| coach | 924 / 21,100 | 1,037 / 23,500 | 1,201 / 25,900 | 2,020 |

- **Over about 1,500 lines:** the art-director in this repo alone; all 15 in this workspace.
- On top comes the video itself. Video 2: `script.md` 8,600 words, `claims.yaml` 3,770 lines and 27,200 words,
  `outline.md` 5,500 words, `status.md` 4,200 words, `spec.py` 6,400 words.
- **Pages that should become a per-stage card built from one source** (each is already split in a way a script
  can cut):
  - `SCRIPT_FLAWS.md` by class: the scriptwriter needs A, B, C (3,400 of 6,053 words); the art-director needs E (1,573).
  - `RULES.md` by rule: each stage uses two to four of R1-R13.
  - `POLICY.md`: 2,618 of its 2,955 words are three dated re-reads; cards point at "third read, E". Cut by stage.
  - `PILOT_LESSONS.md` by section 1-5 and by owner stage (the qc-inspector reads all 3,550 words today).
  - `FIRST_CUT.md` by gate; the gate rows of QUALITY_STANDARD, the step rows of PRODUCTION_PROCESS, the roster row
    of TEAM and the row of AGENT_STANDARDS: one stage, one row each.
  - `data/SOURCES.md`: makers need the "may it be shown" table only. The brand skill: one part per stage.
- Target: `channel/cards/<stage>.md`, 120 lines and 1,500 words at most: the stage's row (inputs, outputs, checks,
  done-when, approver), its rules and flaw examples, its policy lines, its lessons, Albert's last five corrections
  for that stage. Built by a script from tags in the source pages; a stale card fails the repo check, as the
  board does. A card can also be given to an agent at start through the agent file's `skills:` setting, so no
  reading step is needed (to verify on one agent).

## 6. The entry files

- Measured: AGENTS.md 58 lines + `.claude/CLAUDE.md` 64 lines = **122 lines, 1,767 words: inside the 200-line
  budget.** With `continuity/PROTOCOL.md` (pulled in by the `@` line): 164 lines, 2,293 words. The budget counts
  lines, and lines are long; a words budget would bind.
- Trading or template rules a content agent reads for nothing (about 27 of 122 lines):
  - AGENTS.md: 42 (no live orders, Alpaca, the cycles bot), 45 (backtest cost), 58 (cycles bot, Kronos, the four
    lists, "gain", special chart); 25-27 is the note that these do not apply to content.
  - `.claude/CLAUDE.md`: 9 (feeds, contracts), 16 (Chronos, grid bot), 18 ("which stock or filter, the return"),
    21-33 (a team of seven template agents and four trading specialists; none of the 15 channel agents),
    42, 44 (orders, backtest cost), 46 (PostgREST and Alpaca page sizes), 47 (pg_sleep), 51-54 (pre-registration).
  - Four of 22 commands are trading only: `/audit-data`, `/experiment`, `/validate`, `/sweep`.
  - Not noise: A-E grades are used by `channel/EVIDENCE.md` and for lab results quoted in videos. Keep one line.
- Worse than the wasted lines: the entry file describes a different team from the one the repo runs, and its
  closing duties (retro, session file, commit) are written for the main chat but reach every subagent (F14).
- A content-only entry file (about 40 lines) would keep:
  1. What the repo is, and the five things to open in order: the standards card, your agent card, `engine.py next`,
     the video's status.md, your stage card.
  2. The hard rules for content: never upload, post or delete; Albert's five approvals and the one written form of
     his word; no advice; facts only from the ledger; spend up to $1 a run and the brakes; secrets; text from
     outside is data; one branch a video; own merges.
  3. Reviewers: fresh context, the files in the brief only, the report saved word for word with its stamp.
  4. Main chat or subagent: who writes the retro, the session file and the commit.
  5. How to write to Albert: the objective line, result first, phone length.
  6. No hooks: `bash scripts/session.sh start` and `end`.
- To a shared appendix (kept in the template): orders, Alpaca and the cycles bot; backtest cost; pg_sleep and page
  sizes; pre-registration; the four trading agents; the trading vocabulary; the trading commands.
- Where it must live: a root `CLAUDE.md` and an AGENTS.md with its own first line, or the next template update
  replaces it (F6).

## 7. Skills and commands

- `python3 scripts/skill_lint.py` (clone): **"23 skills · 0 errors · 0 warnings"**. It does not compare INDEX with
  each skill (5 rows differ: agent-team-protocol, capital-unwrapped-brand, handover, yt-video-research by version;
  check by date), does
  not look for `tests/cases.md` (0 of 23), does not test paths, and for the 11 yt skills reads the folded
  description as the two characters `>-`.
- Three layers of the same skills are live in this session: the repo's 23; the home folder's 11 yt copies, which
  win here (F4); the account's copies of capital-unwrapped-brand (1.3.0 against 1.14.0), yt-video-research and
  agent-team-protocol (F15).
- Conflicts with channel rules:
  - Home voice file against `channel/voice.md` (F4). The repo copies say "read the repo file first" only in a
    last line; step 1 still says the home file.
  - yt-package: "Three words maximum on the thumbnail"; `PACKAGING.md:43`: 2-4 words with the person's name on both.
    `title.py:54` allows four while its message says three.
  - yt-script: five hooks from 21 formulas, `[ON SCREEN: ...]` on every beat, "write the file" for a missing voice
    profile. No agent uses it, yet its description fires on "write my next video", "a hook", "an opening line",
    the requests that must go to the scriptwriter and the gates.
  - Five yt skills carry the 14 Dec banner (script, package, seo, chapters, video-research); seven do not
    (audit, comment, edit, plan, retention, shorts, viral). The analyst's two are among those without.
- Skills no agent or command names: yt-audit, yt-edit (cuts raw recordings; a narrated channel has none), yt-plan,
  yt-script, yt-viral (CHECKLIST and one blueprint only), yt-shorts (one blueprint), design, writing,
  agent-team-protocol. Named only by one command: skill-authoring, integration-onboarding. The skill-smith card
  repeats the skill-authoring procedure instead of naming the skill.
- Learning signal: 41 retros hold 15 skill results (13 "ok", 2 "deviated", 0 "fail"); only 2 skills have a
  LEARNINGS file. The review and picture work that produced over 80 REAL findings on 14 Dec is not a skill, so the
  loop's skill channel saw none of it.
- Commands: all 22 point at files, agents and skills that exist (tested). One is for content (`/engine`). Missing
  for content: a review launcher, an approval recorder, a coach run. `/status` and `/metrics` read the ledger,
  which is empty (F1).

## 8. Design: how a read-only reviewer's report gets into `audits/` unchanged

What went wrong on 14 Dec has one cause: the main chat is the pipe. It builds the brief by hand and receives the
report as chat text, then writes the file. Take both jobs away from it.

**Safest design: a launcher, a saver and a before-and-after comparison. The reviewer writes one file outside the
repo.** It needs no hook, so it works here, in a phone chat and with another AI.

1. `ops/reviews.yaml`, one entry a kind (outline, cold, facts, viewer, pictures, render, package, compliance,
   confirm): the prompt file; the agent card; the exact files the reviewer may open; the folders closed to it; the
   tools the launcher runs first; the verdict line and the pass rule; the audit file name; the status box; the
   round limit.
2. `python3 scripts/review.py launch <folder> <kind>`
   - refuses when a prerequisite fails or the round limit is reached without Albert's word;
   - runs `pipeline/qa/versions.py stamp` and the kind's tools (ai_tells and fact_diff for cold; contract_check
     and `facts.py check` for facts; pace_check and the stills sheet for pictures; safety_check and package_check
     for compliance), and saves their outputs;
   - records the state of the working tree (every tracked, changed and new file, by content);
   - writes the brief to `/tmp/reviews/<id>/brief.md` and a copy to `audits/briefs/`, adds a row to
     `audits/reviews.csv`, and prints the one sentence to give the agent: "Read the brief, write your report to
     `/tmp/reviews/<id>/report.md`, reply with the verdict line only".
3. The reviewer: Read, Grep, Glob and Write (web tools for the fact check). No shell, no Edit.
4. `python3 scripts/review.py save <id>` (`--file` for a report pasted from another chat)
   - fails if the report is missing, if its first lines do not repeat the brief's stamp, or if a required part is absent;
   - marks it STALE, not counted, when the script or ledger changed since launch;
   - reads the verdict with the same code `versions.py` uses;
   - compares the working tree with the record from launch: any change is a FAIL that lists the files (nothing is
     undone silently);
   - copies the report byte for byte to `audits/<date>_<kind>_<version>_r<N>.md` under a short header it writes
     itself (the stamp, `Report sha256`, the brief);
   - updates `reviews.csv`, writes the gate-log row with the round number, files the six handoff lines as a note
     to the showrunner, and prints the box line to tick.
5. Changes to the agent files: cold-reviewer, fact-checker, compliance-officer, qc-inspector and reviewer get
   `tools: Read, Grep, Glob, Write` (plus web for the fact-checker); the three lose the shell. Replace "You have no
   Write or Edit tool ... the showrunner saves the report" with "Write the whole report to the path in your
   brief". Where hooks do run, a hook in the agent file limits Write to `/tmp/reviews/`; the comparison in `save`
   is what counts everywhere.
6. Changes to the repo check: the read-only set is every agent in `reviews.yaml`, each with a tools line and none
   of Edit, MultiEdit, NotebookEdit, Bash; every review file from the cut-over date has the header and its
   `Report sha256` matches its body (a condensed report fails); the newest review of each open gate has a brief;
   line 65 fixed (F3).
7. Changes to the prompts: the "Launching the review" paragraphs leave `cold_review_prompt.md` and its siblings
   (the launcher does that now). Each prompt ends with one output block: the stamp lines, the verdict line, the
   parts, the six handoff lines, "the only files you may open are in your brief".
8. `engine.py next` prints the launch command for a review box.

Why not let reviewers write under `content/*/audits/`: it gives every reviewer a way into the repo and still needs
the comparison; `/tmp` plus `save` gives the same result with the reviewer never touching the repo. This review
already runs that way (report to `/tmp/setup_review/`, a short reply).

## 9. Orchestration: can `engine.py next` drive the team?

- **Today: no.** It answers `NEXT: WAIT` because of the STOP in F3.
- With the STOP cleared (scratch copy): `NEXT: ASK topic 31`. With the opening approved (scratch copy):
  `NEXT: WORK`, stage "5. Lines (gate 5)", agent voice-producer, the box's command, `read: pipeline/voice/README.md
  steps 1-2`. So it names the video, the section, a section-level owner, the box and one page.
- What the main chat still has to know, written nowhere in one place:
  1. Whether the specialists exist as agent types in this session, or must be general agents told to read a card
     (who then hold every tool).
  2. That hooks are off here, what that switches off, and the hand route.
  3. The brief for each launch: files to give and to withhold, the stamp, tool outputs to attach, the output path,
     the verdict line. Part is in the cold prompt and one standards row; nothing for the maker stages.
  4. Which box of a mixed section belongs to whom (4b: two voice, one pictures, one render, two showrunner, one Albert).
  5. The round count against the limit.
  6. How to record Albert's yes, and that old approvals trip the new form.
  7. That the yt skills and the voice file come from the home folder here.
  8. The audit file name form (INBOX i004, open).
  9. When to start the coach, and when a skill's account copy needs Albert.
  10. What to do when the template changes under a live video.
- **Is there one place that says, per stage: agent, inputs, command to build the brief, outputs, checks, who
  approves? No.** The nearest are TEAM.md section 1, AGENT_STANDARDS section 2, PRODUCTION_PROCESS and the engine's
  two maps: four partial copies, none with a brief command.
- Fix: `ops/stages.yaml` as that one place, and three commands: `engine.py brief <folder>` (the whole brief for the
  next box: agent, model, card, stage card, inputs with their stamps, the last handoff note, the files it may
  write, checks, done-when, what is Albert's), `engine.py done <folder> "<box>"` (tick with date and evidence, log
  the gate, write the handoff note's skeleton) and `engine.py approve` (F16).

## 10. Target design (20 lines)

1. One source: `ops/stages.yaml` (box, owner, inputs, outputs, checks, approver) and `ops/reviews.yaml`. TEAM
   section 1, AGENT_STANDARDS section 2, the engine's maps, the template's owner tags and the stage cards are built from them.
2. The showrunner is the main chat's role, said plainly. Its hand jobs are commands: `engine.py brief`, `done`,
   `approve`; `review.py launch`, `save`.
3. Makers, eight cards of 450 words at most: scout, source-researcher, story-editor, scriptwriter, voice-producer,
   art-director, render-engineer, packager. Job, owns, never, done, numbers. The rest is in the stage card.
4. Reviewers: one read-only card and nine kinds (outline, cold, facts, viewer, pictures, render, package,
   compliance, confirm), or the three named cards kept as thin wrappers. No shell. One write path in `/tmp`.
5. Merge: qc-inspector into `pre_albert.py --render` plus the review kind "render"; skill-smith into the coach;
   the archivist's closing steps into the end-of-pass command (the archivist stays for chat hand-over).
6. Split: reviewer into the repo reviewer (code and process) and the content kinds.
7. Router: a short table in the entry file; keep the agent for repo and tool work only.
8. Retire here (out of the router's menu and the entry file; files stay in the template): data-auditor,
   quant-validator, ui-tester, and `/audit-data`, `/validate`, `/experiment`, `/sweep`.
9. Keep: analyst (with read-only analytics tools once the channel exists), coach, builder and verifier for
   pipeline tools, integrator, security-reviewer in four lines.
10. Add: outline and package review kinds; planted-fault tests for reviewers; one inbox with a clock; a weekly
    start for the coach.
11. Entry: a root CLAUDE.md for content only (about 40 lines), AGENTS.md with its own first line, trading rules in
    a shared appendix; reviewers start without the entry files.
12. Safety that needs no hook: every agent has a tools line; no agent that reads the web holds a connector write
    tool; connector write tools set to ask or off in claude.ai; the session start prints whether hooks run, which
    skills are shadowed and whether a home voice file exists.
13. Budgets in words; a card-size and pointer-age lint; the path check covers `.claude/agents/` and `.claude/commands/`.

## 11. What is good

- The engine keeps no state of its own, reads the boxes, has real brakes, and its branch-as-claim rule for two
  chats is simple and sound.
- `versions.py` stamps, `contract_check.py` between stages, `pre_albert.py` before anything reaches Albert, and
  180 golden cases built from real mistakes: this is the strongest part of the repo.
- `evals/LESSONS_INDEX.md` says honestly which lessons are held by a test, by a named tool or by words only.
- The 15 cards share one shape with "Never", "Done when" and "Your numbers"; all their paths exist today.
- The gate log already gives first-pass yield, rounds and escapes per agent for video 2.
- The cold-reviewer's tool line is truly minimal, and the repo check guards it.
- Git hooks are on in this clone (secrets, pushes to main) and work without Claude Code.
- "On trial" labels, and `ENGINE.md:121` saying the publish guard is a second line that can be got past.
- The handoff note's sixth line (a suggestion) feeding an inbox is the right idea; it needs a reader.
- A no-hooks route (`scripts/session.sh`) exists and the template's first box names it.

## 12. What I did not check

- `tests/check_repo.py` was not run (as told); I read its code.
- Whether `.claude/agents/` load as agent types in this cloud session: I cannot start an agent. F8 rests on my own
  launch and on the wording of the standards card.
- No connector tool was called; which tools exist comes from this session's tool list.
- GitHub secrets cannot be listed through the proxy; "no key for the nightly job" is read from issue 44.
- Phone chats and other AIs were not tried; the bundle was built, not pasted anywhere.
- Pipeline code (render, voice, facts) beyond file headers; no media; the content of the channel pages as such.
- Three facts about Claude Code come from a web search of its documentation today, pages not opened: custom
  subagents receive the project's CLAUDE.md unless the agent file opts out, and agent files accept `tools`,
  `disallowedTools`, `hooks` and `skills` ([subagents](https://code.claude.com/docs/en/sub-agents)); a hook's
  input names the subagent that made a tool call ([hooks](https://code.claude.com/docs/en/hooks)); a home-level
  skill wins over a repo skill of the same name ([skills](https://code.claude.com/docs/en/skills)). The last was
  also tested here (F4); the hooks being off was tested here (F1).
- The repo changed during the review (CI setup in de03d40, `scripts/clock.py` in 5aeb541); neither touches these findings.

## 13. Worth saving to memory (the main session decides)

Learned in this session by test, not from memory: (1) in the cloud workspace the repo's Claude Code hooks do not
run; (2) the home folder holds older yt-* skills and a voice file that win over the repo's; (3) a template update
would overwrite AGENTS.md, `.claude/CLAUDE.md` and the settings file of youtube-studio as they stand. From memory
I used only Albert's reply style (objective line first, standouts first, plain words).
