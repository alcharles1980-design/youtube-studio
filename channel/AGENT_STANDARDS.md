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
| Topic (scout) | CONTENT_GUIDE, PACKAGING 1-2, `yt-video-research`, Albert's words at the top of the brief, earlier videos' titles | `prevideo.py` no "NO DATA"; 10 title candidates linted 85+ (`title.py`); top 1-2 rivals studied with 2 gaps named; blueprint named in `brief.md`; approval packet for Albert marked "(asked <date>)" |
| Checks on the render (qc-inspector) | BENCHMARK, PILOT_LESSONS, the render and `voice/` timings | `pace_check.py` on the render (15+ a minute, no 8 s gap; opening 25+, no 4 s gap, P26); `final_check.py`, `qa_report.py`, `listen_check.py`, `contract_check.py` ran; loudness against -16 LUFS; charts to scale and inside the frame (P22, P23); any number or comparison card under ~2.5 s reported (P27); review pack made; every MEDIUM and WARN answered |
| Results (analyst) | GROWTH 5-6, `scoreboard.py`, the script and `voice/` timings, `yt-retention` | numbers logged with `scoreboard.py add`, `report` read; each retention drop tied to the line playing; no click-through judgement before ~1,000 impressions or 48 h; no rule drawn from one video; lessons proposed through the retro and handoff line 6, never applied by the analyst |
| Training (coach) | `evals/README.md`, `evals/INBOX.md`, PILOT_LESSONS, SCRIPT_FLAWS, `learning/QUEUE.md`, QUALITY_STANDARD 5 | each new lesson has a golden case that fails today and passes after the fix; `evals.py run` shows none broken; `evals.py lessons` shows the lesson locked by a check, a test or an example; a showrunner pointer is locked within 7 days; no new style rule without Albert's yes |
| Pictures (art-director) | R1, R6, R7, R12, SCRIPT_FLAWS E, refs/ | contract_check full 0 FAIL; stills looked at; charts to scale in frame (P22); nothing within 3 vh of an edge (P23); real people from approved reference drawings (P24); no placeholder numbers (P25); fresh pictures review |
| Voice (voice-producer) | pipeline/voice/README.md, R13 | test lines for new names; passages voiced joined, not one sentence at a time (V13, on Albert's yes); listen_check 0 NUMBER?; hook_mix measured at -16 LUFS |
| Opening and render (render-engineer) | engine README, FIRST_CUT | `pipeline/qa/pace_check.py opening-test.mp4 --opening` PASS (25+ a minute, no 4 s gap) BEFORE Albert sees it (P26); stills every 1-2 s looked at; full render: pace_check 15+ a minute, no 8 s gap; final_check, qa_report |
| Package (packager), safety (compliance-officer) | PACKAGING.md, POLICY.md | package_check; safety_check |
| Showrunner | ENGINE.md, TEAM.md, this page | every agent brief starts "Read channel/AGENT_STANDARDS.md and your agent file first"; `python3 scripts/pre_albert.py content/<folder> --opening|--render <video>` PASS, then stills looked at and the piece listened to, before ANYTHING is sent to Albert; a showrunner edit goes through fact_diff and the same fact review as anyone's; every reviewer brief carries the script sha and the outputs of the tools the reviewer cannot run (ai_tells, fact_diff, pace_check); reviews are of the CURRENT version only |


Stage order from 14 Dec 2026 (added 14 Dec 2026, setup review); it replaces any order on this page that puts the opening test after the body voice: the script cold review (gate 4, with the viewer test inside it), then the opening test on the hook alone (status section 4b) and Albert's yes, and only then the body lines (5), pictures (6) and voice (7), then render and checks (9). The one list is `content/_template/status.md`. [stage-order: 4 > 4b > 5 > 6 > 7 > 9]
The rows above are listed by agent, not in stage order; the opening and render row (render-engineer) runs its opening part straight after gate 4, before the body lines, pictures and voice rows (added 14 Dec 2026, setup review).

## 3. Albert's corrections that keep coming back (newest first)
- 14 Dec 2026, opening v3: "At 7 to 11 seconds the animation is too fast it doesnt let the view process it the rest is good" -> fast for mood, but a picture carrying a number or comparison holds ~2.5 s+ (P27). Pace has a ceiling as well as a floor.
  Full note, 14 Dec 2026, 21:20 ET (copied from video 2's `status.md` section 8; (added 14 Dec 2026, setup review)): "At 7 to 11 seconds the animation is too fast it doesnt let the view process it the rest is good the opening image should also feature the nvida logo too". The shorter quote above stops after "the rest is good" and leaves out his request for the NVIDIA logo. The 2.5 s hold is our reading of the first part of his note, not a number he gave.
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

## 4. One target each (process audit row 15, 14 Dec 2026)
- Loudness: aim -16 LUFS; an opening test within -16 +/- 1; a full render within -17 to -12 (BENCHMARK), reported against -16.
- Pace: opening 25+ visible changes a minute, no 4 s stretch (pace_check --opening, on 45 s); body 15+, no 8 s stretch.
- Script: 85+ with facts OK on the FINAL draft (a fact review stamped with the current script's sha).
- "Listen" in any agent brief means the measured proxies (listen_check, pitch jump and gap at each join); the ear test
  is Albert's (opening and watch-through).
- The template's boxes (content/_template/status.md) are the one gate list; the other pages link to it.

## 5. One table of numbers (added 14 Dec 2026, setup review; where another page says a different number, this table and the correction under that page win)
| Measure | The number | Measured by |
|---|---|---|
| Script pass mark | 85+ with fact integrity PASS, on the FINAL draft, stamped with the current script sha | cold review and fact review (`scripts/review.py`) |
| Rounds at gate 4 | at most 3 scored rounds, then Albert decides; from the fourth round `scripts/review.py` asks for his word in the one written form | `scripts/review.py launch / save` |
| Pace, body | 15+ visible changes a minute; no stretch over 8 s without one | `pace_check.py` on the render |
| Pace, opening | 25+ a minute; no gap over 4 s | `pace_check.py --opening` |
| A held picture | a frozen picture is reported from 4 s with the voice on; holds are LOW 5-8 s, MEDIUM 8 s+, HIGH when one runs into a chapter start; a chapter-break hold of about 4 s or more is the P20 warning | `final_check.py`, `seam_stills.py` |
| A picture with a number or comparison | holds about 2.5 s or more (our reading of P27, not Albert's number) | `NUMBER_HOLDS` in `visuals/hook_page.py` and `pipeline/qa/opening_check.py` |
| Loudness | opening -16 LUFS +/- 1; full render -17 to -12, peak at or below -1 dBTP; say how far from -16 | `pre_albert.py`, `final_check.py` |
| Voice speed-up | at most 4% | listen_check (no tool checks it yet: `channel/COVERAGE.md`) |
| `ai_tells` lists that must be empty | FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS, KNOWN-WRONG, MONTH WITHOUT A YEAR, SAME FACT TWICE | `ai_tells.py`, `pre_albert.py` |
| Handoff note | six lines | `content/_template/handoff/_note.md` |
| Stamp lines in a reviewer's brief | the stamp lines printed by `scripts/review.py launch` (no count is fixed on this page) | `scripts/review.py` |
| Video length | open: 12-16 (saved decision) or 11-17 (our pages); Albert decides | no tool |
