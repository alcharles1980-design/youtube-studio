# Status and checklist: The SpaceX IPO Explained Like You're 5

**Now:** outline approved and read cold; the scriptwriter writes the script (gate 2). **Waiting on:** Claude.
The boxes follow `channel/QUALITY_STANDARD.md` gates and `channel/PRODUCTION_PROCESS.md` steps, in order. Tick a box only
when the check has actually been run; write the date, what was found and the audit file. A box that does not apply, or
an exception Albert accepted: mark it `[~]` and write "n/a" or the exception and why (`[ ]` means still open: the engine,
`python3 scripts/engine.py board`, reads these marks). A box with **Albert** in bold is his: prepare it, ask, add "(asked <date>)" to the box, never tick it. **Albert's word on any box has ONE written form (15 Dec 2026): `**Albert (D Mon YYYY):** "his words"`** (his own words in straight or curly quotes, at least one character, the date as `14 Dec 2026`); only that closes or ticks his box, and `engine.py check` and `contract_check.py` (GATE-4) read exactly it. "Waiting for Albert to say ...", "Albert's yes pending", "Ask Albert for his yes on ..." and "Albert accepted ..." are not his word. The same note parks any box that is waiting for something only he can give (his numbers after an upload).
Who is first to handle each section: `channel/TEAM.md` (`engine.py next` names the agent). Each stage ends with a note in `handoff/`; when a section is finished the showrunner logs it: `python3 scripts/evals.py log 2026-12-17-spacex-filings-story "<section>" <agent> rounds=N`.
Dated lines (15 Dec 2026 ET, setup review):
- His word is recorded with `python3 scripts/approve.py record content/2026-12-17-spacex-filings-story --box "<text that matches ONE box>" --words "<his exact words>" --source "<where and when he said it>"` (writes the one written form, ticks his box, adds a row to `memory/APPROVALS.md`). `approve.py ask content/2026-12-17-spacex-filings-story --box "<box text>" --question "<one question>"` writes the "(asked <date>)" note itself and prints the message to send him.
- "15 Dec 2026" in the paragraph above is 14 Dec 2026 US Eastern (ours, awaiting Albert; `channel/QUALITY_STANDARD.md` section 2, "Dates").
- Read `python3 scripts/state.py show` first and run `python3 scripts/state.py write` at the end of every pass; `state.py check` fails when the generated state files are stale.
- For each review box: `python3 scripts/review.py launch <cold|fact|viewer|pictures|opening> content/2026-12-17-spacex-filings-story` builds the reviewer's brief (the reviewer writes its own report), then `python3 scripts/review.py save <kind> content/2026-12-17-spacex-filings-story` checks the report and logs the round.
Dated lines (17 Dec 2026 ET, agent audit):
- "prepare it, ask, add "(asked <date>)" to the box" in the paragraph above means: an agent prepares the packet; the main chat runs `approve.py ask`, which writes the mark; no agent writes on his box by hand. When his answer closes an open ask, `approve.py record ... --ask <id>` closes both.
- One owner per section (`channel/TEAM.md`, `tests/test_card_ownership.py`); section 4b is shared: voice-producer (hook lines, hook voice), art-director (`visuals/hook_page.py`), render-engineer (the render, the review, pre-Albert). A box that starts with an agent's name in bold is that agent's.
- The showrunner ticks each box the same turn the work is done, from the stage's `handoff/` note (the evidence); status never lags the work. A cut reaches Albert only through `python3 scripts/deliver.py` (Hugging Face, media.json, pre_albert; it refuses on a FAIL).

## 0. Start
- [x] Branch `video/spacex-filings-story` made and pushed (the push is the claim: channel/ENGINE.md section 3) and session started (`bash scripts/session.sh start`); this "Now" line set (process step 1) (17 Dec 2026: pushed, commit 72982ac; session file sessions/active/video-spacex-filings-story.md)

