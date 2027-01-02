# Status and checklist: How Anthropic Makes Money (and Spends It)

**Now:** opening (section 4b, gate 9): opening test v1 is filmed (hook only, 69.8 s); next the fresh viewer test on the current script, then the fresh opening review and `pre_albert.py --opening`. **Waiting on:** Claude.
The boxes follow `channel/QUALITY_STANDARD.md` gates and `channel/PRODUCTION_PROCESS.md` steps, in order. Tick a box only
when the check has actually been run; write the date, what was found and the audit file. A box that does not apply, or
an exception Albert accepted: mark it `[~]` and write "n/a" or the exception and why (`[ ]` means still open: the engine,
`python3 scripts/engine.py board`, reads these marks). A box with **Albert** in bold is his: prepare it, ask, add "(asked <date>)" to the box, never tick it. **Albert's word on any box has ONE written form (15 Dec 2026): `**Albert (D Mon YYYY):** "his words"`** (his own words in straight or curly quotes, at least one character, the date as `14 Dec 2026`); only that closes or ticks his box, and `engine.py check` and `contract_check.py` (GATE-4) read exactly it. "Waiting for Albert to say ...", "Albert's yes pending", "Ask Albert for his yes on ..." and "Albert accepted ..." are not his word. The same note parks any box that is waiting for something only he can give (his numbers after an upload).
Who is first to handle each section: `channel/TEAM.md` (`engine.py next` names the agent). Each stage ends with a note in `handoff/`; when a section is finished the showrunner logs it: `python3 scripts/evals.py log 2026-12-30-anthropic "<section>" <agent> rounds=N`.
Dated lines (15 Dec 2026 ET, setup review):
- His word is recorded with `python3 scripts/approve.py record content/2026-12-30-anthropic --box "<text that matches ONE box>" --words "<his exact words>" --source "<where and when he said it>"` (writes the one written form, ticks his box, adds a row to `memory/APPROVALS.md`). `approve.py ask content/2026-12-30-anthropic --box "<box text>" --question "<one question>"` writes the "(asked <date>)" note itself and prints the message to send him.
- "15 Dec 2026" in the paragraph above is 14 Dec 2026 US Eastern (ours, awaiting Albert; `channel/QUALITY_STANDARD.md` section 2, "Dates").
- Read `python3 scripts/state.py show` first and run `python3 scripts/state.py write` at the end of every pass; `state.py check` fails when the generated state files are stale.
- For each review box: `python3 scripts/review.py launch <cold|fact|viewer|pictures|opening> content/2026-12-30-anthropic` builds the reviewer's brief (the reviewer writes its own report), then `python3 scripts/review.py save <kind> content/2026-12-30-anthropic` checks the report and logs the round.
Dated lines (17 Dec 2026 ET, agent audit):
- "prepare it, ask, add "(asked <date>)" to the box" in the paragraph above means: an agent prepares the packet; the main chat runs `approve.py ask`, which writes the mark; no agent writes on his box by hand. When his answer closes an open ask, `approve.py record ... --ask <id>` closes both.
- One owner per section (`channel/TEAM.md`, `tests/test_card_ownership.py`); section 4b is shared: voice-producer (hook lines, hook voice), art-director (`visuals/hook_page.py`), render-engineer (the render, the review, pre-Albert). A box that starts with an agent's name in bold is that agent's.
- The showrunner ticks each box the same turn the work is done, from the stage's `handoff/` note (the evidence); status never lags the work. A cut reaches Albert only through `python3 scripts/deliver.py` (Hugging Face, media.json, pre_albert; it refuses on a FAIL).

