# Status and checklist: Jensen Huang's Three Bets: How NVIDIA Grew 31 Times

**Now:** script cold review (gate 4, section 4): seven scored rounds were run, so the rounds box is Albert's; the opening (hook only, section 4b) is also waiting. **Waiting on:** Albert's word on gate 4 (ask `script-gate4-rounds` in `ops/asks.yaml`) and his yes on opening test v4 (sent 14 Dec 2026).
The boxes follow `channel/QUALITY_STANDARD.md` gates and `channel/PRODUCTION_PROCESS.md` steps, in order. Tick a box only
when the check has actually been run; write the date, what was found and the audit file. A box that does not apply, or
an exception Albert accepted: mark it `[~]` and write "n/a" or the exception and why (`[ ]` means still open: the engine,
`python3 scripts/engine.py board`, reads these marks). A box with **Albert** in bold is his: prepare it, ask, add "(asked <date>)" to the box, never tick it. The same note parks any box that is waiting for something only he can give (his numbers after an upload).
Who is first to handle each section: `channel/TEAM.md` (`engine.py next` names the agent). Each stage ends with a note in `handoff/`; when a section is finished the showrunner logs it: `python3 scripts/evals.py log 2026-12-14-nvidia-jensen-huang "<section>" <agent> rounds=N`.

## 0. Start
- [x] Branch `video/nvidia-jensen-huang` made and pushed (the push is the claim: channel/ENGINE.md section 3) and session started (`bash scripts/session.sh start`); this "Now" line set (process step 1) (14 Dec 2026: commit 2902b0a; Albert: "Lets do nvdia next")

