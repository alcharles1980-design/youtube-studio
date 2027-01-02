# Capital Unwrapped: the minimum quality standard (read this before ANY content work)

**Albert, 13 Dec 2026:** everything learned on the pilot is now the **minimum standard for every video and every other
piece of content** (Shorts, thumbnails, titles, descriptions, posts, captions). It is not optional, not a guide and not
just for one video. Any person, chat or AI working in this repo follows it. If a step cannot be done, stop and tell Albert.
Do not skip it quietly.

**The one-page map of every step, idea to published video and back:** `channel/PRODUCTION_PROCESS.md`.
**Packaging** (title, thumbnails A/B, description, tags, hashtags, chapters) follows `channel/PACKAGING.md`.
**The benchmark is the Buffett pilot v6** (Albert, 13 Dec 2026; for story and quotes SpaceX v6, 29 Dec 2026): `channel/BENCHMARK.md` gives its numbers, and a new
video's first cut must meet or beat them. `channel/FIRST_CUT.md` says how to pass every gate first time.
`channel/PILOT_LESSONS.md` lists every mistake from v1 to v6 and the guard that now stops it.
**Running the gates continuously with agents:** `channel/ENGINE.md` (`python3 scripts/engine.py board`). **Targets, and
what to do after publishing:** `channel/GROWTH.md`. **Channel setup:** `channel/LAUNCH.md` (13 Dec 2026, system review;
the engine, gate 11b and the after-publishing rules are on trial until Albert confirms them: section 5).
**A specialist agent for each stage, the claims ledger and the contract checks between stages:** `channel/TEAM.md`,
`pipeline/qa/contract_check.py`, `evals/README.md` (13 Dec 2026, from the agents-and-tools research; on trial, section 5).
They add checks before a gate; they replace none.
**The skeleton and what is ours (Albert, 14 Dec 2026: "put this structure in place comprehensively so that it's followed
every time"):** every video follows its type's blueprint and records its structure choices (`channel/STRUCTURE.md`,
`research/structure/README.md`), and every video carries our own data, our own sum and three things the viewer can
explain afterwards (`channel/VALUE.md`, sources in `data/SOURCES.md`). What each rule rests on: `channel/EVIDENCE.md`.
Corrections, complaints, living people, logos: `channel/POLICY.md`, third read.

The detail lives in these files; this page is the map and the order:
- `channel/RULES.md`: rules R1-R13 (what good looks like).
- `channel/SCRIPT_FLAWS.md`: every mistake found so far, with real wrong/right examples (what to check for).
- `channel/CHECKLIST.md`: the channel checklist. Each video's `status.md` (copied from `content/_template/`) is the
  per-video checklist, with a date and finding against every box.
- `pipeline/voice/README.md`: the exact voice commands.

## 1. The non-negotiables (one line each)
1. **Natural speech (R10).** It sounds like one person telling a story: no headline fragments, no bullet-point
   narration, no announcer cues, no filler. Lines link with *when / and / so / but / which*.
2. **Facts (R3, R5, R9).** Every number and claim comes from a primary source. It is dated and the same everywhere
   (voice, cards, charts, description). Nothing contradicts anything else, and nothing is overclaimed.
3. **Story first.** A one-page outline (main question, chapters that turn, planted ending) is reviewed before any
   sentence is written. Most of the pilot's fixes were structural.
4. **Meaning.** Every sentence says what it means: the right *it / he*, the right object, no claim that the evidence
   doesn't support, no stale relative dates (SCRIPT_FLAWS B and C).
5. **Cold reviews (R11, R12).** A fresh agent that has never seen the work reviews the script (scorecard: 85+ with facts
   PASS) and, separately, the pictures, against SCRIPT_FLAWS. After any rewrite, fact_diff.py proves the facts didn't move. Every REAL finding is fixed. Every new kind of flaw is added to SCRIPT_FLAWS in the
   same session.
6. **Pictures match the words (R12).** Every caption, card, chart label and source line matches its sentence. Every
   named person is drawn and labelled correctly, in the right era and at the right age. There is no fake lettering,
   no frame border, no overlap and no half-empty frame. A background is used at most twice.
