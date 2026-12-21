# fix_F: builder F (agents, commands, skills, entry page), 14 Dec 2026
Work copy /tmp/wt/F (branch fix/agents). Nothing committed. Tests: all five new ones fail on /tmp/old_F and pass in /tmp/wt/F;
`python3 scripts/skill_lint.py` = 23 skills, 0 errors, 0 warnings; `python3 tests/check_repo.py` = all good (none of its checks tripped; the
"First, every run" and flaw-ID lints still hold because every change is additive).

## Closed (review id -> change -> test)
| Item | Change | Test (old tree -> new) |
|---|---|---|
| F2 / work 1 | scout.md got a tools line: file tools, shell, web search and fetch, plus 7 NexLev read tools and vidiq_balance + vidiq_video_transcript (names from integrations/nexlev.md and others.md; server names Nexlev / vidIQ as in the session's tool list). No upload, publish, update, generate, SQL, deploy, delete. Scout's "Never" line no longer says it inherits every tool. researcher got Write (it was told to save files, had none). | tests/test_agents_tools.py: 1 fail -> ok (28 files; content agents have no forbidden tool word; reviewers no Edit; scout MCP tools inside the read list) |
| 09 finding 6 / work 2 | untrusted-content line + "notes you save from them are marked as quoted material" in the 11 content cards of mine, and in researcher, integrator, reviewer, builder, planner, verifier, security-reviewer, skill-smith, router, data-auditor, quant-validator, ui-tester | tests/test_agents_untrusted.py: 35 fails -> ok. B's four reviewers and archivist already or not yet carry it; test notes archivist (A) is unchecked |
| F5 / work 3 | showrunner.md: dated header, "the showrunner is the MAIN chat's role", the 8-point must-do list tied to state.py / review.py / approve.py / ship.sh; same list short in commands/engine.md (and its step 3 now says ship.sh and state.py write) | tests/test_agents_paths.py (flag/path check); content is words |
| work 4 | AGENTS.md: line 1 changed (stops the template installer replacing the file, review F6); reading order step 0 = state.py show; honest "about 15,000 words, about an hour"; each item says when it is needed; cloud paragraph (hooks do not run; commands are the enforcement); one sentence that sub-agents follow their card and retro/session/commit belong to the main chat. GEMINI.md and README.md say the same. README structure counts now 28 / 23 / 22. Lines: AGENTS.md 58 -> 61, plus CLAUDE.md 64 = 125 of 200 | tests/test_agents_entry.py: 9 fails -> ok |
| F18 / work 5 | dead refs fixed: researcher (kb/learnings.md), integrator (lib/clients, --integrations flag), security-reviewer (wrangler.toml, get_advisors), ui-tester (screens folder noted as made on first use), planner/builder/reviewer descriptions (who runs what), research skill (kb/, docs/); four trading-only commands marked | tests/test_agents_paths.py: 6 dead -> 0; it also checks `script --flag` against the script text. 4 new commands (state.py, review.py, approve.py, ship.sh) are in a PENDING list: delete the entries once merged |
| F4 / work 6a, 6d | one line in all 11 content cards of mine: channel pages win over any skill and over ~/.claude/youtube/voice.md. The 7 yt skills without the 14 Dec banner now have it. In the 6 skills that said "Read ~/.claude/youtube/voice.md" step 1 now reads channel/voice.md first. INDEX.md: 5 stale rows fixed, note on the home copies | tests/test_agents_skills.py: 19 fails -> ok |
| work 7 | each of my 11 content cards: "Then learning/agents/<name>.md if it exists (...)" on the First line | covered by check_repo's "First, every run" lint (still passes) |
| work 8 | data-auditor, quant-validator, ui-tester, integrator: dated line "Not used in youtube-studio's video production; kept in step with the shared template." (integrator IS used by /new-integration; the line is as ordered, you may want it reworded) | - |

## 6b: what scripts/sync_voice.sh does (not run)
It is 3 lines: `mkdir -p ~/.claude/youtube; cp channel/voice.md ~/.claude/youtube/voice.md; echo "voice.md synced"`. It overwrites the home
voice file with the repo's, so yes, running it fixes the stale file (home file today says "calm, clear AI voice", "Short sentences", 6-10 minutes; the repo's says lively but natural R13). Limits: it fixes only this workspace's home folder and is lost on a reset (RUNBOOK.md and MEMORY say "run it in a fresh workspace" but nothing runs it); it does NOT fix the 11 home yt-* skill copies or the brand skill copy (they win over the repo copies in the cloud). Proposal: session.sh start / state.py runs it (or warns), see (c).

