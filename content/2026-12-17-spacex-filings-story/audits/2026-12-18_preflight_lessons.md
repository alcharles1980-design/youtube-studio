# Pre-flight: every lesson, flaw and rule against video 3 (18 Dec 2026)

Video: `content/2026-12-17-spacex-filings-story` (branch video/spacex-filings-story). Asked for by Albert, 18 Dec 2026 01:21 ET: "before you make this video, in terms of the script, slides, and audio, have we run through all the learnings, mistakes that we made, that we do not make them again? Confirm that process and checklist approach of all the elements that must be captured and rules that must be followed is in place."
Made by the coach (sub-agent). Method: every id in `channel/RULES.md` (13), `channel/SCRIPT_FLAWS.md` (112) and `channel/PILOT_LESSONS.md` (81) as `scripts/rules.py` reads them (its stage for each id), then what catches it on THIS video, in this order:
- **auto**: a tool or test that names the id (the `evals.py lessons` / `rules.py` rule: the tool source, a test or a golden case names it), and a box on this video's status.md runs that tool (line given; a test is mapped to the tool it tests);
- **tool (not proven)**: the tool named in the guard runs at a box here, but nothing proves it catches this id (evals/LESSONS_INDEX.md "tool not tied", and the voice flaws V1-V12);
- **box**: the id is written on a box or pointer line of this status.md; **box (words)**: a box covers it in words without the id;
- **reviewer**: a fresh-agent prompt checks it, by id or by section (cold review: every SCRIPT_FLAWS A/B/C entry and RULES; fact review: all of C; pictures review: every E entry and R1-R13; agent cards fact-checker, cold-reviewer, qc-inspector);
- **added now**: it caught on nothing, so a box with its id was added today to this status.md and to `content/_template/status.md`; **declined**: nothing to do per video, reason given.
The first match wins, so a row marked auto may also have a box and a reviewer. Line numbers are of status.md after today's four boxes.

## Totals
| Catch | Before | After |
|---|---|---|
| auto | 91 | 91 |
| tool (not proven) | 25 | 25 |
| box | 17 | 17 |
| box (words) | 4 | 4 |
| reviewer | 65 | 64 |
| added now | 0 | 4 |
| declined | 0 | 1 |
| NOTHING | 4 | 0 |
| total | 206 | 206 |

By kind, after: rule: auto 9, box 2, reviewer 2; flaw: auto 50, box 13, reviewer 42, tool (not proven) 7; lesson: added now 4, auto 32, box 2, box (words) 4, declined 1, reviewer 20, tool (not proven) 18.
Before (from the scripts' own mapping, before any manual reading): 11 lessons matched nothing; reading their guard columns, 6 are held in words by a box or a prompt (PL14, PL23, PL42, PL49, PL65, PL21) and one by the session-end check (PL48); 4 had nothing (PL39, PL41, PL47 and PL44). PL21 got a box anyway (the fact-checker had none). PL44 is declined.

## Boxes added today (video 3 and the template, pointer form, `rules.py lint` 0 new)
- section 4: **fact-checker** PL21 -> a failed fact is re-checked at its source first; say which side was wrong (no check)
- section 6: **art-director** PL39 -> this video's figures and words only in its own visuals/spec.py, never in the engine's scene kinds (no check)
- section 7: **voice-producer** PL41 -> a long take pick runs as PICK_OFFSET halves, never one long local job (no check)
- section 9: **qc-inspector** PL47 -> a watch-and-listen finding counts only once checked at its time in the cut (no check)

## Every specialist now sees its stage's rules
`python3 scripts/engine.py brief <agent> content/2026-12-17-spacex-filings-story` ends with "## Rules for this stage": the lines of `channel/CURRENT_RULES.md` for the agent's own section (the video's current section when the agent owns it), at most 40 lines, the rest by id, the command for every rule's whole text (`python3 scripts/rules.py stage <N> --full`) and the agent's other sections. Test: `tests/test_brief_rules.py` (fails on the engine before the change: no block, no 4b section for the voice-producer).