7. **Pace (R1).** At least 15 visual changes a minute (25+ in the first 45 s). Nothing still for more than 8 s. Long
   sentences get a second reveal partway through.
  (Correction, 14 Dec 2026 (setup review): "25+ in the first 45 s" is a rate. `pipeline/qa/pace_check.py --opening` measures 25 or more visible changes a minute over the opening and no gap over 4 s; it does not count 25 changes inside 45 s. The approved pilot fails the newer 4 s gap rule (longest gap 6.2 s in its first 30 s). The band is Albert's to set: not decided.)
8. **Punchy but flowing (R13).** A lively voice: four takes a line, picked together as one performance; gaps that
   follow the meaning; at most a 4% speed-up. Key words land with a punch. Effects are sparse and stay under the
   voice. No music until Albert picks a licensed track.
   **No sound effects for now** (Albert, 1 Jan 2027: "don't add sounds for now"): none is added to a new mix, recorded or made in code (`sfx.py`), until he says so; the punches on screen stay, and an opening he approved stays as he heard it.
9. **Numbers spoken right.** Years are said like a narrator ("twenty twenty-five"). Names come from the pronunciation
   list. The listen-back check shows no wrong number.
10. **No advice (POLICY).** We explain; we never tell anyone what to buy or sell. Every video ends with the
   education-only line. The description says the voice is synthetic.
11. **Albert sees it before it's final.** A 45-second test of the opening before every full render, then the full
    watch-through. His notes become rules and flaws in this repo, the same day.
12. **Ours, and useful (VALUE; Albert, 14 Dec 2026).** Every video carries data we pulled ourselves from a primary
    source, at least one sum of our own shown step by step, and three things the viewer can explain afterwards, proved
    by a fresh viewer test. No voice job starts without them.

**Added 28 Dec 2026 (Albert):** pictures: R1, P28, P29, P30 (RULES). Voice: V15, V16, V17.
**Added 28 Dec 2026, 23:23 ET (Albert, on SpaceX v5):** V18, P31, P32, R27 (RULES).
**Added 29 Dec 2026 (Albert, on SpaceX v6):**
R27 -> tell it through the person, `channel/STORY_STANDARD.md` (contract_check)
Benchmark film SpaceX v6: story and quotes (his words); pictures and screen text (ours) (`channel/BENCHMARK.md`).
**Added 31 Dec 2026 (Albert):** the style to copy is SpaceX v7, `channel/STYLE_V7.md` (measured facts; the rules stay).

## 2. The order of work (gates: never skip one, never reorder)

**Added 14 Dec 2026 (Albert asked for a process that does the work efficiently; process audit row 1,
research/process/2026-12-14_process_audit.md):** the opening is tested EARLY. Straight after gate 4 passes, the hook
alone goes through lines, voice, hook page and the opening test (gate 9, `render_video.py --opening`), then
`scripts/pre_albert.py` and Albert's yes. Body pictures (gates 6-7) and the body voice (gate 8) start only after his yes,
so a note on the opening never makes body work stale. Video 2's opening tests v1 and v2 came after four picture rounds
and the body voice; both had to be redone.
**Gate order in practice (added 14 Dec 2026; the table below keeps its numbers, this is the order they run in):** 1, 1a,
1b, 2, 3, 4 (with the viewer test) -> then the hook only: 5 (hook lines), 8 (hook voice), the hook page (6, hook only), 9
(opening test), `scripts/pre_albert.py`, **Albert's approval of the opening** -> then the body: 5, 6, 7, 7b, 8 -> 10 (full
render), 10b, 10d -> Albert's watch-through (13) -> 11, 11b, 12. Gate 9 therefore comes straight after gate 4, not after
gate 8 for the whole video. `channel/PRODUCTION_PROCESS.md` shows it as Phase 2b.

