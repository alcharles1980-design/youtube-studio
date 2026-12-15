# ver_E: final verification, part E (rule pages, status pages, agent cards), e7f1d58 vs 5aeb541, 15 Dec 2026

Scratch clone: /tmp/setup_review/v_E at e7f1d58. Mutation copies: /tmp/setup_review/verE_mut/. Nothing in /tmp/wt/INT or
/home/claude/youtube-studio was changed. No web, no GitHub writes.

## Verdict: FIX FIRST

What must be fixed before shipping (each is small):
1. **A check can no longer fail on an unfinished script.** `content/_template/script.md` line 34, the end-card line: the old
   `<...>` placeholders were rewritten as plain sentences (commit c9af6c5). `pipeline/qa/safety_check.py:138` finds template
   placeholders only by `<...>`. Test: a copy of the template with every other placeholder filled and the end card left as it
   is gives `0 FAIL` today and `FAIL script.md still has 1 line(s) of template placeholders` at base (verE_mut/ph). The
   brief's own control (`git diff --stat ... content/*/script.md` must be empty) is not empty. Fix: restore the base line.
2. **An old rule weakened by a new wake-up rule of ours.** AGENTS.md:32 (step 0, every model), showrunner.md:19 (must-do 7)
   and commands/engine.md tell the session to "schedule your own next wake-up with the harness's scheduling tool". ENGINE.md
   section 7 (old): "Every scheduled job is listed in `ops/SCHEDULES.md` first"; ENGINE section 9 (new, ours): "Two
   conditions before any unattended run is switched on ... Neither is done." No SCHEDULES row, no ask in ops/asks.yaml, no
   DECISIONS line, no coach item (`grep -i wake ops/asks.yaml ops/SCHEDULES.md evals/INBOX.md memory/DECISIONS.md`: nothing).
   Only continuity/PROTOCOL.md marks it "(ours, 14 Dec 2026)". Fix: mark it "ours, awaiting Albert" with an ask, and take it
   out of AGENTS step 0 and the must-do list until he answers, or put it in SCHEDULES.md.
3. **An old runbook line rewritten in place.** content/_template/README.md:107: "Copy `voice/hook_mix.wav` over
   `/tmp/work/voice/hook.wav` ..." became "(No copying: the render picks the narration itself ...)". Every other page got a
   dated correction under the old text; this one did not. Fix: restore it and add the dated line.

