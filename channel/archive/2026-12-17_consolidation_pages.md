# Consolidation archive, part 2: the channel pages and the status template, 17 Dec 2026 (one record per rule; channel/ONE_RECORD.md)

Every line below was replaced by a pointer (or a shorter line, or removed as a duplicate) on its page. It is copied here BYTE FOR BYTE from the page as it stood on origin/main (d6cd249), with its old line number, so no history is lost (Albert: do not overwrite existing rules, only improve and add). Format: `<line number> | <the old line, exactly>`; the part after the first ` | ` is the line. `tests/test_one_record.py` checks every archived line against `git show d6cd249:<file>`. The first part is `channel/archive/2026-12-17_consolidation.md`; this file is the same format. Lines added without replacing anything (EVIDENCE.md: one line naming the rule ids its rows rest on) are not archived.

## channel/AGENT_STANDARDS.md

25 | | Script (scriptwriter) | R10, R13, SCRIPT_FLAWS A-C, voice.md | ai_tells.py all must-be-empty lists empty; say.py --check; contract_check --stage script 0 FAIL; fact_diff after every rewrite; one fact once per line (F29); one storyteller, sentences that lean on each other (F12, V13) |
26 | | Reviews (cold-reviewer, fact-checker, compliance-officer, viewer test, pictures review) (reading list made explicit 14 Dec 2026; it replaces "the prompt files only", which contradicted the agents' own Reads lines) | the review's prompt file in `pipeline/qa/` plus the rule pages that prompt and your agent file name: cold-reviewer `script.md`, RULES, SCRIPT_FLAWS; fact-checker `script.md`, `claims.yaml`, the sources; compliance-officer POLICY (all of it), RULES R5, R6, R9, the package; viewer test `value_review_prompt.md` and the brief's three "After watching" lines; pictures review `visual_review_prompt.md`, SCRIPT_FLAWS E and the stills. Read section 3 of this page for the flaw IDs. Never the writer's notes, the outline or drafts. Review the CURRENT version only (script sha in the brief) | 85+ and facts OK on the final draft; viewer test PASS; compliance "Clear to publish"; pictures review 0 REAL left |
28 | | Checks on the render (qc-inspector) | BENCHMARK, PILOT_LESSONS, the render and `voice/` timings | `pace_check.py` on the render (15+ a minute, no 8 s gap; opening 25+, no 4 s gap, P26); `final_check.py`, `qa_report.py`, `listen_check.py`, `contract_check.py` ran; loudness against -16 LUFS; charts to scale and inside the frame (P22, P23); any number or comparison card under ~2.5 s reported (P27); review pack made; every MEDIUM and WARN answered |
31 | | Pictures (art-director) | R1, R6, R7, R12, SCRIPT_FLAWS E, refs/ | contract_check full 0 FAIL; stills looked at; charts to scale in frame (P22); nothing within 3 vh of an edge (P23); real people from approved reference drawings (P24); no placeholder numbers (P25); fresh pictures review |
32 | | Voice (voice-producer) | pipeline/voice/README.md, R13 | test lines for new names; passages voiced joined, not one sentence at a time (V13, on Albert's yes); listen_check 0 NUMBER?; hook_mix measured at -16 LUFS; (added 17 Dec 2026, PILOT_LESSONS 76-80) `prep_lines.py` then `contract_check.py --stage voice` DATES 0 FAIL (V14); close listen `listen_check.py ... --close` (medium.en; Whisper small never proves a date or a name), every FORM? answered; both body listen reports saved in `audits/` and stamped, `contract_check.py --stage render` LISTEN-BODY 0 FAIL; retakes only through `retake_passages.py`; Albert's note times via `at_time.py` |
33 | | Opening and render (render-engineer) | engine README, FIRST_CUT | `pipeline/qa/pace_check.py opening-test.mp4 --opening` PASS (25+ a minute, no 4 s gap) BEFORE Albert sees it (P26); stills every 1-2 s looked at; full render: pace_check 15+ a minute, no 8 s gap; final_check, qa_report; (added 17 Dec 2026, PILOT_LESSONS 70, 71, 79) `plan_holds.py` 0 FAIL before any filming; LISTEN-BODY 0 FAIL (render_video runs `contract_check --stage render` before filming and refuses on it); one render per work folder; stop only with `render_video.py --stop WORK`; the cut goes to the showrunner, who sends it only through `scripts/deliver.py` |
44 | - 17 Dec 2026, full video v2 (chat, 02:18 ET): "Okay, so I have no more notes so far, but go ahead and update our processes, checklists, and learnings for every respective agent and the repo and everything else." (added 17 Dec 2026) -> the v2 fix's hand steps became checks: a date or a name is proven by the close listen (medium.en), never by Whisper small's text (PILOT_LESSONS 78); both body listen reports saved in audits/ and stamped, LISTEN-BODY in `contract_check.py --stage render` (79); retakes through `pipeline/voice/retake_passages.py` (80); his times are video times, `pipeline/qa/at_time.py` (81).
45 | - 17 Dec 2026, full video v1 (chat, 00:38 ET): eight dates heard as a bare number ("22nd jan said as twenty two", "5th march is said as five march" ...) and "10 mins approx a voice slip up error incomplete word" -> V14: a date is said "the twenty-second of January" (prep_lines.py; contract_check --stage voice DATES); listen to every date and every flagged name in the listen-back (PILOT_LESSONS 76, 77). His nine notes in full: `memory/CORRECTIONS.md`.
46 | - 14 Dec 2026, opening v3: "At 7 to 11 seconds the animation is too fast it doesnt let the view process it the rest is good" -> fast for mood, but a picture carrying a number or comparison holds ~2.5 s+ (P27). Pace has a ceiling as well as a floor.
47 |   (Added 14 Dec 2026, setup review: his v3 note is longer than this quote; it is in full in `channel/SCRIPT_FLAWS.md` P27 and `memory/CORRECTIONS.md`. The 2.5 s hold is our reading of the first part, not a number he gave.)
63 | | `channel/RULES.md` R1 | nothing static for more than 8 s (the opening: no gap over 4 s) | the rule for the body and the opening; `pace_check.py` measures it on the render |
84 | | A held picture | a frozen picture is reported from 4 s with the voice on; holds are LOW 5-8 s, MEDIUM 8 s+, HIGH when one runs into a chapter start; a chapter-break hold of about 4 s or more is the P20 warning (17 Dec 2026: the full set, with `plan_holds.py`'s 4.5 s, is the table in section 3a) | `final_check.py`, `seam_stills.py`, `plan_holds.py` |

## channel/BENCHMARK.md

33 | | Visual changes | 17.5 a minute (280 beats, 70 paragraphs) | `pipeline/qa/pace_check.py` on the render (P26; changed 14 Dec 2026; before that: build.py output, which counts the plan, not the picture) | 15+ (R1); 25+ in the first 45 s |
36 | | A number or comparison picture holds (added 14 Dec 2026; Albert, video 2 opening v3) | not measured | stills and the picture review (P27, SCRIPT_FLAWS) | about 2.5 s or more: pace has a ceiling as well as a floor |
62 | Albert, opening v3: "At 7 to 11 seconds the animation is too fast it doesnt let the view process it the rest is good".
67 | - Albert's v3 note is longer than the quote above; it is in full in `channel/SCRIPT_FLAWS.md` P27 and `memory/CORRECTIONS.md`. The 2.5 s hold is our reading of the first part, not a number he gave.

## channel/CHANNEL.md

18 | | Rules | **channel/QUALITY_STANDARD.md (the minimum standard and the order of work: read first)**; **channel/CONTENT_GUIDE.md (what to make: pillars, topics and launch order, winning titles and thumbnails; 13 Dec 2026)**; channel/PRODUCTION_PROCESS.md (every step, idea to published and back); channel/BENCHMARK.md (the pilot v6, the bar for every new video); channel/PACKAGING.md; channel/FIRST_CUT.md; channel/PILOT_LESSONS.md; channel/POLICY.md (platform and safety, read every time); channel/RULES.md (R1-R13); channel/SCRIPT_FLAWS.md (known flaws); channel/ENGINE.md (how agents run production continuously); channel/GROWTH.md (the target in numbers, the last 20 seconds, after-publishing rules); channel/LAUNCH.md (one-time channel setup) |

## channel/COVERAGE.md

3 | Saved from review 07 (`research/process/2026-12-14_setup_review/07_rules_docs.md`, section 3), read at commit 16f6db0 on 14 Dec 2026. Updated 15 Dec 2026 ET for the tools that exist in the work copy at commit 32c48c3 (the six builders' work combined, not yet on main): the P27 row and the "Tools added since" section at the end; every other row still describes 16f6db0. It
11 | Key: A = an automatic check with a verdict; P = partial (a statistic, a tool that improves the result without giving a verdict, or numbers only); K = known_wrong.tsv, which catches only an exact earlier wording. "cold (A)" means the cold prompt's general "check every entry in sections A, B and C"; "visual (E)" means the same for section E. Golden cases: only F29 (evals/golden/ai_tells.yaml a01-a09) has flaw-level golden cases. contract_check.yaml and safety_check.yaml test tool behaviour; their IDs clash with flaw IDs (finding 10).
13 | **Counts:** A 36 · P 27 · K (exact wording only) 11 · **nothing automatic, so the rule rests on a reviewer's or agent's memory: 52 of 126 (41%)**. Of those 52, 45 are covered only by the prompts' general "every entry in section X", and 7 are named only in an agent file or as one line of a prompt (M20, M21, N17, P22-P25). The section-D voice flaws have no reviewer prompt at all.
142 | | P27 | number picture shown too briefly | P pace_check WARN FAST (0.8 s); A `NUMBER_HOLDS` in `visuals/hook_page.py` tested by `pipeline/qa/opening_check.py` (2.5 s, the hook only; added 15 Dec 2026) | test_pace_fast, tests/test_pipeline_holds.py | visual l.50 | render-eng, qc | no |
146 | 1. **R2 hook timing:** read the hook's word timings (voice/hook_words.json). The first number must come by 10 s and the main question (a "?" line or one marked `question: true`) by 30 s. This is the pilot's known miss (37 s).
147 | 2. **P27 number-card hold (done for the hook on 15 Dec 2026: `NUMBER_HOLDS`, `pipeline/qa/opening_check.py`; still open for the body):** in contract_check's render stage, any spec step whose text contains a digit and is on screen under 2.5 s is a FAIL (finding 7).
152 | 7. **F6 / F26 spoken lists:** ai_tells flags ": a, b, c" and three-item "X, Y, or Z" lists in spoken lines so they get read aloud. They are named in Albert's v5 notes.
153 | 8. **P22 / P23 frame edges:** build.py asserts every overlay box is at least 3 vh inside the frame and every bar height is at most the chart area (audit row 10 calls this "later"; it is the cheapest single check for two of Albert's 14 Dec notes).

## channel/EVIDENCE.md

28 | | 8 | R2: open on a huge number made concrete by 0:10 | ten hits coded twice (14 Dec): a number is spoken within about 5 seconds in most (median 5 s, 9 of 10 within 31 s), but only 5 of 10 open on a big number; contradictions, questions and scenes also open hits | D | hook type recorded per video; retention at 30 s |
31 | | 11 | R1: the picture changes every 2-4 s; nothing still over 8 s | a video-watching model's observations of the hits; that model later failed our own test (0 of 4 of Albert's notes, 3 invented) | D | measured on rival videos frame by frame; our retention |
35 | | 14 | R4: the hits skip or rush the mechanism, so explaining it properly is our edge | the 12 Dec watch notes' "weak spots". The 14 Dec coding of the same ten says 8 of 9 explain the mechanism step by step | D, **challenged** | a closer read with transcripts; comments on our videos |
36 | | 15 | R3 and R5: sourced, dated numbers and a fair other side set us apart | the same coding of ten hits from a video model's notes: figures mostly sourced in 2 of 10; a counter-view in 2 of 9. Whether viewers reward it is unknown | D | comments; trust signals; no strikes or corrections |
39 | | 17 | R10: natural speech; R13: punchy but flowing; voice D | Albert's judgement over six versions of the pilot | B as the owner's standard, D for viewers | percentage viewed; comments on the voice |

## channel/FIRST_CUT.md

52 |   (Added 17 Dec 2026, agent audit, PILOT_LESSONS 71: before `seam_stills.py`, `python3 pipeline/qa/plan_holds.py content/<folder>` on the plan, no filming: 0 FAIL (4.5 s into a chapter break). The hold numbers of every page and tool are in one table, `channel/AGENT_STANDARDS.md` section 3a.)
59 |   (Added 17 Dec 2026, agent audit, PILOT_LESSONS 76-80: dates said "the twenty-second of January" (`contract_check.py --stage voice` DATES); the close listen `listen_check.py ... --close` and the full pass both saved in `audits/` and stamped (`contract_check.py --stage render` LISTEN-BODY); a retake only through `pipeline/voice/retake_passages.py`.)

## channel/GROWTH.md

38 | | 3 | **Opening** | the click confirmed in 5 s, the question by 0:30, 25+ changes a minute | RULES R2 and R13, the opening test (gate 9) | viewers still watching at 0:30 |

## channel/PRODUCTION_PROCESS.md

19 | (Added 14 Dec 2026, setup review: these are the five gating approvals. The template also holds other yeses of his: the gate 4 decision after three scored rounds, V13 (joined voice) while it is a trial, the media and GitHub clear-outs (18c, 18d), the A/B start and his numbers after the upload. About thirteen touches a video in all.)
72 | | 12 (hook only) | Hook voice | Claude | the hook's lines voiced (passages joined where Albert said yes, V13), `pick_takes.py`, `hook_gaps.json`, `hook_mix` measured at -16 LUFS; `listen_check.py` on the hook | the hook's audio | 0 NUMBER?; every flag listened to |
73 | | 9 (hook only) | Hook page | Claude | `visuals/hook_page.py`, a fast montage (R1, P26); a number or comparison picture holds ~2.5 s or more (P27) | `visuals/hook_page.py` | contract_check 0 FAIL for the hook |
82 | | 9 | Backgrounds and spec | Claude | `pipeline/cf_image.py`; `visuals/spec.py` and `hook_page.py` (copied from the pilot and rewritten) | `visuals/` | R1 pace; a late step on each chapter's last line; first cards after each cut |
101 | (Added 17 Dec 2026, NVIDIA v2 fix, PILOT_LESSONS 78-81: step 12 ends with both body listen reports saved in the video's audits/ (`listen_check.py` full pass as `<date>_listen_body.md`, `--close` on medium.en as `<date>_listen_close.md`, stamped with the body timings); step 14 does not count until `contract_check.py --stage render` LISTEN-BODY has 0 FAIL. Step 16: his note times are video times (`pipeline/qa/at_time.py`); only changed passages are re-voiced, through `pipeline/voice/retake_passages.py` (pipeline/voice/README.md), with every pick folder kept on Hugging Face.)

## channel/QUALITY_STANDARD.md

82 | | 1 | Topic and research | demand checked; sources primary, dated, saved in script.md Sources; top 1-2 rival videos' gaps noted (R4); `content/<slug>/research/research.md` done (topic, titles, thumbnails, structure, our version) | **`yt-video-research` skill** (`pipeline/research/prevideo.py`), `research/`, NexLev, web |
86 | | 3 | Own script pass | `python pipeline/qa/ai_tells.py script.md`: R10 FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS and KNOWN-WRONG empty; every number, date, name and quote beside its Sources line (document, date, figure or exact words: N15); read aloud as one passage; every SCRIPT_FLAWS A/B/C entry checked | |
90 | | 7 | **Pictures cold review** | check stills of every scene (estimated timings are fine; `pipeline/qa/stills_prep.py`) reviewed against SCRIPT_FLAWS E, plus stills either side of every chapter break (P20, P21); then a fresh agent with `pipeline/qa/visual_review_prompt.md`; REAL findings fixed and re-shot | SCRIPT_FLAWS "How to review the pictures" |
92 | | 8 | Voice | four takes a line at the R13 settings, `pick_takes.py`, `voice/hook_gaps.json`, `assemble.py`; `listen_check.py` on hook and body: no NUMBER? lines, and every UNCLEAR?, RUSHED END? and ENDS RISING/FLAT? line listened to and its take swapped where it sounds wrong (V11, V12) | `pipeline/voice/README.md` |

## channel/RIGHTS.md

21 | | 5 | Other picture makers used in early tests (a Kie.ai model and others, 12 Dec 2026) | no terms recorded | none | Measured by review 10 (finding F5): `content/2026-12-12-buffett-real-engine/visuals/backgrounds/omaha_street.jpg` is the picture labelled "nano-banana (Kie, $0.02)" in `research/image-models/compare.jpg` (correlation 0.99 with that panel, 0.38 or less with the other five), so it was made through Kie.ai and not by the recorded model. It is used in the pilot's opening (`visuals/hook_page.py`, the "OMAHA · 1967" scene). Five of six early pictures with no recorded maker are used in the pilot. Missing: Kie.ai's terms and that model's terms (`integrations/kie.md` has none). See question 6 |

## channel/STRUCTURE.md

15 | | 0:00-0:30 | Hook | A big number made concrete by 0:10 (or a surprise or two-person story); a twist and the question the video answers by 0:30; why it matters to the viewer's money (seen in winners; RULES R2) |

## channel/STYLE.md

68 | - **A/B test (Albert, 13 Dec 2026):** each early long video gets two thumbnails: A = layout 6 above, B = a drawn scene with a caricature of the real founder or victim (R6 ink style) and the Analyst small in a corner. YouTube Studio A/B testing (desktop, needs Advanced features; winner by watch-time share); keep the style that wins after ~5 videos. The person's name goes on both thumbnails (Albert, 13 Dec 2026). Details: channel/CONTENT_GUIDE.md section 4; how to make and test them: channel/PACKAGING.md.

## channel/VALUE.md

21 | | 4 | **The mechanism, properly.** The core "how it works" in steps a newcomer can follow, and two things the top videos on the topic got wrong, skipped or rushed (rule R4) | `research/research.md` section 5; `outline.md` | cold review; the viewer test |

## content/_template/status.md

58 |   (Held by a check, 17 Dec 2026, agent audit: `scripts/pre_albert.py` refuses reviews whose stamped script sha is not the current one, so such an edit shows there; no box needed.)
90 |   (Held by a check, 17 Dec 2026, agent audit: `render_video.py` runs `contract_check --stage render` before filming and refuses on an open PICTURES-REVIEW or ROUNDS FAIL unless `--for-albert-review "<reason>"`; `scripts/deliver.py` then prints the dated line for this section. The showrunner writes it here.)
93 |   (Held by a check, 17 Dec 2026, agent audit: `plan_holds.py` runs inside `contract_check.py --stage render` (HOLDS) and in `render_video.py` before it films; since 17 Dec 2026 it FAILs at 4.5 s into a chapter break, not 8 s. Every hold number in one table: `channel/AGENT_STANDARDS.md` section 3a.)
108 |   (Held by a check, 17 Dec 2026, agent audit: DATES in `contract_check.py --stage voice`; `launch_job.py` refuses while that check fails.)
110 |   (Held by a check, 17 Dec 2026, agent audit: LISTEN-BODY in `contract_check.py --stage render` (the saved report) and the close listen's FORM? lines (names and dates); the ear on a cut-off word stays a person's.)
112 |   (Held by a check, 17 Dec 2026, agent audit: `pick_takes.py` prints CLOSE-LISTEN where no take was heard right; LISTEN-BODY WARNs on each FORM? line still open, which clears only by a new take or an answer in `audits/<date>_listen_close_answers.yaml` (a WARN, not a FAIL: answer each here).)
114 |   (Held by a check, 17 Dec 2026, agent audit: LISTEN-BODY, and `render_video.py` refuses to film without it.)
116 |   (Held by a check, 17 Dec 2026, agent audit: `retake_passages.py swap` refuses to write over the previous pick. Keeping the pick folders on Hugging Face has no check yet (INBOX i044), so it is the box below.)
130 |   (Held by a check, 17 Dec 2026, agent audit: `pipeline/render/engine/render_lock.py` (a second render on the same folder refuses) and `render_video.py --stop WORK`; the plan-holds stop is now 4.5 s, `channel/AGENT_STANDARDS.md` section 3a.)
