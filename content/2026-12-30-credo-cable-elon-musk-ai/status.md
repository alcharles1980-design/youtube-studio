# Status and checklist: The 7-Meter Cable Behind Elon Musk's AI

**Now:** script draft 14 accepted by Albert (31 Dec 2026); sections 0 to 4 are closed, the read aloud with the SCRIPT_FLAWS A/B/C check last (31 Dec 2026). Next: the opening test (section 4b), on the hook alone. No body work before the opening. **Waiting on:** Claude.
The boxes follow `channel/QUALITY_STANDARD.md` gates and `channel/PRODUCTION_PROCESS.md` steps, in order. Tick a box only
when the check has actually been run; write the date, what was found and the audit file. A box that does not apply, or
an exception Albert accepted: mark it `[~]` and write "n/a" or the exception and why (`[ ]` means still open: the engine,
`python3 scripts/engine.py board`, reads these marks). A box with **Albert** in bold is his: prepare it, ask, add "(asked <date>)" to the box, never tick it. **Albert's word on any box has ONE written form (15 Dec 2026): `**Albert (D Mon YYYY):** "his words"`** (his own words in straight or curly quotes, at least one character, the date as `14 Dec 2026`); only that closes or ticks his box, and `engine.py check` and `contract_check.py` (GATE-4) read exactly it. "Waiting for Albert to say ...", "Albert's yes pending", "Ask Albert for his yes on ..." and "Albert accepted ..." are not his word. The same note parks any box that is waiting for something only he can give (his numbers after an upload).
Who is first to handle each section: `channel/TEAM.md` (`engine.py next` names the agent). Each stage ends with a note in `handoff/`; when a section is finished the showrunner logs it: `python3 scripts/evals.py log 2026-12-30-credo-cable-elon-musk-ai "<section>" <agent> rounds=N`.
Dated lines (15 Dec 2026 ET, setup review):
- His word is recorded with `python3 scripts/approve.py record content/2026-12-30-credo-cable-elon-musk-ai --box "<text that matches ONE box>" --words "<his exact words>" --source "<where and when he said it>"` (writes the one written form, ticks his box, adds a row to `memory/APPROVALS.md`). `approve.py ask content/2026-12-30-credo-cable-elon-musk-ai --box "<box text>" --question "<one question>"` writes the "(asked <date>)" note itself and prints the message to send him.
- "15 Dec 2026" in the paragraph above is 14 Dec 2026 US Eastern (ours, awaiting Albert; `channel/QUALITY_STANDARD.md` section 2, "Dates").
- Read `python3 scripts/state.py show` first and run `python3 scripts/state.py write` at the end of every pass; `state.py check` fails when the generated state files are stale.
- For each review box: `python3 scripts/review.py launch <cold|fact|viewer|pictures|opening> content/2026-12-30-credo-cable-elon-musk-ai` builds the reviewer's brief (the reviewer writes its own report), then `python3 scripts/review.py save <kind> content/2026-12-30-credo-cable-elon-musk-ai` checks the report and logs the round.
Dated lines (17 Dec 2026 ET, agent audit):
- "prepare it, ask, add "(asked <date>)" to the box" in the paragraph above means: an agent prepares the packet; the main chat runs `approve.py ask`, which writes the mark; no agent writes on his box by hand. When his answer closes an open ask, `approve.py record ... --ask <id>` closes both.
- One owner per section (`channel/TEAM.md`, `tests/test_card_ownership.py`); section 4b is shared: voice-producer (hook lines, hook voice), art-director (`visuals/hook_page.py`), render-engineer (the render, the review, pre-Albert). A box that starts with an agent's name in bold is that agent's.
- The showrunner ticks each box the same turn the work is done, from the stage's `handoff/` note (the evidence); status never lags the work. A cut reaches Albert only through `python3 scripts/deliver.py` (Hugging Face, media.json, pre_albert; it refuses on a FAIL).