(Dated line, 24 Dec 2026 ET, ops/topic-yes: for a video with his topic message on record, his yes on the opening is that message, recorded by `approve.py record-topic` after the opening's checks and fresh review; he is sent the opening for information and body work does not wait for a reply. See `channel/ENGINE.md` section 4.)

Stage order: written once, in `channel/AGENT_STANDARDS.md` section 2a (the sections of `content/_template/status.md`). [stage-order: 4 > 4b > 5 > 6 > 7 > 9]
Gate 11 ends with Albert's approval, and gate 11b runs before it: read the order as 11 (up to the approval packet), 11b, Albert's approval, 12 (added 14 Dec 2026, setup review).

| # | Stage | Done when | How |
|---|---|---|---|
| 1 | Topic and research | demand checked; sources saved in script.md Sources; rival gaps noted; `content/<slug>/research/research.md` done (topic, titles, thumbnails, structure, our version) | **`yt-video-research` skill** (`pipeline/research/prevideo.py`), `research/`, NexLev, web |
| 1a | **Facts, our own data and the value plan** (14 Dec 2026) | `claims.yaml` rows for every planned number, date and quote; our own data pulled and kept with its manifest; `brief.md` has the type and blueprint, three "After watching" lines, our own data and our own analysis | `pipeline/facts/facts.py`, `data/SOURCES.md`, `channel/VALUE.md`; `contract_check.py --stage script` |
| 1b | **Story outline** | structure choices recorded (`outline.md` table, `metadata.json`); `outline.md` filled in (promise, main question, misconception, chapters that turn, midpoint flip, planted ending); a fresh agent can name the main question and each chapter's turn | `content/_template/outline.md` |
| 2 | Script | written from the approved outline; R2 hook; R10 natural speech; channel's own view present; no advice | `script.md` |
| 3 | Own script pass | `python pipeline/qa/ai_tells.py script.md`: the must-be-empty lists empty; N15 (safety_check); read aloud as one passage; every SCRIPT_FLAWS A/B/C entry checked | |
| 4 | **Script cold review** | fresh agent with `pipeline/qa/cold_review_prompt.md`: scorecard **85+ and fact integrity PASS**; every REAL finding fixed; after any rewrite `pipeline/qa/fact_diff.py` shows only intended changes; at most three fix rounds, then Albert decides; then a fresh fact-only review of the FINAL draft, after the last rewrite (decided 13 Dec 2026; its prompt `pipeline/qa/fact_review_prompt.md` is on trial, section 5: fact_diff sees numbers, not claims made in words); reviews saved in `audits/` | a fresh agent: Claude's Agent tool (reviewer type), or any new chat given only the prompt file and the repo |
| 5 | Lines | `python pipeline/voice/prep_lines.py script.md voice/lines.json`; `say.py --check` read-back reviewed | |
| 6 | Pictures | backgrounds (no lettering, full-bleed, right era, crop drawn borders); spec.py beats meet R1 | `pipeline/cf_image.py`, `visuals/` |
| 7 | **Pictures cold review** | check stills (`stills_prep.py`) against SCRIPT_FLAWS E, either side of every chapter break; then a fresh agent with `visual_review_prompt.md`; REAL findings fixed | SCRIPT_FLAWS "How to review the pictures" |
| 7b | **Seam and hold check (before render)** | `python pipeline/qa/seam_stills.py WORK` on the pages built with `--stills`: the hold map (the page filmed at 5 fps, measured exactly as final_check measures the file) has **0 HIGH** (no picture held into a chapter) and every MEDIUM answered; every seam sheet looked at (clean cut, the chapter title alone, the last second ends on something new, no overlap). Run again once the real voice timings exist | caught both of v5's chapter holds before render in the test; ~9 min |
| 8 | Voice | four takes a line (R13), `pick_takes.py`, `assemble.py`; `listen_check.py` on hook and body: 0 NUMBER?; V11, V12 (no check) | `pipeline/voice/README.md` |
| 9 | **Opening test** | first 45 s rendered with punches (no sound effects for now, Albert 1 Jan 2027) (`voice/hook_punch.json`, `pipeline/audio/sfx.py`) by `render_video.py VIDEO WORK --opening`; Albert approves | |
| 10 | Full render | `python pipeline/render/engine/render_video.py VIDEO WORK --chunks` (copy `voice/hook_mix.wav` over WORK/voice/hook.wav and the new body.wav into WORK/voice first; for a new version of an old video seed the cache from the last render with `chunks.py seed`, so only changed paragraphs are filmed); frames spot-checked, including 0.5 s either side of every chapter break | `pipeline/render/engine/chunks.py` |
| 10b | **Final-file check** | `pipeline/qa/final_check.py` (runs at the end of every render; `WORK/final_check.md`): no CRITICAL; every HIGH fixed (a held picture into a chapter, a frozen picture, black, a sync gap); each MEDIUM fixed or answered in `status.md` | measured on the file itself |
| 10c | **Watch-and-listen review (optional, on trial)** | `pipeline/qa/gemini_review.py` on the phone copy. On v5 (13 Dec 2026) it caught 0 of Albert's 4 notes in the parts it read, and its 3 'heard' slips were false when checked against the audio; so it is NOT a gate: run it only to test a new model or prompt, and check every item at its time | Gemini free tier: ~20 parts a day |
| 10d | **QA report** | `pipeline/qa/qa_report.py` merges 10b, the gate-8 listen-back and 10c if run into `audits/<date>_qa_report_<version>.md`: no CRITICAL or HIGH left before Albert watches; the report goes to him with the video | one list, one severity scale |
| 11 | Package | `channel/PACKAGING.md` end to end: title A and B (researched, linted 85+), thumbnails A and B in the film's own realistic look (since 30 Dec 2026, `channel/PACKAGING.md` section 2; never a photo of a real person), description whose first two lines carry the three searches, 8-15 tags, exactly 3 hashtags, chapters from the render's timings, pinned comment, A/B test plan; `packaging.md` filled in; `pipeline/qa/package_check.py` 0 FAIL; Albert approves | `metadata.json`, `UPLOAD.md`, `packaging.md`, `thumbnail/` |
| 11b | **Safety and policy check** (13 Dec 2026, system review; before Albert approves the package). **On trial:** added at Albert's request for safety checks and first run on the pilot that day (it found four package faults: the pilot's `audits/2026-12-13_compliance_review.md`); it becomes standard when he says so (section 5). Until then it is run on every video and its result goes to him with the package | `python3 pipeline/publish/publish_prep.py content/<folder>` (captions.srt from the voice timings; the upload-day extras in UPLOAD.md); `python3 pipeline/qa/safety_check.py content/<folder>`: **0 FAIL**, every WARN answered in `status.md`; then a fresh agent with `pipeline/qa/compliance_review_prompt.md`: **"Clear to publish"**, saved in `audits/` | `channel/POLICY.md` (what can cost the channel its income: advice, an AI "expert" voice, unsupported accusations, kids' settings, missing disclosure) |
| 12 | Store | big files on Hugging Face (`media.json` updated); `python3 scripts/export_video.py index` (content/INDEX.md shows nothing missing from the standard folder); repo merged; `status.md` boxes ticked with dates | |
| 13 | Albert's watch-through (after 10d, before packaging: PRODUCTION_PROCESS step 16) | his notes become rules (RULES), flaws (SCRIPT_FLAWS) and checklist lines before the next version | |

(Correction, 14 Dec 2026 ET (setup review): the render now picks the narration itself (`pipeline/qa/voice_check.py pick_narration`: `voice/hook_mix.wav` first); nobody copies `hook_mix.wav` into WORK by hand.)
(Added 17 Dec 2026, agent audit: row 7b also runs `python3 pipeline/qa/plan_holds.py content/<folder>` first, with no filming (FAIL at 4.5 s into a chapter break; every hold number on the pages is in the one table, `channel/AGENT_STANDARDS.md` section 3a). Row 10: one render per work folder, stopped only with `render_video.py --stop WORK`; the render runs `contract_check --stage render` itself and refuses on LISTEN-BODY (both body listen reports saved and stamped). Row 10d: the cut and its report reach Albert only through `python3 scripts/deliver.py`. Row 13 (his notes into the rule pages the same day): the showrunner writes the PILOT_LESSONS / SCRIPT_FLAWS rows, the checklist and template lines and the pointers; the coach locks each with a check or a test and changes card text; the analyst only proposes (`channel/TEAM.md` section 2).)

After **any** script change, go back to step 3, then do steps 4 and 7 again. A changed sentence can break a caption,
a chart or a fact elsewhere.

(Correction, 14 Dec 2026 (setup review): the rounds in row 4 are three SCORED rounds (`memory/DECISIONS.md`, 13 Dec 2026: "three-round scorecard cap"); ENGINE section 5 and `pipeline/qa/cold_review_prompt.md` say "three fix rounds": same rule. `python3 scripts/review.py launch` counts them and, from the fourth, refuses without Albert's word in the one written form. This replaces "no tool counts them" in ENGINE section 5.)

- R11 -> 18 Dec 2026: at most 7 scored rounds, then Albert decides (RULES)


**Dates (ours, 14 Dec 2026, awaiting Albert):** the repo's one clock is US Eastern (`scripts/clock.py`), because his notes in this repo are stamped in it. It says nothing about where he lives. A tool that needs today's date reads `scripts/clock.py`. About 25 lines written on the evening of 14 Dec 2026 ET carry "15 Dec 2026"; they keep their text, and a dated line beside the main ones says "14 Dec 2026 ET". A time from a tool is written with its zone ("UTC" or "ET").

## 3. Any other content (Shorts, thumbnails, titles, descriptions, posts)
The same bar applies, sized to the piece:
- **Shorts are BLOCKED until a Shorts tool exists** (13 Dec 2026 cold-start test): the render engine is 16:9 only and
  there is no 9:16 re-layout or burned-in caption code. Tell Albert; do not improvise one inside a video's folder.
  Building it is in projects/youtube-studio/ROADMAP.md, "Before video 2".
- **Shorts** are normally cut from a long video (channel/blueprints/5-shorts.md) and link to it. A stand-alone Short
  is allowed only if Albert asks for one. It goes through the same gates, and its "opening test" (gate 9) is the whole
  Short. Use the template's status.md; skip the long-video-only boxes (chapters) and write "n/a (Short)" beside them.
- Words: R10 natural speech, the same facts as the video, no advice, SCRIPT_FLAWS A-C checked.
- Pictures: R12 (labels match, the right people, no fake lettering), brand look (skill `capital-unwrapped-brand`),
  readable on a phone.
- Voice (Shorts): R13 settings and the takes picker; listen-back with numbers checked.
- A fresh-agent review before Albert sees it. His notes are written back into this repo.

## 4. What went wrong on the pilot (so it never happens again)
In short; the examples are in SCRIPT_FLAWS:
- **Robotic opening** ("176 billion other people's money") → R10, F1.
- **Stacked statements and bullet-point narration** ("The coins arrive now. The storms arrive later.") → F4, F12.
- **Overcorrecting** into 40-word lines and filler → F13.
- **A sentence that said the opposite of its meaning; the wrong "it" / "he"** → B.
- **Contradictions** ("third year running" vs "tenth in a row"), **overclaims**, a **mechanism misattributed** to its source → C.
- **Captions left on screen after the script changed**; **pie labels that disagreed with the voice**; **the wrong
  man labelled as Buffett**; **computers in 1951 and 1976 scenes** → E.
- **A monotone, slow opening**; then a fix that didn't flow (pasted takes, one fixed gap, rushed, a statement
  ending going up); **a take that said "$76 billion"** → R13, V6-V10.

- **The complete list, v1 to v6, with the guard for each: `channel/PILOT_LESSONS.md`.**
- **Albert's v5 watch-through (13 Dec 2026), eight notes the checks had missed:** a phrase heard as a slip ("over the
  year", M15); a list whose middle item sounded like a new sentence (F26); "they" and "the insurer" for one firm (M16);
  "insurance holds money" (M17); a slurred word that still transcribed right (V11); a rushed last word that didn't fall
  (V12); "a railway" for a railway company (M18); a chapter with no bridge, a 6-second still picture and a muddy
  cross-fade at the break (M19, P20, P21). Each now has a flaw entry, and the voice ones an automatic flag.

## 5. Changing the process itself
A new rule, checker, prompt, voice setting or tool becomes standard only after a blind before-and-after test on a real
script (`pipeline/qa/benchmark_prompt.md`) and Albert's yes. More checks are not proof of better writing.
Outside skill packs and plugins are read for ideas only and never installed without a security read and Albert's
yes (see `research/2026-12-13_writing-repos-review.md`).
- Added 14 Dec 2026 (process audit row 17): an automatic check that only measures a rule Albert has already stated (pace
  for R1, loudness, a repeated date for F29, version stamps on reviews) is binding the day it is added; the blind
  before-and-after test above is for new style rules, voices and prompts.
  (Marked, 14 Dec 2026 (setup review): this exception, "binding the day it is added", was written by us. No decision of Albert's is recorded for it in `memory/DECISIONS.md`: ours, awaiting his confirm-or-strike. The same holds for the opening-first order, the joined-voice trial, `scripts/pre_albert.py` and the one written form for his word.)

## 6. Definition of done for any video
Every box in its `status.md` is ticked with a date. Both cold reviews and the listen-back checks are saved in `audits/`.
Albert has approved the opening test and the full cut, and the QA report (gate 10d) is saved with no open CRITICAL or HIGH. The video meets or beats every row of `channel/BENCHMARK.md`, or `status.md` says why not. Big files are on Hugging Face and listed in `media.json`. The
repo is merged. Any new flaw or rule is written back here, in RULES, SCRIPT_FLAWS and the checklists.