## Residual risk: what only a person or a fresh reviewer catches, and where we look
| Risk (ids) | Why no tool holds it | Where we look on video 3 |
|---|---|---|
| Voice slips the transcript hides: a slurred or cut-off word, a squeezed ending, a misread number (PL25-PL27, PL77, V4, V10-V12) | listen_check and the close listen flag; they do not hear | status.md 107 (every flagged line listened to), 73 (Albert hears the opening) and 145 (his full watch) |
| Delivery feel: monotone, pasted joins, even pauses, pace that feels slow (PL22-PL24, PL61, V5-V7, V13) | pitch jump and gap are measured; feel is not | status.md 101-105 (joined passages, joins listed in audits/), the opening listen at 72, Albert at 73 and 145 |
| Meaning slips and story seams: the opposite of the point, wrong "it", a cold chapter start, a list that does not join (PL2, PL3, PL5, PL8, PL12, PL15, M1-M19) | ai_tells sees patterns, not meaning | status.md 48 (read aloud as one passage), 52 (cold review Part 1 sweep of every line), 40 (outline read) |
| Pictures that are wrong but well-formed: a drifted face, wrong era or age, a chart not to scale, a muddy chapter change (PL29, PL30, PL33, PL37, PL60, PL67, P22-P25) | no check reads a drawn face or a scale | status.md 82, 87, 89 (stills), 92 (pictures review: every E entry), 95 (seam sheets) |
| Opening pace and how much a viewer can take in (PL63, PL64, P26, P27) | pace_check counts changes; "too fast to read" is judged | status.md 69-72: opening review, pre_albert pace, contact sheet; then Albert's yes at 73 |
| A claim in words that no source makes, a widened source (PL50, PL66, N13-N15) | fact_diff sees numbers; contract_check sees rows | status.md 55-58: fact_diff read sentence by sentence, then the fresh fact review of the FINAL draft |
| Package reading: a figure beside a name read as his wealth, an off-topic tag, advice wording (PL51-PL55) | safety_check catches listed words, not a reading | status.md 158-159: safety_check, compliance review "Clear to publish" and Albert's approval |

Not covered by any tool and left that way on purpose: voice speed-up (at most 4%; `channel/AGENT_STANDARDS.md` section 5 says nothing measures it) is held by box 103 in words.

