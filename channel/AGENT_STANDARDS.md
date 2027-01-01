# Agent standards card: read this first, every run (Albert, 14 Dec 2026)

Albert, 14 Dec 2026: "Make sure as we're going along that we're updating all the skills and each independent agent to make
sure that they have the right checklist to follow and they know what the standards are and the quality benchmarks and the
rules. You're making a lot of mistakes that should not have happened. We've already gone over this already in our repo."

Every Capital Unwrapped agent (and the showrunner when it briefs one) reads this page before any work, then its own stage
below. It points at the full pages; it does not replace them. A stage is not done until its checks here pass. When Albert
corrects something, the correction is added to section 3 the same day and to the flaw list, the rules, the checklist, the
template and the agent files it touches.

## 1. The standard and the benchmark
- Minimum standard: `channel/QUALITY_STANDARD.md` (gates in order). Rules: `channel/RULES.md` R1-R13. Known flaws:
  `channel/SCRIPT_FLAWS.md` (A spoken style, B meaning, C facts, D voice, E pictures). Checklist: `channel/CHECKLIST.md`.
- Benchmark: `channel/BENCHMARK.md` (pilot v6 for numbers; SpaceX v6 for story, quotes, and, ours, pictures and screen text). Meet or beat: 85+ script score with facts PASS on the final draft; 15+
  visible picture changes a minute, 25+ in the opening; 0 holds into a chapter; -16 LUFS; 0 number misreads; 0 known-wrong
  wordings; Albert's notes on the first cut: aim for none.
- The style to copy since 31 Dec 2026 (Albert): SpaceX v7. What it did at your stage: `channel/STYLE_V7_CHECKLISTS.md` (measured facts, not checks).
- How to match it first time: `channel/FIRST_CUT.md`; every past mistake: `channel/PILOT_LESSONS.md`.
- R27 -> tell it through the person; SpaceX v6 is the model (contract_check)