Also blocking the ship itself (not a ship-rule criterion, but ship.sh merges only on green):
4. `tests/test_agents_paths.py` exits 1 in a fresh clone: `.claude/agents/skill-smith.md:10` and `.claude/commands/status.md:5`
   point at `sessions/ledger/*.csv`, which commit 9b37594 took out of git (`.gitignore:5`). It passes only in /tmp/wt/INT,
   where the ignored folder exists. Confirmed: `python3 tests/check_repo.py` in the fresh clone exits 1 after 1,575 s
   (verE_checkrepo.txt): test_agents_paths fails; test_append_only also fails (outside part E: the header of
   evals/gate_log.csv on main was changed by adding columns, "1 line(s) that are on main are gone or changed"); test_c9_clean_tree
   HUNG at 600 s (the machine was running other reviewers' checks at the same time: not judged).
5. `python3 scripts/state.py check` fails on any branch at e7f1d58: `projects/youtube-studio/STATE.md` is stale (the Now block
   says "90 open, 14 block work now"; `write` gives "92 open, 7"). ship.sh:172 dies on it.

Nothing found in the other FIX FIRST classes: no word of Albert's changed, invented or lost on any page or status page; no
proposal attributed to him; all 28 agent cards load and hold only allowed tools.

## Part 1a. Re-test of rev_E (20 rows)
| # | Was | Now | Evidence |
|---|---|---|---|
| 1 | commands and checks that did not exist | FIXED (the scripts exist) / but see must-fix 4, 5 | `ls scripts/`: approve.py, review.py, state.py, ship.sh; `NUMBER_HOLDS` in content/_template/visuals/hook_page.py:25; pre_albert.py --help step 0 checks sha256 in media.json and on Hugging Face |
| 2 | voice guard on the wrong row | FIXED | template status.md section 10 "until Albert has answered `channel/RIGHTS.md` question 1"; RIGHTS "Closing row 1 (the engine's licence) does not unlock it" |
| 3 | quote test misses changed quotes | PARTLY | The three required mutations fail (q1 SCRIPT_FLAWS:148 one word; q2 RULES:24 "doesn't"; q3 invented GROWTH quote: all rc=1). Still passes: a word changed in AGENT_STANDARDS section 3 ("repeats the two dates", q4 rc=0: that list has no "Albert" before each quote) and `Albert said "..."` (q5 rc=0). .py files are not read |
| 4 | date rule written as settled | PARTLY | QUALITY_STANDARD "Dates (ours, 14 Dec 2026, awaiting Albert)", ask date-clock-us-eastern; old lines kept with dated lines. Left: RIGHTS.md:8 "Dates are Albert's day (US Eastern)" and approve.py --help "Dates are Albert's day", against QS "It says nothing about where he lives" |
| 5 | template rules reworded in place | FIXED | "thumbnail A" and "at most 3 rounds" restored with dated lines (template :46, :133); NVIDIA upload box has the dated line |
| 6 | proposals written as settled | PARTLY | each now marked "ours ... awaiting Albert"; but 4 ask ids named on pages do not exist: `pair1-fallback` (LAUNCH:58, template status:134, UPLOAD:11, NVIDIA:149), `upload-days` (GROWTH:121, LAUNCH:57), `nvidia-chapter7-verb-lawyer` (NVIDIA:53), `nvidia-brief-promise-3` (NVIDIA:54); the questions exist as pilot-go-live-pair, cadence, chapter7-wording + chapter7-lawyer, brief-promise-3 |
| 7 | v2 quote cut | FIXED | CHECKLIST:73 quotes it in full; found in record |
| 8 | RIGHTS row 15 | FIXED | "Albert's yes covers showing GRADED results only, and ungraded ones need his yes for each use" |
| 9 | "the cleared model" | FIXED in RIGHTS | grep "cleared" in RIGHTS and research/licences: none. ops/asks.yaml pilot-omaha-picture still says "the cleared picture model" (goes to Albert) |
| 10 | dead pointers | FIXED | no /tmp/setup_review path; no "COVERAGE open questions"; no "LAUNCH section 5" |
| 11 | three fix vs scored rounds | FIXED | QUALITY_STANDARD correction under row 4 |
| 12 | "(asked 14 Dec)" on gate 4 | FIXED | NVIDIA section 4 first box has no "(asked"; ask script-gate4-rounds has no `asked:` |
| 13 | chapter 6 vs 7 | FIXED | NVIDIA:53 "filed under chapter 6, which is chapter 7 in the draft's numbering" |
| 14 | order test only markers | PARTLY | The two required mutations fail (o1 FIRST_CUT, o2 brand SKILL: rc=1). A wrong-order line placed next to any "correction" line or the marker passes (o3, o4: rc=0); the exemption window is one paragraph before, two after |
| 15 | "replaces" vs "ours" | FIXED | AGENT_STANDARDS 2a heading "ours, in force, awaiting Albert's confirmation" |
| 16 | pilot not synced | PARTLY (as designed) | engine check: "lacks 23 box(es)" pilot, "lacks 7" NVIDIA (WARN) |
| 17 | COVERAGE P27 row | FIXED | COVERAGE:142 names NUMBER_HOLDS / opening_check |
| 18 | length | STILL OPEN | channel/*.md 47,677 -> 58,039 words (+21.7%); stage order now one line per page (7 pointers); v3 full note once (SCRIPT_FLAWS:148) |
| 19 | "no tool checks it yet" | FIXED | "nothing measures it yet" |
| 20 | F12 note garbled | FIXED | SCRIPT_FLAWS:42 rewritten; NVIDIA chapter 7 question has no brackets |

## Part 1b. Re-test of rev_F (16 rows)
| # | Was | Now | Evidence |
|---|---|---|---|
| 1 | builder/researcher YAML broken | FIXED | yaml.safe_load: 28 of 28 parse, name = file stem, description, tools |
| 2 | nothing catches it | FIXED | mutation a1 (": " in builder description): test_agents_tools rc=1 "front matter is not valid YAML" |
| 3 | forbidden-word list narrow | FIXED | allow-list; a2 (vidiq_video_upload on packager) rc=1 |
| 4 | paths blind to "First" line | FIXED, but test is red at HEAD | a4 (nope_pace.py on render-engineer) caught; baseline already fails on sessions/ledger (must-fix 4) |
| 5 | untrusted skips | FIXED | test reads every card; a5 (line removed from cold-reviewer) rc=1 |
| 6 | showrunner contradiction | FIXED | showrunner.md:15 and :38 agree; commands/engine.md:13,20 the same; test_agents_cards ok |
| 7 | must-do 6-8 without commands | PARTLY | 6 and 8 say what to do; 7 (wake-up) has no mechanism or SCHEDULES row: must-fix 2 |
| 8 | TEAM wrong about scout | PARTLY | dated line added, but it says "the seven NexLev research tools"; scout.md:4 also has two vidIQ tools (cosmetic) |
| 9 | reviewer / scout behaviour edits | FIXED | reviewer.md diff = only the template lines; scout's paid-vidIQ sentence gone; i016 in evals/INBOX.md |
| 10 | WebFetch on five agents | FIXED | no card carries WebFetch |
| 11 | installer --update reverts cards | NOT RE-TESTED | carried as open |
| 12 | AGENTS retro duties | FIXED | AGENTS.md:57, :59 "main chat only" |
| 13 | skill banners dated as Albert's | STILL OPEN (cosmetic) | e.g. yt-audit/SKILL.md:10 "(local change, 14 Dec 2026, Albert)" |
| 14 | showrunner layout | FIXED | "## Who the showrunner is"; README "28 here: 15 channel specialists + 13 template" |
| 15 | RPM tool name | FIXED | check_repo.py:110 and scout both `get_video_rpm` |
| 16 | no version bump | STILL OPEN (safe) | skill_lint 23 / 0 / 0 |

## Part 1c. Other checks
- **Removed or changed lines since 5aeb541** (`git diff 5aeb541 e7f1d58 -- channel content/_template content/*/status.md`, every `-` line): channel/: none removed. Template: README re-render step 3 (must-fix 3); media.json (data file, note added: fine); script.md end card (must-fix 1); hook_page.py docstring and the `D =` line (code that changed with the tool: fine). NVIDIA status: the `[~]` gate-4 box (reopened as asked; its reason kept in the dated line), the old section-8 approval box (now a "Moved" note), the Now line. Pilot: nothing removed.
- **Albert's words**: test_docs_quotes ok, 33 quotations found. OLD_QUOTES lists 9 old quotes not in the four records: 6 with no saved source, 3 whose source is a research or handoff page. On their pages: CHANNEL, GROWTH, PILOT_LESSONS and SCRIPT_FLAWS (F12) carry a dated "not in the saved record" line; **VALUE.md:3 does not**; the TEAM and EVIDENCE quotes are not marked (sources exist, outside the record); RULES:128 is marked. Two more old quotes the test never sees: AGENT_STANDARDS section 3 "we need a smooth presentation ..." and "you've missed all of this after telling me ..." (neither in the record; not marked there).
- **Status pages, NVIDIA**: section 4 first box open, seven scored rounds stated, no "(asked" on it; one "Albert approved the opening", in 4b (line 66); no line holding his quoted words at base is missing or altered (script compare: 0 lost). Contradiction: NVIDIA:53-54 say the two questions "block nothing", while ops/asks.yaml has chapter7-wording and brief-promise-3 as `blocks: now`, and engine next lists them under WAITING ON ALBERT NOW. New box "Fresh opening review" (4b) is open while the opening was already sent to Albert.
- **Pilot**: the approval box is byte-identical (base line 58 = now line 60; two lines were added above it); new box only in section 10 (unfinished). Its dated note's command lacks `--source`.
- **script / claims / brief / outline**: only content/_template/script.md changed (must-fix 1). **visuals/**: NVIDIA hook_page.py declares NUMBER_HOLDS and adds a guard that throws if the shot starts run past the hook: no picture changes. Its note "this stretch was the same in v3, which Albert said was good" is our reading of "the rest is good", not his words about that stretch.
- **RIGHTS and look-ups**: each licence line points to the repo or the look-ups file with page and date; "not legal advice"; no "cleared"; no legal conclusion. Gaps without a question: row 1 watermark, row 4 Cloudflare terms, rows 6, 12, 13, 15, 16 (some are tasks for us; 12 and 15 have asks quote-limit and lab-terms-read). `grep -rn /tmp/`: only content/_template/README.md:105-116 `/tmp/work` (a scratch work folder in commands, old) and a skill script's temp file. ops/ clean.
- **Agent cards**: 28 parse; every card has tools; only the scout has connector tools (7 NexLev + 2 vidIQ, all reads); none uploads, publishes, posts, generates media, runs SQL or deploys; no WebFetch anywhere. All 5 required breaks fail their tests. Behaviour lines changed without a coach item: showrunner must-do 6-8 (7 = must-fix 2); the three reviewers now write their own report file and reply in at most ten lines; qc-inspector writes nothing; archivist steps 0-3 rewritten for generated state; builder/planner/researcher descriptions scoped. Covered: fact-checker's N20 "first / record / never" (INBOX i001, i010).
- **Commands**: every `scripts/` command under channel/, content/_template/, .claude/agents/, .claude/commands/ exists with the named sub-commands. One wrong: `approve.py record ... --box ... --words ...` with no `--source` (template status.md:10, commands/engine.md:20, showrunner.md:15, the pilot note): run in a scratch repo it exits 2, "--source is required".
- **AGENTS.md + .claude/CLAUDE.md**: 62 + 64 = 126 lines. Files it names exist except placeholders and generated files (yt-x, CLAUDE.md "if it exists", HANDOFF_BUNDLE.md, learning/QUEUE.md). .claude/CLAUDE.md and .claude/settings.json unchanged.
- **Length** (words, channel/*.md, base -> now): COVERAGE 0 -> 3,794; RIGHTS 0 -> 2,263; ENGINE 2,318 -> 2,955; LAUNCH 1,018 -> 1,559; AGENT_STANDARDS 1,299 -> 1,828; QUALITY_STANDARD 2,786 -> 3,135; PRODUCTION_PROCESS 2,485 -> 2,783; GROWTH 1,879 -> 2,138; SCRIPT_FLAWS 6,054 -> 6,307; PILOT_LESSONS 3,550 -> 3,798. Total 47,677 -> 58,039 (+21.7%). Template status.md 2,583 -> 3,154; AGENTS.md 912 -> 1,132. Required reading grew in words; the list everyone must read shrank (AGENTS.md:30 "Everyone reads 0 to 2").

## Proposals list (new lines since 5aeb541 that require, forbid or set a pass mark)
| Line | Kind | Marked ours + awaiting? | Blocks work? | Ask |
|---|---|---|---|---|
| AGENT_STANDARDS 2a stage order | fix to agree with the order in force (QS, PRODUCTION_PROCESS Phase 2b at base) | yes | no | gate-order-wording |
| AGENT_STANDARDS 5 table wins clashes | new, ours | yes; RULES wins until he answers | no | numbers-table-wins |
| CHECKLIST / template / QS: 3 SCORED rounds, review.py refuses the 4th | fix to agree with DECISIONS 13 Dec | n/a | enforces his rule | script-gate4-rounds |
| review.py / approve.py / state.py / ship.sh as "the only way" (ENGINE, TEAM, template, showrunner) | new mechanism, ours | **no** (helper-tools-go-ahead in asks.yaml asks his go-ahead, `blocks: later`) | the boxes name them | helper-tools-go-ahead |
| Self-scheduled wake-ups (AGENTS:32, showrunner 7, /engine) | new, ours | **only in PROTOCOL** | no, but runs work unattended | **none** (must-fix 2) |
| ENGINE 9 may-run / must-stop table | new, ours | "in our name"; no "awaiting" | adds stops | none |
| Template 4b "Fresh opening review" box | new box; arguably Albert's "fresh reviews of the pictures are mandatory" (AGENTS.md:9) applied to the hook | **no** | yes (an open box before his approval) | none |
| Template / NVIDIA / pilot section 10 "Platform rules read" box, incl. "do not write 'copies no real person'" | mostly existing POLICY rules; the voice line is ours (POLICY dated line, RIGHTS) | **not in the box** | yes: publish_prep.py:131 still writes that phrase into every upload sheet | voice-ai-disclosure |
| QS "Dates" US Eastern | new, ours | yes | no | date-clock-us-eastern |
| QS binding-check exception | old, now marked | yes | no | binding-check-exception |
| LAUNCH trade mark and second-owner boxes | new, ours | yes, "blocks nothing" | no | trademark-search, second-owner |
| LAUNCH 7, PRODUCTION_PROCESS step-19 correction, UPLOAD "Before upload", template 12 proposals | new, ours | yes | no | pair1-fallback (**missing id**), upload-device, upload-reminders, reread-30-60-90 |
| GROWTH upload days | new, ours | yes | no | upload-days (**missing id**; cadence exists) |
| RIGHTS klein4 only; rights re-read | new, ours | yes | no | picture-models, rights-reread |
| LAUNCH financial-promotion before first upload | old rule (base: "before launching") | n/a | n/a | financial-promotion-check |
| CHANNEL / CONTENT_GUIDE / STRUCTURE / CHECKLIST length notes | correction | yes | no | video-length-range |

## Part 2. A newcomer reading AGENTS.md, AGENT_STANDARDS.md, the template status.md
1. AGENTS.md:32 tells every model to schedule its own wake-up; ENGINE 7 and 9 say no unattended run yet (must-fix 2).
2. Template status.md:10 gives `approve.py record` without `--source`; copied as written, it fails (exit 2).
3. The order is given as status section numbers (AGENT_STANDARDS 2a: "9 render"), while QUALITY_STANDARD and the template headings use gate numbers ("gate 9" = the opening). "9" means two things on the same page.
4. AGENT_STANDARDS 2a says "the opening row runs straight after gate 4", but the table has no "opening" row (it is "Opening and render (render-engineer)"), and no row for the new fresh opening review.
5. Four ask ids on pages are not in ops/asks.yaml (pair1-fallback, upload-days, nvidia-chapter7-verb-lawyer, nvidia-brief-promise-3).
6. NVIDIA page says its two questions "block nothing"; the engine lists them as blocking now.
7. Fresh clone: `state.py check` fails (STATE.md stale) and `test_agents_paths.py` fails (sessions/ledger), though AGENTS.md:41 names state.py check as the enforcement.
8. A newcomer in a fresh detached checkout gets "the session file ... has no objective or no task" from `state.py check`; AGENTS.md does not say to run `state.py objective` first.
9. AGENT_STANDARDS section 1 still says "25+ in the opening" with no "a minute"; the rate is explained only in corrections on other pages.
10. The template still tells agents to add "(asked <date>)" by hand (status.md:7, old) while the dated line says `approve.py ask` writes it: two routes; the page doesn't say which wins.

## OPEN items (after the must-fixes), with severity
| # | Item | Sev |
|---|---|---|
| O1 | Four missing ask ids (Part 2 item 5) | M |
| O2 | `approve.py record` shown without `--source` in 4 places | M |
| O3 | Helper tools stated as "the only way" while helper-tools-go-ahead is open; mark "(ours, awaiting Albert)" | M |
| O4 | "Platform rules" box forbids a phrase publish_prep.py still writes; mark the voice line ours and fix the tool or the box | M |
| O5 | Quote test blind to AGENT_STANDARDS section 3, "Albert said", and .py files; two unsourced quotes there unmarked; VALUE.md:3 unmarked on its page | M |
| O6 | NVIDIA "blocks nothing" vs asks.yaml `blocks: now` | L |
| O7 | Order test exemption next to any "correction" or marker (o3, o4 pass) | L |
| O8 | "Fresh opening review" box has no stated source | L |
| O9 | Behaviour edits with no coach item: reviewers' report-file / ten-line reply; qc-inspector; archivist; descriptions | L |
| O10 | RIGHTS:8, approve.py: "Albert's day (US Eastern)" vs QS | L |
| O11 | NVIDIA hook_page.py "which Albert said was good": our reading, not marked | L |
| O12 | asks.yaml "the cleared picture model" | L |
| O13 | TEAM dated line: "seven NexLev tools" (also two vidIQ) | cosmetic |
| O14 | Skill banners "(local change, 14 Dec 2026, Albert)" (rev_F 13) | cosmetic |
| O15 | Length +21.7% under channel/ | L |
| O16 | rev_F 11 installer --update not re-tested; rev_F 16 no version bumps | safe-but-noted |

## Not checked
Claude Code's own agent loader; live connector tool names; the upstream template installer; the behaviour of review.py /
ship.sh beyond --help and one approve.py run; COVERAGE rows; media.