## Every id
| Id | rules.py stage | Bucket | Before | After | What catches it on video 3 |
|---|---|---|---|---|---|
| R1 | pictures | pictures+slides | auto | auto | pace_check.py->pace_check.py (status:85); plan_holds.py->contract_check.py (status:49) |
| R2 | opening | opening | auto | auto | contract_check.py->contract_check.py (status:49); export_video.py->export_video.py (status:163) |
| R3 | script | script | auto | auto | contract_check.py->contract_check.py (status:49); engine.py->engine.py (status:68) |
| R4 | script | script | box | box | status.md:24 |
| R5 | script | script | auto | auto | safety_check.py->safety_check.py (status:158) |
| R6 | pictures | pictures+slides | auto | auto | safety_check.py->safety_check.py (status:158) |
| R7 | pictures | pictures+slides | auto | auto | review.py->review.py (status:58) |
| R8 | outline | script | reviewer | reviewer | cold (reads RULES), visual (R1-R13) |
| R9 | research | script | auto | auto | approve.py->approve.py (status:54) |
| R10 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46); engine.py->engine.py (status:68) |
| R11 | cold-review | script | reviewer | reviewer | cold, cold (reads RULES), cold-reviewer card |
| R12 | pictures | pictures+slides | box | box | status.md:90 |
| R13 | voice | lines+voice | auto | auto | test_review_1217_loop.py->listen_check.py (status:66) |
| F1 | script | script | auto | auto | contract_check.py->contract_check.py (status:49); contract_check.yaml->contract_check.py (status:49) |
| F2 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46); contract_check.py->contract_check.py (status:49) |
| F3 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46); contract_check.py->contract_check.py (status:49) |
| F4 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46); engine.py->engine.py (status:68) |
| F5 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46); test_review_1217_loop.py->listen_check.py (status:66) |
| F6 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| F7 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46); test_review_1217_loop.py->listen_check.py (status:66) |
| F8 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| F9 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| F10 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| F11 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| F12 | script | script | box | box | status.md:48 |
| F13 | script | script | tool (not proven) | tool (not proven) | ai_tells.py->ai_tells.py (status:46) (the tool runs; it does not name the id) |
| F14 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| F15 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| F16 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| F17 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| F18 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| F19 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| F20 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| F21 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| F22 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| F23 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| F24 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| F25 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46); known_wrong.tsv->ai_tells.py (status:46) |
| F26 | script | script | reviewer | reviewer | cold, cold (every A/B/C entry) |
| F27 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| F28 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| F29 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46); ai_tells.yaml->ai_tells.py (status:46) |
| M1 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| M2 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M3 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M4 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M5 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M6 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M7 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M8 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M9 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M10 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M11 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M12 | script | script | reviewer | reviewer | cold, cold (every A/B/C entry) |
| M13 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M14 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| M15 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| M16 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M17 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| M18 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| M19 | script | script | auto | auto | final_check.py->final_check.py (status:138); seam_stills.py->seam_stills.py (status:95) |
| M20 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M21 | script | script | reviewer | reviewer | cold (every A/B/C entry) |
| M22 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| N1 | script | script | auto | auto | versions.py->review.py (status:58) |
| N2 | script | script | reviewer | reviewer | cold (every A/B/C entry), fact (all of C) |
| N3 | script | script | reviewer | reviewer | cold (every A/B/C entry), fact (all of C) |
| N4 | script | script | auto | auto | contract_check.yaml->contract_check.py (status:49) |
| N5 | script | script | reviewer | reviewer | cold (every A/B/C entry), fact (all of C) |
| N6 | script | script | auto | auto | versions.py->review.py (status:58) |
| N7 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46); versions.py->review.py (status:58) |
| N8 | script | script | auto | auto | versions.py->review.py (status:58) |
| N9 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| N10 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46); known_wrong.tsv->ai_tells.py (status:46) |
| N11 | script | script | auto | auto | contract_check.py->contract_check.py (status:49); review.py->review.py (status:58) |
| N12 | script | script | auto | auto | fact_diff.py->fact_diff.py (status:55); pace_check.py->pace_check.py (status:85) |
| N13 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| N14 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46); versions.py->review.py (status:58) |
| N15 | script | script | auto | auto | safety_check.py->safety_check.py (status:158) |
| N16 | script | script | auto | auto | approve.py->approve.py (status:54); contract_check.py->contract_check.py (status:49) |
| N17 | script | script | auto | auto | pre_albert.py->pre_albert.py (status:67) |
| N18 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| N19 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| N20 | script | script | auto | auto | contract_check.py->contract_check.py (status:49); contract_check.yaml->contract_check.py (status:49) |
| P1 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P2 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P3 | pictures | pictures+slides | box | box | status.md:87 |
| P4 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P5 | pictures | pictures+slides | auto | auto | seam_stills.py->seam_stills.py (status:95) |
| P6 | pictures | pictures+slides | tool (not proven) | tool (not proven) | hook_page.py->hook_page.py (status:67); spec.py->spec.py (status:84) (the tool runs; it does not name the id) |
| P7 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P8 | pictures | pictures+slides | box | box | status.md:87 |
| P9 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P10 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P11 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P12 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P13 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P14 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P15 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P16 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P17 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P18 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) |
| P19 | pictures | pictures+slides | auto | auto | seam_stills.py->seam_stills.py (status:95) |
| P20 | pictures | pictures+slides | auto | auto | contract_check.py->contract_check.py (status:49); final_check.py->final_check.py (status:138) |
| P21 | pictures | pictures+slides | auto | auto | final_check.py->final_check.py (status:138); seam_stills.py->seam_stills.py (status:95) |
| P22 | pictures | pictures+slides | box | box | status.md:67 |
| P23 | pictures | pictures+slides | box | box | status.md:67 |
| P24 | pictures | pictures+slides | reviewer | reviewer | visual, visual (every E entry) |
| P25 | opening | opening | box | box | status.md:67 |
| P26 | opening-test | opening | auto | auto | pre_albert.py->pre_albert.py (status:67) |
| P27 | opening | opening | auto | auto | opening_check.py->pre_albert.py (status:67); pace_check.py->pace_check.py (status:85) |
| V1 | voice | lines+voice | tool (not proven) | tool (not proven) | say.py->say.py (status:61) (the tool runs; it does not name the id) |
| V2 | voice | lines+voice | tool (not proven) | tool (not proven) | prep_lines.py->prep_lines.py (status:65); say.py->say.py (status:61) (the tool runs; it does not name the id) |
| V3 | voice | lines+voice | tool (not proven) | tool (not proven) | prep_lines.py->prep_lines.py (status:65) (the tool runs; it does not name the id) |
| V4 | voice | lines+voice | tool (not proven) | tool (not proven) | listen_check.py->listen_check.py (status:66) (the tool runs; it does not name the id) |
| V5 | voice | lines+voice | tool (not proven) | tool (not proven) | assemble.py->assemble.py (status:106) (the tool runs; it does not name the id) |
| V6 | voice | lines+voice | box | box | status.md:102 |
| V7 | voice | lines+voice | box | box | status.md:102 |
| V8 | voice | lines+voice | box | box | status.md:106 |
| V9 | voice | lines+voice | box | box | status.md:106 |
| V10 | voice | lines+voice | box | box | status.md:107 |
| V11 | voice | lines+voice | box | box | status.md:107 |
| V12 | voice | lines+voice | box | box | status.md:107 |
| V13 | voice | lines+voice | auto | auto | pre_albert.py->pre_albert.py (status:67) |
| V14 | voice | lines+voice | auto | auto | contract_check.py->contract_check.py (status:49); listen_check.py->listen_check.py (status:66) |
| PL1 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| PL2 | script | script | reviewer | reviewer | cold (every A/B/C entry) via F4, cold via F12 |
| PL3 | script | script | reviewer | reviewer | cold (every A/B/C entry) via F10, cold (every A/B/C entry) via F13 |
| PL4 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| PL5 | script | script | reviewer | reviewer | cold (every A/B/C entry) via M1, cold (every A/B/C entry) via M11 |
| PL6 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| PL7 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| PL8 | script | script | reviewer | reviewer | cold via F26 |
| PL9 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| PL10 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| PL11 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| PL12 | script | script | reviewer | reviewer | cold via M19 |
| PL13 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| PL14 | script | script | box (words) | box (words) | status.md:40 gate 1b: a fresh agent names the main question and each turn before any sentence |
| PL15 | script | script | reviewer | reviewer | cold (every A/B/C entry) via N1 |
| PL16 | script | script | auto | auto | chunks.py->render_video.py (status:68) |
| PL17 | script | script | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| PL18 | script | script | auto | auto | fact_diff.py->fact_diff.py (status:55) |
| PL19 | script | script | reviewer | reviewer | cold via N15 |
| PL20 | script | script | auto | auto | known_wrong.tsv->ai_tells.py (status:46) |
| PL21 | script | script | reviewer | added now | status.md:61 (box with id) |
| PL22 | voice | lines+voice | tool (not proven) | tool (not proven) | say.py->say.py (status:61) (the tool runs; it does not name the id) |
| PL23 | voice | lines+voice | box (words) | box (words) | status.md:101 four takes at the R13 settings (launch_job.py) |
| PL24 | voice | lines+voice | tool (not proven) | tool (not proven) | pick_takes.py->pick_takes.py (status:102) (the tool runs; it does not name the id) |
| PL25 | voice | lines+voice | tool (not proven) | tool (not proven) | listen_check.py->listen_check.py (status:66) (the tool runs; it does not name the id) |
| PL26 | voice | lines+voice | tool (not proven) | tool (not proven) | listen_check.py->listen_check.py (status:66) (the tool runs; it does not name the id) |
| PL27 | voice | lines+voice | tool (not proven) | tool (not proven) | listen_check.py->listen_check.py (status:66) (the tool runs; it does not name the id) |
| PL28 | voice | lines+voice | tool (not proven) | tool (not proven) | listen_check.py->listen_check.py (status:66) (the tool runs; it does not name the id) |
| PL29 | every | process | reviewer | reviewer | visual (every E entry) via P1, visual (every E entry) via P3, visual (every E entry) via P9 |
| PL30 | voice | lines+voice | reviewer | reviewer | visual (every E entry) via P10, visual (every E entry) via P18, visual (every E entry) via P8 |
| PL31 | pictures | pictures+slides | auto | auto | fact_diff.py->fact_diff.py (status:55) |
| PL32 | every | process | reviewer | reviewer | visual (every E entry) via P15, visual (every E entry) via P19, visual (every E entry) via P5 |
| PL33 | every | process | reviewer | reviewer | visual (every E entry) via P12, visual (every E entry) via P13 |
| PL34 | every | process | reviewer | reviewer | visual (every E entry) via P17 |
| PL35 | pictures | pictures+slides | reviewer | reviewer | visual (every E entry) via P11 |
| PL36 | pictures | pictures+slides | auto | auto | final_check.py->final_check.py (status:138); seam_stills.py->seam_stills.py (status:95) |
| PL37 | outline | script | reviewer | reviewer | visual via P21 |
| PL38 | every | process | reviewer | reviewer | visual (every E entry) via P19, visual (every E entry) via P5 |
| PL39 | script | script | NOTHING | added now | status.md:86 (box with id) |
| PL40 | every | process | tool (not proven) | tool (not proven) | launch_job.py->launch_job.py (status:101) (the tool runs; it does not name the id) |
| PL41 | every | process | NOTHING | added now | status.md:103 (box with id) |
| PL42 | every | process | box (words) | box (words) | status.md:100 one test line per new name before the full voice job (the cold-start test) |
| PL43 | every | process | tool (not proven) | tool (not proven) | render_video.py->render_video.py (status:68) (the tool runs; it does not name the id) |
| PL44 | every | process | NOTHING | declined | fixed inside chunks.py (half-frame seek, whole-frame compare); no per-video action, so a box would be noise |
| PL45 | every | process | tool (not proven) | tool (not proven) | final_check.py->final_check.py (status:138) (the tool runs; it does not name the id) |
| PL46 | every | process | tool (not proven) | tool (not proven) | final_check.py->final_check.py (status:138) (the tool runs; it does not name the id) |
| PL47 | every | process | NOTHING | added now | status.md:140 (box with id) |
| PL48 | every | process | auto | auto | process: handoff_check.py at session end (rules and lessons current, bundle builds); tests/test_fresh_clone.py in CI |
| PL49 | every | process | box (words) | box (words) | status.md:145 gate 13: his notes into RULES / SCRIPT_FLAWS / PILOT_LESSONS the same day |
| PL50 | every | process | auto | auto | contract_check.py->contract_check.py (status:49) |
| PL51 | every | process | tool (not proven) | tool (not proven) | safety_check.py->safety_check.py (status:158) (the tool runs; it does not name the id) |
| PL52 | every | process | tool (not proven) | tool (not proven) | safety_check.py->safety_check.py (status:158) (the tool runs; it does not name the id) |
| PL53 | every | process | tool (not proven) | tool (not proven) | safety_check.py->safety_check.py (status:158) (the tool runs; it does not name the id) |
| PL54 | every | process | tool (not proven) | tool (not proven) | publish_prep.py->publish_prep.py (status:156) (the tool runs; it does not name the id) |
| PL55 | every | process | auto | auto | safety_check.py->safety_check.py (status:158) |
| PL56 | every | process | auto | auto | test_review_1217_loop.py->listen_check.py (status:66) |
| PL57 | every | process | tool (not proven) | tool (not proven) | engine.py->engine.py (status:68) (the tool runs; it does not name the id) |
| PL58 | every | process | tool (not proven) | tool (not proven) | media_prune.py->media_prune.py (status:165) (the tool runs; it does not name the id) |
| PL59 | opening | opening | auto | auto | ai_tells.py->ai_tells.py (status:46) |
| PL60 | opening | opening | reviewer | reviewer | qc-inspector card via P22, qc-inspector card via P23 |
| PL61 | opening | opening | reviewer | reviewer | cold via V13 |
| PL62 | opening | opening | auto | auto | pace_check.py->pace_check.py (status:85) |
| PL63 | opening | opening | auto | auto | pace_check.py->pace_check.py (status:85); pre_albert.py->pre_albert.py (status:67) |
| PL64 | opening | opening | reviewer | reviewer | qc-inspector card via P27 |
| PL65 | cold-review | script | reviewer | reviewer | cold_review_prompt.md:56 Part 1, every line swept one flaw class at a time (in words) |
| PL66 | cold-review | script | tool (not proven) | tool (not proven) | fact_diff.py->fact_diff.py (status:55) (the tool runs; it does not name the id) |
| PL67 | pictures | pictures+slides | reviewer | reviewer | visual via P24 |
| PL68 | every | process | auto | auto | contract_check.py->contract_check.py (status:49) |
| PL69 | voice | lines+voice | tool (not proven) | tool (not proven) | pre_albert.py->pre_albert.py (status:67) (the tool runs; it does not name the id) |
| PL70 | render | render | auto | auto | test_pipeline_render_guard.py->render_video.py (status:132); chunks.py->render_video.py (status:132) |
| PL71 | render | render | auto | auto | contract_check.py->contract_check.py (status:131); plan_holds.py->contract_check.py (status:131) |
| PL72 | voice | lines+voice | box | box | status.md:59 |
| PL73 | voice | lines+voice | auto | auto | test_pipeline_voice_tools.py->pick_takes.py (status:102); assemble_joined.py->assemble_joined.py (status:110) |
| PL74 | render | render | box | box | status.md:93 |
| PL75 | voice | lines+voice | auto | auto | test_review_1217_loop.py->listen_check.py (status:66); test_review_1217_loop.py->listen_check.py (status:66) |
| PL76 | voice | lines+voice | auto | auto | contract_check.py->contract_check.py (status:49); test_pipeline_spoken_dates.py->contract_check.py (status:49) |
| PL77 | voice | lines+voice | auto | auto | listen_check.py->listen_check.py (status:66); test_pipeline_close_listen.py->pick_takes.py (status:102) |
| PL78 | voice | lines+voice | auto | auto | test_pipeline_close_listen.py->pick_takes.py (status:102); listen_check.py->listen_check.py (status:66) |
| PL79 | voice | lines+voice | auto | auto | contract_check.py->contract_check.py (status:49); listen_check.py->listen_check.py (status:66) |
| PL80 | every | process | auto | auto | test_pipeline_retake.py->retake_passages.py (status:120); retake_passages.py->retake_passages.py (status:120) |
| PL81 | opening | opening | auto | auto | at_time.py->at_time.py (status:147); test_pipeline_at_time.py->at_time.py (status:147) |

Re-run: the mapping script is not kept (a one-off); its inputs are `scripts/rules.py` (stages, enforcers), `evals/LESSONS_INDEX.md` (lesson tools) and this status.md. Commands run: `python3 scripts/rules.py lint`, `python3 tests/test_one_record.py`, `python3 tests/test_card_ownership.py`, `python3 tests/test_brief_rules.py`, `python3 scripts/engine.py check`, `python3 tests/check_repo.py --fast`.