## 2. Every stage: what you must check before you hand off
| Stage (agent) | Read first | Checks that must pass |
|---|---|---|
| Facts (source-researcher) | data/SOURCES.md, claims template | contract_check --stage script; facts.py check; dates get their own value-less row |
| Story (story-editor) | blueprint, brief top (Albert's words) | three spoken figures a chapter; a turn per chapter; setbacks told as attempts (M20) |
| Script (scriptwriter) | R10, R13, SCRIPT_FLAWS A-C, voice.md | ai_tells.py lists empty; contract_check --stage script 0 FAIL; fact_diff; one fact once per line; F29, F12, V13 (ai_tells, join_check); PL83 (note_screen) |
| Reviews (cold-reviewer, fact-checker, compliance-officer, viewer test, pictures review) | the review's prompt file in `pipeline/qa/` plus the rule pages that prompt and your agent file name: cold-reviewer `script.md`, RULES, SCRIPT_FLAWS; fact-checker `script.md`, `claims.yaml`, the sources; compliance-officer POLICY (all of it), the compliance rules in RULES, the package; viewer test `value_review_prompt.md` and the brief's three "After watching" lines; pictures review `visual_review_prompt.md`, SCRIPT_FLAWS E and the stills. Never the writer's notes, the outline or drafts. Review the CURRENT version only (script sha in the brief) | 85+ and facts OK on the final draft; viewer test PASS; compliance "Clear to publish"; pictures review 0 REAL left |
| Topic (scout) | CONTENT_GUIDE, PACKAGING 1-2, `yt-video-research`, Albert's words at the top of the brief, earlier videos' titles | `prevideo.py` no "NO DATA"; 10 title candidates linted 85+ (`title.py`); top 1-2 rivals studied with 2 gaps named; blueprint named in `brief.md`; approval packet for Albert marked "(asked <date>)" (corrected 17 Dec 2026: the scout puts the packet in its handoff note; the main chat asks with `python3 scripts/approve.py ask`, which writes the mark; no agent writes on his box) |
| Checks on the render (qc-inspector) | BENCHMARK, PILOT_LESSONS, the render and `voice/` timings | `pace_check.py` on the render (numbers: section 3a); the five checks ran; loudness -16 LUFS; see section 3 (pre_albert, opening_check); every MEDIUM and WARN answered |
| Results (analyst) | GROWTH 5-6, `scoreboard.py`, the script and `voice/` timings, `yt-retention` | numbers logged with `scoreboard.py add`, `report` read; each retention drop tied to the line playing; no click-through judgement before ~1,000 impressions or 48 h; no rule drawn from one video; lessons proposed through the retro and handoff line 6, never applied by the analyst |
| Training (coach) | `evals/README.md`, `evals/INBOX.md`, PILOT_LESSONS, SCRIPT_FLAWS, `learning/QUEUE.md`, QUALITY_STANDARD 5 | each new lesson has a golden case that fails today and passes after the fix; `evals.py run` shows none broken; `evals.py lessons` shows the lesson locked by a check, a test or an example; a showrunner pointer is locked within 7 days; no new style rule without Albert's yes |
| Pictures (art-director) | R1, R6, R7, R12, SCRIPT_FLAWS E, refs/ | contract_check full 0 FAIL; stills looked at; P22-P25 (no check; pictures review); fresh pictures review; PL83 (note_screen); PL89 (info_check) |
| Voice (voice-producer) | pipeline/voice/README.md, R13 | test lines for new names; listen_check 0 NUMBER?; hook_mix at -16 LUFS; V13, V14, PL76-81 (join_check, contract_check) |
| Opening and render (render-engineer) | engine README, FIRST_CUT | opening `pace_check.py` PASS; stills every 1-2 s looked at; PL70, PL71, PL79 (contract_check); cut sent via `scripts/deliver.py` |
| Package (packager), safety (compliance-officer) | PACKAGING.md, POLICY.md | package_check; safety_check |
| Showrunner | ENGINE.md, TEAM.md, this page | every agent brief starts "Read channel/AGENT_STANDARDS.md and your agent file first"; `python3 scripts/pre_albert.py content/<folder> --opening|--render <video>` PASS, then stills looked at and the piece listened to, before ANYTHING is sent to Albert; a showrunner edit goes through fact_diff and the same fact review as anyone's; every reviewer brief carries the script sha and the outputs of the tools the reviewer cannot run (ai_tells, fact_diff, pace_check); reviews are of the CURRENT version only |
| Whole operation (project-manager; added 17 Dec 2026) | ENGINE.md, TEAM.md (dated lines 17 Dec 2026), `ops/asks.yaml`, `ops/SCHEDULES.md` | `python3 scripts/pm.py check` exit code and the REAL list are in the note; every REAL finding has its clearing command; nothing ticked, asked or changed by this agent; the sweep (`pm.py sweep`) ran when it is the weekly run |
| Decisions that wait on Albert (chief-of-staff; added 31 Dec 2026) | docs/CHIEF_OF_STAFF.md, `ops/mandate.yaml`, his earlier words (`scripts/kb.py find`) | `python3 scripts/chief.py check` PASS; every decision names its reason, its evidence and the way back; nothing in his name; what is his goes to him in the one daily message |


### 2a. Stage order (the one place; added 14 Dec 2026, setup review; ours, in force, awaiting Albert's confirmation)
The order is the order of the numbered sections of `content/_template/status.md`: 4 script cold review (the viewer test is inside it), 4b opening (hook only, then Albert's yes), 5 lines, 6 pictures, 7 voice, 9 render and checks. [stage-order: 4 > 4b > 5 > 6 > 7 > 9]
Other pages point here and say nothing of their own. A page that puts the opening test after the voice is out of date, and a dated line under it says so. The table above lists agents, not stages: the opening row runs straight after gate 4.

## 3. Albert's corrections that keep coming back (newest first)
- P29, P30 -> relevant, punchy pictures with tied text: see RULES R1 (no check)
- V18, P31, P32, R27 -> clean joins, whole objects, one end label, the founder speaks (test_pipeline_scrap_check)
- 17 Dec 2026, full video v2 (chat, 02:18 ET): his words are in PILOT_LESSONS 78 -> PL78-81 (contract_check, test_pipeline_close_listen, test_pipeline_retake)
- 17 Dec 2026, full video v1 (chat, 00:38 ET): his nine notes in full: `memory/CORRECTIONS.md` -> V14, PL76, PL77 (contract_check)
- 14 Dec 2026, opening v3: his words in `memory/CORRECTIONS.md` and `channel/SCRIPT_FLAWS.md` -> P27 (opening_check)
- 14 Dec 2026, opening v2: "too less, too slow, not interesting, not captivating. It needs heavy user engagement
  captivation." -> the opening is a fast montage; pace measured on the render (P26, R1 addition, pace_check.py).
- 14 Dec 2026, opening v1: "repeats the 2 dates"; "the bar runs off the screen. It's not in scale and has no purpose";
  "still feels like sentences being spoken and not joined up"; "we need a smooth presentation, documentary style delivery
  that is natural and not AI" -> F29, P22, V13, R13 and R7 additions.
- 13 Dec 2026: punchy but it must flow (R13); four takes picked together.
- 12 Dec 2026: narration sounds like a person talking, not headlines (R10, F12); every script gets a cold review (R11);
  pictures checked against the script after every change (R12).
- Earlier: "you've missed all of this after telling me you've done several reviews": reviews check evidence, not
  completeness; a fresh agent reviews the fixes too.

### 3a. Held pictures: the one table of hold thresholds (added 17 Dec 2026, agent audit; the pages below state their own numbers and point here)
Four pages give four numbers for a held picture; they measure different things, and none replaces another.
| Page or tool | The number | What it measures |
|---|---|---|
| `channel/RULES.md` R1 | nothing still over 8 s; the opening, no gap over 4 s (RULES R1) | the rule; `pace_check.py` measures it on the render (RULES) |
| `channel/SCRIPT_FLAWS.md` (picture flaw list) | a picture still for more than about 4 s, worst before a chapter break | the flaw a reviewer looks for on the stills |
| `pipeline/qa/final_check.py` | a hold is LOW 5-8 s, MEDIUM 8 s+, HIGH when a 5 s+ hold ends within 1.5 s of a chapter start; a frozen picture under the voice is MEDIUM, HIGH at 6 s | the finished file |
| `pipeline/qa/plan_holds.py` (since 17 Dec 2026) | into a chapter break: FAIL at 4.5 s, WARN at 3.5 s; anywhere else WARN at 8 s, LOW 5-8 s | the plan and the voice timings, before any filming (run by `contract_check.py --stage render` and by `render_video.py`) |
| a picture with a number or comparison | holds about 2.5 s or more (our reading of P27) | `NUMBER_HOLDS` in `visuals/hook_page.py`, `pipeline/qa/opening_check.py` |

## 4. One target each (process audit row 15, 14 Dec 2026)
- Loudness: aim -16 LUFS; an opening test within -16 +/- 1; a full render within -17 to -12 (BENCHMARK), reported against -16.
- Pace: opening 25+ visible changes a minute, no 4 s stretch (pace_check --opening, on 45 s); body 15+, no 8 s stretch.
- Script: 85+ with facts OK on the FINAL draft (a fact review stamped with the current script's sha).
- "Listen" in any agent brief means the measured proxies (listen_check, pitch jump and gap at each join); the ear test
  is Albert's (opening and watch-through).
- The template's boxes (content/_template/status.md) are the one gate list; the other pages link to it.

## 5. One table of numbers (added 14 Dec 2026, setup review; the table is a reading of the other pages. That it settles a clash between pages is ours, proposed 14 Dec 2026, awaiting Albert; until he says yes, `channel/RULES.md` line 5 stands: where a number there is stricter, RULES.md wins)
| Measure | The number | Measured by |
|---|---|---|
| Script pass mark | 85+ with fact integrity PASS, on the FINAL draft, stamped with the current script sha | cold review and fact review (`scripts/review.py`) |
| Rounds at gate 4 | the round limit is **7 scored rounds** for every scored review, then Albert decides (Albert, 18 Dec 2026 20:12 ET: "you can do 7 rounds without my go ahead automatically"; `max_fix_rounds` in `ops/engine.json`; older pages say 3 or 5: read 7); from the eighth `scripts/review.py launch` refuses without his word in the one written form | `scripts/review.py launch / save` |
| Pace, body | 15+ visible changes a minute; no stretch over 8 s without one | `pace_check.py` on the render |
| Pace, opening | 25+ a minute; no gap over 4 s | `pace_check.py --opening` |
| A held picture | frozen picture reported from 4 s with the voice on; LOW 5-8 s, MEDIUM 8 s+, HIGH when one runs into a chapter start; the chapter-break hold: section 3a | `final_check.py`, `seam_stills.py`, `plan_holds.py` |
| A picture with a number or comparison | holds about 2.5 s or more (our reading of P27, not Albert's number) | `NUMBER_HOLDS` in `visuals/hook_page.py` and `pipeline/qa/opening_check.py` |
| Loudness | opening -16 LUFS +/- 1; full render -17 to -12, peak at or below -1 dBTP; say how far from -16 | `pre_albert.py`, `final_check.py` |
| Voice speed-up | at most 4% | nothing measures it yet (`channel/COVERAGE.md`) |
| `ai_tells` lists that must be empty | FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS, KNOWN-WRONG, MONTH WITHOUT A YEAR, SAME FACT TWICE | `ai_tells.py`, `pre_albert.py` |
| Handoff note | six lines | `content/_template/handoff/_note.md` |
| Stamp lines in a reviewer's brief | six: Script, Claims, Revision, Claims blob, Spoken, Screen sha | `scripts/review.py launch` |
| Video length | open: 12-16 (saved decision) or 11-17 (our pages); Albert decides | no tool |

- R11 -> 18 Dec 2026: at most 7 scored rounds, then Albert decides (RULES)

## Added 20 Dec 2026 (Albert 16:10 ET: R18 documentary imagery; numbers in channel/imagery_targets.json, the one place to tune them)
- Pictures stage: the pack's UNIQUE, ARCHIVE, MOTION, LAYOUT and TEXTFIT lines pass (R18a-e); AI clips <= 10 on key moments (R18f); models and spend inside channel/models_allowed.yaml, $3 a run, $5 a video (R18g); a cloud render passes the same final_check (R18h); realistic AI scenes set ai_disclosure (R18i). Strict for videos from 2026-12-21 and SpaceX after v3.
- art-director owns R18a-d and f; render-engineer R18c, e and h; source-researcher the archive and licence rows (R18b); cold-reviewer and qc-inspector look for repeats, static backgrounds, overlapping text and missing credits.

## Added 20 Dec 2026 (Albert 21:42 ET: R19 visibly different pictures, about twice as many; numbers in channel/imagery_targets.json "r19")
- Pictures stage: the pack's COUNT, NEARCOPY, SCENES and SHOTS lines pass (R19a-d): 8+ different images a paragraph (none under 6, aim 16), no near-copies, 12+ scene types none over 15%, shot labels rotating. Strict for videos from 2026-12-21 and SpaceX v5+; SpaceX v4 and older videos get WARN only. R18a's per-paragraph target is now 8.
- art-director owns R19a-d (and writes the shot labels); render-engineer runs the embedding in the GPU batch job or on CPU (`scene_similarity.py --embed`); cold-reviewer and qc-inspector look for pictures that are the same scene in a new style.