## For another builder
1. state.py show (6c): print a line `VOICE: home file differs from channel/voice.md (run: bash scripts/sync_voice.sh)` when `cmp -s channel/voice.md ~/.claude/youtube/voice.md` fails or the home file is missing; and `SKILLS: home copy of yt-seo shadows the repo copy` for each ~/.claude/skills/<name> that has the name of a .claude/skills folder.
2. tests/check_repo.py (another builder): run every tests/test_*.py, including my five test_agents_*.py. When scripts/state.py, review.py, approve.py, ship.sh land, remove them from PENDING in test_agents_paths.py and test_agents_entry.py (mine; one-line edit).
3. Builder B (reviewers): add the "Notes you save from them are marked as quoted material" sentence to cold-reviewer, fact-checker, compliance-officer, qc-inspector, then drop them from LATER in tests/test_agents_untrusted.py. Builder A: archivist.md has no untrusted line, and its refs to docs/HANDOVER.md / kb/learnings.md are conditional ("if the repo has") so they pass.
4. Builder E (channel/): channel/AGENT_STANDARDS.md should carry the long detail my AGENTS.md now only points at (reading order by stage); channel/TEAM.md should say the showrunner is the main chat (it still says a subagent role); ENGINE.md lines 72-75 still name researcher/builder/verifier as fallback writers; TEAM.md section 8 owner tags (sections 8, 9, 11 are gone: 4b).
5. Proposed lines for .claude/CLAUDE.md (Albert's; not edited): (a) under Team workflow: "In youtube-studio the main chat is the showrunner (`.claude/agents/showrunner.md`); sub-agents are the 15 cards in that folder, not the template seven." (b) under Hard rules: "In a cloud chat the Claude Code hooks do not run: use state.py, review.py, approve.py, ship.sh." (c) delete line 17's "read the objective from sessions/active/<branch>.md" fallback problem: say "from `python3 scripts/state.py show` if no session file". Also the trading lines (feeds, Chronos, backtest cost, pg_sleep, pre-registration) could move to a shared appendix.
6. Proposed settings.json (Albert's; not edited): connector write tools of vidIQ and NexLev (upload, update, publish, reply, remove, generate) set to ask or deny; add Bash deny for `git push origin main`-style variants is for security builder.

### Rows for evals/INBOX.md (builder B owns the file; these change how agents act or are judged, so they go to the coach, not into the cards)
- i-F1: researcher.md says "save files" and now has Write; no behaviour change, FYI only.
- i-F2: cold-reviewer / reviewer split (review 04 "reviewer": line 10 lets it run gate 4): I added a pointer in reviewer.md only; coach to decide whether the repo reviewer loses content routes.
- i-F3: yt-package says "three words maximum on the thumbnail", PACKAGING.md:43 says 2-4 words with the person's name; title.py:54 allows four while its message says three. Coach: pick one and lock with a golden case.
- i-F4: yt-script (five hooks from 21 formulas, [ON SCREEN] tags, "write the file" when no voice profile) conflicts with the scriptwriter's rules; its description fires on "write my next video". Coach: narrow the description or remove from the repo copy.
- i-F5: scout's "coded by two agents separately" names no second agent (review 04 table 3a); coach to name the second coder.
- i-F6: showrunner card lines 11/12/15 (what it may edit the same day; "Never write or change content" vs AGENT_STANDARDS:35). Albert decides; I added only the who-is-the-showrunner header and said "do not edit a script line until he answers".
- i-F7: the skill-smith card repeats skill-authoring instead of naming it, never names the coach; 0 of 23 skills have tests/cases.md.

## NOT closed, and why
- F1 (hooks do not fire): needs Albert's workspace choice; I only documented it and made commands the enforcement (their existence is other builders').
- F8 reviewers' tools (Write path outside repo, no shell): B's files.
- F11 card growth: not rewritten (ordered). I made it slightly worse: the same 40-word "Skills and the voice file" line is in 11 cards (ordered by item 6a). Could become one pointer to AGENT_STANDARDS later.
- F13 one stage table (ops/stages.yaml), F10 review kinds, F12 inbox clock, F15 account-level skill copies (dist/ package and Albert's upload), F19 planted-fault tests: not mine.
- skill versions: I changed 13 skill files without bumping their version/last_verified (banner and voice step only); skill_lint is happy. LEARNINGS.md entries not written.
- planner still has Edit+Write on the whole repo and skill-smith may edit skills/hooks (wide, template agents); left as is, noted.
- The brand skill (capital-unwrapped-brand) and yt-video-research mention many bare file names; the path test accepts a bare name when any file with that name exists.

## Content-only team list (work 8)
Showrunner (main chat), scout, source-researcher, story-editor, scriptwriter, cold-reviewer, fact-checker, art-director, voice-producer, render-engineer, qc-inspector, packager, compliance-officer, analyst, coach (15) + archivist (end of session) + builder and verifier (pipeline/scripts code) + integrator (new services) + security-reviewer (four lines: secrets, workers) + reviewer (repo and process only) + skill-smith (until folded into the coach) + router (repo work only) = 22. Retire from the menu: data-auditor, quant-validator, ui-tester (and /audit-data, /experiment, /validate, /sweep, marked).

## Reading load (item 9), measured 14 Dec on /tmp/wt/F with /tmp/F_work/load.py
A = the card + AGENT_STANDARDS + every whole .md/.txt/.yaml page the card names (not the video's own files); B = A + TEAM, QUALITY_STANDARD, PRODUCTION_PROCESS (6,758 words). Words.
| agent | card | pages it names | A | B |
|---|---|---|---|---|
| showrunner | 917 | 5,889 (4) | 8,105 | 14,870 |
| scout | 636 | 5,477 (4) | 7,412 | 14,177 |
| source-researcher | 715 | 4,432 (4) | 6,446 | 13,211 |
| story-editor | 529 | 3,949 (4) | 5,777 | 12,542 |
| scriptwriter | 531 | 11,159 (4) | 12,989 | 19,754 |
| cold-reviewer | 421 | 9,655 (4) | 11,375 | 18,140 |
| fact-checker | 551 | 816 (1) | 2,666 | 9,431 |
| voice-producer | 496 | 1,441 (3) | 3,236 | 10,001 |
| art-director | 544 | 5,088 (6) | 6,931 | 13,696 |
| render-engineer | 496 | 2,996 (4) | 4,791 | 11,556 |
| qc-inspector | 486 | 4,612 (2) | 6,397 | 13,162 |
| packager | 508 | 1,841 (2) | 3,648 | 10,413 |
| compliance-officer | 451 | 5,747 (3) | 7,497 | 14,262 |
| analyst | 531 | 2,188 (2) | 4,018 | 10,783 |
| coach | 643 | 17,591 (7) | 19,533 | 26,298 |
(Lower than review 04's table because it counts pages named in backticks only, not each stage row's dated lines or the prompts. Same ranking: coach, scriptwriter, cold-reviewer, showrunner heaviest.)
Duplicated paragraphs that could become pointers (for the coach's inbox): (1) the 15-card sentence "Your row and the team's rules are in channel/TEAM.md; ..." and "Albert's approvals are his..." and "If a step cannot be done, stop..." (identical in all 15); (2) the "First, every run" line prefix (all 15); (3) the four reviewers' "You have no Write or Edit tool and change no file: end your report with the handoff lines"; (4) the "Same-day pointers" paragraph in showrunner and coach; (5) the "Skills and the voice file" line I added to 11 cards; (6) from review 04: source-researcher lines 20-21 copy data/SOURCES.md and fact-checker line 20; SCRIPT_FLAWS (6,053 words) split by class, POLICY (2,618 of 2,955 words are three dated re-reads), PILOT_LESSONS by stage.
