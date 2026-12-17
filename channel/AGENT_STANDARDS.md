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
- Benchmark: `channel/BENCHMARK.md` (pilot v6). Meet or beat: 85+ script score with facts PASS on the final draft; 15+
  visible picture changes a minute, 25+ in the opening; 0 holds into a chapter; -16 LUFS; 0 number misreads; 0 known-wrong
  wordings; Albert's notes on the first cut: aim for none.
- How to match it first time: `channel/FIRST_CUT.md`; every past mistake: `channel/PILOT_LESSONS.md`.

## 2. Every stage: what you must check before you hand off
| Stage (agent) | Read first | Checks that must pass |
|---|---|---|
| Facts (source-researcher) | data/SOURCES.md, claims template | contract_check --stage script; facts.py check; dates get their own value-less row |
| Story (story-editor) | blueprint, brief top (Albert's words) | three spoken figures a chapter; a turn per chapter; setbacks told as attempts (M20) |
| Script (scriptwriter) | R10, R13, SCRIPT_FLAWS A-C, voice.md | ai_tells.py all must-be-empty lists empty; say.py --check; contract_check --stage script 0 FAIL; fact_diff after every rewrite; one fact once per line (F29); one storyteller, sentences that lean on each other (F12, V13) |
| Reviews (cold-reviewer, fact-checker, compliance-officer, viewer test, pictures review) (reading list made explicit 14 Dec 2026; it replaces "the prompt files only", which contradicted the agents' own Reads lines) | the review's prompt file in `pipeline/qa/` plus the rule pages that prompt and your agent file name: cold-reviewer `script.md`, RULES, SCRIPT_FLAWS; fact-checker `script.md`, `claims.yaml`, the sources; compliance-officer POLICY (all of it), RULES R5, R6, R9, the package; viewer test `value_review_prompt.md` and the brief's three "After watching" lines; pictures review `visual_review_prompt.md`, SCRIPT_FLAWS E and the stills. Read section 3 of this page for the flaw IDs. Never the writer's notes, the outline or drafts. Review the CURRENT version only (script sha in the brief) | 85+ and facts OK on the final draft; viewer test PASS; compliance "Clear to publish"; pictures review 0 REAL left |
| Topic (scout) | CONTENT_GUIDE, PACKAGING 1-2, `yt-video-research`, Albert's words at the top of the brief, earlier videos' titles | `prevideo.py` no "NO DATA"; 10 title candidates linted 85+ (`title.py`); top 1-2 rivals studied with 2 gaps named; blueprint named in `brief.md`; approval packet for Albert marked "(asked <date>)" (corrected 17 Dec 2026: the scout puts the packet in its handoff note; the main chat asks with `python3 scripts/approve.py ask`, which writes the mark; no agent writes on his box) |
| Checks on the render (qc-inspector) | BENCHMARK, PILOT_LESSONS, the render and `voice/` timings | `pace_check.py` on the render (15+ a minute, no 8 s gap; opening 25+, no 4 s gap, P26); `final_check.py`, `qa_report.py`, `listen_check.py`, `contract_check.py` ran; loudness against -16 LUFS; charts to scale and inside the frame (P22, P23); any number or comparison card under ~2.5 s reported (P27); review pack made; every MEDIUM and WARN answered |
| Results (analyst) | GROWTH 5-6, `scoreboard.py`, the script and `voice/` timings, `yt-retention` | numbers logged with `scoreboard.py add`, `report` read; each retention drop tied to the line playing; no click-through judgement before ~1,000 impressions or 48 h; no rule drawn from one video; lessons proposed through the retro and handoff line 6, never applied by the analyst |
| Training (coach) | `evals/README.md`, `evals/INBOX.md`, PILOT_LESSONS, SCRIPT_FLAWS, `learning/QUEUE.md`, QUALITY_STANDARD 5 | each new lesson has a golden case that fails today and passes after the fix; `evals.py run` shows none broken; `evals.py lessons` shows the lesson locked by a check, a test or an example; a showrunner pointer is locked within 7 days; no new style rule without Albert's yes |
| Pictures (art-director) | R1, R6, R7, R12, SCRIPT_FLAWS E, refs/ | contract_check full 0 FAIL; stills looked at; charts to scale in frame (P22); nothing within 3 vh of an edge (P23); real people from approved reference drawings (P24); no placeholder numbers (P25); fresh pictures review |
| Voice (voice-producer) | pipeline/voice/README.md, R13 | test lines for new names; passages voiced joined, not one sentence at a time (V13, on Albert's yes); listen_check 0 NUMBER?; hook_mix measured at -16 LUFS; (added 17 Dec 2026, PILOT_LESSONS 76-80) `prep_lines.py` then `contract_check.py --stage voice` DATES 0 FAIL (V14); close listen `listen_check.py ... --close` (medium.en; Whisper small never proves a date or a name), every FORM? answered; both body listen reports saved in `audits/` and stamped, `contract_check.py --stage render` LISTEN-BODY 0 FAIL; retakes only through `retake_passages.py`; Albert's note times via `at_time.py` |
| Opening and render (render-engineer) | engine README, FIRST_CUT | `pipeline/qa/pace_check.py opening-test.mp4 --opening` PASS (25+ a minute, no 4 s gap) BEFORE Albert sees it (P26); stills every 1-2 s looked at; full render: pace_check 15+ a minute, no 8 s gap; final_check, qa_report; (added 17 Dec 2026, PILOT_LESSONS 70, 71, 79) `plan_holds.py` 0 FAIL before any filming; LISTEN-BODY 0 FAIL (render_video runs `contract_check --stage render` before filming and refuses on it); one render per work folder; stop only with `render_video.py --stop WORK`; the cut goes to the showrunner, who sends it only through `scripts/deliver.py` |
| Package (packager), safety (compliance-officer) | PACKAGING.md, POLICY.md | package_check; safety_check |
| Showrunner | ENGINE.md, TEAM.md, this page | every agent brief starts "Read channel/AGENT_STANDARDS.md and your agent file first"; `python3 scripts/pre_albert.py content/<folder> --opening|--render <video>` PASS, then stills looked at and the piece listened to, before ANYTHING is sent to Albert; a showrunner edit goes through fact_diff and the same fact review as anyone's; every reviewer brief carries the script sha and the outputs of the tools the reviewer cannot run (ai_tells, fact_diff, pace_check); reviews are of the CURRENT version only |
| Whole operation (project-manager; added 17 Dec 2026) | ENGINE.md, TEAM.md (dated lines 17 Dec 2026), `ops/asks.yaml`, `ops/SCHEDULES.md` | `python3 scripts/pm.py check` exit code and the REAL list are in the note; every REAL finding has its clearing command; nothing ticked, asked or changed by this agent; the sweep (`pm.py sweep`) ran when it is the weekly run |


### 2a. Stage order (the one place; added 14 Dec 2026, setup review; ours, in force, awaiting Albert's confirmation)
The order is the order of the numbered sections of `content/_template/status.md`: 4 script cold review (the viewer test is inside it), 4b opening (hook only, then Albert's yes), 5 lines, 6 pictures, 7 voice, 9 render and checks. [stage-order: 4 > 4b > 5 > 6 > 7 > 9]
Other pages point here and say nothing of their own. A page that puts the opening test after the voice is out of date, and a dated line under it says so. The table above lists agents, not stages: the opening row runs straight after gate 4.

## 3. Albert's corrections that keep coming back (newest first)
- 17 Dec 2026, full video v2 (chat, 02:18 ET): "Okay, so I have no more notes so far, but go ahead and update our processes, checklists, and learnings for every respective agent and the repo and everything else." (added 17 Dec 2026) -> the v2 fix's hand steps became checks: a date or a name is proven by the close listen (medium.en), never by Whisper small's text (PILOT_LESSONS 78); both body listen reports saved in audits/ and stamped, LISTEN-BODY in `contract_check.py --stage render` (79); retakes through `pipeline/voice/retake_passages.py` (80); his times are video times, `pipeline/qa/at_time.py` (81).
- 17 Dec 2026, full video v1 (chat, 00:38 ET): eight dates heard as a bare number ("22nd jan said as twenty two", "5th march is said as five march" ...) and "10 mins approx a voice slip up error incomplete word" -> V14: a date is said "the twenty-second of January" (prep_lines.py; contract_check --stage voice DATES); listen to every date and every flagged name in the listen-back (PILOT_LESSONS 76, 77). His nine notes in full: `memory/CORRECTIONS.md`.
- 14 Dec 2026, opening v3: "At 7 to 11 seconds the animation is too fast it doesnt let the view process it the rest is good" -> fast for mood, but a picture carrying a number or comparison holds ~2.5 s+ (P27). Pace has a ceiling as well as a floor.
  (Added 14 Dec 2026, setup review: his v3 note is longer than this quote; it is in full in `channel/SCRIPT_FLAWS.md` P27 and `memory/CORRECTIONS.md`. The 2.5 s hold is our reading of the first part, not a number he gave.)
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
| `channel/RULES.md` R1 | nothing static for more than 8 s (the opening: no gap over 4 s) | the rule for the body and the opening; `pace_check.py` measures it on the render |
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
| Rounds at gate 4 | at most 3 scored rounds, then Albert decides (the older pages say "3 rounds" and "three fix rounds": same rule, `memory/DECISIONS.md` 13 Dec); from the fourth scored round `scripts/review.py launch` refuses without his word in the one written form | `scripts/review.py launch / save` |
| Pace, body | 15+ visible changes a minute; no stretch over 8 s without one | `pace_check.py` on the render |
| Pace, opening | 25+ a minute; no gap over 4 s | `pace_check.py --opening` |
| A held picture | a frozen picture is reported from 4 s with the voice on; holds are LOW 5-8 s, MEDIUM 8 s+, HIGH when one runs into a chapter start; a chapter-break hold of about 4 s or more is the P20 warning (17 Dec 2026: the full set, with `plan_holds.py`'s 4.5 s, is the table in section 3a) | `final_check.py`, `seam_stills.py`, `plan_holds.py` |
| A picture with a number or comparison | holds about 2.5 s or more (our reading of P27, not Albert's number) | `NUMBER_HOLDS` in `visuals/hook_page.py` and `pipeline/qa/opening_check.py` |
| Loudness | opening -16 LUFS +/- 1; full render -17 to -12, peak at or below -1 dBTP; say how far from -16 | `pre_albert.py`, `final_check.py` |
| Voice speed-up | at most 4% | nothing measures it yet (`channel/COVERAGE.md`) |
| `ai_tells` lists that must be empty | FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS, KNOWN-WRONG, MONTH WITHOUT A YEAR, SAME FACT TWICE | `ai_tells.py`, `pre_albert.py` |
| Handoff note | six lines | `content/_template/handoff/_note.md` |
| Stamp lines in a reviewer's brief | six: Script, Claims, Revision, Claims blob, Spoken, Screen sha | `scripts/review.py launch` |
| Video length | open: 12-16 (saved decision) or 11-17 (our pages); Albert decides | no tool |