## 1. Topic and research (gate 1)
- [x] Research gate run (`yt-video-research` skill, `pipeline/research/prevideo.py`): research/research.md filled (demand, winning titles, thumbnails, structure of the winners, our version) (14 Dec: all but the structure of the winners, which is WAITING for tonight's structure-study notes; Trends could not be refreshed, 429; the live-news section is in) (14 Dec 2026, done: demand, winners, thumbnails and our version in research/research.md; the structure of the closest rival from the watch notes, section 5. Albert, 14 Dec: "We have enough research on structure to proceed")
- [x] Top 1-2 rival videos watched (Gemini watch tool or transcripts); at least 2 of their gaps fixed by our angle (rule R4) (WAITING: tonight's allowance is reserved for the structure study; four gaps are named in research.md section 3 but unconfirmed) (14 Dec 2026: Crayon Capital's NVIDIA video watched in full with our own watch route, notes in research/notes/; five gaps named in research/research.md section 5, at least four fixed by our angle)
- [x] Packaging started (`packaging.md`, channel/PACKAGING.md): rival titles and thumbnails logged; 10 title candidates linted (title.py); title A and B picked; thumbnail A and B words (2-4, the person's name on both, nothing else repeated from the paired title); the three searches the video should win (14 Dec 2026: 14 titles linted, 98 to 80; proposed A "Jensen Huang's Three Bets: How NVIDIA Grew 31 Times" 98, B "NVIDIA: $6.9 Billion to $215.9 Billion in 9 Years" 98; thumbnail pairs lint 100; search volume not measurable tonight)
- [x] **Albert said yes** to the topic, title A and the angle (**Albert (14 Dec 2026):** "Angle A / Title A", and "We have enough research on structure to proceed we must make the content useful, insightful, captivating and engaging all whilst telling a powerful story". Angle (a): the evergreen company story, filings only, one dated chapter on November 2026. Title A: "Jensen Huang's Three Bets: How NVIDIA Grew 31 Times")
- [x] Brief written (brief.md): the one question, the angle, the competitor gap, budget (drafted 14 Dec for option (a); final after Albert's choice) (14 Dec 2026: approved angle (a) and title A; Albert's direction in his words at the top of brief.md; budget: the engine's $5 a video, ops/engine.json)
- [x] Type and blueprint named in brief.md; the blueprint's Evidence block and the rows for this type in `channel/EVIDENCE.md` read (what is proven, what is a guess) (14 Dec 2026: A company story, blueprint 1 v1, plus blueprint 2 v1; both grade D; EVIDENCE rows 5, 8, 13, 14 read)
- [~] The rival videos studied in step 4 coded into `research/structure/videos.csv` with the codebook (`python3 pipeline/research/structure_study.py add <file>`) (WAITING for tonight's notes; none coded) (the rival is video 1 of the company-stories structure study, branch structure-study-A: it is coded there by two coders when the study's notes are complete; not coded twice here)
- [x] brief.md (channel/VALUE.md): three "After watching" lines, our own data, our own analysis, two gaps of the top videos (drafted 14 Dec: lines, data, sums done; gaps unconfirmed until the notes arrive) (14 Dec 2026: three "After watching" lines, our own data and analysis named; the gaps confirmed from the notes)
- [x] Our own data pulled and kept (`python3 pipeline/facts/facts.py ... --out content/2026-12-14-nvidia-jensen-huang`; `facts.py check content/2026-12-14-nvidia-jensen-huang` passes); `data/SOURCES.md` says it may be shown (14 Dec 2026: edgar_NVDA.csv, 141 rows, check PASS; filed figures may be shown. Note: stops at fiscal 2026; the 10-Q to 25 Oct 2026 is newer and saved in research/sources/)
- [x] Claims ledger started (`claims.yaml`, on trial; source-researcher): a row for every number, date and quote the outline will use, each with a dated source, primary wherever one exists (channel/TEAM.md section 3) (14 Dec 2026, source-researcher: 169 rows c01-c169 covering briefs A-G and the owner's timeline request, then c170-c210 for the outline's ask list: 210 rows, 172 primary (82%), 38 our own sums; first pass 140 primary (83%), 29 our own sums, 0 secondary; every quote checked against its saved copy; 39 rows `stale_after` (21 sensitive, November 2026, 2026-12-28; 18 latest-year and 10-Q figures, 2027-02-15); `contract_check --stage script` 0 FAIL, 2 WARN (scope not yet all: no script); `facts.py check` PASS. Not sourced, so not in the ledger: the "$40,000" and the Denny's month/booth plaque. Note: handoff/02-source-researcher-to-story-editor.md; round-1 repairs and rows, 14 Dec 2026: c249-c264 added (15 primary, 1 own), says moved per the fact review, notes on c168, c170, c233, c234, c240; 264 rows, 219 primary (83%), 45 own, 0 secondary; contract_check 0 FAIL; note handoff/05-source-researcher-to-scriptwriter.md; round-2 repairs and rows, 14 Dec 2026: c266-c271 added (4 primary, 2 own: c266 1.53x "half as much again", c267 1.88x "almost double"; Mellanox mechanism c268-c271), notes on c81 (10-Q new categories), c240 fact (the charge), c249 ("processor designer" gloss), c251 (script wording); ChatGPT/OpenAI not named in any NVIDIA 2016 or 2022-24 document searched (research/sources/nvidia-chatgpt-openai-search.txt); 271 rows, 224 primary (83%), 47 own, 0 secondary; contract_check 0 FAIL; note handoff/07-source-researcher-to-scriptwriter.md)

## 2. Story outline (gate 1b)
- [x] outline.md filled in (promise, main question, misconception, chapters that turn, midpoint flip, planted ending) (14 Dec 2026, story-editor, revision 4 after fresh reads of 66, 73 and 77: ch. 6 a plain dated report outside the last-third question, status words beside the investigation line; ch. 5 one spoken contrast (buybacks vs research, "buyback" explained); ch. 3 fiscal 2023 = gaming down 27% and the Arm write-off as the old business sags; ch. 4 one Huang quote, buyers in plain words; 31 times anchored to fiscal 2017 (the DGX-1 year); ends on the Denny's table and the irony line; SCENES marked. Earlier, revision 3: cold open + 7 chapters + ending, ~14 min; spine "three times NVIDIA paid first for a buyer who had not arrived; the third is where the 31 times came from"; the last third's question ("where is the money going, and what could still undo it?") answered by ch. 5-7; bet three = Mellanox at 93% of cash (c247) and the 55% profit fall with its causes (c240-c245); ch. 4 opens on Huang's Feb 2023 words (c236-c239); ch. 6 neutral per the showrunner's POLICY D decision, no "lack of candor", removable; one row asked (a plain definition of a graphics standard); note handoff/03-story-editor-to-scriptwriter.md)
- [x] Structure choices recorded in outline.md and in `metadata.json` (`structure`): the codebook's words, the blueprint version, one planned change (14 Dec 2026: A, 1-company-stories.md v1, big_number, now_then_back, 7 chapters, twist 39%, answer_callback, 14 min; one change: the money-in / money-out picture moves from 0:45 to chapter 5 (revision 3). Checked by hand against `structure_study.py ours_problems`; the script itself was not run: this agent has no shell)
- [x] A fresh agent read the outline and named the main question, each chapter's turn and the ending, before any sentence was written (14 Dec 2026: read three times by three fresh agents given only outline.md, after revisions 1, 2 and 3: 66, 73 and 77 out of 100. Each named the question, every chapter's turn and the ending; the third said "ready: yes, with the fixes listed", and those five fixes are revision 4. The outline was not read a fourth time: the script's cold review is the next gate)

## 3. Script (gates 2-3)
- [x] Written from the approved outline; hook: biggest number by 0:10, twist and question by 0:30 (rule R2) (14 Dec 2026, scriptwriter, draft 2: hook cut to about 70 words, the question ends near 0:28 at 150 words a minute; no felt per-day comparison yet, it needs a ledger row; for the cold-reviewer to judge; draft 3: the hook is 73 words, so its question ends near 0:29 at 150 words a minute, and now reads "take that company from a failed first chip to sales that big"; draft 4: hook unchanged, 73 words)
- [x] Fairness on contested claims: the source's own counterpoint and any author conflict of interest disclosed (rule R5)
- [x] Channel's own view present ("our arithmetic", "our view"; YouTube inauthentic-content policy); no advice; ends "Educational only. Not investment advice."
- [x] `python pipeline/qa/ai_tells.py content/2026-12-14-nvidia-jensen-huang/script.md`: R10 FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS and KNOWN-WRONG lists empty; rhythm varied (14 Dec 2026, draft 2: all required lists empty; CV 0.35, 2 spoken sentences over 25 words; distinct first words 0.39; draft 3: all required lists empty; CV 0.35, longest flat run 4, 1 spoken sentence over 25 words (ch.7, left unchanged as asked), distinct first words 0.37; draft 4: all required lists empty; CV 0.36, longest flat run 4, 2 spoken sentences over 25 words (ch.6 export-rules sentence, ch.7 unchanged), distinct first words 0.39)
- [x] Every number, date, name and quote has its Sources line (document, date, figure or exact words; N15); VERIFY items resolved
- [x] Read aloud as one passage; every channel/SCRIPT_FLAWS.md A/B/C entry checked
- [x] `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage script` (on trial): 0 FAIL **with `scope: all` in claims.yaml** (every spoken number has a row; each row's value agrees with its words; our own arithmetic worked out again; quotations are the source's words); every warning read: amounts written in words, new names (14 Dec 2026, draft 2: 0 FAIL, 2 WARN; 110 of 110 spoken numbers, 15 quotations; says refreshed by the scriptwriter with the showrunner's leave; handoff/06; draft 3: 0 FAIL, 2 WARN; 104 of 104 spoken numbers, 18 quotations; 38 rows' says changed, no other field; handoff/08; draft 4: 0 FAIL; 101 of 101 spoken numbers, 18 quotations; 28 rows' says changed, no other field; handoff/09)
  Evidence (14 Dec 2026): draft 4 (commit after 13bac11); ai_tells all must-be-empty lists empty; say.py --check exit 0; contract_check --stage script 0 FAIL with scope all (101 of 101 spoken numbers, 18 quotes); fact review of draft 4: Facts: OK (audits/2026-12-14_fact_review_draft4.md). Scope set to all on 14 Dec 2026.
  Evidence (14 Dec 2026): draft 5c (line edits on the draft 5b cold review's 6 REAL and fact review r2's 1 REAL; Hook unchanged, its 5 lines.json rows identical; 2,095 spoken words, about 14.0 min): ai_tells KNOWN-WRONG and SAME FACT TWICE empty; say.py --check exit 0; contract_check --stage script 0 FAIL, 4 WARN (80 of 80 spoken numbers, 17 quotes); facts.py check PASS; fact_diff 5b to 5c: 0 gone, 1 new (the Payoff's "2023"), audits/2026-12-14_fact_diff_draft5c.txt; says changed on c13, c154, c221, c272 only; handoff/12. Not yet reviewed (not committed).
  Setup review, 14 Dec 2026 ET: stale. Draft 5c was reviewed afterwards (cold 86, then draft 5d: cold 87, fact review PASS, viewer test PASS; section 4).

## 4. Script cold review (gate 4)
- [x] Fresh agent with `pipeline/qa/cold_review_prompt.md`, saved in audits/: scorecard **85+** and **fact integrity PASS**; every REAL finding fixed; at most 3 rounds, then Albert decides (any departure written here). **Albert (16 Dec 2026):** "Continue to Produce full video version ill review"
  (Dated line, 15 Dec 2026 ET (setup review): reopened. Draft 5d scored 87 with fact integrity PASS, the fact check PASS and the viewer test PASS, but SEVEN scored rounds were run (80, 83, 83, then 86, 86, 86, 87 on drafts 5 to 5d). The `[~]` that closed this box earlier was written by an agent, with the reason "draft 5d scored 87 ... the one REAL left is notes-only"; it is not his word. His word is needed: ask `script-gate4-rounds` in `ops/asks.yaml`. The rounds are three SCORED rounds (`memory/DECISIONS.md`, 13 Dec 2026); the box stays open until he answers.)
  Detail (14 Dec 2026, late): draft 5d (sha 09ab7d363d14) scored **87/100, fact integrity PASS** (audits/2026-12-14_scorecard_draft5d.md); fact review of 5d **PASS** (audits/2026-12-14_fact_review_draft5d.md); viewer test of 5d **PASS** (audits/2026-12-14_value_review_draft5d.md, re-run after the brief's promise 3 was corrected to the facts). The one REAL left is in the Sources notes only (the Chapter 3 "said as" text quotes the 5c wording; no spoken line changes). It is fixed before the body voice, once the spoken-text stamp is built (a notes edit then needs only fact_diff 0/0 and a fact confirmation), and recorded here. Rounds on draft 5: 86 (5), 86 (5b), 86 (5c), 87 (5d).
  Setup review, 14 Dec 2026 ET: one notes-only fix is still OPEN and belongs to the scriptwriter (nobody else changes `script.md`): (1) the Chapter 3 line of the Sources section still quotes the old wording of line 59; (2) the header of `script.md` says "draft 5c" on draft 5d's text; (3) there is no Changes entry for 5d. No spoken line changes (spoken-text fingerprint 8a4a9d404dff must stay the same: `python3 -c "import sys; sys.path.insert(0,'pipeline/qa'); import versions; print(versions.spoken_sha('content/2026-12-14-nvidia-jensen-huang/script.md'))"`). After the scriptwriter's edit: the fact confirmation on the new file (`python3 scripts/review.py launch fact content/2026-12-14-nvidia-jensen-huang`, then `save fact`; `contract_check` warns REVIEWED-VERSION until then) and the viewer test on the new file (`review.py launch viewer ...`, `save viewer`).
  (Dated correction, 15 Dec 2026 ET (final fixes): the line above that tells the next agent to make the scriptwriter's notes fix and then launch the fact and viewer reviews again is overtaken. The viewer test has run 4 rounds and the cold review 7, so no review is launched again, and the notes fix waits, until Albert has decided on this box.)
  (Dated line, 15 Dec 2026 ET (final fixes): when the limit is reached the showrunner asks Albert with `python3 scripts/approve.py ask content/2026-12-14-nvidia-jensen-huang --box "at most 3 rounds, then Albert decides" --question "<one question>"`. His yes closes this box as it stands and no further round runs; his no allows one more round, then he is asked again. He has NOT been asked about this box yet.)
  (Dated correction, 15 Dec 2026 ET, 03:30: the question was put to Albert on 15 Dec 2026 at 03:12 ET, so the box above now says "(asked 15 Dec 2026)". Next: wait for his answer, then record it with `python3 scripts/approve.py record content/2026-12-14-nvidia-jensen-huang --box "at most 3 rounds, then Albert decides" --words "<his exact words>" --source "<where and when he said it>"` (add `--no` if he asks for another round), and set the question `script-gate4-rounds` in ops/asks.yaml to answered.)
- [x] After every rewrite: `python pipeline/qa/fact_diff.py git:<rev>:content/2026-12-14-nvidia-jensen-huang/script.md content/2026-12-14-nvidia-jensen-huang/script.md` shows only intended changes (N11), AND every changed sentence read for new claims made in words (fact_diff sees only numbers; PILOT_LESSONS 50)
- [x] Viewer test (`pipeline/qa/value_review_prompt.md`, a fresh agent): each of the three "after watching" lines answered from the script alone; what is ours named; nothing that reads as advice; saved in audits/
- [x] Fresh fact-integrity review of the FINAL draft (after the last rewrite, not only the last scored round), by a fresh agent with `pipeline/qa/fact_review_prompt.md`: PASS, saved in audits/
  Showrunner note (14 Dec 2026): three cold-review rounds scored 80, 83, 83 (audits/2026-12-14_scorecard-round1..3.md); the 85 pass mark was NOT reached. Round 3's findings were all fixed in draft 4 and the fact check of draft 4 is clean (Facts: OK). Under the rule, the open question goes to Albert: his read of the script (or a fourth fresh score) decides. The 85 box is left unticked; the viewer test PASSED on draft 4b (audits/2026-12-14_value_review_draft4.md).
  Update 14 Dec 2026, late: after Albert's notes (documentary delivery), drafts 5 and 5b: a fresh cold review scored draft 5 at **86/100 with fact integrity PASS** (audits/2026-12-14_scorecard-draft5.md; its six REAL line edits made in 5b), and the fact review of the final draft 5b (sha 96dd970b459b) says **Facts: OK** (audits/2026-12-14_fact_review_draft5b.md). The viewer test is due again on 5b.
  Setup review, 14 Dec 2026 ET: stale. The viewer test passed on draft 5d (`audits/2026-12-14_value_review_draft5d.md`); it is due again only on the new file after the open notes fix.
- Questions for Albert, not boxes (they block nothing; asks `nvidia-chapter7-verb-lawyer`): two open questions on chapter 7 (ours, 15 Dec 2026; not yet put to him): (1) line 91 says "whether that relationship broke U.S. law or NVIDIA's own policies"; the 10-Q's own words (claims.yaml, the row for the 8 Nov 2026 investigation) are "whether such relationship resulted in any violation of U.S. law or our policies, including our Code of Conduct and Conflict of Interest Policy". He said "Keep that line" on 14 Dec about the chapter's neutral line (`memory/DECISIONS.md`, filed under chapter 6, which is chapter 7 in the draft's numbering), so the spoken text is NOT changed here: should it use the filing's own verb? (2) Is a media lawyer's read wanted before chapter 7 is published? (Chapter 7 is one self-contained block that can be left out.)
  (Dated correction, 15 Dec 2026 ET (final fixes): the id `nvidia-chapter7-verb-lawyer` above is not in `ops/asks.yaml`. The questions are `chapter7-wording` (the verb and the board's investigation) and `chapter7-lawyer` (a media lawyer). Both are `blocks: now` there, so "blocks nothing" above is the old wording: the register wins. The line above is the old text, kept.)
- Question for Albert, not a box (blocks nothing; ask `nvidia-brief-promise-3`): one thing on the brief (ours, 15 Dec 2026; not yet put to him): the brief's third promise was reworded on 14 Dec by the showrunner after the viewer test marked it partly taught. Old: "...and which two dated things will show what happens next." New: "...and which two things will show what happens next (one has a date, the year-end; the other, the board's investigation, has none in any filing)." The reason given: no filing supports "two dated things". Does he accept the new promise? (`brief.md`; a changed promise is part of what the viewer test judges.)
  (Dated correction, 15 Dec 2026 ET (final fixes): the id `nvidia-brief-promise-3` above is a typo for `brief-promise-3` in `ops/asks.yaml` (`blocks: now` there). The line above is the old text, kept.)

## 4b. Opening (hook only; gate 9, Phase 2b of channel/PRODUCTION_PROCESS.md)
- Order (14 Dec 2026): straight after section 4, on the hook alone; sections 5-7 (body lines, pictures, voice) start only after Albert approves the opening, so a note on the opening never makes body work stale.
- [x] Hook lines prepared (`prep_lines.py`, `say.py --check`; one test line for each new name); `voice/lines.json` hook rows read right (numbers, years, names): 14 Dec 2026, the 5 hook rows unchanged from 5b to 5d
- [x] Hook voiced: passages joined (V13 trial; becomes standard only on his word), four takes picked together, `hook_gaps.json`, `hook_mix.wav` measured at -16.0 LUFS; listen check on the hook (audits/2026-12-14_hook_listen_joined.md)
- [x] `visuals/hook_page.py` built: a fast montage (R1, P26), the 7-10 s comparison held ~3 s (P27); stills every 0.5 s from 5 to 13 s and every second 0-44 s looked at (to scale, in frame, no partial numbers); NVIDIA wordmark at 0-1.5 s (visuals/logos/SOURCES.md)
- [x] `render_video.py --opening` made the opening test; the hook-only cut (0-25.2 s) is what goes to Albert, because 25-45 s is the old body (rebuilt after his yes)
  (Dated line, 15 Dec 2026 ET: the command was `python pipeline/render/engine/render_video.py content/2026-12-14-nvidia-jensen-huang WORK --opening`, which made `WORK/opening-test.mp4` (opening test v4).)
- [x] `python3 scripts/pre_albert.py content/2026-12-14-nvidia-jensen-huang --opening <hook cut>` PASS (14 Dec 2026; one WARN: hook_sentences.json predates the "say" field)
- [x] Contact sheet looked at (every second, and every 0.5 s around 7-11 s), 14 Dec 2026
- [ ] Fresh opening review (`python3 scripts/review.py launch opening content/2026-12-14-nvidia-jensen-huang`, then `review.py save opening ...`) on opening test v4's hook cut: REAL findings fixed (not yet done)
- [x] **Albert approved the opening** (date; his own words only tick this box) **Albert (16 Dec 2026):** "Continue to Produce full video version ill review"

## 5. Lines (gate 5)
- Stale (setup review, 14 Dec 2026): the body lines for draft 4 were prepared before Albert approved the opening; draft 5d changed the script. Redo `prep_lines.py` for the body after his yes on 4b; these boxes stay open.
- [ ] `python pipeline/voice/prep_lines.py content/2026-12-14-nvidia-jensen-huang/script.md content/2026-12-14-nvidia-jensen-huang/voice/lines.json`
- [ ] `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage voice` (on trial): 0 FAIL before any voice job is paid for (the lines still say what the script says)
- [ ] `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check content/2026-12-14-nvidia-jensen-huang/script.md` read-back reviewed (years, names); numbers read naturally in voice/lines.json (R10)

## 6. Pictures (gates 6-7b)
- Stale (setup review, 14 Dec 2026): the body pictures (four picture rounds, 16, 13, 5 and 9 REAL findings) were made before the opening was approved and were aligned to draft 5b, not 5d, so they are partly stale. After his yes on 4b: check every card against the 5d script, then run the pictures review again; these boxes stay open.
- [ ] Backgrounds drawn (`visuals/background_prompts.py`); each looked at: no lettering, no empty halves, right era, drawn borders cropped
- [ ] No background used more than twice (QUALITY_STANDARD 1.6), except the plain paper page
- [ ] spec.py and hook_page.py written; at least 15 picture changes a minute (R1), 25+ in the first 45 s
- [ ] Every named person drawn, labelled beside the right figure, right era and age (P3, P8; rule R6)
- [ ] Each chapter: bridge line in, a late step (`frac` ~0.6) on its last line, its first cards after the cut (`frac` ~0.15)
- [ ] Check stills (`render_video.py --stills`, `pipeline/qa/stills_prep.py`) of every scene and either side of every chapter break looked at against SCRIPT_FLAWS E (P20, P21); no card hidden behind a headline or name card
- [ ] Captions, cards, chart labels and sources match the script sentence by sentence (rule R12); on-screen words still match after every script edit
- [ ] `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang` (on trial): 0 FAIL before the pictures review (one picture entry per paragraph; no step that is never shown; every number drawn is in the script or the ledger; a quote card's words are the source's; the TIMINGS line only warns until the voice exists)
- [ ] Pictures cold review by a fresh agent (`pipeline/qa/visual_review_prompt.md`) saved in audits/; REAL findings fixed and re-shot
- [ ] Seam and hold check (gate 7b, `python pipeline/qa/seam_stills.py WORK`): hold map 0 HIGH, every MEDIUM answered below, seam sheets looked at
- (Dated line, 17 Dec 2026 ET; PILOT_LESSONS 74) The full cut of 16 Dec 2026 was rendered for Albert's review with the pictures-rounds decision still open (four pictures rounds against the limit of 3; `contract_check.py` ROUNDS-PICTURES FAILs). His watch is the review. No ask for this decision is in `ops/asks.yaml` yet; nobody answers it for him.

## 7. Voice (gate 8)
- [x] **Albert** approves spend up to $5 on this video (body voice and full render) (added 16 Dec 2026) **Albert (16 Dec 2026):** "The approval covers spend upto $5"
- Stale (setup review, 14 Dec 2026): the body voice (four jobs, about $1.20) was made on draft 4 before the opening was approved, so it is stale for 5d. After his yes on 4b: new body takes from the final script. Next: Albert's yes on opening v4, then 5, 6, 7 in order.
- [ ] One test line voiced for each new name or hard word before the full voice job (process step 8)
- [ ] Four takes a line at the R13 settings (`pipeline/voice/launch_job.py`, four seeds); cost logged in sessions/costs.csv
- [ ] Takes picked together (`pick_takes.py`): one performance, small pitch jumps, statements end falling (V6, V7)
- [ ] Hook gaps follow the meaning (`voice/hook_gaps.json`); speed-up at most 4% (V8, V9); `assemble.py` with N = HOOK_PARAGRAPHS; -16 LUFS
- [ ] Listen-back (`listen_check.py` on hook and body, saved in audits/): 0 NUMBER? lines (V10); every UNCLEAR?, RUSHED END? and ENDS RISING/FLAT? line listened to, take swapped where it sounds wrong (V11, V12); fewer flags than the benchmark (49)
- [ ] Hook punches and effects (`voice/hook_punch.json`, `pipeline/audio/sfx.py` -> `voice/hook_mix.wav`): at most 2-3 slammed phrases; effects sparse, none over serious lines (R13)
- [ ] Seam and hold check run again on pages built from the real voice timings
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang` again, now with the voice timings: 0 FAIL and the TIMINGS line passes (the lines, the pictures and the voice still agree before anything is rendered)

## 8. Opening test (gate 9)
- Moved (setup review, 14 Dec 2026): this was the old approval box, asked for opening test v1. The one approval box for the opening is in section 4b (now asked for v4). Albert's notes on v1 to v3 stay below, in his words.
  Albert's notes on opening test v1 (14 Dec 2026, 20:03 ET), his words: "The opening repeats the 2 dates, which is not very
  efficient or useful. Also, the bar runs off the screen. It's not in scale and has no purpose, ends up looking like a banner
  on the right side. Also, the presentation still feels like sentences being spoken and not joined up in a smooth delivery."
  Our fixes: (1) the first line now carries one date ("In the year to January 2026, ..."); (2) two bars to scale, both in
  frame, the small one labelled nine years before; (3) a trial of voicing whole passages in one generation instead of one
  sentence at a time, sent to Albert as opening test v2 for his yes before it becomes standard (QUALITY_STANDARD 5).
  Albert on opening test v2 (14 Dec 2026, 20:48 ET), his words: "The opening, the graphics, the animation is too less, too
  slow, not interesting, not captivating. It needs heavy user engagement captivation." and "I want you to go over the entire
  video and make sure you have followed our rules on animation and the graphics and number of images if you haven't
  already." Measured: v2 had 3 visible changes in 25 s (pace_check FAIL); the pilot's opening had 22 in 45 s.
  Albert on opening test v3 (14 Dec 2026, 21:20 ET), his words: "At 7 to 11 seconds the animation is too fast it doesnt let
  the view process it the rest is good the opening image should also feature the nvida logo too". Our fixes: 7-11 s (the
  31 blocks, the one block, the nine-year line) slowed so each picture holds long enough to read; the logo: see the reply
  of 14 Dec 2026 (our default is no logos, POLICY; his request is recorded here).

## 9. Render and checks (gates 10-10d)
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang`: 0 FAIL on the day of the render (nothing changed since the voice: lines, pictures, numbers on screen and timings still agree)
- [ ] Full render (`render_video.py --chunks`, `voice/hook_mix.wav` copied over WORK/voice/hook.wav first)
  (Dated line, 15 Dec 2026 ET: the render now picks the narration itself, `voice/hook_mix.wav` first; nobody copies it by hand.)
- [ ] Frames spot-checked, including 0.5 s either side of every chapter break; sound in sync
- [ ] Final-file check (WORK/final_check.md, copied to audits/): no CRITICAL; every HIGH fixed; each MEDIUM fixed or answered below
- [ ] Watch-and-listen review (gate 10c, optional): run, or n/a
- [ ] QA report (`pipeline/qa/qa_report.py content/2026-12-14-nvidia-jensen-huang/audits/<date>_qa_report_<v> ...`): no CRITICAL or HIGH; every MEDIUM answered; sent to Albert with the video
- [ ] (on trial) Review pack made (`python3 pipeline/qa/review_pack.py content/2026-12-14-nvidia-jensen-huang <phone copy>`) and sent with the cut: the riskiest moments in about three minutes, an addition to the full watch below, never in its place
- [ ] Compared with channel/BENCHMARK.md row by row: meets or beats the pilot's v6, or the reason here
- [ ] **Albert watched it in full** (date); his notes written into RULES / SCRIPT_FLAWS / PILOT_LESSONS the same day (gate 13)
- (Dated line, 17 Dec 2026 ET; not a tick of the box above) Albert's notes on full video v1 (chat, 17 Dec 2026 00:38 ET), his words:
  2 mins 46 second - 22nd jan said as twenty two
  3 mins 3 seconds - 5th march is said as five march
  5 mins 50 seconds - 5th april said as five april
  7 mins - 8th feb said as eight feb
  7 mins 49 seconds - 22nd feb said as twenty two
  8 mins 32 seconds - 23rd aug said as twenty three
  10 mins approx a voice slip up error incomplete word
  11 mins 52 seconds - 9th dec said as nine dec
  12 mins 50 seconds - 31st jan said as thrity one
  Filed as flaw V14 and PILOT_LESSONS 76 (dates) and 77 (the incomplete word near 10:00); cause and fix: `pipeline/voice/prep_lines.py` `spoken_dates()` ("22 January" is now said "the twenty-second of January"), `contract_check.py --stage voice` DATES fails on a bare number before a month; the nine dates and passage 57 ("CUDA") are being re-voiced.

## 10. Package (gate 11, channel/PACKAGING.md)
- [ ] Thumbnail A (`thumbnail/make_thumbnail.py`, layout 6) and B (`thumbnail/make_thumbnail_b.py`, drawn caricature, never a photo, R6); 1280x720 under 2 MB; checked at phone size; no fake lettering
- [ ] Title A and B in metadata.json and UPLOAD.md (title.py 85+); every number in them in script.md Sources
- [ ] Description: first two lines carry the three searches; chapters, Sources, education-only and synthetic-voice lines
- [ ] Tags 8-15 under 500 characters; exactly 3 hashtags on the description's last line (person, company or event, subject)
- [ ] Chapters from the render's timings (WORK/chapters.json): 0:00 first, 3+, 10 s+ each
- [ ] Pinned comment written; A/B pairs in metadata.json `ab_test` (each thumbnail with the title it does not repeat)
- [ ] Upload extras (gate 11b): `python3 pipeline/publish/publish_prep.py content/2026-12-14-nvidia-jensen-huang` made `captions.srt` and the "Upload-day extras" block in UPLOAD.md; the end card's time on screen noted (aim 15-20 s, proposed: GROWTH.md section 4) and it names a video that will exist
- [ ] Platform rules read against this video (`channel/POLICY.md`, `channel/RIGHTS.md`): the altered-content answer matches the pictures (drawn real people named; AI-made pictures); no advice wording in title, thumbnails, description or pinned comment; children's setting still "not made for kids"; the NVIDIA wordmark and the three drawn Huang references have their rows (`visuals/logos/SOURCES.md`, `channel/RIGHTS.md`). The voice statement does not say "copies no real person" until Albert has answered `channel/RIGHTS.md` question 1 (where the reference voice came from)
- [ ] Safety and policy check (gate 11b): `python3 pipeline/qa/safety_check.py content/2026-12-14-nvidia-jensen-huang` 0 FAIL, every WARN answered below; fresh-agent review with `pipeline/qa/compliance_review_prompt.md` saved in audits/: "Clear to publish"
- [ ] `python3 pipeline/qa/package_check.py content/2026-12-14-nvidia-jensen-huang`: 0 FAIL; **Albert approved** title, both thumbnails and description (date)

## 11. Store (gate 12)
- [ ] Big files on Hugging Face (final/upload-1080p.mp4, master, phone copy, thumbnail.png, thumbnail-b.png, voice); media.json updated
- [ ] `python3 scripts/export_video.py index`: nothing missing for this video; branch merged
- [ ] Old media cleared (process step 18c): `python3 scripts/media_prune.py plan content/2026-12-14-nvidia-jensen-huang` sent to Albert; **Albert said yes** to the list (date); `apply --yes` run; the plan now shows nothing to delete
- [ ] GitHub tidied (process step 18d): superseded files in `drafts/` listed for Albert; **Albert said yes** to the list (date); removed in one commit; `audits/` kept
- [ ] Copy for other storage if wanted: `python3 scripts/export_video.py video content/2026-12-14-nvidia-jensen-huang OUT` (process step 18)

## 12. Publish and learn (process phases 6-7)
- [ ] Upload day: `python3 pipeline/qa/contract_check.py content/2026-12-14-nvidia-jensen-huang --stage upload`: 0 FAIL (no figure is past its re-check date; if one changed, Albert decides: a line in the description, or a new version)
- [ ] **Albert uploaded it** (YouTube Studio: file, title A, description, tags, thumbnail A, Education, not made for kids, altered/synthetic label as UPLOAD.md says, playlist, end screen) - video id:
  (Dated line, 15 Dec 2026 ET; ours, proposed, awaiting Albert (ask `pair1-fallback`): thumbnail A repeats title A's words and `title.py` calls that pair a duplicate; `metadata.json` `ab_test` pair 1 is the pairing that does not. Until he answers, the box above stands.)
- [ ] After-upload checks (UPLOAD.md extras): audience still "not made for kids"; captions track live; playlist; end screen (Subscribe + one video); video id in metadata.json
- [ ] **Albert started** the A/B test the day it went public ("Title and thumbnail", the two pairs in UPLOAD.md)
- Proposal (ours, proposed 15 Dec 2026, awaiting Albert; blocks nothing; ask `reread-30-60-90`): the analyst agent reads every ledger row marked `sensitive` or with a `stale_after` (chapter 7's 22 rows, stale after 28 Dec 2026) against its source again at 30, 60 and 90 days while the matter is open, and writes what it found; if a status word changed, Claude drafts a dated line for the description and pinned comment and Albert posts it.
- [ ] First 48 hours: replies drafted (/yt-comment) and sent to Albert, who posts them and pins the comment; his numbers logged (`python3 scripts/scoreboard.py add 2026-12-14-nvidia-jensen-huang 48h ...`, GROWTH.md section 5)
- [ ] A/B result logged in packaging.md and the tally in CONTENT_GUIDE.md section 4
- [ ] 7-day review: numbers logged (`scoreboard.py add 2026-12-14-nvidia-jensen-huang 7d ...`); /yt-retention on the export, saved in audits/
- [ ] 28-day review: numbers logged (`scoreboard.py add 2026-12-14-nvidia-jensen-huang 28d ...`); `scoreboard.py report` flags acted on (GROWTH.md rules 1-5)
- [ ] Any error found after upload: logged in `business/corrections.csv` and handled by `channel/POLICY.md`, "Corrections" (Claude drafts the note; **Albert posts it**)
- [ ] Structure results read: `python3 pipeline/research/structure_study.py ours`; the planned change's result noted in the blueprint's Evidence block
- [ ] Lessons written back: PILOT_LESSONS.md, SCRIPT_FLAWS.md, known_wrong.tsv, DECISIONS.md; retro and learn.py run

## Answers to MEDIUM and WARN items (final check, QA report, seam check, safety check)
- (time: what it is, fixed or accepted and why)

## Where the big files are
Hugging Face dataset `Greattests/youtube-studio-media` (private), folder `videos/<this folder name>/`; list in media.json.

## Spend
$ (also logged in sessions/costs.csv)
(Dated line, 15 Dec 2026 ET: left blank here; the logged total is in `sessions/costs.csv`, and `python3 scripts/engine.py board` shows the month's total.)
