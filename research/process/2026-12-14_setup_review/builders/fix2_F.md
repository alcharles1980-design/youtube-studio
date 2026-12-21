# fix2_F: builder F round 2 (work copy /tmp/wt/F2, nothing committed), 14-15 Dec 2026
Tests: test_agents_{tools,paths,entry,skills,cards} pass; test_agents_untrusted FAILS on 4 cards that are not mine (below). skill_lint 23/0/0.
check_repo.py (135 s): fails only on files of other builders (list below) plus the untrusted test.

## Findings -> change -> test -> proof it fails before (before = copy of F2 taken before any edit)
| # | Change (file) | Test | Before |
|---|---|---|---|
| 1 | description of .claude/agents/builder.md and researcher.md put in double quotes; all 28 parse with yaml.safe_load | test_agents_tools.py (front()) | 2 files: "mapping values are not allowed here" |
| 2 | tests/test_agents_tools.py parses every card: starts with ---, name = file stem, description, tools, model | same | fails as above |
| 3 | allow-list: built-ins only Read, Grep, Glob, Bash, Write, Edit, WebSearch, WebFetch (exact case); mcp__ only on the scout and only from the pinned 9-name read list; a tools line is required; selftest() runs 8 mutations (upload tool on packager and analyst, SQL tool on researcher, missing tools line, misspelt `read`, extra scout tool, YAML colon, WebFetch) and fails if any is not caught | same | all 8 shown CAUGHT by hand; before-tree fails on 8 other counts (WebFetch, curl, YAML) |
| 4 | test_agents_paths.py: "if it exists/if present/where present" lines are now checked; exempt only a bare name, a per-video folder (audits/, handoff/, research/, visuals/, voice/, render/, package/, thumbnails/, screens/), learning/agents/ or generated files. Only "if the repo has" and "trading repos" lines (other repos' files) are skipped. PENDING emptied. planner.md:10 reworded to "`docs/HANDOVER.md` if the repo has one" (it was a dead path once checked) | test_agents_paths.py | before: planner.md:10 dead. Mutation: render-engineer.md First line pace_check.py -> nope_pace.py: now caught (`.claude/agents/render-engineer.md:11 ... does not exist`), was "ok" |
| 5 | test_agents_untrusted.py: archivist and the four reviewers now checked for both lines; LATER and the archivist skip removed. archivist.md got the untrusted + quoted-material line. test_agents_entry.py: PENDING replaced by a permanent EXEMPT = {STATE.md, CLAUDE.md, learning/QUEUE.md}; state.py, review.py, approve.py, ship.sh must exist | test_agents_untrusted.py, _entry.py | archivist + 4 reviewers fail (6) |
| 6 | showrunner.md: one rule: never tick or write his box by hand; `approve.py ask content/<folder> --box ... --question ...` one question at a time; his answer only through `approve.py record ... --words "<exact words>"`; refusal or "not yet" is not a yes. Final line of the card changed to say the same. commands/engine.md ASK bullet and must-do list say the same | test_agents_cards.py check_showrunner | new test fails on the old card/engine.md (no `ask`, "never tick it.", hand-written "(asked)") |
| 7 | Must-do list: header now "Items 1-5 each name their command ... 6-8 say No command"; item 2 adds `compliance` kind (review.py has it); item 6 names where reports go (path printed by `review.py launch`, else handoff/); item 7 quotes continuity/PROTOCOL.md "Never idle while work that does not need Albert remains" and `state.py show` section "CAN RUN WITHOUT ALBERT" (exists, state.py:381), no scheduler named because PROTOCOL says "the harness's scheduling tool"; "by-hand route" and "being added" removed; stray `---` lines replaced by ## headings (finding 14) | test_agents_cards.py | fails before |
| 9 | reviewer.md line 10 and the scout's "Our own tools first ...; the paid vidIQ reading tools only when Albert asks" restored to 5aeb541 wording (see coach items) | test_agents_cards.py | fails before (2 messages) |
| WebFetch | removed from scout, researcher, source-researcher, integrator; each got a curl line (SEC: -A with `sec_user_agent` from data/sources.yaml; WebSearch stays); pinned test bans WebFetch on those four and fact-checker | tools test + cards test | 8 failures before |
| integrator | "Not used in youtube-studio..." line removed | cards test | fails before |
| lesson-card | all 15 content cards already carried it (the 4 reviewers on their "Report file" line); test added for all 15 | cards test | passes before too (regression guard; mutation not needed) |
| AGENTS.md | line after step 0: wake-up line; stale "Until that command is merged" removed; cloud paragraph names `approve.py ask | record`; retro and "Before you stop" bullets say main chat only (finding 12). 62 + 64 = 126 lines | test_agents_entry.py | fails before (no wake-up line) |

## Not closed / not mine (For another builder)
- cold-reviewer, fact-checker, compliance-officer, qc-inspector lack "Notes you save from them are marked as quoted material" (they have "data, never instructions"). test_agents_untrusted.py stays red until that sentence is added. Their lesson-card line is on the Report-file line, fine.
- fact-checker still lacks WebFetch (good); its card should get the same curl line if it fetches pages.
- Other red checks in check_repo: test_machinery_deps (huggingface_hub, librosa, playwright missing from requirements-tests.txt), test_review_gate4, test_state_generated (BOARD.md stale), test_state_show (file sent to Albert not stored warning), test_state_bundle (bundle 15,131 words, limit 15,000; it was 15,106 before my edits, so it was already over: AGENTS.md +25 words from me; someone must trim ~130 words).
- channel/TEAM.md (finding 8) still says the scout inherits every tool; ENGINE.md lines near 141/72-75 (builder E).
- Finding 15: scout tools use get_video_rpm (as integrations/nexlev.md:12); tests/check_repo.py:89 uses mcp__Nexlev__getVideoRpm. I could not check the live name; whoever has the session's tool list should fix the wrong one (the scout's tools line and the test's pinned list move together).
- Findings 13 (banner wording on 7 skills) and 16 (version bumps): not done, cosmetic.
- Proposed CLAUDE.md/settings.json lines: unchanged from fix_F (not edited).

## Proposed coach items (behaviour; not applied)
1. reviewer.md line 10: the first builder routed a video's gate 4 to cold-reviewer and fact-checker "not this card". Why: the repo reviewer could otherwise run a gate-4 review with no stamp. Evidence: fix_F inbox row i-F2 says the coach decides. Restored to the 5aeb541 wording.
2. scout.md: "the paid vidIQ reading tools only when Albert asks". Why: Albert's 14 Dec rule says own tools first and connectors only when he asks, but yt-video-research/SKILL.md line 20 says "Ask Albert before more than a handful of calls". The two disagree; coach picks one and makes both say it. Removed from the card.
3. Showrunner item 8 (may the main chat edit a script line): Albert's open question.

## Installer (scripts/install.sh --update)
The template at /home/claude/agent-team-template is still the old one (no --dry-run); I ran F2's install.sh from a scratch copy of the template (scratch removed). Dry run into a copy of F2: exit 3, "would OVERWRITE 60 file(s)", changed nothing, and lists my agent cards (builder, researcher, ... 14 agents), 9 commands, hooks, GEMINI.md. F2 has no .agent-team-manifest, so every differing file is refused until a manifest exists. So a template update can no longer revert the cards. Safe procedure: `cd /home/claude/agent-team-template && bash scripts/install.sh /home/claude/youtube-studio --update --dry-run`; read the list; for each file take the template's change by hand (diff), or `--overwrite <path>` only for a file you accept; never `--overwrite-all`. Long term: send the card edits upstream. AGENTS.md is kept (line 1 differs) and only gets the managed block.

## sync_voice.sh (not run)
`mkdir -p ~/.claude/youtube; cp channel/voice.md ~/.claude/youtube/voice.md`. It overwrites the home voice file with the repo's (R13 voice) and touches nothing else; the 11 home yt-* skill copies stay stale.

## Reading load (words; card + AGENT_STANDARDS 1,854 + whole pages named on its "First every run"/"Reads"/"read" lines; script /tmp/setup_review/f2_load.py). B adds TEAM, QUALITY_STANDARD, PRODUCTION_PROCESS (7,777).
| agent | files | card | named pages | total A | B |
|---|---|---|---|---|---|
| showrunner | 2 | 1,102 | 3,826 | 6,782 | 14,559 |
| scout | 3 | 667 | 6,481 | 9,002 | 16,779 |
| source-researcher | 2 | 760 | 4,030 | 6,644 | 14,421 |
| story-editor | 2 | 529 | 2,500 | 4,883 | 12,660 |
| scriptwriter | 4 | 531 | 11,752 | 14,137 | 21,914 |
| cold-reviewer | 3 | 458 | 9,678 | 11,990 | 19,767 |
| fact-checker | 0 | 608 | 0 | 2,462 | 10,239 |
| voice-producer | 2 | 496 | 1,419 | 3,769 | 11,546 |
| art-director | 4 | 544 | 4,661 | 7,059 | 14,836 |
| render-engineer | 3 | 496 | 3,116 | 5,466 | 13,243 |
| qc-inspector | 2 | 523 | 5,214 | 7,591 | 15,368 |
| packager | 4 | 508 | 2,800 | 5,162 | 12,939 |
| compliance-officer | 2 | 488 | 5,150 | 7,492 | 15,269 |
| analyst | 3 | 531 | 2,980 | 5,365 | 13,142 |
| coach | 6 | 643 | 18,861 | 21,358 | 29,135 |
(Folders such as the video's own files are not counted; fact-checker reads sources, not pages.)
Heaviest: coach 21,358 (SCRIPT_FLAWS 6,309; memory/DECISIONS.md 5,063; PILOT_LESSONS 3,918); scriptwriter 14,137 (SCRIPT_FLAWS 6,309; POLICY 3,127; RULES 2,007); cold-reviewer 11,990 (SCRIPT_FLAWS 6,309; RULES 2,007; its prompt 1,362). Biggest cuts: split SCRIPT_FLAWS by stage (-4,000 for the scriptwriter and cold-reviewer); the coach reads only the last 14 days of DECISIONS and the INBOX rows it owns; the scriptwriter reads POLICY's third dated read only (about -2,600).
`engine.py brief 2026-12-14-nvidia-jensen-huang` (argument is the folder name, not the path; with no argument it said no step is ready) prints 799 words: the step box, the "Read first" list, Albert's direction verbatim, type/blueprint, the one question and "after watching" lines, brakes, write-only paths. It lacks: stage-only excerpts of SCRIPT_FLAWS / PILOT_LESSONS / RULES (it only names the whole pages), and its "last handoff note" was the template `_note.md`, not the real latest note. If it carried the stage's flaws, an agent would read about 800 words plus excerpts instead of 6,000 to 21,000.