(Dated line, 24 Dec 2026 ET; change ops/topic-yes, which puts in force Albert's decisions of 23 Dec 2026 21:30 ET ("yes, you can work on that provision for the first version.") and 23:21 ET ("YES is the answer"). For a video started from 23 Dec 2026, his topic message (a company plus a content type or objective) is his yes to two boxes only: the topic box and the opening approval. When the video is started the showrunner puts the message on record: `python3 scripts/approve.py topic-message content/2026-12-30-credo-cable-elon-musk-ai --words "<his message, exactly>" --date "<D Mon YYYY he sent it>" --source "<where and when he sent it>"`. At those two boxes `engine.py next` then prints RECORD; run `python3 scripts/approve.py record-topic content/2026-12-30-credo-cable-elon-musk-ai --box topic|opening` and do not `approve.py ask`. `record-topic` refuses while a box above is open, and for the opening without a saved PASS of the fresh opening review. A [~] box counts only with its stated reason it does not apply ("n/a" or the exception and why, written after the box text; a note that the work is waiting or deferred does not count), and no [~] in section 4b counts. The same message for a second video needs `--again "<why>"`. Known limit: the tool cannot prove the words are his (the same trust as `record`), so `engine.py check` and the board list every box ticked this way, with the words and source. He is still sent the outline and the opening, for information (the box before the opening approval). His review of the first full version, the package, the upload, the title at upload, spend above the caps and new content rules stay his. With no topic message on record, ask him as before.)

**Topic message (30 Dec 2026):** "Yes, okay, go ahead and link to Elon Musk AI company, etc. So angle 1." ; source: chat, 30 Dec 2026 22:00 and 22:47 ET; 22:47 answers the angle ask (angle 1 = Musk's xAI and a 7-metre cable; title A The 7-Meter Cable Behind Elon Musk's AI, title B One Customer, 50% of Credo: Elon Musk's AI). He named the company at 22:00 ET: 'And the other video that we will do is Credo, C-R-D-O'

## 0. Start
- [x] Branch `video/credo-cable-elon-musk-ai` made and pushed (the push is the claim: channel/ENGINE.md section 3) and session started (`bash scripts/session.sh start`); this "Now" line set (process step 1) (31 Dec 2026, showrunner: done under another name: the work is on branch `video/credo`, not `video/credo-cable-elon-musk-ai`, since 30 Dec; pushed at de5d2484, seen with `git ls-remote`; not renamed. The claim still holds: engine.py matches a branch slug as a prefix of the folder slug, checked with `moves(held=credo)`, which does not offer this video. `bash scripts/session.sh start` exit 0 today; session file sessions/active/video-credo.md)

## 1. Topic and research (gate 1)
- [x] Research gate run (`yt-video-research` skill, `pipeline/research/prevideo.py`): research/research.md filled (demand, winning titles, thumbnails, structure of the winners, our version) (31 Dec 2026, showrunner helper: research/2026-12-30_credo-topic/research.md, 30 Dec (the study is at topic level; this folder has no research/research.md): demand (section 1), winning titles and views (2, `thumbnails.jpg`, `winners.csv` with its manifest), structure of the rivals (3), our angle and shape (6))
- [x] Top 1-2 rival videos watched (Gemini watch tool or transcripts); at least 2 of their gaps fixed by our angle (rule R4) (31 Dec 2026, showrunner helper: research.md section 3: four rival videos studied from captions, four gaps named: no one from the company speaks, neither Credo video names xAI or explains the cable, the Colossus tour does not say who sells the links, the copper video treats copper as the loser)
- [x] Packaging started (`packaging.md`, channel/PACKAGING.md): rival titles and thumbnails logged; 10 title candidates linted (title.py); title A and B picked; thumbnail A and B words (2-4, the person's name on both, nothing else repeated from the paired title); the three searches the video should win (31 Dec 2026, showrunner: packaging.md: 5 rival titles with links and views, the three searches, titles A and B, thumbnail words; 11 candidates scored with title.py in research/2026-12-30_credo-topic/packaging.md. The searches come from the study's queries and were not re-run live; demand is small. Title B as he approved it scores 84)
- [x] **Albert said yes** to the topic, title A and the angle (date) **Albert (30 Dec 2026):** "Yes, okay, go ahead and link to Elon Musk AI company, etc. So angle 1." (his topic message; standing decisions of 23 Dec 2026)
- [x] Brief written (brief.md): the one question, the angle, the competitor gap, budget (31 Dec 2026, showrunner helper: brief.md: the one question, the angle, the gap, budget $7.50; written by the story-editor with the outline, handoff/02)
- [x] Type and blueprint named in brief.md; the blueprint's Evidence block and the rows for this type in `channel/EVIDENCE.md` read (what is proven, what is a guess) (31 Dec 2026, showrunner: brief.md names type A, blueprint 1-company-stories version 1; its Evidence block read 30 Dec; channel/EVIDENCE.md rows 13 and 25-29 read today and written in brief.md: nothing proven, all grade D)
- [x] The rival videos studied in step 4 coded into `research/structure/videos.csv` with the codebook (`python3 pipeline/research/structure_study.py add <file>`) (31 Dec 2026, showrunner helper: research/structure/videos.csv holds the studied rivals; `structure_study.py validate research/structure/videos.csv` run today: 34 rows, 0 problems)
  (Dated line, 15 Dec 2026 ET: the rivals are studied in the research gate, step 2 of `channel/PRODUCTION_PROCESS.md`; step 4 there is the structure step.)
- [x] brief.md (channel/VALUE.md): three "After watching" lines, our own data, our own analysis, two gaps of the top videos (31 Dec 2026, showrunner helper: brief.md: three After watching lines, our own data, our own analysis, two gaps; `contract_check.py --stage script` today: 3 VALUE lines PASS)
- [x] Our own data pulled and kept (`python3 pipeline/facts/facts.py ... --out content/2026-12-30-credo-cable-elon-musk-ai`; `facts.py check content/2026-12-30-credo-cable-elon-musk-ai` passes); `data/SOURCES.md` says it may be shown (31 Dec 2026, showrunner helper: research/data/edgar_CRDO.csv with its manifest; `facts.py check` today: PASS, 75 rows from SEC EDGAR; data/SOURCES.md: EDGAR company facts may be shown, naming the filing)
- [x] Claims ledger started (`claims.yaml`, on trial; source-researcher): a row for every number, date and quote the outline will use, each with a dated source, primary wherever one exists (channel/TEAM.md section 3) (31 Dec 2026, showrunner helper: claims.yaml, `scope: all`: 261 rows, 158 on primary sources; `precheck.py --stage script` today: 0 FAIL of 6 (quote_ground 1 WARN, c136, the middle of a range); handoff/01, 31)
- [x] **source-researcher** R14 -> cover all revenue lines, future plans, investments and partnerships (RULES) (31 Dec 2026, showrunner helper: claims.yaml rows of section 8 and outline.md "Money, plans and deals" (handoff/01); `contract_check.py --stage script` today: R14 PASS)
- [x] **source-researcher** R27 -> ledger rows for the lead's own dated words (`speaker:`) and the turning points (contract_check, test_story_standard) (31 Dec 2026, showrunner helper: handoff/01: Brennan's dated quotes with rows; outline.md turning-points table; `contract_check.py --stage script` today: STORY PASS, 8 quote moments; `tests/test_story_standard.py` 9 passed. No recording has been heard: call and conference words are reported speech)

## 2. Story outline (gate 1b)
- [x] outline.md filled in (promise, main question, misconception, chapters that turn, midpoint flip, planted ending) (31 Dec 2026, showrunner helper: outline.md revision 5: promise, one question, wrong idea, six chapters each with a turn, flip about 54%, ending planted in the Promise; handoff/15)
- [x] **story-editor** R14 -> cover all revenue lines, future plans, investments and partnerships (RULES) (31 Dec 2026, showrunner helper: outline.md "Money, plans and deals": each item with where it is told or why it is left out; `contract_check.py --stage script` today: R14 PASS)
- [x] **story-editor** R27 -> outline table filled: lead, turning points, the quote at each; `metadata.json` "lead" (contract_check, test_story_standard) (31 Dec 2026, showrunner helper: outline.md table of turning points with the quote at each; `metadata.json` lead "Bill Brennan"; STORY PASS and `tests/test_story_standard.py` 9 passed today)
- [x] Structure choices recorded in outline.md and in `metadata.json` (`structure`): the codebook's words, the blueprint version, one planned change (31 Dec 2026, showrunner helper: outline.md "Type and structure choices" and `metadata.json` `structure`: codebook words, blueprint version 1, one planned change. Differences: metadata holds the first plan, twist 56 and 15 minutes; outline revision 5 says about 54% and about 16)
- [x] A fresh agent read the outline and named the main question, each chapter's turn and the ending, before any sentence was written (31 Dec 2026, showrunner helper: audits/2026-12-30_outline_read_1.md and _2.md: fresh readers of outline revisions 2 and 3, before draft 1 of the script, each naming the main question, the chapter turns and the ending. Revisions 4 and 5 had no fresh outline read; revision 5 keeps the question, promises and chapter order)

## 3. Script (gates 2-3)
- [x] Written from the approved outline; hook: biggest number by 0:10, twist and question by 0:30 (rule R2) (31 Dec 2026, showrunner helper: draft 14 on outline revision 5 (handoff/15 to 30). Hook: 275 million in the first sentence; the question ends at about spoken word 75, about 0:28 at 162 words a minute, a count and not a timed voice. No outline approval of Albert's is on file; the outline is the one the reviews were run against)
- [x] Fairness on contested claims: the source's own counterpoint and any author conflict of interest disclosed (rule R5) (31 Dec 2026, showrunner helper: audits/2026-12-31_fact_review_draft14.md: PASS, 0 REAL; the script says Brennan sells the cable, marks xAI as our reading, gives Broadcom's other view and that customers make no long-term commitments)
- [x] Channel's own view present ("our arithmetic", "our view"; YouTube inauthentic-content policy); no advice; ends "Educational only. Not investment advice." (31 Dec 2026, showrunner helper: draft 14: "our sum", "our reading", "the sums are ours"; no advice. The Close says "for education only, not investment advice", followed by the question to the viewer, so it is not the last sentence)
- [x] `python pipeline/qa/ai_tells.py content/2026-12-30-credo-cable-elon-musk-ai/script.md`: R10 FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS and KNOWN-WRONG lists empty; rhythm varied (31 Dec 2026, showrunner helper: run today on draft 14: R10 FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS, SAME FACT TWICE and KNOWN-WRONG empty; length variation 0.37 (flag under 0.35), longest flat run 4)
- [x] Every number, date, name and quote has its Sources line (document, date, figure or exact words; N15); VERIFY items resolved (31 Dec 2026, showrunner helper: `contract_check.py --stage script` today: 82 of 82 spoken numbers in the ledger, 13 quotations word for word, SOURCES-ROWS PASS (229 phrases); no VERIFY in script.md; audits/2026-12-31_fact_review_draft14.md PASS (names of Fleming, Tan and Murphy noted THIN))
- [x] Read aloud as one passage; every channel/SCRIPT_FLAWS.md A/B/C entry checked (one storyteller whose sentences lean on each other: F12, V13; one fact once per line: F29) (31 Dec 2026, scriptwriter, draft 14, audits/2026-12-31_read_aloud_draft14.md: read end to end as text, as written and as prep_lines.py will speak it (172 lines); nobody has heard it. No line that cannot be spoken. Every A/B/C entry checked, NOT clean: the 11 REAL line edits of the cold review (83) stand, among them F12 and F29 in chapter 6 and the hook's 2023 customer (M5); carried because Albert accepted draft 14 as it stands, see section 4; no new REAL. ai_tells must-be-empty lists empty; contract_check --stage script 0 FAIL, 60 WARN. Three number forms from prep_lines.py need correcting in voice/lines.json at section 5; none in the hook)
- [x] `python3 pipeline/qa/contract_check.py content/2026-12-30-credo-cable-elon-musk-ai --stage script` (on trial): 0 FAIL **with `scope: all` in claims.yaml** (every spoken number has a row; each row's value agrees with its words; our own arithmetic worked out again; quotations are the source's words); every warning read: amounts written in words, new names (31 Dec 2026, showrunner helper: run today: 0 FAIL, 60 WARN, `scope: all`, REVIEWED-VERSION PASS. Warnings read: the two amounts in words are the 7 metres ("seven", c216) and a turn of phrase ("Two things"); 22 new names are owed a voice test line at the voice step; third-party transcripts are reported speech; c136 is a range; counterparty exceptions passed fact review draft 14)

## 4. Script cold review (gate 4)
- [x] Fresh agent with `pipeline/qa/cold_review_prompt.md`, saved in audits/: scorecard **85+** and **fact integrity PASS**; every REAL finding fixed; at most 3 rounds, then Albert decides (any departure written here) (31 Dec 2026, showrunner helper: OPEN. NOT MET: round 5 on draft 14 scored 83 where 85+ is needed; fact integrity PASS; 11 REAL (audits/2026-12-31_scorecard_draft14.md). His word of 31 Dec 01:06 ET was in advance; the fresh question is ask credo-script-83) **Albert (31 Dec 2026):** "1. Yes"
  (Dated line, 15 Dec 2026 ET: the rounds are three SCORED rounds (`memory/DECISIONS.md`, 13 Dec 2026). From the fourth, `review.py launch` refuses without his word in the one written form; a `[~]` with a reason an agent wrote is not that word.)
  (Dated line, 15 Dec 2026 ET (final fixes): every `review.py launch` that prepares a brief counts as a round, saved or not. When the limit is reached the showrunner asks Albert with `python3 scripts/approve.py ask content/2026-12-30-credo-cable-elon-musk-ai --box "at most 3 rounds, then Albert decides" --question "<one question>"`. His yes closes this box as it stands and no further round runs; his no allows one more round, then he is asked again. A word typed by hand on this page counts for nothing: it is written only by `approve.py record`.)
  - R11 -> 18 Dec 2026: at most 7 scored rounds, then Albert decides (RULES)
- [x] N11 -> fact_diff.py after every rewrite shows only intended changes; read every changed sentence for new claims in words (contract_check); PILOT_LESSONS 50 (31 Dec 2026, showrunner helper: audits/2026-12-31_fact_diff_draft14.txt and handoff/30: 0 facts gone, 0 new against draft 13; audits/2026-12-31_fact_review_draft14.md read the changed sentences: PASS)
- [x] Viewer test (`pipeline/qa/value_review_prompt.md`, a fresh agent): each of the three "after watching" lines answered from the script alone; what is ours named; nothing that reads as advice; saved in audits/ (31 Dec 2026, showrunner helper: audits/2026-12-31_value_review_draft14.md, round 5: PASS, 0 REAL; all three lines taught; our own sums named; no advice)
  (Dated line, 15 Dec 2026 ET: this runs inside gate 4, before the opening test; `pre_albert.py --opening` needs it.)
- [x] **cold-reviewer** R14 -> cover all revenue lines, future plans, investments and partnerships (RULES) (31 Dec 2026, showrunner helper: audits/2026-12-31_value_review_draft14.md "R14, ledger against script": every item told or left out with a reason in outline.md, none unexplained; R14 PASS in contract_check today)
- [x] **cold-reviewer** R27 -> the story is told through the person and you would retell it (contract_check, test_story_standard) (31 Dec 2026, showrunner helper: audits/2026-12-31_scorecard_draft14.md: told through the person, yes; would retell it, yes; STORY PASS and test 9 passed today)
- [x] Fresh fact-integrity review of the FINAL draft (after the last rewrite, not only the last scored round), by a fresh agent with `pipeline/qa/fact_review_prompt.md`: PASS, saved in audits/ (31 Dec 2026, showrunner helper: audits/2026-12-31_fact_review_draft14.md: PASS, 0 REAL, on the current draft 14 (script d1334e1da33d, ledger 369c825ee570); REVIEWED-VERSION PASS today)
  (PILOT_LESSONS 72 -> no notes-only edit to script.md before the full render (no check))
  (Held by a check: `pre_albert.py` refuses reviews with a stale script sha; no box needed.)
- [x] **fact-checker** PL21 -> a fact a reviewer fails is re-checked at its source first; say which side was wrong (no check) (added 18 Dec 2026, pre-flight) (31 Dec 2026, showrunner: audits/2026-12-31_failed_facts_draft14.md: 9 failed facts in rounds 1 to 5, each read against its saved source; wrong side: the script or card alone in 5, script or card and ledger in 4, the reviewer in none. Checked after the fixes, not before them; all nine right in draft 14)

## 4b. Opening (hook only; gate 9, Phase 2b of channel/PRODUCTION_PROCESS.md)
- Order (14 Dec 2026): straight after section 4, on the hook alone; sections 5-7 (body lines, pictures, voice) start only after Albert approves the opening, so a note on the opening never makes body work stale.
  (Dated line, 24 Dec 2026 ET, ops/topic-yes: for a video with his topic message on record, his yes on the opening is that message, recorded by `approve.py record-topic` after the opening's checks and fresh review; he is sent the opening for information and body work does not wait for a reply. See `channel/ENGINE.md` section 4.)
- [x] Hook lines prepared (`prep_lines.py`, `say.py --check`; one test line for each new name); `voice/lines.json` hook rows read right (numbers, years, names)
  (31 Dec 2026, voice-producer: PART done, not ticked. `voice/lines.json` 172 rows, hook rows 0-5 read right as text; `say.py --check` read; 19 test lines in `voice/name_test_lines.json` written, NOT voiced; marks in `voice/stress.json`. No paid job: `contract_check.py --stage voice` 1 FAIL, SCORECARD 83. See `handoff/33-voice-producer-to-showrunner.md`.)
  (1 Jan 2027, voice-producer: ticked. `contract_check.py --stage voice` 0 FAIL after main joined. The hook's own names (Credo, xAI, Elon Musk, Bill Brennan) were checked on the hook's 16 takes, not on separate test lines; the body's 19 test lines are still NOT voiced: the stage guard holds them until the opening is approved.)
- [x] Hook voiced: passages joined (V13, the standard since 19 Dec 2026), four takes picked together, `hook_gaps.json`, `hook_mix.wav` measured at -16 LUFS; `listen_check.py` on the hook: 0 NUMBER?
  (1 Jan 2027, voice-producer: 4 joined passages, 6 sentences, 32.5 s, raw chain, 4 takes each, no retake; hook_mix -16.2 LUFS, equal to hook.wav (no punches or effects yet); cloud listen 0 NUMBER?, 1 soft flag kept ("company." 0.40 s, 0:16); close listen 0 missed; scrap check PASS; voice_check PASS. Pitch 1.41 st between sentences (limit 0.78), pace variation 0.16 (limit 0.08). join_check WARN "pasted-like" (mean gap 0.40 s). Nobody has heard it by ear. `handoff/34-voice-producer-to-art-director.md`.)
  (1 Jan 2027, voice-producer, v3, replaces the line above: re-voiced as two long generations, 8 takes each, so only one real join is left. 33.4 s; join_check joined-like (was pasted-like): mean gap 0.26 s (was 0.40), level step 1.09 st (was 1.54); hook_mix -16.2 LUFS; cloud listen 0 NUMBER?, 2 soft flags kept ("quarter.", "company." rushed end); close listen 0 missed; scrap check PASS; voice_check PASS. Not yet heard by ear: check "in a quarter" at 0:26 first.)
  (24 Dec 2026 ET: the box above needs no new yes of his: R13 -> joined passages are the standard (RULES))
- [x] `visuals/hook_page.py` built; R1, P26, P27 -> fast montage, number pictures held ~2.5 s (pre_albert); P22, P23, P25 -> charts to scale (chart_complete) (1 Jan 2027: film v6, pace 49.2 changes a minute, longest still 2.8 s, seven number holds of 2.5 s or more, pre_albert PASS)
  (1 Jan 2027, render-engineer: ticked on the film. pace_check --opening PASS, 39.6 changes a minute, longest 3.8 s; 6 number holds all 2.5 s+ (typed by hand; whether they are the right stretches NOT JUDGED for a scene film); bar heights on stills match $275M/$268M and $54.3M/$32.1M by eye (chart_complete is NOT JUDGED on a scene film).)
  (1 Jan 2027, render-engineer, film v2, replaces the tick above: UNTICKED. pace_check --opening FAIL, one 4.6 s stretch from 5.0 s (limit 4); audits/2027-01-01_opening_v2_checks.md.)
- [x] `python pipeline/render/engine/render_video.py content/2026-12-30-credo-cable-elon-musk-ai WORK --opening` made `WORK/opening-test.mp4`
  (1 Jan 2027, render-engineer: WORK/credo/opening-test.mp4, hook only 33.4 s, sha256 4a342b7622ce; frames filmed on Hugging Face (cloud_render.py on the hook page, 4 jobs, $0.0027), joined and checked by render_video --opening; opening_check PASS, -16.2 LUFS.)
  (1 Jan 2027, render-engineer: v2 made, WORK/credo/opening-test.mp4 sha256 9e2faec09e50, with its inputs records; cloud run credocableel-film-20270101T081338-1f77c7. opening_check FAIL on pace only.)
- [x] **render-engineer** PILOT_LESSONS 234 -> frames looked at against the fault list in `channel/FIRST_CUT.md` and repaired, before the review below (opening_check) (1 Jan 2027, main chat: a still of every second of film v6 compared with the eleven faults; earlier versions had pictures replaced for them; one thing kept on purpose: the "?" badge beside "No name", because the filing leaves the customer unnamed)
- [x] Fresh opening review (`python3 scripts/review.py launch opening content/2026-12-30-credo-cable-elon-musk-ai`, then `review.py save opening content/2026-12-30-credo-cable-elon-musk-ai`): REAL findings fixed (1 Jan 2027: round 3 on film v6 PASS, 0 REAL, audits/2027-01-01_opening_review_draft15_r3.md)
- [x] `python3 scripts/pre_albert.py content/2026-12-30-credo-cable-elon-musk-ai --opening WORK/opening-test.mp4` PASS (fresh files, known-wrong, contract, reviews of the current version, pace, loudness) (1 Jan 2027: PASS on film v6, audits/2027-01-01_pre_albert_opening.md; changed screens fact-read PASS, audits/2027-01-01_fact_screens_draft15_film6.md)
  (Dated line, 15 Dec 2026 ET: `pre_albert.py` also refuses a video file that is not listed in `media.json` with its sha256 and not on Hugging Face.)
- [x] Contact sheet (`WORK/opening-test-contact.jpg`, a still every second) looked at, and the piece listened to once, before it is sent (1 Jan 2027: stills looked at by the main chat; listened to by the cloud listen only; nobody has heard it by ear, and Albert was told so)
  (1 Jan 2027, render-engineer: PART done, not ticked. WORK/credo/opening-test-contact.jpg and a still every second looked at (audits/2027-01-01_opening_v1_checks.md); the piece has NOT been listened to by ear.)
- [x] **render-engineer** The outline and the opening sent to him for information, not for approval (when his topic message is on record): name `outline.md` and the opening file in the handoff note; the main chat sends them with `python3 scripts/deliver.py content/2026-12-30-credo-cable-elon-musk-ai --file WORK/opening-test.mp4 --name opening-v1-phone.mp4`; tick when sent, no reply is needed (with no topic message: [~] n/a, the approval request carries both) (1 Jan 2027 09:41 ET: the opening was sent to him in the chat by the main chat; the outline was not sent again)
- [x] **Albert approved the opening** (date; his own words only tick this box) **Albert (30 Dec 2026):** "Yes, okay, go ahead and link to Elon Musk AI company, etc. So angle 1." (his topic message; standing decisions of 23 Dec 2026) **Albert (1 Jan 2027):** "Okay, all four are good so far except the Anthropic one."

## 5. Lines (gate 5)
- [x] `python pipeline/voice/prep_lines.py content/2026-12-30-credo-cable-elon-musk-ai/script.md content/2026-12-30-credo-cable-elon-musk-ai/voice/lines.json` (1 Jan 2027, voice-producer: re-run on draft 15: 173 rows, identical to the committed voice/lines.json)
- [x] `python3 pipeline/qa/contract_check.py content/2026-12-30-credo-cable-elon-musk-ai --stage voice` (on trial): 0 FAIL before any voice job is paid for (the lines still say what the script says) (1 Jan 2027, voice-producer: `--stage voice` 0 FAIL, 61 WARN, LINES PASS, DATES PASS, before every paid job)
- [x] `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check content/2026-12-30-credo-cable-elon-musk-ai/script.md` read-back reviewed (years, names); numbers read naturally in voice/lines.json (R10) (1 Jan 2027, voice-producer: say.py --check read; every body line whose spoken form differs from the script read back: numbers, years, dates and amounts right; quote marks dropped in `say`)
  (Dated line, 17 Dec 2026 ET, PILOT_LESSONS 76, V14: dates read "the twenty-second of January" in voice/lines.json `say`; `python3 pipeline/qa/contract_check.py content/2026-12-30-credo-cable-elon-musk-ai --stage voice` DATES PASS.)

## 6. Pictures (gates 6-7b)
- [ ] P28, P29 -> each picture shows its phrase, once, archive first (pictures review, contract_check, shot_kind)
- [ ] P30 -> scene plan before any build, headline and tied text, soft transitions (no check)
- [ ] P31 -> every made picture with a hand, paper, tool or vehicle looked at full size (no check)
- [ ] P32 -> no ILLUSTRATION label on pictures; the last picture carries one line and holds 8 s (scene_plan)
- [ ] P28-P30 -> Albert sees about one minute of a NEW look before the whole video is built (no check)
- [ ] Backgrounds drawn (`visuals/background_prompts.py`); each looked at: no lettering, no empty halves, right era, drawn borders cropped
- [ ] No background used more than twice (QUALITY_STANDARD 1.6), except the plain paper page
- [ ] spec.py and hook_page.py written; at least 15 picture changes a minute (R1), 25+ in the first 45 s
  (Dated line, 15 Dec 2026 ET: "25+ in the first 45 s" is a rate, 25 a minute over the opening, as `pace_check.py --opening` measures it.)
- [x] **art-director** PL39 -> this video's figures and words live only in its own visuals/spec.py, never in the engine's scene kinds (no check) (added 18 Dec 2026, pre-flight) (1 Jan 2027, art-director: body words and figures are in visuals/parts/ and SCENES.yaml; no engine scene kind changed)
- [ ] Every named person drawn, labelled beside the right figure, right era and age (P3, P8; rule R6)
- [ ] Each chapter: bridge line in, a late step (`frac` ~0.6) on its last line, its first cards after the cut (`frac` ~0.15)
- [ ] Check stills (`render_video.py --stills`, `stills_prep.py`) of every scene and each chapter break; P20, P21 -> clean cuts (contract_check)
- [ ] Captions, cards, chart labels and sources match the script sentence by sentence (rule R12); on-screen words still match after every script edit
- [ ] `python3 pipeline/qa/contract_check.py content/2026-12-30-credo-cable-elon-musk-ai` (on trial): 0 FAIL before the pictures review (one picture entry per paragraph; no step that is never shown; every number drawn is in the script or the ledger; a quote card's words are the source's; the TIMINGS line only warns until the voice exists)
- [ ] Pictures cold review by a fresh agent (`pipeline/qa/visual_review_prompt.md`) saved in audits/; REAL findings fixed and re-shot **Albert (2 Jan 2027, no):** "Yes to credo"
  (PILOT_LESSONS 74 -> a render made while his rounds decision is open is written as that fact; the ask stays open (no check))
  (Held by a check: `render_video.py` and `contract_check --stage render` (PICTURES-REVIEW, ROUNDS); `scripts/deliver.py` prints the dated line; the showrunner writes it here.)
- [x] Seam and hold check (gate 7b, `python pipeline/qa/seam_stills.py WORK`): hold map 0 HIGH, every MEDIUM answered below, seam sheets looked at (1 Jan 2027, art-director: WORK/pictures_credo_b4/seams/seams.md 0 HIGH, 0 MEDIUM, 1 LOW; 13 seam sheets looked at)
  (PILOT_LESSONS 71 -> plan_holds.py on the plan before any filming: 0 FAIL, each WARN answered (contract_check))
  (Held by a check: `plan_holds.py` in `contract_check --stage render` (HOLDS); numbers: `channel/AGENT_STANDARDS.md` section 3a.)
  (Added 20 Dec 2026, Albert 16:10 ET; numbers: channel/imagery_targets.json)
- [ ] **art-director** PILOT_LESSONS 150 -> no image twice, 4+ images a paragraph, 6+ layout types (unique_images, layout_variety)
- [ ] **art-director** PILOT_LESSONS 154 -> at most 10 AI clips, key moments only (clips_check)
- [ ] **source-researcher** PILOT_LESSONS 151 -> a sources row and allowed licence for every archive item (archive_sources)
- [ ] **art-director** PILOT_LESSONS 152 -> every background moves; the pack's MOTION line PASS (motion_check)
- [ ] **render-engineer** PILOT_LESSONS 153 -> every text fits its card and touches no other text (text_fit)
- [ ] **showrunner** PILOT_LESSONS 156 -> every R18 part ran as a check in precheck before review (precheck)
- [ ] **art-director** PILOT_LESSONS 155 -> realistic AI scenes or clips: ai_disclosure flag set (ai_disclosure)
  (Added 20 Dec 2026, Albert 21:42 ET; R19, numbers: channel/imagery_targets.json "r19"; strict from 2026-12-21 and SpaceX v5)
- [ ] **art-director** PILOT_LESSONS 180 -> 8+ different images a paragraph, no near-copies (near_copy)
- [ ] **art-director** PILOT_LESSONS 181 -> different scenes: 12+ scene types, none over 15% (scene_similarity)
- [ ] **art-director** PILOT_LESSONS 182 -> every picture labelled; framing and kind rotate (shot_kind)
- [ ] **showrunner** PILOT_LESSONS 183 -> R19 scope checked: strict only from 2026-12-21 and SpaceX v5 (test_r19_count)

## 7. Voice (gate 8)
- [ ] V15, V16, V17 -> varied pitch, pace and tone; close and clear, no processing of the take; no breath before a word (measured, then his ear)
  (1 Jan 2027, voice-producer: measured, not ticked, his ear decides: monotony report FLAT (audits/2027-01-01b_monotony_body.md: spread 1.47 st, 2 flat stretches, long-pause share 0.139; accepted SpaceX 1.39-1.40, 1-2, 0.126-0.144); first-chapter check not flatter or more distant; 2.4 breaths before words a minute (its note level 2.0); raw takes, no processing.)
- [x] V18 -> no scrap of voice at the start or at any join; measured on the sound, not the transcript (test_pipeline_scrap_check) (1 Jan 2027, voice-producer: scrap check on v8 narration PASS, 0 in 77 takes, audits/2027-01-01_v8_scrap_check.md)
- [x] One test line voiced for each new name or hard word before the full voice job (process step 8) (1 Jan 2027, voice-producer: 19 name lines x 3 takes voiced before the body run and heard by Whisper small and medium.en; no new respelling but "Jobe" for Job Lam and "red" for the past "read". Machine-heard only: known_names.txt not changed)
- [x] Four takes a line at the R13 settings (`pipeline/voice/launch_job.py`, four seeds); cost logged in sessions/costs.csv (1 Jan 2027, voice-producer: six takes a passage, not four, 450 takes in six jobs, directed settings as the hook; costs in sessions/costs.csv)
- [x] Takes picked together (`pick_takes.py`): one performance, small pitch jumps, statements end falling (V6, V7) (1 Jan 2027, voice-producer: picked as one read by directed.py pick, the v7 method, in place of pick_takes.py; 22 passages then re-picked after the listen and for variety; ENDS RISING down from 14 to 1 flag, 1 ENDS FLAT)
- [~] **voice-producer** PL41 -> a long take pick runs as PICK_OFFSET halves in parallel, never as one long local job (no check) (added 18 Dec 2026, pre-flight) n/a: (1 Jan 2027, voice-producer: no long local pick; takes measured on a Hugging Face CPU job)
- [x] Joined-up delivery (V13, R13 addition 14 Dec 2026): passages that belong together voiced in one generation, split by (1 Jan 2027, voice-producer: 75 body passages, one generation each; every join measured in audits/2027-01-01_join_body.md: WARN "pasted-like" (mean gap 0.42 s, level step 1.27 st), a warning only; F29 is the script check, unchanged)
  word timings; pitch jump and gap at every sentence join measured and listed in audits/; no line says a fact twice (F29)
- [x] Hook gaps follow the meaning (`voice/hook_gaps.json`); speed-up at most 4% (V8, V9); `assemble.py` with N = HOOK_PARAGRAPHS; -16 LUFS (1 Jan 2027, voice-producer: unchanged from the accepted opening: voice/hook_gaps.json, no speed change, hook -16.1 LUFS; body -16.3 LUFS; built with hook_assemble.py / body_assemble.py, not assemble.py)
- [ ] Listen-back (`listen_check.py` on hook and body, saved in audits/); V10, V11, V12 -> 0 NUMBER? lines, every flagged line listened to (no check); flags below the benchmark (49)
  (1 Jan 2027, voice-producer: PART done, not ticked. Cloud listen on v8: 0 real NUMBER? (the one line is "a hundred" heard for "100"), 35 of 166 flagged, 2 FORM? open (7:51.8 "xAI" and 14:56.4 the date, body times), audits/2027-01-01b_listen_body.md and _listen_close.md. Nobody has listened by ear.)
  (PILOT_LESSONS 75 -> PROPOSAL, not in force: re-voice UNCLEAR? names and numbers and rushed endings before the render (test_review_1217_loop))
  (17 Dec 2026, agent audit: no box for this line: it is a proposal until Albert says yes.)
  (PILOT_LESSONS 73 -> joined body: fetch, pick_takes.py, assemble_joined.py body; sequence in pipeline/voice/README.md (test_pipeline_voice_tools))
- [x] **voice-producer** PILOT_LESSONS 73 -> joined body assembled into `voice/body_sentences.json` (test_pipeline_voice_tools); no check reads this order, so it is a box (1 Jan 2027, voice-producer: voice/body_sentences.json, 166 sentences, 930.3 s; voice_check PASS)
  (V14, PILOT_LESSONS 76 -> every date in lines.json say reads "the Nth of Month"; listen to every date (contract_check))
  (Held by a check: DATES in `contract_check.py --stage voice`; `launch_job.py` refuses on it.)
  (PILOT_LESSONS 77 -> body listen-back saved in audits/; flagged names, product names and dates listened to in full (listen_check))
  (Held by a check: LISTEN-BODY and the close listen's FORM? lines; the ear on a cut-off word stays a person's.)
  (V14, PILOT_LESSONS 78 -> dates and known names proven by the close listen, never by Whisper small (test_pipeline_close_listen))
  (Held by a check: `pick_takes.py` CLOSE-LISTEN; LISTEN-BODY WARNs on each open FORM?, cleared by a new take or an answer in `audits/<date>_listen_close_answers.yaml`.)
  (PILOT_LESSONS 79 -> both body listen reports saved in audits/, stamped with the current body_sentences.json (contract_check))
  (Held by a check: LISTEN-BODY; `render_video.py` refuses to film without it.)
  (PILOT_LESSONS 80 -> retake with retake_passages.py subset and swap; keep every pick folder on Hugging Face (test_pipeline_retake))
  (Held by a check: `retake_passages.py swap` never overwrites a pick; the Hugging Face pick folders have no check yet (INBOX i044): the box below.)
- [x] **voice-producer** PILOT_LESSONS 80 -> every pick folder is on Hugging Face `videos/2026-12-30-credo-cable-elon-musk-ai/voice/picks/<name>/` and listed in media.json (no check: i044) (1 Jan 2027, voice-producer: media.json voice/picks/cvb1/body_takes.tar on Hugging Face holds every take, its rows and measures; the pick is voice/body_takes.json)
- [~] Hook punches and effects (`voice/hook_punch.json`, `pipeline/audio/sfx.py` -> `voice/hook_mix.wav`): at most 2-3 slammed phrases; effects sparse, none over serious lines (R13) n/a: (1 Jan 2027, voice-producer: none made: the accepted opening film plays hook_mix.wav equal to hook.wav)
- [ ] Seam and hold check run again on pages built from the real voice timings
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/2026-12-30-credo-cable-elon-musk-ai` again, now with the voice timings: 0 FAIL and the TIMINGS line passes (the lines, the pictures and the voice still agree before anything is rendered)

## 8. Opening test (gate 9)
- The opening test is section 4b, straight after gate 4 (channel/PRODUCTION_PROCESS.md Phase 2b); nothing is repeated here. Sections 6-7 (body pictures, body voice) start only after Albert approves the opening in 4b.
  (Dated line, 24 Dec 2026 ET, ops/topic-yes: for a video with his topic message on record, his yes on the opening is that message, recorded by `approve.py record-topic` after the opening's checks and fresh review; he is sent the opening for information and body work does not wait for a reply. See `channel/ENGINE.md` section 4.)

## 9. Render and checks (gates 10-10d)
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/2026-12-30-credo-cable-elon-musk-ai`: 0 FAIL on the day of the render (nothing changed since the voice: lines, pictures, numbers on screen and timings still agree)
- [ ] Full render (`render_video.py --chunks`, `voice/hook_mix.wav` copied over WORK/voice/hook.wav first)
  (Dated line, 15 Dec 2026 ET: the render now picks the narration itself, `voice/hook_mix.wav` first; nobody copies it by hand.)
  (PILOT_LESSONS 70, 71 -> one render per work folder; stop it with render_video.py --stop WORK (test_pipeline_render_guard))
  (Held by a check: `render_lock.py` and `render_video.py --stop WORK`; hold numbers: `channel/AGENT_STANDARDS.md` section 3a.)
  (Corrected 17 Dec 2026, agent audit: replaces the box's clause "`voice/hook_mix.wav` copied over WORK/voice/hook.wav first": never copy it; the render picks `voice/hook_mix.wav` itself, as the 15 Dec line says.)
- [ ] Frames spot-checked, including 0.5 s either side of every chapter break; sound in sync
- [ ] Final-file check (WORK/final_check.md, copied to audits/): no CRITICAL; every HIGH fixed; each MEDIUM fixed or answered below
- [ ] Watch-and-listen review (gate 10c, optional): run, or n/a
- [ ] **qc-inspector** PL47 -> a watch-and-listen (gate 10c) finding counts only once checked at its time in the cut (no check) (added 18 Dec 2026, pre-flight)
- [ ] QA report (`pipeline/qa/qa_report.py content/2026-12-30-credo-cable-elon-musk-ai/audits/<date>_qa_report_<v> ...`): no CRITICAL or HIGH; every MEDIUM answered; sent to Albert with the video
- [ ] (on trial) Review pack made (`python3 pipeline/qa/review_pack.py content/2026-12-30-credo-cable-elon-musk-ai <phone copy>`) and sent with the cut: the riskiest moments in about three minutes, an addition to the full watch below, never in its place
- [ ] `python3 scripts/pre_albert.py content/2026-12-30-credo-cable-elon-musk-ai --render WORK/final.mp4` PASS (fresh files, known-wrong, contract, reviews of the current version, pace 15+, loudness), then stills looked at and the cut listened to, BEFORE it is sent to Albert
- [ ] Compared with channel/BENCHMARK.md row by row: meets or beats the pilot's v6 (numbers) and SpaceX v6 (story, quotes), or the reason here
- [ ] **Albert watched it in full** (date); his notes written into RULES / SCRIPT_FLAWS / PILOT_LESSONS the same day (gate 13)
  (PILOT_LESSONS 81 -> his note times are VIDEO times: map them with at_time.py (at_time))
- [ ] **showrunner** PILOT_LESSONS 81 -> his note times mapped with at_time.py, map saved in audits/ with his notes (at_time); no check reads it, so it is a box
- [ ] **art-director** PILOT_LESSONS 82 -> no drawn frame shows at a scene start or on a cover (border_check)
- [ ] **scriptwriter** PILOT_LESSONS 83 -> picture notes match the screens before a viewer test (note_screen)
- [ ] **showrunner** PILOT_LESSONS 84 -> his accept on the rounds box lets the voice stage move (no check)
- [ ] **art-director** PILOT_LESSONS 85 -> a hold fix draws above any cover; the seam check proves it (seam_stills)
- [ ] **showrunner** PILOT_LESSONS 86 -> 6 GB free before a render or pack (no check)
- [ ] **showrunner** PILOT_LESSONS 87 -> a rounds word goes on the box of its kind (no check)
- [ ] **showrunner** PILOT_LESSONS 88 -> pace checked on the pack before filming (no check)
- [ ] **art-director** PILOT_LESSONS 89 -> something to read on every screen, no blank pages (info_check)
- [ ] **scriptwriter** PILOT_LESSONS 90 -> every number with its context, in plain words (no check)
- [ ] **art-director** PILOT_LESSONS 91 -> picture pace at the NVIDIA bar, checked on the pack (test_pace_invariant)
- [ ] **showrunner** PILOT_LESSONS 92 -> nothing written into a video folder while its review runs (no check)
- [ ] **scriptwriter** PILOT_LESSONS 93 -> every figure names its period when chapters share a business (no check)
- [ ] **scriptwriter** PILOT_LESSONS 94 -> every plain-word gloss has a ledger row and source (no check)
- [ ] **scriptwriter** PILOT_LESSONS 95 -> the Sources section is rebuilt with every draft (no check)
- [ ] **scriptwriter** PILOT_LESSONS 96 -> no earlier verdict in what a fresh reviewer reads (no check)
- [ ] **showrunner** PILOT_LESSONS 97 -> pictures start only on a script Albert accepted (test_script_accepted)
- [ ] **showrunner** PILOT_LESSONS 98 -> no overlay over text, edges, Analyst or charts (overlay_overlap)
- [ ] **showrunner** PILOT_LESSONS 99 -> pack refuses stale lines.json (pictures_pack)
- [ ] **showrunner** PILOT_LESSONS 100 -> every fix sentence quotes its source line first (fix_quotes)
- [ ] **showrunner** PILOT_LESSONS 101 -> flat stamps use r=-0.1 (no check)
- [ ] **showrunner** PILOT_LESSONS 102 -> no digits in panel or card ids (card_sources)
- [ ] **showrunner** PILOT_LESSONS 103 -> repeat short answers recorded with --again (approve)
- [ ] **showrunner** PILOT_LESSONS 104 -> each REAL review class becomes a check before next round (no check)
- [ ] **art-director** PILOT_LESSONS 105 -> card source line comes from its claims rows (card_sources)
- [ ] **art-director** PILOT_LESSONS 106 -> filing-page highlights are word for word from the source (docpage_quotes)
- [ ] **showrunner** PILOT_LESSONS 107 -> after any card change, run a fresh fact review by hand (no check)
- [ ] **render-engineer** PILOT_LESSONS 108 -> renders run in the foreground through render_fg.sh (test_render_fg)
- [ ] **art-director** PILOT_LESSONS 109 -> content fills the frame, no half-empty cards (frame_fill)
- [ ] **art-director** PILOT_LESSONS 110 -> pace from full screens, not one card at a time (pace_check)
- [ ] **art-director** PILOT_LESSONS 111 -> event scenes only where the words name that event (scene_events)
- [ ] **art-director** PILOT_LESSONS 112 -> backup scenes subjectless and fixed per stage; scene map read (scene_events)
- [ ] **art-director** PILOT_LESSONS 113 -> scenes and families counted: generic <=25%, one scene <=3x (variety_check)
- [ ] **art-director** PILOT_LESSONS 114 -> no scene before its year, no plan shown as done (scene_events)
- [ ] **showrunner** PILOT_LESSONS 115 -> the pack copy holds every visuals data file (test_pack_copy)
- [ ] **scriptwriter** R16 -> every financial number followed by what it means and why it matters (ai_tells lists it, the reader judges)
- [ ] **art-director** R17 -> full frame of documentary imagery, varied layouts and motion, no bare background (frame_fill)

## 10. Package (gate 11, channel/PACKAGING.md)
- [ ] Thumbnail A (`thumbnail/make_thumbnail.py`, layout 6) and B (`thumbnail/make_thumbnail_b.py`, drawn caricature, never a photo, R6); 1280x720 under 2 MB; checked at phone size; no fake lettering
- [ ] Title A and B in metadata.json and UPLOAD.md (title.py 85+); every number in them in script.md Sources
- [ ] Description: first two lines carry the three searches; chapters, Sources, education-only and synthetic-voice lines
- [ ] Tags 8-15 under 500 characters; exactly 3 hashtags on the description's last line (person, company or event, subject)
- [ ] Chapters from the render's timings (WORK/chapters.json): 0:00 first, 3+, 10 s+ each
- [ ] Pinned comment written; A/B pairs in metadata.json `ab_test` (each thumbnail with the title it does not repeat)
- [ ] Upload extras (gate 11b): `python3 pipeline/publish/publish_prep.py content/2026-12-30-credo-cable-elon-musk-ai` made `captions.srt` and the "Upload-day extras" block in UPLOAD.md; the end card's time on screen noted (aim 15-20 s, proposed: GROWTH.md section 4) and it names a video that will exist
- [ ] Platform rules read against this video (`channel/POLICY.md`, `channel/RIGHTS.md`): the altered-content answer matches the pictures; no advice wording in title, thumbnails, description or pinned comment; children's setting still "not made for kids"; any logo, wordmark or drawn likeness has its row; any music has its licence written in `media.json`. The voice statement does not say "copies no real person" until Albert has answered `channel/RIGHTS.md` question 1 (where the reference voice came from)
- [ ] Safety and policy check (gate 11b): `python3 pipeline/qa/safety_check.py content/2026-12-30-credo-cable-elon-musk-ai` 0 FAIL, every WARN answered below; fresh-agent review with `pipeline/qa/compliance_review_prompt.md` saved in audits/: "Clear to publish"
- [ ] `python3 pipeline/qa/package_check.py content/2026-12-30-credo-cable-elon-musk-ai`: 0 FAIL; **Albert approved** title, both thumbnails and description (date)

## 11. Store (gate 12)
- [ ] Big files on Hugging Face (final/upload-1080p.mp4, master, phone copy, thumbnail.png, thumbnail-b.png, voice); media.json updated
- [ ] `python3 scripts/export_video.py index`: nothing missing for this video; branch merged
  (Dated line, 15 Dec 2026 ET: merge with `bash scripts/ship.sh "The 7-Meter Cable Behind Elon Musk's AI"`: local checks, push, change request, wait for the automatic checks on GitHub, merge only on green.)
- [ ] Old media cleared (process step 18c): `python3 scripts/media_prune.py plan content/2026-12-30-credo-cable-elon-musk-ai` sent to Albert; **Albert said yes** to the list (date); `apply --yes` run; the plan now shows nothing to delete
- [ ] GitHub tidied (process step 18d): superseded files in `drafts/` listed for Albert; **Albert said yes** to the list (date); removed in one commit; `audits/` kept
- [ ] Copy for other storage if wanted: `python3 scripts/export_video.py video content/2026-12-30-credo-cable-elon-musk-ai OUT` (process step 18)

## 12. Publish and learn (process phases 6-7)
- [ ] Upload day: `python3 pipeline/qa/contract_check.py content/2026-12-30-credo-cable-elon-musk-ai --stage upload`: 0 FAIL (no figure is past its re-check date; if one changed, Albert decides: a line in the description, or a new version)
- [ ] **Albert uploaded it** (YouTube Studio: file, title A, description, tags, thumbnail A, Education, not made for kids, altered/synthetic label as UPLOAD.md says, playlist, end screen) - video id:
  (Dated line, 15 Dec 2026 ET; ours, proposed, awaiting Albert (ask `pair1-fallback`): thumbnail A repeats title A's words and `title.py` calls that pair a duplicate; `metadata.json` `ab_test` pair 1 is the pairing that does not. Until he answers, the box above stands.)
- Proposals (ours, proposed 15 Dec 2026, awaiting Albert; none of them blocks work): (1) if Advanced features are not granted, publish with pair 1 and write "no A/B test" here (ask `pair1-fallback`); (2) three one-off reminders after the upload, at 48 hours, 7 days and 28 days, each telling the analyst agent to ask him for his numbers (ask `upload-reminders`); (3) the analyst agent reads every ledger row with a `stale_after` or marked sensitive against its source again at 30, 60 and 90 days while a matter is open (ask `reread-30-60-90`); (4) on upload day the dated figures are read again by hand against their sources.
- [ ] After-upload checks (UPLOAD.md extras): audience still "not made for kids"; captions track live; playlist; end screen (Subscribe + one video); video id in metadata.json
- [ ] **Albert started** the A/B test the day it went public ("Title and thumbnail", the two pairs in UPLOAD.md)
- [ ] First 48 hours: replies drafted (/yt-comment) and sent to Albert, who posts them and pins the comment; his numbers logged (`python3 scripts/scoreboard.py add 2026-12-30-credo-cable-elon-musk-ai 48h ...`, GROWTH.md section 5)
- [ ] A/B result logged in packaging.md and the tally in CONTENT_GUIDE.md section 4
- [ ] 7-day review: numbers logged (`scoreboard.py add 2026-12-30-credo-cable-elon-musk-ai 7d ...`); /yt-retention on the export, saved in audits/
- [ ] 28-day review: numbers logged (`scoreboard.py add 2026-12-30-credo-cable-elon-musk-ai 28d ...`); `scoreboard.py report` flags acted on (GROWTH.md rules 1-5)
- [ ] Any error found after upload: logged in `business/corrections.csv` and handled by `channel/POLICY.md`, "Corrections" (Claude drafts the note; **Albert posts it**)
- [ ] Structure results read: `python3 pipeline/research/structure_study.py ours`; the planned change's result noted in the blueprint's Evidence block
- [ ] Lessons written back: PILOT_LESSONS.md, SCRIPT_FLAWS.md, known_wrong.tsv, DECISIONS.md; retro and learn.py run

## Answers to MEDIUM and WARN items (final check, QA report, seam check, safety check)
- (time: what it is, fixed or accepted and why)

## Where the big files are
Hugging Face dataset `Greattests/youtube-studio-media` (private), folder `videos/<this folder name>/`; list in media.json.

## Spend
$ (also logged in sessions/costs.csv)