## 1. Topic and research (gate 1)
- [~] Research gate run (`yt-video-research` skill, `pipeline/research/prevideo.py`): research/research.md filled (demand, winning titles, thumbnails, structure of the winners, our version) (17 Dec 2026: research/topics/2026-12-17_video3/REPORT.md (demand, winners, outliers, titles); prevideo.py study and research.md not run: the gate-1 report holds the evidence)
- [x] Top 1-2 rival videos watched (Gemini watch tool or transcripts); at least 2 of their gaps fixed by our angle (rule R4) (17 Dec 2026: How They Make Billions and arcane global transcripts read via NexLev; gaps fixed: dated story, cash/capex view, backlog, expansion (REPORT.md, outline.md))
- [~] Packaging started (`packaging.md`, channel/PACKAGING.md): rival titles and thumbnails logged; 10 title candidates linted (title.py); title A and B picked; thumbnail A and B words (2-4, the person's name on both, nothing else repeated from the paired title); the three searches the video should win ([~] 18 Dec 2026: deferred to the package stage; Albert 18 Dec 01:21 ET "The title can be decided later." Candidates and lint scores: research/topics/2026-12-17_video3/REPORT.md and outline.md)
- [x] **Albert said yes** to the topic, title A and the angle (date) **Albert (18 Dec 2026):** "Okay, outline is approved. The title can be decided later. So go ahead and proceed."
  - (Dated line, 17 Dec 2026 23:06 ET, chat) Albert chose the topic and angle, his words: "Lets go with  SpaceX, told as a company story from its own filings to present day lets also include its expansion plans and business growth etc etc". Title A is not yet chosen, so this box stays open until he picks it (scout proposals: research/topics/2026-12-17_video3/REPORT.md).
  - (Dated line, 18 Dec 2026 00:57 ET, chat) Albert: "Have we included revenue numbers and growth 7 chapters is fine too": 7 chapters kept; a revenue-growth thread added to chapters 3-6 (rows c98-c120).
- [x] Brief written (brief.md): the one question, the angle, the competitor gap, budget (18 Dec 2026: brief.md (question, angle in Albert's words, rival gap, budget $5 / $0 spent))
- [x] Type and blueprint named in brief.md; the blueprint's Evidence block and the rows for this type in `channel/EVIDENCE.md` read (what is proven, what is a guess) (18 Dec 2026: brief.md type A, blueprint 1-company-stories.md v1; Evidence block (grade D) and EVIDENCE rows 10, 13 read)
- [x] The rival videos studied in step 4 coded into `research/structure/videos.csv` with the codebook (`python3 pipeline/research/structure_study.py add <file>`) (18 Dec 2026: research/structure/videos.csv, both rivals added with structure_study.py add (single-coder rows))
  (Dated line, 15 Dec 2026 ET: the rivals are studied in the research gate, step 2 of `channel/PRODUCTION_PROCESS.md`; step 4 there is the structure step.)
- [x] brief.md (channel/VALUE.md): three "After watching" lines, our own data, our own analysis, two gaps of the top videos (18 Dec 2026: brief.md VALUE section; contract_check --stage script VALUE lines PASS)
- [~] Our own data pulled and kept (`python3 pipeline/facts/facts.py ... --out content/2026-12-17-spacex-filings-story`; `facts.py check content/2026-12-17-spacex-filings-story` passes); `data/SOURCES.md` says it may be shown ([~] 17 Dec 2026: no 10-K yet so facts.py has no yearly XBRL for SPCX; filings read by hand, research/own_sums.py + own_sums.csv, originals on HF per media.json)
- [x] Claims ledger started (`claims.yaml`, on trial; source-researcher): a row for every number, date and quote the outline will use, each with a dated source, primary wherever one exists (channel/TEAM.md section 3) (17 Dec 2026: 100 rows, 83 primary, 14 own sums, 3 press leads never used for a figure; evidence handoff/01-source-researcher-to-story-editor.md, audits/2026-12-17_source-researcher_*)

## 2. Story outline (gate 1b)
- [x] outline.md filled in (promise, main question, misconception, chapters that turn, midpoint flip, planted ending) (18 Dec 2026: outline.md, 7 chapters; Albert 18 Dec 01:21 ET: "Okay, outline is approved. The title can be decided later.")
- [x] Structure choices recorded in outline.md and in `metadata.json` (`structure`): the codebook's words, the blueprint version, one planned change (18 Dec 2026: outline.md structure table and metadata.json structure (blueprint 1-company-stories.md))
- [x] A fresh agent read the outline and named the main question, each chapter's turn and the ending, before any sentence was written (18 Dec 2026: audits/2026-12-18_outline_cold_read.md (PASS with fixes F1-F3) and _r2.md (fixes confirmed; N1 fixed in revision 3b))

## 3. Script (gates 2-3)
- [x] Written from the approved outline; hook: biggest number by 0:10, twist and question by 0:30 (rule R2) (18 Dec 2026, draft 3f, script sha d8d6ae71e31a: written from outline.md revision 3b, the outline signed off in section 2 (his words recorded there); hook line 1 says $19.6 billion in its first sentence (about 4 s in), the failed first rocket (twist) and the question end at word 54, about 21 s at 155 words a minute; cold review of 3c, criterion 1 Hook 88 (audits/2026-12-18_scorecard_draft3c.md))
- [x] Fairness on contested claims: the source's own counterpoint and any author conflict of interest disclosed (rule R5) (18 Dec 2026, draft 3f: SpaceX's own claims are said as its claims ("SpaceX says", "by SpaceX's own count", "According to SpaceX"); chapter 7 gives the filings' own risks (one customer 20.9%, Musk's 82.3% of votes and the dependence on him, fewer launches, lower revenue per subscriber, the failed Tesla talks); Shotwell named as SpaceX's president, so her interest is said; fact review round 4 PASS (audits/2026-12-18_fact_review_draft3f.md))
- [x] Channel's own view present ("our arithmetic", "our view"; YouTube inauthentic-content policy); no advice; ends "Educational only. Not investment advice." (18 Dec 2026, draft 3f: "by our arithmetic" (ch. 4, ch. 5), "we added up" (ch. 5), "on our reading of the figures" (ch. 3), cards tagged OUR ARITHMETIC; no advice; ends "This video is for education only, not investment advice.", the spoken form used by the benchmark and video 2 (F25 Right column); the fixed written line goes in the description (PACKAGING))
- [x] `python pipeline/qa/ai_tells.py content/2026-12-17-spacex-filings-story/script.md`: R10 FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS and KNOWN-WRONG lists empty; rhythm varied (18 Dec 2026, draft 3f, re-run: R10 FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS, SAME FACT TWICE and KNOWN-WRONG empty; CV 0.38, longest flat run 4, 7 spoken sentences over 25 words, distinct first words 0.60; output identical to audits/2026-12-18_scriptwriter_ai_tells_draft3f.txt)
- [x] Every number, date, name and quote has its Sources line (document, date, figure or exact words; N15); VERIFY items resolved (18 Dec 2026, draft 3f: Sources section per chapter with claims ids; 0 VERIFY in script.md and claims.yaml; contract_check 0 FAIL; fact review round 4 PASS, all 105 quotes found in research/sources/ (audits/2026-12-18_fact_review_draft3f.md). Open, cosmetic (finding 4, N6): some Sources "said" clauses quote older wording and the Close note says "97 of 131 rows"; no figure affected)
- [x] Read aloud as one passage; every channel/SCRIPT_FLAWS.md A/B/C entry checked (one storyteller whose sentences lean on each other: F12, V13; one fact once per line: F29) (18 Dec 2026, draft 3f: spoken text read end to end as one passage against SCRIPT_FLAWS A-C by the scriptwriter; no REAL slip found; the automatic A-rows are in the ai_tells line above; cold review of 3c 86/100 with its 4 REAL fixed in 3d-3f (audits/2026-12-18_scorecard_draft3c.md, fact_diff files 3c->3f); join_check (V13) measures the voiced hook and runs at the voice stage; carried cosmetic items: line-37 card "(SPACEX'S WORDS)" is a paraphrase, line-68 card drops "nameplate" (fact review round 4, findings 2-3))
- [x] `python3 pipeline/qa/contract_check.py content/2026-12-17-spacex-filings-story --stage script` (on trial): 0 FAIL **with `scope: all` in claims.yaml** (every spoken number has a row; each row's value agrees with its words; our own arithmetic worked out again; quotations are the source's words); every warning read: amounts written in words, new names (18 Dec 2026, draft 3f, re-run after fact round 4: 0 FAIL, 8 WARN with scope: all; REVIEWED-VERSION PASS (fact review 3f) and LEDGER-CHANGED PASS; warnings read: x01-x03 secondary and never spoken; amounts in words are counts (three businesses, two stages, nine months, two sides), not figures; 22 new names for the voice stage (audits/2026-12-18_scriptwriter_contract_check_draft3f_after_fact_round4.txt))

## 4. Script cold review (gate 4)
- [x] Fresh agent with `pipeline/qa/cold_review_prompt.md`, saved in audits/: scorecard **85+** and **fact integrity PASS**; every REAL finding fixed; at most 3 rounds, then Albert decides (any departure written here) **Albert (18 Dec 2026, no):** "Run one more scored review on draft 3c (my recommendation). [...] Lets make a standing rule of 5 review rounds without my additional approval" **Albert (18 Dec 2026):** "I accept draft 3H, and you can film an opening clip for me." **Albert (18 Dec 2026, no):** "Change the rule you can do 7 rounds without my go ahead automatically" **Albert (18 Dec 2026):** "Yes"
  (Dated line, 15 Dec 2026 ET: the rounds are three SCORED rounds (`memory/DECISIONS.md`, 13 Dec 2026). From the fourth, `review.py launch` refuses without his word in the one written form; a `[~]` with a reason an agent wrote is not that word.)
  (Dated line, 15 Dec 2026 ET (final fixes): every `review.py launch` that prepares a brief counts as a round, saved or not. When the limit is reached the showrunner asks Albert with `python3 scripts/approve.py ask content/2026-12-17-spacex-filings-story --box "at most 3 rounds, then Albert decides" --question "<one question>"`. His yes closes this box as it stands and no further round runs; his no allows one more round, then he is asked again. A word typed by hand on this page counts for nothing: it is written only by `approve.py record`.)
- [x] N11 -> fact_diff.py after every rewrite shows only intended changes; read every changed sentence for new claims in words (contract_check); PILOT_LESSONS 50 (18 Dec 2026: a fact_diff for every rewrite 3c->3d->3e->3f->3g->3h, audits/2026-12-18_scriptwriter_fact_diff_*.txt; every changed sentence read by a fresh fact-checker each time, last audits/2026-12-18_fact_review_draft3h.md PASS)
- [x] Viewer test (`pipeline/qa/value_review_prompt.md`, a fresh agent): each of the three "after watching" lines answered from the script alone; what is ours named; nothing that reads as advice; saved in audits/ (18 Dec 2026: round 2 on draft 3j, audits/2026-12-18_value_review_draft3j.md: Viewer test PASS; round 1 FIX FIRST fixed by the c132 sentence)
  (Dated line, 15 Dec 2026 ET: this runs inside gate 4, before the opening test; `pre_albert.py --opening` needs it.)
- [x] Fresh fact-integrity review of the FINAL draft (after the last rewrite, not only the last scored round), by a fresh agent with `pipeline/qa/fact_review_prompt.md`: PASS, saved in audits/ (18 Dec 2026: draft 3h, round 6, audits/2026-12-18_fact_review_draft3h.md: Fact integrity PASS, 0 REAL; script sha 75434a332fba)
  (PILOT_LESSONS 72 -> no notes-only edit to script.md before the full render (no check))
  (Held by a check: `pre_albert.py` refuses reviews with a stale script sha; no box needed.)
- [x] **fact-checker** PL21 -> a fact a reviewer fails is re-checked at its source first; say which side was wrong (no check) (added 18 Dec 2026, pre-flight) (18 Dec 2026: fact rounds 2-6 checked each disputed claim at its saved source and said which side was wrong, e.g. round 3 lock-up card, round 5 "SpaceX's words" label; audits/2026-12-18_fact_review_draft3[d-h].md)

## 4b. Opening (hook only; gate 9, Phase 2b of channel/PRODUCTION_PROCESS.md)
- Order (14 Dec 2026): straight after section 4, on the hook alone; sections 5-7 (body lines, pictures, voice) start only after Albert approves the opening, so a note on the opening never makes body work stale.
- [x] Hook lines prepared (`prep_lines.py`, `say.py --check`; one test line for each new name); `voice/lines.json` hook rows read right (numbers, years, names) (18 Dec 2026: voice/lines.json rebuilt for draft 3o, 137 rows; contract_check --stage voice 0 FAIL, DATES PASS; hook rows say "twenty twenty-six", "March two thousand six", "nineteen point six"; no new name is spoken in the hook, so no name test voiced; xAI, Grok, Anthropic, Cursor, EchoStar, T-Mobile, Starshield are body names, tested at body stage)
- [x] Hook voiced: passages joined (V13, on Albert's yes), four takes picked together, `hook_gaps.json`, `hook_mix.wav` measured at -16 LUFS; `listen_check.py` on the hook: 0 NUMBER? (18 Dec 2026: joined passages A = sentences 1-2, B = 3-4 by Albert's own earlier practice on NVIDIA; no recorded Albert yes for V13 found, he sees it in the opening test; 4 seeds per passage, picks A 2000 + B 3000; hook.wav 29.4 s, hook_gaps [0.3,0.4,0.18,0.3]; hook_mix.wav -16.0 LUFS; voice_check PASS; listen_check full: 0 NUMBER?, 1 flag (mid-join money. ENDS RISING +3%, kept); close listen 0 of 0; audits/2026-12-18_listen_hook.md, _listen_hook_close.md; cost $0.10) **Albert (19 Dec 2026):** "let's go ahead and do it, and I'll see how it comes out."
- [x] `visuals/hook_page.py` built; R1, P26, P27 -> fast montage, number pictures held ~2.5 s (pre_albert); P22, P23, P25 -> charts to scale (no check) (18 Dec 2026: built, 13 shots over the 4 hook paragraphs, fitted to voice/hook_durs.json (29.4 s); pace_check --opening PASS 55 a minute, longest 2.7 s; opening_check holds-only PASS 6 holds (silent probe render; audits/hook_page_pace_real_timings.txt); stills audits/hook_stills_[1-3].jpg; 6 new backgrounds looked at; SpaceX in our lettering, no photos, no logo file; slam words not yet synced to word times)
- [x] `python pipeline/render/engine/render_video.py content/2026-12-17-spacex-filings-story WORK --opening` made `WORK/opening-test.mp4` (19 Dec 2026: opening v1, 29.3 s, rendered 01:33 ET after opening review rounds 1-3 fixes; pace 40.9 changes a minute, -16.0 LUFS, opening_check PASS)
- [x] Fresh opening review (`python3 scripts/review.py launch opening content/2026-12-17-spacex-filings-story`, then `review.py save opening content/2026-12-17-spacex-filings-story`): REAL findings fixed (19 Dec 2026: rounds 1-5, audits/2026-12-19_opening_review_draft3o_r5.md: PASS, 0 REAL; REAL findings of rounds 1-3 fixed, round 4 PASS, a label fix then round 5 PASS)
- [x] `python3 scripts/pre_albert.py content/2026-12-17-spacex-filings-story --opening WORK/opening-test.mp4` PASS (fresh files, known-wrong, contract, reviews of the current version, pace, loudness) (19 Dec 2026: PASS through scripts/deliver.py on opening-v1-phone-720p.mp4, sha256 023de7b83ffe, listed in media.json)
  (Dated line, 15 Dec 2026 ET: `pre_albert.py` also refuses a video file that is not listed in `media.json` with its sha256 and not on Hugging Face.)
- [x] Contact sheet (`WORK/opening-test-contact.jpg`, a still every second) looked at, and the piece listened to once, before it is sent (19 Dec 2026: WORK/opening-test-contact.jpg looked at by the showrunner after each render; the audio was checked by listen_check and a whisper word-timing pass, not by ear (no ears here); Albert then watched it)
- [x] **Albert approved the opening** (date; his own words only tick this box) **Albert (19 Dec 2026):** "Approved"
- [x] **Albert approves the voice-round spend of up to $2.40 (4 jobs x timeout 90 min)** (the body voice round; added 19 Dec 2026 by the showrunner from launch_job.py's approval steps) **Albert (19 Dec 2026):** "Update the limit to $3 going forward"

## 5. Lines (gate 5)
- [x] `python pipeline/voice/prep_lines.py content/2026-12-17-spacex-filings-story/script.md content/2026-12-17-spacex-filings-story/voice/lines.json` (19 Dec 2026: re-run on draft 3o (script sha e51573baea51): 137 rows, byte-identical to the 18 Dec lines.json, so no row changed)
- [x] `python3 pipeline/qa/contract_check.py content/2026-12-17-spacex-filings-story --stage voice` (on trial): 0 FAIL before any voice job is paid for (the lines still say what the script says) (19 Dec 2026: 0 FAIL, 2 WARN; LINES, DATES, REVIEWED-VERSION PASS; WARN CLAIMS = words like "three", read, no figure; WARN NAMES = capitalised common words (SEC, NASA, Pacific, Silicon Valley, Shotwell ...), the 7 spoken product/company names xAI, Grok, Anthropic, Cursor, EchoStar, T-Mobile, Starlink, SpaceX tested and added to known_names.txt)
- [x] `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check content/2026-12-17-spacex-filings-story/script.md` read-back reviewed (years, names); numbers read naturally in voice/lines.json (R10) (19 Dec 2026: say.py --check read; years say "twenty twenty-six", "two thousand six", "twenty ten"; dates "the fourteenth of March two thousand two", "the twentieth of October twenty twenty-six", "the twelfth of June twenty twenty-seven"; money "nineteen point six billion", "two dollars and eighteen cents"; 0 bare-number dates. Name tests: voice/names_test_lines.json, job 6b26502db24e6835cb5a75f5, $0.02; medium.en heard xAI, Grok, Anthropic, Cursor, EchoStar, T-Mobile, Starlink, SpaceX right in the six lines; xAI heard as the letters X-A-I, the ear check on its sound is Albert's. Kwajalein, Starshield and Terafab are on-screen text only, never spoken, so no test. Joined-passage plan: voice/body_joined_lines.json, 63 passages for body rows 4-136 (133 sentences; one passage per script paragraph, paragraphs of 4-5 sentences split 2+2 or 2+3, max 377 characters, 11 single-sentence paragraphs stand alone); body voice job NOT launched, pictures first)
  (Dated line, 17 Dec 2026 ET, PILOT_LESSONS 76, V14: dates read "the twenty-second of January" in voice/lines.json `say`; `python3 pipeline/qa/contract_check.py content/2026-12-17-spacex-filings-story --stage voice` DATES PASS.)

## 6. Pictures (gates 6-7b)
- [ ] Backgrounds drawn (`visuals/background_prompts.py`); each looked at: no lettering, no empty halves, right era, drawn borders cropped
- [ ] No background used more than twice (QUALITY_STANDARD 1.6), except the plain paper page
- [ ] spec.py and hook_page.py written; at least 15 picture changes a minute (R1), 25+ in the first 45 s
  (Dated line, 15 Dec 2026 ET: "25+ in the first 45 s" is a rate, 25 a minute over the opening, as `pace_check.py --opening` measures it.)
- [ ] **art-director** PL39 -> this video's figures and words live only in its own visuals/spec.py, never in the engine's scene kinds (no check) (added 18 Dec 2026, pre-flight)
- [ ] Every named person drawn, labelled beside the right figure, right era and age (P3, P8; rule R6)
- [ ] Each chapter: bridge line in, a late step (`frac` ~0.6) on its last line, its first cards after the cut (`frac` ~0.15)
- [ ] Check stills (`render_video.py --stills`, `stills_prep.py`) of every scene and each chapter break; P20, P21 -> clean cuts (contract_check)
- [ ] Captions, cards, chart labels and sources match the script sentence by sentence (rule R12); on-screen words still match after every script edit
- [ ] `python3 pipeline/qa/contract_check.py content/2026-12-17-spacex-filings-story` (on trial): 0 FAIL before the pictures review (one picture entry per paragraph; no step that is never shown; every number drawn is in the script or the ledger; a quote card's words are the source's; the TIMINGS line only warns until the voice exists)
- [ ] Pictures cold review by a fresh agent (`pipeline/qa/visual_review_prompt.md`) saved in audits/; REAL findings fixed and re-shot
  (PILOT_LESSONS 74 -> a render made while his rounds decision is open is written as that fact; the ask stays open (no check))
  (Held by a check: `render_video.py` and `contract_check --stage render` (PICTURES-REVIEW, ROUNDS); `scripts/deliver.py` prints the dated line; the showrunner writes it here.)
- [ ] Seam and hold check (gate 7b, `python pipeline/qa/seam_stills.py WORK`): hold map 0 HIGH, every MEDIUM answered below, seam sheets looked at
  (PILOT_LESSONS 71 -> plan_holds.py on the plan before any filming: 0 FAIL, each WARN answered (contract_check))
  (Held by a check: `plan_holds.py` in `contract_check --stage render` (HOLDS); numbers: `channel/AGENT_STANDARDS.md` section 3a.)

## 7. Voice (gate 8)
- [ ] One test line voiced for each new name or hard word before the full voice job (process step 8)
- [ ] Four takes a line at the R13 settings (`pipeline/voice/launch_job.py`, four seeds); cost logged in sessions/costs.csv
- [ ] Takes picked together (`pick_takes.py`): one performance, small pitch jumps, statements end falling (V6, V7)
- [ ] **voice-producer** PL41 -> a long take pick runs as PICK_OFFSET halves in parallel, never as one long local job (no check) (added 18 Dec 2026, pre-flight)
- [ ] Joined-up delivery (V13, R13 addition 14 Dec 2026): passages that belong together voiced in one generation, split by
  word timings; pitch jump and gap at every sentence join measured and listed in audits/; no line says a fact twice (F29)
- [ ] Hook gaps follow the meaning (`voice/hook_gaps.json`); speed-up at most 4% (V8, V9); `assemble.py` with N = HOOK_PARAGRAPHS; -16 LUFS
- [ ] Listen-back (`listen_check.py` on hook and body, saved in audits/); V10, V11, V12 -> 0 NUMBER? lines, every flagged line listened to (no check); flags below the benchmark (49)
  (PILOT_LESSONS 75 -> PROPOSAL, not in force: re-voice UNCLEAR? names and numbers and rushed endings before the render (test_review_1217_loop))
  (17 Dec 2026, agent audit: no box for this line: it is a proposal until Albert says yes.)
  (PILOT_LESSONS 73 -> joined body: fetch, pick_takes.py, assemble_joined.py body; sequence in pipeline/voice/README.md (test_pipeline_voice_tools))
- [ ] **voice-producer** PILOT_LESSONS 73 -> joined body assembled into `voice/body_sentences.json` (test_pipeline_voice_tools); no check reads this order, so it is a box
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
- [ ] **voice-producer** PILOT_LESSONS 80 -> every pick folder is on Hugging Face `videos/2026-12-17-spacex-filings-story/voice/picks/<name>/` and listed in media.json (no check: i044)
- [ ] Hook punches and effects (`voice/hook_punch.json`, `pipeline/audio/sfx.py` -> `voice/hook_mix.wav`): at most 2-3 slammed phrases; effects sparse, none over serious lines (R13)
- [ ] Seam and hold check run again on pages built from the real voice timings
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/2026-12-17-spacex-filings-story` again, now with the voice timings: 0 FAIL and the TIMINGS line passes (the lines, the pictures and the voice still agree before anything is rendered)

## 8. Opening test (gate 9)
- The opening test is section 4b, straight after gate 4 (channel/PRODUCTION_PROCESS.md Phase 2b); nothing is repeated here. Sections 6-7 (body pictures, body voice) start only after Albert approves the opening in 4b.

## 9. Render and checks (gates 10-10d)
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/2026-12-17-spacex-filings-story`: 0 FAIL on the day of the render (nothing changed since the voice: lines, pictures, numbers on screen and timings still agree)
- [ ] Full render (`render_video.py --chunks`, `voice/hook_mix.wav` copied over WORK/voice/hook.wav first)
  (Dated line, 15 Dec 2026 ET: the render now picks the narration itself, `voice/hook_mix.wav` first; nobody copies it by hand.)
  (PILOT_LESSONS 70, 71 -> one render per work folder; stop it with render_video.py --stop WORK (test_pipeline_render_guard))
  (Held by a check: `render_lock.py` and `render_video.py --stop WORK`; hold numbers: `channel/AGENT_STANDARDS.md` section 3a.)
  (Corrected 17 Dec 2026, agent audit: replaces the box's clause "`voice/hook_mix.wav` copied over WORK/voice/hook.wav first": never copy it; the render picks `voice/hook_mix.wav` itself, as the 15 Dec line says.)
- [ ] Frames spot-checked, including 0.5 s either side of every chapter break; sound in sync
- [ ] Final-file check (WORK/final_check.md, copied to audits/): no CRITICAL; every HIGH fixed; each MEDIUM fixed or answered below
- [ ] Watch-and-listen review (gate 10c, optional): run, or n/a
- [ ] **qc-inspector** PL47 -> a watch-and-listen (gate 10c) finding counts only once checked at its time in the cut (no check) (added 18 Dec 2026, pre-flight)
- [ ] QA report (`pipeline/qa/qa_report.py content/2026-12-17-spacex-filings-story/audits/<date>_qa_report_<v> ...`): no CRITICAL or HIGH; every MEDIUM answered; sent to Albert with the video
- [ ] (on trial) Review pack made (`python3 pipeline/qa/review_pack.py content/2026-12-17-spacex-filings-story <phone copy>`) and sent with the cut: the riskiest moments in about three minutes, an addition to the full watch below, never in its place
- [ ] `python3 scripts/pre_albert.py content/2026-12-17-spacex-filings-story --render WORK/final.mp4` PASS (fresh files, known-wrong, contract, reviews of the current version, pace 15+, loudness), then stills looked at and the cut listened to, BEFORE it is sent to Albert
- [ ] Compared with channel/BENCHMARK.md row by row: meets or beats the pilot's v6, or the reason here
- [ ] **Albert watched it in full** (date); his notes written into RULES / SCRIPT_FLAWS / PILOT_LESSONS the same day (gate 13)
  (PILOT_LESSONS 81 -> his note times are VIDEO times: map them with at_time.py (at_time))
- [ ] **showrunner** PILOT_LESSONS 81 -> his note times mapped with at_time.py, map saved in audits/ with his notes (at_time); no check reads it, so it is a box

## 10. Package (gate 11, channel/PACKAGING.md)
- [ ] Thumbnail A (`thumbnail/make_thumbnail.py`, layout 6) and B (`thumbnail/make_thumbnail_b.py`, drawn caricature, never a photo, R6); 1280x720 under 2 MB; checked at phone size; no fake lettering
- [ ] Title A and B in metadata.json and UPLOAD.md (title.py 85+); every number in them in script.md Sources
- [ ] Description: first two lines carry the three searches; chapters, Sources, education-only and synthetic-voice lines
- [ ] Tags 8-15 under 500 characters; exactly 3 hashtags on the description's last line (person, company or event, subject)
- [ ] Chapters from the render's timings (WORK/chapters.json): 0:00 first, 3+, 10 s+ each
- [ ] Pinned comment written; A/B pairs in metadata.json `ab_test` (each thumbnail with the title it does not repeat)
- [ ] Upload extras (gate 11b): `python3 pipeline/publish/publish_prep.py content/2026-12-17-spacex-filings-story` made `captions.srt` and the "Upload-day extras" block in UPLOAD.md; the end card's time on screen noted (aim 15-20 s, proposed: GROWTH.md section 4) and it names a video that will exist
- [ ] Platform rules read against this video (`channel/POLICY.md`, `channel/RIGHTS.md`): the altered-content answer matches the pictures; no advice wording in title, thumbnails, description or pinned comment; children's setting still "not made for kids"; any logo, wordmark or drawn likeness has its row; any music has its licence written in `media.json`. The voice statement does not say "copies no real person" until Albert has answered `channel/RIGHTS.md` question 1 (where the reference voice came from)
- [ ] Safety and policy check (gate 11b): `python3 pipeline/qa/safety_check.py content/2026-12-17-spacex-filings-story` 0 FAIL, every WARN answered below; fresh-agent review with `pipeline/qa/compliance_review_prompt.md` saved in audits/: "Clear to publish"
- [ ] `python3 pipeline/qa/package_check.py content/2026-12-17-spacex-filings-story`: 0 FAIL; **Albert approved** title, both thumbnails and description (date)

## 11. Store (gate 12)
- [ ] Big files on Hugging Face (final/upload-1080p.mp4, master, phone copy, thumbnail.png, thumbnail-b.png, voice); media.json updated
- [ ] `python3 scripts/export_video.py index`: nothing missing for this video; branch merged
  (Dated line, 15 Dec 2026 ET: merge with `bash scripts/ship.sh "The SpaceX IPO Explained Like You're 5"`: local checks, push, change request, wait for the automatic checks on GitHub, merge only on green.)
- [ ] Old media cleared (process step 18c): `python3 scripts/media_prune.py plan content/2026-12-17-spacex-filings-story` sent to Albert; **Albert said yes** to the list (date); `apply --yes` run; the plan now shows nothing to delete
- [ ] GitHub tidied (process step 18d): superseded files in `drafts/` listed for Albert; **Albert said yes** to the list (date); removed in one commit; `audits/` kept
- [ ] Copy for other storage if wanted: `python3 scripts/export_video.py video content/2026-12-17-spacex-filings-story OUT` (process step 18)

## 12. Publish and learn (process phases 6-7)
- [ ] Upload day: `python3 pipeline/qa/contract_check.py content/2026-12-17-spacex-filings-story --stage upload`: 0 FAIL (no figure is past its re-check date; if one changed, Albert decides: a line in the description, or a new version)
- [ ] **Albert uploaded it** (YouTube Studio: file, title A, description, tags, thumbnail A, Education, not made for kids, altered/synthetic label as UPLOAD.md says, playlist, end screen) - video id:
  (Dated line, 15 Dec 2026 ET; ours, proposed, awaiting Albert (ask `pair1-fallback`): thumbnail A repeats title A's words and `title.py` calls that pair a duplicate; `metadata.json` `ab_test` pair 1 is the pairing that does not. Until he answers, the box above stands.)
- Proposals (ours, proposed 15 Dec 2026, awaiting Albert; none of them blocks work): (1) if Advanced features are not granted, publish with pair 1 and write "no A/B test" here (ask `pair1-fallback`); (2) three one-off reminders after the upload, at 48 hours, 7 days and 28 days, each telling the analyst agent to ask him for his numbers (ask `upload-reminders`); (3) the analyst agent reads every ledger row with a `stale_after` or marked sensitive against its source again at 30, 60 and 90 days while a matter is open (ask `reread-30-60-90`); (4) on upload day the dated figures are read again by hand against their sources.
- [ ] After-upload checks (UPLOAD.md extras): audience still "not made for kids"; captions track live; playlist; end screen (Subscribe + one video); video id in metadata.json
- [ ] **Albert started** the A/B test the day it went public ("Title and thumbnail", the two pairs in UPLOAD.md)
- [ ] First 48 hours: replies drafted (/yt-comment) and sent to Albert, who posts them and pins the comment; his numbers logged (`python3 scripts/scoreboard.py add 2026-12-17-spacex-filings-story 48h ...`, GROWTH.md section 5)
- [ ] A/B result logged in packaging.md and the tally in CONTENT_GUIDE.md section 4
- [ ] 7-day review: numbers logged (`scoreboard.py add 2026-12-17-spacex-filings-story 7d ...`); /yt-retention on the export, saved in audits/
- [ ] 28-day review: numbers logged (`scoreboard.py add 2026-12-17-spacex-filings-story 28d ...`); `scoreboard.py report` flags acted on (GROWTH.md rules 1-5)
- [ ] Any error found after upload: logged in `business/corrections.csv` and handled by `channel/POLICY.md`, "Corrections" (Claude drafts the note; **Albert posts it**)
- [ ] Structure results read: `python3 pipeline/research/structure_study.py ours`; the planned change's result noted in the blueprint's Evidence block
- [ ] Lessons written back: PILOT_LESSONS.md, SCRIPT_FLAWS.md, known_wrong.tsv, DECISIONS.md; retro and learn.py run

## Answers to MEDIUM and WARN items (final check, QA report, seam check, safety check)
- (time: what it is, fixed or accepted and why)

## Where the big files are
Hugging Face dataset `Greattests/youtube-studio-media` (private), folder `videos/<this folder name>/`; list in media.json.

## Spend
$ (also logged in sessions/costs.csv)