(Dated line, 24 Dec 2026 ET; change ops/topic-yes, which puts in force Albert's decisions of 23 Dec 2026 21:30 ET ("yes, you can work on that provision for the first version.") and 23:21 ET ("YES is the answer"). For a video started from 23 Dec 2026, his topic message (a company plus a content type or objective) is his yes to two boxes only: the topic box and the opening approval. When the video is started the showrunner puts the message on record: `python3 scripts/approve.py topic-message content/2026-12-30-anthropic --words "<his message, exactly>" --date "<D Mon YYYY he sent it>" --source "<where and when he sent it>"`. At those two boxes `engine.py next` then prints RECORD; run `python3 scripts/approve.py record-topic content/2026-12-30-anthropic --box topic|opening` and do not `approve.py ask`. `record-topic` refuses while a box above is open, and for the opening without a saved PASS of the fresh opening review. A [~] box counts only with its stated reason it does not apply ("n/a" or the exception and why, written after the box text; a note that the work is waiting or deferred does not count), and no [~] in section 4b counts. The same message for a second video needs `--again "<why>"`. Known limit: the tool cannot prove the words are his (the same trust as `record`), so `engine.py check` and the board list every box ticked this way, with the words and source. He is still sent the outline and the opening, for information (the box before the opening approval). His review of the first full version, the package, the upload, the title at upload, spend above the caps and new content rules stay his. With no topic message on record, ask him as before.)

**Topic message (29 Dec 2026):** "Yes for Anthropic" ; source: chat, 29 Dec 2026 21:19 ET, item 2, answering the topic, the angle and titles A and B; he first named Anthropic at 19:03 ET

## 0. Start
- [x] Branch `video/anthropic` made and pushed (the push is the claim: channel/ENGINE.md section 3) and session started (`bash scripts/session.sh start`); this "Now" line set (process step 1) (30 Dec 2026: pushed 03:34 ET, session file filled)

## 1. Topic and research (gate 1)
- [x] Research gate run (`yt-video-research` skill, `pipeline/research/prevideo.py`): research/research.md filled (demand, winning titles, thumbnails, structure of the winners, our version) - scout, 30 Dec 2026: run 29 Dec (research.md, topics.csv, winners.csv, thumbnails.jpg), prevideo.py with no NO DATA; rivals and thumbnails completed 30 Dec (research.md section 8). Novelty is limited: expect no breakout
- [x] Top 1-2 rival videos watched (Gemini watch tool or transcripts); at least 2 of their gaps fixed by our angle (rule R4) - scout, 30 Dec 2026: seven transcripts read (3 on 29 Dec, 4 on 30 Dec). Two gaps our angle fills: none splits the computer bill into serving customers and building models (c255); none sizes the clouds' cut (c173, c174). The Money Timeline asks nearly our question
- [x] Packaging started (`packaging.md`, channel/PACKAGING.md): rival titles and thumbnails logged; 10 title candidates linted (title.py); title A and B picked; thumbnail A and B words (2-4, the person's name on both, nothing else repeated from the paired title); the three searches the video should win - scout, 30 Dec 2026: 8 rival videos logged, 12 titles linted (A 100, B 100), thumbnails A AMODEI: WHO KEEPS IT? and B AMODEI: CAN CLAUDE PAY? (three choices each; his yes not asked on the words), three searches named. package_check: FAILs left are gate 11 items and the title's $17 B not yet in script.md
- [x] **Albert said yes** to the topic, title A and the angle (date) **Albert (29 Dec 2026):** "Yes for Anthropic" (his topic message; standing decisions of 23 Dec 2026)
- [x] Brief written (brief.md): the one question, the angle, the competitor gap, budget - scout, 30 Dec 2026: question, angle, gap, budget $7.50; his 30 Dec 03:28 ET words on the removed line noted
- [x] Type and blueprint named in brief.md; the blueprint's Evidence block and the rows for this type in `channel/EVIDENCE.md` read (what is proven, what is a guess) - scout, 30 Dec 2026: type A, 1-company-stories v1; Evidence block and EVIDENCE rows 13, 25-29 read: all grade D
- [x] The rival videos studied in step 4 coded into `research/structure/videos.csv` with the codebook (`python3 pipeline/research/structure_study.py add <file>`) - scout, 30 Dec 2026: Boyle, Think School, Bloomberg added (single coder), Casual Finance already there; 33 rows validate. Crayon, Plain Bagel, Money Timeline fall between the breakout and ordinary bands: no group for them
  (Dated line, 15 Dec 2026 ET: the rivals are studied in the research gate, step 2 of `channel/PRODUCTION_PROCESS.md`; step 4 there is the structure step.)
- [x] brief.md (channel/VALUE.md): three "After watching" lines, our own data, our own analysis, two gaps of the top videos - scout, 30 Dec 2026: all four written; contract_check VALUE lines PASS
- [~] Our own data pulled and kept (`python3 pipeline/facts/facts.py ... --out content/2026-12-30-anthropic`; `facts.py check content/2026-12-30-anthropic` passes); `data/SOURCES.md` says it may be shown - source-researcher, 30 Dec 2026: no pull exists. `facts.py company ANT` finds no yearly figures (newly listed, no annual report yet), so every figure is read by hand from the saved prospectus. `facts.py check`: nothing pulled, exit 0. Our own data are 41 sums from sourced rows, all worked out again by `research/own_sums.py` (0 differ). Rights (`data/SOURCES.md`): SEC filings and government records may be shown with credit; interviews and press only as short credited quotes; no market price is used, only the 83 dollar listing price from the filing
- [x] Claims ledger started (`claims.yaml`, on trial; source-researcher): a row for every number, date and quote the outline will use, each with a dated source, primary wherever one exists (channel/TEAM.md section 3) - source-researcher, 30 Dec 2026: 283 rows, 215 primary (76%), 27 press or third-party, 41 our own sums; 0 FAIL in quote_ground, evidence_check and the CLAIMS and COUNTERPARTY checks. Not read: the four states' complaint and court dockets (sites refused us)
- [x] **source-researcher** R14 -> cover all revenue lines, future plans, investments and partnerships (RULES) - 30 Dec 2026: revenue lines c49 to c51, c55, c276; plans c74, c75, c146, c147, c277 to c279; investments in and by it c103, c104, c115, c116, c132, c133, c143, c144, c250, c251, c281, c282; deals and partners c87 to c102, c145, c280, c283. The check still FAILS on the outline: its heading must read exactly "## Money, plans and deals" (story-editor)
- [x] **source-researcher** R27 -> ledger rows for the lead's own dated words (`speaker:`) and the turning points (contract_check, test_story_standard) - 30 Dec 2026: 33 rows of Dario Amodei's own words, Dec 2020 to Nov 2026, each dated with `speaker:`; 24 from a primary page or the publisher's own transcript, 9 marked second-hand or third-party. Turning points: leaving OpenAI c02, first money c05, Senate c13 to c15, 2023 choice c16, c243, c244, Pentagon c247, listing c108, share sales c226, c265, c182

## 2. Story outline (gate 1b)
- [x] outline.md filled in (promise, main question, misconception, chapters that turn, midpoint flip, planted ending) (30 Dec 2026, story-editor: outline.md version 4, handoff/02: promise and main question (section 2), two wrong ideas corrected, 6 chapters each with a Turn line, the flip at 51%, payoff and close planted by the Senate quote c14; its own list in section 12 has two boxes open: the chapter 1 [GAP] on free users (the c234 limit is spoken instead) and a read by a non-Anthropic model, still owed)
- [x] **story-editor** R14 -> cover all revenue lines, future plans, investments and partnerships (RULES) (30 Dec 2026: outline.md section "Money, plans and deals", each item with where it is told or why it is left out; `contract_check.py --stage script` run 30 Dec: R14 PASS)
- [x] **story-editor** R27 -> outline table filled: lead, turning points, the quote at each; `metadata.json` "lead" (contract_check, test_story_standard) (30 Dec 2026: outline.md table "The person the story is told through", 8 turning points each with its dated quote row; `metadata.json` "lead": Dario Amodei; run 30 Dec: `contract_check.py --stage script` STORY PASS (15 quote moments, first at word 151, longest stretch 394 of 2979 words), `tests/test_story_standard.py` 9 passed)
- [x] Structure choices recorded in outline.md and in `metadata.json` (`structure`): the codebook's words, the blueprint version, one planned change (30 Dec 2026: outline.md section 1 and `metadata.json` `structure` read side by side, they agree: A, 1-company-stories.md version 1, big_number, now_then_back, 6 chapters, turn at 51% (`twist_pct`), answer_callback, 16.3 min; the one planned change: the first spoken sentence carries the big number, by 0:03)
- [x] A fresh agent read the outline and named the main question, each chapter's turn and the ending, before any sentence was written (30 Dec 2026: two fresh reads before draft 1, audits/2026-12-30_outline_read_1.md (version 2) and _2.md (version 3); each named the question, every chapter's change and the ending; both said FIX FIRST, and their fixes are versions 3 and 4 (outline.md sections 10 and 10c, all eleven of the second read taken). Version 4 itself was not read again: the script's cold review was the next gate (draft 6, 88, PASS). Both readers were Claude)

## 3. Script (gates 2-3)
- [x] Written from the approved outline; hook: biggest number by 0:10, twist and question by 0:30 (rule R2) - scriptwriter, 30 Dec 2026: draft 1 from outline version 4; 17 billion in the first sentence, the question at about word 65 (about 0:25)
- [~] Fairness on contested claims: the source's own counterpoint and any author conflict of interest disclosed (rule R5) - exception, for the half on the maker's conflict of interest only (30 Dec 2026): Albert, 30 Dec 2026, 03:28 ET, chat, on record in memory/DECISIONS.md and brief.md: "Remove it"; why: his decision for this film only, after we recommended keeping the line; the rule stays for other videos. The other half is done and checked: fact review of draft 11 PASS, 0 REAL (audits/2026-12-30_fact_review_draft11.md); the round-9 fact review lists the missing disclosure as safe-but-noted, "for him and the compliance review" (audits/2026-12-30_fact_review_draft9_r3.md, finding 1): the compliance review at gate 11b still reads it. scriptwriter, 30 Dec 2026: the critics, lawsuits, losses and the three founder sales are spoken, each with its answer. The conflict of interest is NOT disclosed in the film: Albert, 30 Dec 2026, 03:28 ET, about the line "This video is made with Claude, an AI made by Anthropic": "Remove it". His exception to R5 for this film only. Nothing in the script or its picture notes says or suggests that the maker has no link to Anthropic; the AI-illustration and synthetic-voice notes stay
- [x] Channel's own view present ("our arithmetic", "our view"; YouTube inauthentic-content policy); no advice; ends "Educational only. Not investment advice." - scriptwriter, 30 Dec 2026: "by our sum", "we worked out", "our reading"; no advice; closes "for education only, not investment advice"
- [x] `python pipeline/qa/ai_tells.py content/2026-12-30-anthropic/script.md`: R10 FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS and KNOWN-WRONG lists empty; rhythm varied - scriptwriter, 30 Dec 2026: all must-be-empty lists empty; variation 0.48; 2 short self-answered questions left on purpose (audits/2026-12-30_script_draft1_checks.txt)
- [x] Every number, date, name and quote has its Sources line (document, date, figure or exact words; N15); VERIFY items resolved - scriptwriter, 30 Dec 2026: Sources built by drafts/build_sources.py from the ledger and the proposed says; press-only lines named to their outlet in the voice
- [x] Read aloud as one passage; every channel/SCRIPT_FLAWS.md A/B/C entry checked (one storyteller whose sentences lean on each other: F12, V13; one fact once per line: F29) - scriptwriter, 30 Dec 2026: one full read (by eye, no voice) and one pass over A, B and C; fixed: "it" and "he" with two readings, a fee with nothing to point back to, sales said as money received. Draft 2: read again; every line that joins two ledger rows re-read against both. Draft 3: read again after the fixes
- [x] `python3 pipeline/qa/contract_check.py content/2026-12-30-anthropic --stage script` (on trial): 0 FAIL **with `scope: all` in claims.yaml** (every spoken number has a row; each row's value agrees with its words; our own arithmetic worked out again; quotations are the source's words); every warning read: amounts written in words, new names - scriptwriter, 30 Dec 2026: 0 FAIL on a copy with drafts/says_proposed_draft1.yaml applied. On this folder it FAILS until the source-researcher applies that file: this agent may not change claims.yaml. Draft 2, 30 Dec 2026: says applied by the source-researcher; 0 FAIL on this folder; precheck --stage script PASS. Draft 3: 0 FAIL on a copy with drafts/says_proposed_draft3.yaml applied; FAILS on this folder until the source-researcher applies it. Draft 4: 0 FAIL on a copy with drafts/says_proposed_draft4b.yaml applied (four rows left to apply here). 30 Dec 2026, on the frozen draft 11 in this folder (every proposed says applied, `scope: all`): 0 FAIL, 41 WARN; 103 of 103 spoken numbers in the ledger, 32 quotations word for word; warnings read by fact rounds 1 to 11; one is new, SCREEN-CHANGED (hook_page.py and graphics.yaml changed after the draft 11 fact review, handoff/41): the screen text needs a fresh fact read before the opening goes out

## 4. Script cold review (gate 4)
- [x] Fresh agent with `pipeline/qa/cold_review_prompt.md`, saved in audits/: scorecard **85+** and **fact integrity PASS**; every REAL finding fixed; at most 3 rounds, then Albert decides (any departure written here) **Albert (30 Dec 2026):** "1. Yes"
  (Dated line, 15 Dec 2026 ET: the rounds are three SCORED rounds (`memory/DECISIONS.md`, 13 Dec 2026). From the fourth, `review.py launch` refuses without his word in the one written form; a `[~]` with a reason an agent wrote is not that word.)
  (Dated line, 15 Dec 2026 ET (final fixes): every `review.py launch` that prepares a brief counts as a round, saved or not. When the limit is reached the showrunner asks Albert with `python3 scripts/approve.py ask content/2026-12-30-anthropic --box "at most 3 rounds, then Albert decides" --question "<one question>"`. His yes closes this box as it stands and no further round runs; his no allows one more round, then he is asked again. A word typed by hand on this page counts for nothing: it is written only by `approve.py record`.)
  - R11 -> 18 Dec 2026: at most 7 scored rounds, then Albert decides (RULES)
- [x] N11 -> fact_diff.py after every rewrite shows only intended changes; read every changed sentence for new claims in words (contract_check); PILOT_LESSONS 50 (30 Dec 2026, showrunner: draft 11 against draft 9: only the two intended sentences changed, 0 leftover cards; every changed sentence of drafts 4 to 11 listed in handoff/18 to 37 and read by fact rounds 1 to 11)
- [x] Viewer test (`pipeline/qa/value_review_prompt.md`, a fresh agent): each of the three "after watching" lines answered from the script alone; what is ours named; nothing that reads as advice; saved in audits/ (30 Dec 2026, showrunner: PASS on draft 9, audits/2026-12-30_value_review_draft9.md; two sentences changed since; Albert accepted the script as it stands, 30 Dec 20:43 ET)
  (Dated line, 15 Dec 2026 ET: this runs inside gate 4, before the opening test; `pre_albert.py --opening` needs it.)
- [x] **cold-reviewer** R14 -> cover all revenue lines, future plans, investments and partnerships (RULES) (30 Dec 2026: audits/2026-12-30_value_review_draft9.md, line R14: every ledger item left out has a reason in outline.md)
- [x] **cold-reviewer** R27 -> the story is told through the person and you would retell it (contract_check, test_story_standard) (30 Dec 2026: contract_check STORY PASS, 15 quote moments of Dario Amodei; cold review of draft 6 PASS, 88)
- [x] Fresh fact-integrity review of the FINAL draft (after the last rewrite, not only the last scored round), by a fresh agent with `pipeline/qa/fact_review_prompt.md`: PASS, saved in audits/ (30 Dec 2026: PASS, 0 REAL, audits/2026-12-30_fact_review_draft11.md, words and screens)
  (PILOT_LESSONS 72 -> no notes-only edit to script.md before the full render (no check))
  (Held by a check: `pre_albert.py` refuses reviews with a stale script sha; no box needed.)
- [x] **fact-checker** PL21 -> a fact a reviewer fails is re-checked at its source first; say which side was wrong (no check) (added 18 Dec 2026, pre-flight) (30 Dec 2026: each failed fact re-read in its saved source by the source-researcher; the script was wrong each time, not the reviewer; handoff/20 to 33)

## 4b. Opening (hook only; gate 9, Phase 2b of channel/PRODUCTION_PROCESS.md)
- Order (14 Dec 2026): straight after section 4, on the hook alone; sections 5-7 (body lines, pictures, voice) start only after Albert approves the opening, so a note on the opening never makes body work stale.
  (Dated line, 24 Dec 2026 ET, ops/topic-yes: for a video with his topic message on record, his yes on the opening is that message, recorded by `approve.py record-topic` after the opening's checks and fresh review; he is sent the opening for information and body work does not wait for a reply. See `channel/ENGINE.md` section 4.)
- [x] Hook lines prepared (`prep_lines.py`, `say.py --check`; one test line for each new name); `voice/lines.json` hook rows read right (numbers, years, names)
  (30 Dec 2026, voice-producer: prep_lines and say.py --check as in handoff 27; contract_check --stage voice 0 FAIL. The separate names test is still to run (the guard refuses it until the opening is approved): the hook's own names were checked on the picked takes by phoneme model and medium.en: Anthropic, Claude, Amodei ("-day") and Dwarkesh.)
  (1 Jan 2027, voice-producer, draft 16: voice/lines.json hook rows read; `say.py --check` was the scriptwriter's (handoff 76); contract_check --stage voice 0 FAIL, 41 WARN, audits/2027-01-01_contract_check_voice_opening_draft16_round8.txt. Claude heard by medium.en in every take checked.)
- [x] Hook voiced: passages joined (V13, the standard since 19 Dec 2026), four takes picked together, `hook_gaps.json`, `hook_mix.wav` measured at -16 LUFS; `listen_check.py` on the hook: 0 NUMBER?
  (30 Dec 2026, voice-producer: 7 joined passages, 13 sentences, 69.8 s, raw chain; 4 takes each, passage 4 from the one retake of 8; hook_mix -16.2 LUFS, equal to hook.wav (no punches or effects yet); scrap_check PASS; listen_check 0 NUMBER?, 3 soft flags kept (`audits/2026-12-30_listen_hook.md`); close listen 0 missed; voice_check PASS. Monotony report: pace variation 0.075 under its provisional 0.13, 0 flat stretches.)
  (24 Dec 2026 ET: the box above needs no new yes of his: R13 -> joined passages are the standard (RULES))
  (1 Jan 2027, voice-producer, draft 16: the first passage, four sentences, voiced again as one take of 16 (000_02r5); the other five passages kept. 13 sentences, 78.7 s, no speed-up; hook_mix = hook.wav, -16.2 LUFS, no punches or effects. Cloud listen of commit ad82c3a8: 0 NUMBER?, 3 soft flags and 1 close-listen FORM? "Anthropic" at 36 s, all in kept takes (audits/2027-01-01b_listen_hook*.md); scrap PASS; voice_check PASS; join_check WARN pasted-like, as before; monotony report FLAT, 0 flat stretches. Nobody has heard it by ear.)
- [x] `visuals/hook_page.py` built; R1, P26, P27 -> fast montage, number pictures held ~2.5 s (pre_albert); P22, P23, P25 -> charts to scale (chart_complete) - art-director, 1 Jan 2027, opening v13 (what Claude is, shown): 40.0 changes a minute, longest 3.8 s, 11 number holds, tail 1.07 s, -16.1 LUFS, pre_albert --opening PASS on both files (audits/2027-01-01_pre_albert_opening.md); handoff/78
  (30 Dec 2026, render-engineer: built on the real hook timings, 23 pictures, 69.8 s; NUMBER_HOLDS 7 stretches, all 2.5 s+, PASS; text_fit measured on the built hook page, 92 samples, 436 boxes, 0 FAIL; pace 37.8 a minute, longest still stretch 3.8 s. chart_complete NOT JUDGED on a scene film (not a PASS); the charts were looked at on the stills)
- [x] `python pipeline/render/engine/render_video.py content/2026-12-30-anthropic WORK --opening` made `WORK/opening-test.mp4`
  (30 Dec 2026, render-engineer: WORK/anthropic/opening-test.mp4, hook only 69.8 s (body not voiced); frames filmed on Hugging Face (cloud_render.py on the hook page, $0.012 for both takes), joined and checked by render_video --opening; opening_check PASS, -16.2 LUFS)
- [x] Fresh opening review (`python3 scripts/review.py launch opening content/2026-12-30-anthropic`, then `review.py save opening content/2026-12-30-anthropic`): REAL findings fixed [~] overtaken by Albert's word 1 Jan 2027 (not ticked) NOT DONE on film v13: all 7 review rounds were used on earlier versions, so no independent opening review read v13 (its checks, screen facts and pre_albert passed); Albert watched v13 and approved it as it stands on 1 Jan 2027 23:43 ET. Open: whether v13 stands without that review is Albert's decision (rounds limit); he is asked 2 Jan 2027. **Albert (2 Jan 2027):** "Yes"
- [x] `python3 scripts/pre_albert.py content/2026-12-30-anthropic --opening WORK/opening-test.mp4` PASS (fresh files, known-wrong, contract, reviews of the current version, pace, loudness) (1 Jan 2027: PASS on film v13, 79.5 s, before it was sent)
  (31 Dec 2026, render-engineer: opening v2 filmed on Hugging Face, WORK/anthropic/opening-test-v2.mp4; opening_check FAIL on pace only, 4.2 s still from 10.4 s; audits/2026-12-31_opening_v2_checks.md; handoff 48; pre_albert not run)
  (31 Dec 2026, render-engineer: opening v3 filmed on Hugging Face, WORK/anthropic/opening-test-v3.mp4; opening_check PASS (37.0 a minute, longest still 3.8 s, -16.2 LUFS); pre_albert FAIL: VIEWER-TEST and MEDIA (not uploaded); audits/2026-12-31_opening_v3_checks.md; handoff 50)
  (31 Dec 2026, render-engineer: opening v4 filmed on Hugging Face, WORK/anthropic/opening-test-v4.mp4; opening_check PASS (37.8 a minute, longest still 3.8 s, -16.2 LUFS); no text under 1.0 s; pre_albert FAIL; audits/2026-12-31_opening_v4_checks.md; handoff 53)
  (31 Dec 2026, render-engineer: opening v6 filmed on Hugging Face, WORK/anthropic/opening-test-v6.mp4; opening_check PASS (33.5 a minute, longest still 3.8 s, -16.2 LUFS); review 3's 8 REAL gone on the frames; pre_albert FAIL (VIEWER-TEST, MEDIA); audits/2026-12-31_opening_v6_checks.md; handoff 58)
  (31 Dec 2026, render-engineer: opening v8 filmed on Hugging Face, WORK/anthropic/opening-test-v8.mp4; opening_check PASS (37.8 a minute, longest still 3.8 s, -16.2 LUFS); review 5's 2 REAL gone on the frames; stored and listed in media.json; pre_albert FAIL (VIEWER-TEST only); new doubt: drawing fault in the slot picture, 22.5 to 24.6 s; audits/2026-12-31_opening_v8_checks.md; handoff 62)
  (31 Dec 2026, render-engineer: opening v9 filmed on Hugging Face, WORK/anthropic/opening-test-v9.mp4; opening_check PASS (38.4 a minute, longest still 3.9 s, -16.2 LUFS); v8's faults gone on the frames, no REAL seen; stored and listed in media.json; pre_albert FAIL (VIEWER-TEST, STATE); audits/2026-12-31_opening_v9_checks.md; handoff 64)
  (30 Dec 2026, render-engineer: FAIL, one line: VIEWER-TEST, audits/2026-12-30_value_review_draft9.md read script 4dc1a64ff56d, not the current 544645ae1875; audits/2026-12-30_pre_albert_opening.md)
  (Dated line, 15 Dec 2026 ET: `pre_albert.py` also refuses a video file that is not listed in `media.json` with its sha256 and not on Hugging Face.)
- [x] Contact sheet (`WORK/opening-test-contact.jpg`, a still every second) looked at, and the piece listened to once, before it is sent
  (30 Dec 2026, render-engineer: WORK/anthropic/opening-test-contact.jpg looked at, every second; heard by measure only: listen_check 3 soft flags, the same as the voiced hook, close listen 0 missed (audits/2026-12-30_listen_opening_film.md, _listen_close_opening_film.md). Nothing was sent)
- [x] **render-engineer** The outline and the opening sent to him for information, not for approval (when his topic message is on record): name `outline.md` and the opening file in the handoff note; the main chat sends them with `python3 scripts/deliver.py content/2026-12-30-anthropic --file WORK/opening-test.mp4 --name opening-v1-phone.mp4`; tick when sent, no reply is needed (with no topic message: [~] n/a, the approval request carries both) (1 Jan 2027: film v13 sent by the main chat 18:49 ET)
- [x] **Albert approved the opening** (date; his own words only tick this box) **Albert (1 Jan 2027, no):** "Okay, feedback for the Anthropic opening sample they sent me. First of all, the voice isn't very sharp, it sounds a little bit muffly. Second of all, the opening green image of a shop has no relevance. Thirdly, the positioning, the Anthropic, the company behind Claude, which sold 17 billion of it, that's kind of not clearly stated as it could be. It would be better to say that sold $17 billion worth of Claude services or subscriptions or collected fees, Claude usage or whatever would be better. Also, the opening video doesn't really tell the listener or viewer what they're about to gain from this video, essentially, and it doesn't give context about the money that we're trying to position in terms of the 17 billion and how it looks to how much they raised or spent, or also doesn't say how many shares you sold either. So we need to be a bit more sharper and give context in the opening with folks and what people are going to gain." **Albert (1 Jan 2027, no):** "Okay, all four are good so far except the Anthropic one. The way that it mentions Claude, it doesn't explicitly make sense what Claude is. You need to understand that this could be a viewer that's not used AI, does not know anything about Anthropic or what Claude is. So we need to position it, sold XYZ of its AI called Claude, or its software called Claude, or its AI software app called Claude, or something along those lines, just to make it a bit more coherent and clearer. But the rest is all good." **Albert (1 Jan 2027):** "The new Anthropic opening is excellent. Well done."

## 5. Lines (gate 5)
- [x] `python pipeline/voice/prep_lines.py content/2026-12-30-anthropic/script.md content/2026-12-30-anthropic/voice/lines.json`
  (2 Jan 2027, voice-producer: voice/lines.json as rebuilt for draft 16; contract_check --stage voice: LINES PASS, voice/lines.json says what script.md says, 199 lines.)
- [x] `python3 pipeline/qa/contract_check.py content/2026-12-30-anthropic --stage voice` (on trial): 0 FAIL before any voice job is paid for (the lines still say what the script says)
  (2 Jan 2027, voice-producer: 0 FAIL, 42 WARN (names and the screen-changed note), run before the six body voice jobs were launched; each launch printed CONTRACT PASS.)
- [x] `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check content/2026-12-30-anthropic/script.md` read-back reviewed (years, names); numbers read naturally in voice/lines.json (R10)
  (2 Jan 2027, voice-producer: say.py --check read back (years said right); the 199 `say` lines of voice/lines.json read: numbers, years and names written for speech; DATES PASS.)
  (Dated line, 17 Dec 2026 ET, PILOT_LESSONS 76, V14: dates read "the twenty-second of January" in voice/lines.json `say`; `python3 pipeline/qa/contract_check.py content/2026-12-30-anthropic --stage voice` DATES PASS.)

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
- [ ] **art-director** PL39 -> this video's figures and words live only in its own visuals/spec.py, never in the engine's scene kinds (no check) (added 18 Dec 2026, pre-flight)
- [ ] Every named person drawn, labelled beside the right figure, right era and age (P3, P8; rule R6)
- [ ] Each chapter: bridge line in, a late step (`frac` ~0.6) on its last line, its first cards after the cut (`frac` ~0.15)
- [ ] Check stills (`render_video.py --stills`, `stills_prep.py`) of every scene and each chapter break; P20, P21 -> clean cuts (contract_check)
- [ ] Captions, cards, chart labels and sources match the script sentence by sentence (rule R12); on-screen words still match after every script edit
- [ ] `python3 pipeline/qa/contract_check.py content/2026-12-30-anthropic` (on trial): 0 FAIL before the pictures review (one picture entry per paragraph; no step that is never shown; every number drawn is in the script or the ledger; a quote card's words are the source's; the TIMINGS line only warns until the voice exists)
- [ ] Pictures cold review by a fresh agent (`pipeline/qa/visual_review_prompt.md`) saved in audits/; REAL findings fixed and re-shot
  (PILOT_LESSONS 74 -> a render made while his rounds decision is open is written as that fact; the ask stays open (no check))
  (Held by a check: `render_video.py` and `contract_check --stage render` (PICTURES-REVIEW, ROUNDS); `scripts/deliver.py` prints the dated line; the showrunner writes it here.)
- [ ] Seam and hold check (gate 7b, `python pipeline/qa/seam_stills.py WORK`): hold map 0 HIGH, every MEDIUM answered below, seam sheets looked at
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
- [x] V18 -> no scrap of voice at the start or at any join; measured on the sound, not the transcript (test_pipeline_scrap_check)
  (2 Jan 2027, voice-producer, narration v6: scrap_check PASS, 0 scraps or cut words in 89 takes, audits/2027-01-02_v6_scrap_check.md.)
- [ ] One test line voiced for each new name or hard word before the full voice job (process step 8)
- [x] Four takes a line at the R13 settings (`pipeline/voice/launch_job.py`, four seeds); cost logged in sessions/costs.csv
  (2 Jan 2027, voice-producer: 6 takes a passage for the 83 body passages (directed.py launch, six jobs), $0.76, in sessions/costs.csv.)
- [x] Takes picked together (`pick_takes.py`): one performance, small pitch jumps, statements end falling (V6, V7)
  (2 Jan 2027, voice-producer: picked together with directed.pick (body_assemble.py, forced takes in voice/body_force.txt); statement ends measured at the true speech end do not rise on the rows checked. Not heard.)
- [x] **voice-producer** PL41 -> a long take pick runs as PICK_OFFSET halves in parallel, never as one long local job (no check) (added 18 Dec 2026, pre-flight)
  (2 Jan 2027, voice-producer: take analysis ran on a Hugging Face CPU job, job 6b388c3896fdc27e8a67da4f (voice/body_cloud.py), not as a long local job.)
- [ ] Joined-up delivery (V13, R13 addition 14 Dec 2026): passages that belong together voiced in one generation, split by
  word timings; pitch jump and gap at every sentence join measured and listed in audits/; no line says a fact twice (F29)
- [ ] Hook gaps follow the meaning (`voice/hook_gaps.json`); speed-up at most 4% (V8, V9); `assemble.py` with N = HOOK_PARAGRAPHS; -16 LUFS
- [ ] Listen-back (`listen_check.py` on hook and body, saved in audits/); V10, V11, V12 -> 0 NUMBER? lines, every flagged line listened to (no check); flags below the benchmark (49)
  (PILOT_LESSONS 75 -> PROPOSAL, not in force: re-voice UNCLEAR? names and numbers and rushed endings before the render (test_review_1217_loop))
  (17 Dec 2026, agent audit: no box for this line: it is a proposal until Albert says yes.)
  (PILOT_LESSONS 73 -> joined body: fetch, pick_takes.py, assemble_joined.py body; sequence in pipeline/voice/README.md (test_pipeline_voice_tools))
- [x] **voice-producer** PILOT_LESSONS 73 -> joined body assembled into `voice/body_sentences.json` (test_pipeline_voice_tools); no check reads this order, so it is a box
  (2 Jan 2027, voice-producer: voice/body_sentences.json written by voice/body_assemble.py, 186 sentences, 1022.9 s.)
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
- [ ] **voice-producer** PILOT_LESSONS 80 -> every pick folder is on Hugging Face `videos/2026-12-30-anthropic/voice/picks/<name>/` and listed in media.json (no check: i044)
- [ ] Hook punches and effects (`voice/hook_punch.json`, `pipeline/audio/sfx.py` -> `voice/hook_mix.wav`): at most 2-3 slammed phrases; effects sparse, none over serious lines (R13)
- [ ] Seam and hold check run again on pages built from the real voice timings
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/2026-12-30-anthropic` again, now with the voice timings: 0 FAIL and the TIMINGS line passes (the lines, the pictures and the voice still agree before anything is rendered)

## 8. Opening test (gate 9)
- The opening test is section 4b, straight after gate 4 (channel/PRODUCTION_PROCESS.md Phase 2b); nothing is repeated here. Sections 6-7 (body pictures, body voice) start only after Albert approves the opening in 4b.
  (Dated line, 24 Dec 2026 ET, ops/topic-yes: for a video with his topic message on record, his yes on the opening is that message, recorded by `approve.py record-topic` after the opening's checks and fresh review; he is sent the opening for information and body work does not wait for a reply. See `channel/ENGINE.md` section 4.)

## 9. Render and checks (gates 10-10d)
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/2026-12-30-anthropic`: 0 FAIL on the day of the render (nothing changed since the voice: lines, pictures, numbers on screen and timings still agree)
- [ ] Full render (`render_video.py --chunks`, `voice/hook_mix.wav` copied over WORK/voice/hook.wav first)
  (Dated line, 15 Dec 2026 ET: the render now picks the narration itself, `voice/hook_mix.wav` first; nobody copies it by hand.)
  (PILOT_LESSONS 70, 71 -> one render per work folder; stop it with render_video.py --stop WORK (test_pipeline_render_guard))
  (Held by a check: `render_lock.py` and `render_video.py --stop WORK`; hold numbers: `channel/AGENT_STANDARDS.md` section 3a.)
  (Corrected 17 Dec 2026, agent audit: replaces the box's clause "`voice/hook_mix.wav` copied over WORK/voice/hook.wav first": never copy it; the render picks `voice/hook_mix.wav` itself, as the 15 Dec line says.)
- [ ] Frames spot-checked, including 0.5 s either side of every chapter break; sound in sync
- [ ] Final-file check (WORK/final_check.md, copied to audits/): no CRITICAL; every HIGH fixed; each MEDIUM fixed or answered below
- [ ] Watch-and-listen review (gate 10c, optional): run, or n/a
- [ ] **qc-inspector** PL47 -> a watch-and-listen (gate 10c) finding counts only once checked at its time in the cut (no check) (added 18 Dec 2026, pre-flight)
- [ ] QA report (`pipeline/qa/qa_report.py content/2026-12-30-anthropic/audits/<date>_qa_report_<v> ...`): no CRITICAL or HIGH; every MEDIUM answered; sent to Albert with the video
- [ ] (on trial) Review pack made (`python3 pipeline/qa/review_pack.py content/2026-12-30-anthropic <phone copy>`) and sent with the cut: the riskiest moments in about three minutes, an addition to the full watch below, never in its place
- [ ] `python3 scripts/pre_albert.py content/2026-12-30-anthropic --render WORK/final.mp4` PASS (fresh files, known-wrong, contract, reviews of the current version, pace 15+, loudness), then stills looked at and the cut listened to, BEFORE it is sent to Albert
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
- [x] **scriptwriter** PILOT_LESSONS 93 -> every figure names its period when chapters share a business (no check) - scriptwriter, 30 Dec 2026: each figure names its quarter, year or nine months
- [ ] **scriptwriter** PILOT_LESSONS 94 -> every plain-word gloss has a ledger row and source (no check)
- [x] **scriptwriter** PILOT_LESSONS 95 -> the Sources section is rebuilt with every draft (no check) - scriptwriter, 30 Dec 2026: rebuilt with draft 1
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
- [x] **scriptwriter** R16 -> every financial number followed by what it means and why it matters (ai_tells lists it, the reader judges) - scriptwriter, 30 Dec 2026: the money figures carry a plain meaning in the voice or a MEANS line in the note; number_meaning.py still lists some by pattern, for the reader to judge
- [ ] **art-director** R17 -> full frame of documentary imagery, varied layouts and motion, no bare background (frame_fill)

## 10. Package (gate 11, channel/PACKAGING.md)
- [ ] Thumbnail A (`thumbnail/make_thumbnail.py`, layout 6) and B (`thumbnail/make_thumbnail_b.py`, drawn caricature, never a photo, R6); 1280x720 under 2 MB; checked at phone size; no fake lettering
- [ ] Title A and B in metadata.json and UPLOAD.md (title.py 85+); every number in them in script.md Sources
- [ ] Description: first two lines carry the three searches; chapters, Sources, education-only and synthetic-voice lines
- [ ] Tags 8-15 under 500 characters; exactly 3 hashtags on the description's last line (person, company or event, subject)
- [ ] Chapters from the render's timings (WORK/chapters.json): 0:00 first, 3+, 10 s+ each
- [ ] Pinned comment written; A/B pairs in metadata.json `ab_test` (each thumbnail with the title it does not repeat)
- [ ] Upload extras (gate 11b): `python3 pipeline/publish/publish_prep.py content/2026-12-30-anthropic` made `captions.srt` and the "Upload-day extras" block in UPLOAD.md; the end card's time on screen noted (aim 15-20 s, proposed: GROWTH.md section 4) and it names a video that will exist
- [ ] Platform rules read against this video (`channel/POLICY.md`, `channel/RIGHTS.md`): the altered-content answer matches the pictures; no advice wording in title, thumbnails, description or pinned comment; children's setting still "not made for kids"; any logo, wordmark or drawn likeness has its row; any music has its licence written in `media.json`. The voice statement does not say "copies no real person" until Albert has answered `channel/RIGHTS.md` question 1 (where the reference voice came from)
- [ ] Safety and policy check (gate 11b): `python3 pipeline/qa/safety_check.py content/2026-12-30-anthropic` 0 FAIL, every WARN answered below; fresh-agent review with `pipeline/qa/compliance_review_prompt.md` saved in audits/: "Clear to publish"
- [ ] `python3 pipeline/qa/package_check.py content/2026-12-30-anthropic`: 0 FAIL; **Albert approved** title, both thumbnails and description (date) **Albert (30 Dec 2026, no):** "3. No need thumbnail to match video images and style (same as spcx video style)"

## 11. Store (gate 12)
- [ ] Big files on Hugging Face (final/upload-1080p.mp4, master, phone copy, thumbnail.png, thumbnail-b.png, voice); media.json updated
- [ ] `python3 scripts/export_video.py index`: nothing missing for this video; branch merged
  (Dated line, 15 Dec 2026 ET: merge with `bash scripts/ship.sh "How Anthropic Makes Money (and Spends It)"`: local checks, push, change request, wait for the automatic checks on GitHub, merge only on green.)
- [ ] Old media cleared (process step 18c): `python3 scripts/media_prune.py plan content/2026-12-30-anthropic` sent to Albert; **Albert said yes** to the list (date); `apply --yes` run; the plan now shows nothing to delete
- [ ] GitHub tidied (process step 18d): superseded files in `drafts/` listed for Albert; **Albert said yes** to the list (date); removed in one commit; `audits/` kept
- [ ] Copy for other storage if wanted: `python3 scripts/export_video.py video content/2026-12-30-anthropic OUT` (process step 18)

## 12. Publish and learn (process phases 6-7)
- [ ] Upload day: `python3 pipeline/qa/contract_check.py content/2026-12-30-anthropic --stage upload`: 0 FAIL (no figure is past its re-check date; if one changed, Albert decides: a line in the description, or a new version)
- [ ] **Albert uploaded it** (YouTube Studio: file, title A, description, tags, thumbnail A, Education, not made for kids, altered/synthetic label as UPLOAD.md says, playlist, end screen) - video id:
  (Dated line, 15 Dec 2026 ET; ours, proposed, awaiting Albert (ask `pair1-fallback`): thumbnail A repeats title A's words and `title.py` calls that pair a duplicate; `metadata.json` `ab_test` pair 1 is the pairing that does not. Until he answers, the box above stands.)
- Proposals (ours, proposed 15 Dec 2026, awaiting Albert; none of them blocks work): (1) if Advanced features are not granted, publish with pair 1 and write "no A/B test" here (ask `pair1-fallback`); (2) three one-off reminders after the upload, at 48 hours, 7 days and 28 days, each telling the analyst agent to ask him for his numbers (ask `upload-reminders`); (3) the analyst agent reads every ledger row with a `stale_after` or marked sensitive against its source again at 30, 60 and 90 days while a matter is open (ask `reread-30-60-90`); (4) on upload day the dated figures are read again by hand against their sources.
- [ ] After-upload checks (UPLOAD.md extras): audience still "not made for kids"; captions track live; playlist; end screen (Subscribe + one video); video id in metadata.json
- [ ] **Albert started** the A/B test the day it went public ("Title and thumbnail", the two pairs in UPLOAD.md)
- [ ] First 48 hours: replies drafted (/yt-comment) and sent to Albert, who posts them and pins the comment; his numbers logged (`python3 scripts/scoreboard.py add 2026-12-30-anthropic 48h ...`, GROWTH.md section 5)
- [ ] A/B result logged in packaging.md and the tally in CONTENT_GUIDE.md section 4
- [ ] 7-day review: numbers logged (`scoreboard.py add 2026-12-30-anthropic 7d ...`); /yt-retention on the export, saved in audits/
- [ ] 28-day review: numbers logged (`scoreboard.py add 2026-12-30-anthropic 28d ...`); `scoreboard.py report` flags acted on (GROWTH.md rules 1-5)
- [ ] Any error found after upload: logged in `business/corrections.csv` and handled by `channel/POLICY.md`, "Corrections" (Claude drafts the note; **Albert posts it**)
- [ ] Structure results read: `python3 pipeline/research/structure_study.py ours`; the planned change's result noted in the blueprint's Evidence block
- [ ] Lessons written back: PILOT_LESSONS.md, SCRIPT_FLAWS.md, known_wrong.tsv, DECISIONS.md; retro and learn.py run

## Answers to MEDIUM and WARN items (final check, QA report, seam check, safety check)
- (time: what it is, fixed or accepted and why)

## Where the big files are
Hugging Face dataset `Greattests/youtube-studio-media` (private), folder `videos/<this folder name>/`; list in media.json.

## Spend
$ (also logged in sessions/costs.csv)
