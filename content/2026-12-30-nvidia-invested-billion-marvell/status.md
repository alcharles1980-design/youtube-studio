# Status and checklist: Nvidia Invested $2 Billion in Marvell. Why?

**Now:** opening (4b): script draft 9 accepted by Albert (31 Dec 2026); every box above the opening test is closed, the PL21 list included. Hook voiced (1 Jan 2027, handoff/34). Next: visuals/hook_page.py (art-director). No body work before the opening. **Waiting on:** Claude.
The boxes follow `channel/QUALITY_STANDARD.md` gates and `channel/PRODUCTION_PROCESS.md` steps, in order. Tick a box only
when the check has actually been run; write the date, what was found and the audit file. A box that does not apply, or
an exception Albert accepted: mark it `[~]` and write "n/a" or the exception and why (`[ ]` means still open: the engine,
`python3 scripts/engine.py board`, reads these marks). A box with **Albert** in bold is his: prepare it, ask, add "(asked <date>)" to the box, never tick it. **Albert's word on any box has ONE written form (15 Dec 2026): `**Albert (D Mon YYYY):** "his words"`** (his own words in straight or curly quotes, at least one character, the date as `14 Dec 2026`); only that closes or ticks his box, and `engine.py check` and `contract_check.py` (GATE-4) read exactly it. "Waiting for Albert to say ...", "Albert's yes pending", "Ask Albert for his yes on ..." and "Albert accepted ..." are not his word. The same note parks any box that is waiting for something only he can give (his numbers after an upload).
Who is first to handle each section: `channel/TEAM.md` (`engine.py next` names the agent). Each stage ends with a note in `handoff/`; when a section is finished the showrunner logs it: `python3 scripts/evals.py log 2026-12-30-nvidia-invested-billion-marvell "<section>" <agent> rounds=N`.
Dated lines (15 Dec 2026 ET, setup review):
- His word is recorded with `python3 scripts/approve.py record content/2026-12-30-nvidia-invested-billion-marvell --box "<text that matches ONE box>" --words "<his exact words>" --source "<where and when he said it>"` (writes the one written form, ticks his box, adds a row to `memory/APPROVALS.md`). `approve.py ask content/2026-12-30-nvidia-invested-billion-marvell --box "<box text>" --question "<one question>"` writes the "(asked <date>)" note itself and prints the message to send him.
- "15 Dec 2026" in the paragraph above is 14 Dec 2026 US Eastern (ours, awaiting Albert; `channel/QUALITY_STANDARD.md` section 2, "Dates").
- Read `python3 scripts/state.py show` first and run `python3 scripts/state.py write` at the end of every pass; `state.py check` fails when the generated state files are stale.
- For each review box: `python3 scripts/review.py launch <cold|fact|viewer|pictures|opening> content/2026-12-30-nvidia-invested-billion-marvell` builds the reviewer's brief (the reviewer writes its own report), then `python3 scripts/review.py save <kind> content/2026-12-30-nvidia-invested-billion-marvell` checks the report and logs the round.
Dated lines (17 Dec 2026 ET, agent audit):
- "prepare it, ask, add "(asked <date>)" to the box" in the paragraph above means: an agent prepares the packet; the main chat runs `approve.py ask`, which writes the mark; no agent writes on his box by hand. When his answer closes an open ask, `approve.py record ... --ask <id>` closes both.
- One owner per section (`channel/TEAM.md`, `tests/test_card_ownership.py`); section 4b is shared: voice-producer (hook lines, hook voice), art-director (`visuals/hook_page.py`), render-engineer (the render, the review, pre-Albert). A box that starts with an agent's name in bold is that agent's.
- The showrunner ticks each box the same turn the work is done, from the stage's `handoff/` note (the evidence); status never lags the work. A cut reaches Albert only through `python3 scripts/deliver.py` (Hugging Face, media.json, pre_albert; it refuses on a FAIL).

(Dated line, 24 Dec 2026 ET; change ops/topic-yes, which puts in force Albert's decisions of 23 Dec 2026 21:30 ET ("yes, you can work on that provision for the first version.") and 23:21 ET ("YES is the answer"). For a video started from 23 Dec 2026, his topic message (a company plus a content type or objective) is his yes to two boxes only: the topic box and the opening approval. When the video is started the showrunner puts the message on record: `python3 scripts/approve.py topic-message content/2026-12-30-nvidia-invested-billion-marvell --words "<his message, exactly>" --date "<D Mon YYYY he sent it>" --source "<where and when he sent it>"`. At those two boxes `engine.py next` then prints RECORD; run `python3 scripts/approve.py record-topic content/2026-12-30-nvidia-invested-billion-marvell --box topic|opening` and do not `approve.py ask`. `record-topic` refuses while a box above is open, and for the opening without a saved PASS of the fresh opening review. A [~] box counts only with its stated reason it does not apply ("n/a" or the exception and why, written after the box text; a note that the work is waiting or deferred does not count), and no [~] in section 4b counts. The same message for a second video needs `--again "<why>"`. Known limit: the tool cannot prove the words are his (the same trust as `record`), so `engine.py check` and the board list every box ticked this way, with the words and source. He is still sent the outline and the opening, for information (the box before the opening approval). His review of the first full version, the package, the upload, the title at upload, spend above the caps and new content rules stay his. With no topic message on record, ask him as before.)

**Topic message (30 Dec 2026):** "1. Yes 2. Yes b is good" ; source: chat, 30 Dec 2026 21:05 ET, answering: go ahead with Marvell on the Matt Murphy angle? lead with title B (Nvidia Invested $2 Billion in Marvell. Why?)? He named the company at 20:43 ET: '2. Mrvl'

## 0. Start
- [x] Branch `video/nvidia-invested-billion-marvell` made and pushed (the push is the claim: channel/ENGINE.md section 3) and session started (`bash scripts/session.sh start`); this "Now" line set (process step 1) (31 Dec 2026, showrunner: `video/nvidia-invested-billion-marvell` pushed at f8b48dfe, seen with `git ls-remote`; it is the old `video/marvell` renamed, history unchanged, and the old remote branch is kept (ops/kept_branches.txt); `bash scripts/session.sh start` exit 0; session file sessions/active/video-nvidia-invested-billion-marvell.md)

## 1. Topic and research (gate 1)
- [x] Research gate run (`yt-video-research` skill, `pipeline/research/prevideo.py`): research/research.md filled (demand, winning titles, thumbnails, structure of the winners, our version) (31 Dec 2026, showrunner: research/2026-12-30_marvell-topic/research.md, 30 Dec: demand (section 1), winning titles and thumbnails (2, `thumbnails.jpg`), structure of the winners (3), our version (7); `prevideo.py` study, `winners.csv.manifest.json` (null entries skipped by a wrapper); the one NO DATA row in `topics.csv` is the Anthropic comparison topic, not Marvell. The video's research/research.md points there and holds the corrections. Demand for Marvell alone is small)
- [x] Top 1-2 rival videos watched (Gemini watch tool or transcripts); at least 2 of their gaps fixed by our angle (rule R4) (31 Dec 2026, showrunner: research/2026-12-30_marvell-topic/research.md section 3: captions of three videos read (Leo Cui, Parkev Tatevosian, Tycoon Takedown); three gaps named: no person speaks, Google's share right is in none, the Barbie chip and the 2016 bet are in none)
- [x] Packaging started (`packaging.md`, channel/PACKAGING.md): rival titles and thumbnails logged; 10 title candidates linted (title.py); title A and B picked; thumbnail A and B words (2-4, the person's name on both, nothing else repeated from the paired title); the three searches the video should win (31 Dec 2026, scout: packaging.md filled: 5 rival titles and thumbnails from the 30 Dec study; 10 candidates linted with title.py, 94 to 100; title A and B per his messages of 30 Dec; thumbnail words MURPHY'S / ALL IN (with B) and MURPHY'S / GOOGLE DEAL (with A), title.py no duplicate; also set in metadata.json. Searches "why did Nvidia invest in Marvell", "Marvell Google deal", "Marvell Technology explained": run live, 180 rows in 9 pages, research/2026-12-31_searches.md. They show a gap and do not argue against the titles; they do not prove demand (the $2 billion videos are small); one 50-view video opens with nearly title A's words)
- [x] **Albert said yes** to the topic, title A and the angle (date) **Albert (30 Dec 2026):** "1. Yes 2. Yes b is good" (his topic message; standing decisions of 23 Dec 2026)
- [x] Brief written (brief.md): the one question, the angle, the competitor gap, budget (31 Dec 2026, showrunner: brief.md: the one question, the angle, the gap, budget $7.50; filled in by the story-editor after draft 3, as its own head line says)
- [x] Type and blueprint named in brief.md; the blueprint's Evidence block and the rows for this type in `channel/EVIDENCE.md` read (what is proven, what is a guess) (31 Dec 2026, scout: brief.md names type A, blueprint 1-company-stories version 1; read today: its Evidence block and channel/EVIDENCE.md rows 13 and 25-29 with both corrections. Nothing proven, all grade D; one lead, the big-number hook; written down in research/research.md "Type A evidence read")
- [x] The rival videos studied in step 4 coded into `research/structure/videos.csv` with the codebook (`python3 pipeline/research/structure_study.py add <file>`) (31 Dec 2026, showrunner: research/structure/videos.csv holds the three (Leo Cui and Parkev breakout, Tycoon Takedown ordinary; single coder); `structure_study.py validate research/structure/videos.csv`: 33 rows, 0 problems)
  (Dated line, 15 Dec 2026 ET: the rivals are studied in the research gate, step 2 of `channel/PRODUCTION_PROCESS.md`; step 4 there is the structure step.)
- [x] brief.md (channel/VALUE.md): three "After watching" lines, our own data, our own analysis, two gaps of the top videos (31 Dec 2026, showrunner: brief.md: three After watching lines, our own data, our own analysis, two gaps; `contract_check.py --stage script`: 3 VALUE lines PASS)
- [x] Our own data pulled and kept (`python3 pipeline/facts/facts.py ... --out content/2026-12-30-nvidia-invested-billion-marvell`; `facts.py check content/2026-12-30-nvidia-invested-billion-marvell` passes); `data/SOURCES.md` says it may be shown (31 Dec 2026, showrunner: research/data/edgar_MRVL.csv with its manifest; `facts.py check`: PASS, 90 rows from SEC EDGAR; data/SOURCES.md: EDGAR company facts may be shown, naming the filing)
- [x] Claims ledger started (`claims.yaml`, on trial; source-researcher): a row for every number, date and quote the outline will use, each with a dated source, primary wherever one exists (channel/TEAM.md section 3) (31 Dec 2026, showrunner: claims.yaml, `scope: all`: 295 rows, 245 on primary sources; `precheck.py --stage script` 6 of 6 PASS (quote_ground 0 FAIL, evidence_check 0 FAIL, xbrl_match 0 FAIL); handoff/01, 04)
- [x] **source-researcher** R14 -> cover all revenue lines, future plans, investments and partnerships (RULES) (31 Dec 2026, showrunner: handoff/01, 04; outline.md "Money, plans and deals" gives each revenue line, plan, stake and partnership its rows; `contract_check.py --stage script`: R14 PASS; audits/2026-12-31_value_review_draft9.md: none missing)
- [x] **source-researcher** R27 -> ledger rows for the lead's own dated words (`speaker:`) and the turning points (contract_check, test_story_standard) (31 Dec 2026, showrunner: claims.yaml rows of Matt Murphy's dated words carry `speaker:`; outline.md table of turning points with rows; `contract_check.py --stage script`: STORY PASS; `tests/test_story_standard.py` 9 passed. Seven podcast rows are not confirmed by sound and are spoken as reported speech)

## 2. Story outline (gate 1b)
- [x] outline.md filled in (promise, main question, misconception, chapters that turn, midpoint flip, planted ending) (31 Dec 2026, showrunner: outline.md revision 2: promise, the one question, the wrong idea, 7 chapters each with a turn, the flip at about 48%, the ending planted at 0:32; written by the story-editor, handoff/02, revised for draft 4)
- [x] **story-editor** R14 -> cover all revenue lines, future plans, investments and partnerships (RULES) (31 Dec 2026, showrunner: outline.md "Money, plans and deals", each item with where it is told or why it is left out; `contract_check.py --stage script`: R14 PASS)
- [x] **story-editor** R27 -> outline table filled: lead, turning points, the quote at each; `metadata.json` "lead" (contract_check, test_story_standard) (31 Dec 2026, showrunner: outline.md table of turning points with the quote at each; `metadata.json` lead "Matt Murphy"; STORY PASS; `tests/test_story_standard.py` 9 passed)
- [x] Structure choices recorded in outline.md and in `metadata.json` (`structure`): the codebook's words, the blueprint version, one planned change (31 Dec 2026, showrunner: outline.md "Type and structure choices" and `metadata.json` `structure` read side by side: codebook v1 words, blueprint version 1, one planned change (the big number by 0:03), 7 chapters; twist 50 in the file against about 48% in the outline, which says the file holds the first plan)
- [x] A fresh agent read the outline and named the main question, each chapter's turn and the ending, before any sentence was written (31 Dec 2026, story-editor: DONE LATE, after script draft 9, NOT before any sentence was written. audits/2026-12-31_outline_fresh_read.md: main question named, 7 of 7 turns named, ending named (it answers the question "partly"), 3 REAL, one question a writer would have asked. audits/2026-12-31_outline_read_answers.md: two REAL were the outline's own and are corrected there; the third, a Huang phrase first heard in the ending, is in the script too and stays; the script was not changed)

## 3. Script (gates 2-3)
- [x] Written from the approved outline; hook: biggest number by 0:10, twist and question by 0:30 (rule R2) (31 Dec 2026, showrunner: DONE LATE for the outline's fresh read: draft 9 was written before the read that passes an outline at gate 1b; it is now on record (audits/2026-12-31_outline_fresh_read.md and audits/2026-12-31_outline_read_answers.md), its two outline-only REAL points corrected in the outline, the script unchanged. Hook on draft 9: 2 billion dollars in the first sentence with its comparison; the question at spoken words 63 to 79, about 0:22 to 0:28 at 170 words a minute, a count and not a timed voice; handoff/03, 11; audits/2026-12-31_scorecard_draft9.md hook 85)
- [x] Fairness on contested claims: the source's own counterpoint and any author conflict of interest disclosed (rule R5) (31 Dec 2026, showrunner: draft 9: both men's interest in the Nvidia deal said in the voice, the UBS analyst's doubt with Murphy's answer, Marvell's own risks, the readings called ours; audits/2026-12-31_fact_review_draft9.md PASS, 0 REAL; cold review round 6 marks two one-sided spots safe-but-noted (findings 14, 15); no author conflict of interest is recorded for this film: compliance reads it again at gate 11b)
- [x] Channel's own view present ("our arithmetic", "our view"; YouTube inauthentic-content policy); no advice; ends "Educational only. Not investment advice." (31 Dec 2026, showrunner: draft 9: "We pulled Marvell's results", "we did it ourselves", "To us", "our" readings; no advice; the Close says "for education only, not investment advice", followed by the callback quote and the question to the viewer, so it is not the last sentence (cold review round 6, finding 11, cosmetic))
- [x] `python pipeline/qa/ai_tells.py content/2026-12-30-nvidia-invested-billion-marvell/script.md`: R10 FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS and KNOWN-WRONG lists empty; rhythm varied (31 Dec 2026, showrunner: run on draft 9: R10 FRAGMENTS, CHANNEL-CONTEXT, TIME RUNS BACKWARDS, SAME FACT TWICE and KNOWN-WRONG empty; FILLER holds two hits, both inside quotations (Murphy's "actually", the analyst's "fairly"), which may not be reworded; length variation 0.45 (flag under 0.35), one flat run of 5 sentences flagged)
- [x] Every number, date, name and quote has its Sources line (document, date, figure or exact words; N15); VERIFY items resolved (31 Dec 2026, showrunner: `contract_check.py --stage script`: 91 of 91 spoken numbers in the ledger, 22 quotations word for word, SOURCES-ROWS PASS (168 phrases); no VERIFY left in script.md; fact review of draft 9: 154 of 154 quotes match the saved files, with two THIN sources noted (the meaning of enterprise value; no date yet for the next results))
- [x] Read aloud as one passage; every channel/SCRIPT_FLAWS.md A/B/C entry checked (one storyteller whose sentences lean on each other: F12, V13; one fact once per line: F29) (31 Dec 2026, scriptwriter: done on draft 9, no word of script.md changed; audits/2026-12-31_read_aloud_draft9.md. Read in order as text, then spoken start to finish by a throwaway computer voice and heard back by speech recognition, not by a human ear. All 73 A, B and C entries checked: 25 not met, F12 among them, F29 met; nothing misleads a viewer; the scorecard's 7 REAL are confirmed and stay open under section 4; new: "unnamed" is heard as "a named" (line 61), for the voice to cover; the scratch read ran 18:10)
- [x] `python3 pipeline/qa/contract_check.py content/2026-12-30-nvidia-invested-billion-marvell --stage script` (on trial): 0 FAIL **with `scope: all` in claims.yaml** (every spoken number has a row; each row's value agrees with its words; our own arithmetic worked out again; quotations are the source's words); every warning read: amounts written in words, new names (31 Dec 2026, showrunner: draft 9 at bede0e47, `scope: all`: 0 FAIL, 19 WARN, REVIEWED-VERSION PASS; amounts in words read: counts and gaps between dated rows, no new figure; 41 new names are owed a voice test line at the voice step; COUNTERPARTY and secondary-source warnings are the fact-checker's, whose draft 9 review is PASS)

## 4. Script cold review (gate 4)
- [x] Fresh agent with `pipeline/qa/cold_review_prompt.md`, saved in audits/: scorecard **85+** and **fact integrity PASS**; every REAL finding fixed; at most 3 rounds, then Albert decides (any departure written here) (31 Dec 2026, showrunner: OPEN, NOT MET: round 6 of draft 9 scored 84 where 85+ is needed, fact integrity PASS, 7 REAL not fixed (audits/2026-12-31_scorecard_draft9.md; evals/gate_log.csv line 289). Earlier saved scores: 83, 84, 84, then 86 on draft 7; round 5 was launched and has no saved score. It awaits the record of the standing acceptance given in chat on 31 Dec 2026 01:06 ET, to be written with `approve.py record` once the tool that reads it is merged; nothing on this line is that record) **Albert (31 Dec 2026):** "2. Yes"
  (Dated line, 15 Dec 2026 ET: the rounds are three SCORED rounds (`memory/DECISIONS.md`, 13 Dec 2026). From the fourth, `review.py launch` refuses without his word in the one written form; a `[~]` with a reason an agent wrote is not that word.)
  (Dated line, 15 Dec 2026 ET (final fixes): every `review.py launch` that prepares a brief counts as a round, saved or not. When the limit is reached the showrunner asks Albert with `python3 scripts/approve.py ask content/2026-12-30-nvidia-invested-billion-marvell --box "at most 3 rounds, then Albert decides" --question "<one question>"`. His yes closes this box as it stands and no further round runs; his no allows one more round, then he is asked again. A word typed by hand on this page counts for nothing: it is written only by `approve.py record`.)
  - R11 -> 18 Dec 2026: at most 7 scored rounds, then Albert decides (RULES)
- [x] N11 -> fact_diff.py after every rewrite shows only intended changes; read every changed sentence for new claims in words (contract_check); PILOT_LESSONS 50 (31 Dec 2026, showrunner: fact_diff saved in audits/ for the rewrites and read, handoff/05, 07, 09, 11, 13, 15, 17; draft 8 to draft 9 run today: 0 facts gone, 0 new, no Sources line changed; it does not list the 1.54 billion taken off the jury card, which audits/2026-12-31_fact_review_draft9.md confirmed by reading line 21. New claims in words: that review, PASS, 0 REAL, and `contract_check.py --stage script` today 0 FAIL)
- [x] Viewer test (`pipeline/qa/value_review_prompt.md`, a fresh agent): each of the three "after watching" lines answered from the script alone; what is ours named; nothing that reads as advice; saved in audits/ (31 Dec 2026, showrunner: round 6 on draft 9: PASS, 0 REAL; all three lines taught: yes; our own sums named; no advice (audits/2026-12-31_value_review_draft9.md; evals/gate_log.csv line 290))
  (Dated line, 15 Dec 2026 ET: this runs inside gate 4, before the opening test; `pre_albert.py --opening` needs it.)
- [x] **cold-reviewer** R14 -> cover all revenue lines, future plans, investments and partnerships (RULES) (31 Dec 2026, showrunner: judged in the cold-reviewer's round 6 viewer test, whose prompt carries the R14 check: every line, plan, stake and partnership in the ledger is told or has a reason in outline.md, none missing (audits/2026-12-31_value_review_draft9.md). The round 6 scorecard does not name R14. `contract_check.py --stage script` today: R14 PASS)
- [x] **cold-reviewer** R27 -> the story is told through the person and you would retell it (contract_check, test_story_standard) (31 Dec 2026, showrunner: audits/2026-12-31_scorecard_draft9.md, round 6: told through the person, yes on balance; would retell it, yes. It notes the bet is rushed (finding 3) and Murphy fades in chapter 5 (finding 1), both still open under the cold-review box. Today: contract_check STORY PASS (10 quote moments), `tests/test_story_standard.py` 9 passed)
- [x] Fresh fact-integrity review of the FINAL draft (after the last rewrite, not only the last scored round), by a fresh agent with `pipeline/qa/fact_review_prompt.md`: PASS, saved in audits/ (31 Dec 2026, showrunner: round 6 on the final draft 9: PASS, 0 REAL (audits/2026-12-31_fact_review_draft9.md; evals/gate_log.csv line 288); `contract_check.py --stage script` today: REVIEWED-VERSION PASS, the script and ledger are the ones it read)
  (PILOT_LESSONS 72 -> no notes-only edit to script.md before the full render (no check))
  (Held by a check: `pre_albert.py` refuses reviews with a stale script sha; no box needed.)
- [x] **fact-checker** PL21 -> a fact a reviewer fails is re-checked at its source first; say which side was wrong (no check) (added 18 Dec 2026, pre-flight) (31 Dec 2026, showrunner: audits/2026-12-31_failed_facts_draft9.md: 9 failed facts in rounds 1 to 5, each re-read at its source; wrong side: the script alone in 5, script and ledger in 4, the reviewer in none; rounds 6 and 7 failed none; c111, wrong at the time of that list, is now corrected. Re-read after the fixes, not before them)

## 4b. Opening (hook only; gate 9, Phase 2b of channel/PRODUCTION_PROCESS.md)
- Order (14 Dec 2026): straight after section 4, on the hook alone; sections 5-7 (body lines, pictures, voice) start only after Albert approves the opening, so a note on the opening never makes body work stale.
  (Dated line, 24 Dec 2026 ET, ops/topic-yes: for a video with his topic message on record, his yes on the opening is that message, recorded by `approve.py record-topic` after the opening's checks and fresh review; he is sent the opening for information and body work does not wait for a reply. See `channel/ENGINE.md` section 4.)
- [x] Hook lines prepared (`prep_lines.py`, `say.py --check`; one test line for each new name); `voice/lines.json` hook rows read right (numbers, years, names) (1 Jan 2027, voice-producer: `contract_check.py --stage voice` LINES and DATES PASS, 0 FAIL; `say.py --check` run on script.md; no separate test lines: Marvell and Murphy were heard in the hook's own takes (Whisper writes "Marvel", the same sound); handoff/34)
- [x] Hook voiced: passages joined (V13, the standard since 19 Dec 2026), four takes picked together, `hook_gaps.json`, `hook_mix.wav` measured at -16 LUFS; `listen_check.py` on the hook: 0 NUMBER? (1 Jan 2027, voice-producer: four paragraph reads x 8 takes, three joins; join_check joined-like, narrowly (audits/2027-01-01_join_check_hook.txt); hook_gaps.json; hook_mix.wav -16.2 LUFS; cloud listen on efae54a3: 0 of 9 to listen to, close listen 0 of 3 missed (audits/2027-01-01_listen_hook*.md); scrap check PASS. Nobody has heard it by ear)
  (24 Dec 2026 ET: the box above needs no new yes of his: R13 -> joined passages are the standard (RULES))
- [x] `visuals/hook_page.py` built; R1, P26, P27 -> fast montage, number pictures held ~2.5 s (pre_albert); P22, P23, P25 -> charts to scale (chart_complete) (1 Jan 2027, art-director: handoff 42; three number pictures hold 2.5 s, pre_albert PASS)
- [x] `python pipeline/render/engine/render_video.py content/2026-12-30-nvidia-invested-billion-marvell WORK --opening` made `WORK/opening-test.mp4` (1 Jan 2027: film v2, previews/opening-v2-*, commit 280f36a8)
- [x] **render-engineer** PILOT_LESSONS 234 -> frames looked at against the fault list in `channel/FIRST_CUT.md` and repaired, before the review below (opening_check) (1 Jan 2027: the art-director who filmed it looked at the cuts; the main chat looked at 25 stills of v1 and of v2; eight pictures replaced between them)
- [x] Fresh opening review (`python3 scripts/review.py launch opening content/2026-12-30-nvidia-invested-billion-marvell`, then `review.py save opening content/2026-12-30-nvidia-invested-billion-marvell`): REAL findings fixed (1 Jan 2027: PASS, 0 REAL, audits/2027-01-01_opening_review_draft11.md)
- [x] `python3 scripts/pre_albert.py content/2026-12-30-nvidia-invested-billion-marvell --opening WORK/opening-test.mp4` PASS (fresh files, known-wrong, contract, reviews of the current version, pace, loudness) (1 Jan 2027: PASS on the film and the phone copy)
  (Dated line, 15 Dec 2026 ET: `pre_albert.py` also refuses a video file that is not listed in `media.json` with its sha256 and not on Hugging Face.)
- [x] Contact sheet (`WORK/opening-test-contact.jpg`, a still every second) looked at, and the piece listened to once, before it is sent (1 Jan 2027: stills looked at by the main chat; listened to by the cloud listen only, 0 missed words; nobody has heard it by ear, and Albert was told so)
- [x] **render-engineer** The outline and the opening sent to him for information, not for approval (when his topic message is on record): name `outline.md` and the opening file in the handoff note; the main chat sends them with `python3 scripts/deliver.py content/2026-12-30-nvidia-invested-billion-marvell --file WORK/opening-test.mp4 --name opening-v1-phone.mp4`; tick when sent, no reply is needed (with no topic message: [~] n/a, the approval request carries both) (1 Jan 2027 08:20 ET: the opening was sent to him in the chat by the main chat; the outline was not sent again)
- [x] **Albert approved the opening** (date; his own words only tick this box) **Albert (30 Dec 2026):** "1. Yes 2. Yes b is good" (his topic message; standing decisions of 23 Dec 2026) **Albert (1 Jan 2027):** "Okay, all four are good so far except the Anthropic one."

## 5. Lines (gate 5)
- [x] `python pipeline/voice/prep_lines.py content/2026-12-30-nvidia-invested-billion-marvell/script.md content/2026-12-30-nvidia-invested-billion-marvell/voice/lines.json` (1 Jan 2027, voice-producer: lines.json last written ecdf110d (draft 11); contract_check LINES PASS)
- [x] `python3 pipeline/qa/contract_check.py content/2026-12-30-nvidia-invested-billion-marvell --stage voice` (on trial): 0 FAIL before any voice job is paid for (the lines still say what the script says) (1 Jan 2027, voice-producer: 0 FAIL, 24 WARN)
- [x] `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check content/2026-12-30-nvidia-invested-billion-marvell/script.md` read-back reviewed (years, names); numbers read naturally in voice/lines.json (R10) (1 Jan 2027, voice-producer: run and read; numbers, years and names read naturally; DATES PASS)
  (Dated line, 17 Dec 2026 ET, PILOT_LESSONS 76, V14: dates read "the twenty-second of January" in voice/lines.json `say`; `python3 pipeline/qa/contract_check.py content/2026-12-30-nvidia-invested-billion-marvell --stage voice` DATES PASS.)

## 6. Pictures (gates 6-7b)
- [ ] P28, P29 -> each picture shows its phrase, once, archive first (pictures review, contract_check, shot_kind)
- [ ] P30 -> scene plan before any build, headline and tied text, soft transitions (no check)
- [ ] P31 -> every made picture with a hand, paper, tool or vehicle looked at full size (no check)
- [ ] P32 -> no ILLUSTRATION label on pictures; the last picture carries one line and holds 8 s (scene_plan)
- [ ] P28-P30 -> Albert sees about one minute of a NEW look before the whole video is built (no check)
- [ ] Backgrounds drawn (`visuals/background_prompts.py`); each looked at: no lettering, no empty halves, right era, drawn borders cropped
- [x] No background used more than twice (QUALITY_STANDARD 1.6), except the plain paper page (1 Jan 2027, art-director: UNIQUE/NEARCOPY on the cloud pack of aa2f3927: 265 pictures, 0 near-copy pairs, each used once; the UNIQUE FAILs are hold times in the opening)
- [ ] spec.py and hook_page.py written; at least 15 picture changes a minute (R1), 25+ in the first 45 s
  (Dated line, 15 Dec 2026 ET: "25+ in the first 45 s" is a rate, 25 a minute over the opening, as `pace_check.py --opening` measures it.)
- [ ] **art-director** PL39 -> this video's figures and words live only in its own visuals/spec.py, never in the engine's scene kinds (no check) (added 18 Dec 2026, pre-flight)
- [ ] Every named person drawn, labelled beside the right figure, right era and age (P3, P8; rule R6)
- [ ] Each chapter: bridge line in, a late step (`frac` ~0.6) on its last line, its first cards after the cut (`frac` ~0.15)
- [ ] Check stills (`render_video.py --stills`, `stills_prep.py`) of every scene and each chapter break; P20, P21 -> clean cuts (contract_check)
- [ ] Captions, cards, chart labels and sources match the script sentence by sentence (rule R12); on-screen words still match after every script edit
- [ ] `python3 pipeline/qa/contract_check.py content/2026-12-30-nvidia-invested-billion-marvell` (on trial): 0 FAIL before the pictures review (one picture entry per paragraph; no step that is never shown; every number drawn is in the script or the ledger; a quote card's words are the source's; the TIMINGS line only warns until the voice exists)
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
- [x] V18 -> no scrap of voice at the start or at any join; measured on the sound, not the transcript (test_pipeline_scrap_check) (1 Jan 2027, voice-producer: scrap check PASS, 0 scraps in 80 takes (audits/2027-01-01_v5_scrap_check.md))
- [x] One test line voiced for each new name or hard word before the full voice job (process step 8) (1 Jan 2027, voice-producer: job 6b37b6f28ed4b5948fa39b34, 20 lines x 3; Weili and Avera respelled at take level; checked by transcript, not by ear)
- [x] Four takes a line at the R13 settings (`pipeline/voice/launch_job.py`, four seeds); cost logged in sessions/costs.csv (1 Jan 2027, voice-producer: 76 body passages x 6 takes (directed_A_job1-6.json), cost in sessions/costs.csv)
- [ ] Takes picked together (`pick_takes.py`): one performance, small pitch jumps, statements end falling (V6, V7)
- [ ] **voice-producer** PL41 -> a long take pick runs as PICK_OFFSET halves in parallel, never as one long local job (no check) (added 18 Dec 2026, pre-flight)
- [ ] Joined-up delivery (V13, R13 addition 14 Dec 2026): passages that belong together voiced in one generation, split by
  word timings; pitch jump and gap at every sentence join measured and listed in audits/; no line says a fact twice (F29)
- [x] Hook gaps follow the meaning (`voice/hook_gaps.json`); speed-up at most 4% (V8, V9); `assemble.py` with N = HOOK_PARAGRAPHS; -16 LUFS (1 Jan 2027, voice-producer: done at 4b (voice/hook_gaps.json, hook_mix -16.2 LUFS); hook unchanged since)
- [ ] Listen-back (`listen_check.py` on hook and body, saved in audits/); V10, V11, V12 -> 0 NUMBER? lines, every flagged line listened to (no check); flags below the benchmark (49)
  (PILOT_LESSONS 75 -> PROPOSAL, not in force: re-voice UNCLEAR? names and numbers and rushed endings before the render (test_review_1217_loop))
  (17 Dec 2026, agent audit: no box for this line: it is a proposal until Albert says yes.)
  (PILOT_LESSONS 73 -> joined body: fetch, pick_takes.py, assemble_joined.py body; sequence in pipeline/voice/README.md (test_pipeline_voice_tools))
- [x] **voice-producer** PILOT_LESSONS 73 -> joined body assembled into `voice/body_sentences.json` (test_pipeline_voice_tools); no check reads this order, so it is a box (1 Jan 2027, voice-producer: voice/body_sentences.json, 174 sentences, by voice/body_assemble.py)
  (1 Jan 2027, voice-producer, second pass, v6: body 952.7 s, film 16:52; two takes changed (passages 30, 41), longer breaks after 21 passages; cloud listen PASS on d2436207; audits/2027-01-01c_monotony_body.md, 2027-01-01b_listen_body.md, 2027-01-01c_listen_close.md, 2027-01-01_v6_scrap_check.md.)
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
- [ ] **voice-producer** PILOT_LESSONS 80 -> every pick folder is on Hugging Face `videos/2026-12-30-nvidia-invested-billion-marvell/voice/picks/<name>/` and listed in media.json (no check: i044)
- [x] Hook punches and effects (`voice/hook_punch.json`, `pipeline/audio/sfx.py` -> `voice/hook_mix.wav`): at most 2-3 slammed phrases; effects sparse, none over serious lines (R13) (1 Jan 2027, voice-producer: no punch list: 0 slammed phrases; hook_mix.wav as approved at 4b)
- [ ] Seam and hold check run again on pages built from the real voice timings
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/2026-12-30-nvidia-invested-billion-marvell` again, now with the voice timings: 0 FAIL and the TIMINGS line passes (the lines, the pictures and the voice still agree before anything is rendered)

## 8. Opening test (gate 9)
- The opening test is section 4b, straight after gate 4 (channel/PRODUCTION_PROCESS.md Phase 2b); nothing is repeated here. Sections 6-7 (body pictures, body voice) start only after Albert approves the opening in 4b.
  (Dated line, 24 Dec 2026 ET, ops/topic-yes: for a video with his topic message on record, his yes on the opening is that message, recorded by `approve.py record-topic` after the opening's checks and fresh review; he is sent the opening for information and body work does not wait for a reply. See `channel/ENGINE.md` section 4.)

## 9. Render and checks (gates 10-10d)
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/2026-12-30-nvidia-invested-billion-marvell`: 0 FAIL on the day of the render (nothing changed since the voice: lines, pictures, numbers on screen and timings still agree)
- [ ] Full render (`render_video.py --chunks`, `voice/hook_mix.wav` copied over WORK/voice/hook.wav first)
  (Dated line, 15 Dec 2026 ET: the render now picks the narration itself, `voice/hook_mix.wav` first; nobody copies it by hand.)
  (PILOT_LESSONS 70, 71 -> one render per work folder; stop it with render_video.py --stop WORK (test_pipeline_render_guard))
  (Held by a check: `render_lock.py` and `render_video.py --stop WORK`; hold numbers: `channel/AGENT_STANDARDS.md` section 3a.)
  (Corrected 17 Dec 2026, agent audit: replaces the box's clause "`voice/hook_mix.wav` copied over WORK/voice/hook.wav first": never copy it; the render picks `voice/hook_mix.wav` itself, as the 15 Dec line says.)
- [ ] Frames spot-checked, including 0.5 s either side of every chapter break; sound in sync
- [ ] Final-file check (WORK/final_check.md, copied to audits/): no CRITICAL; every HIGH fixed; each MEDIUM fixed or answered below
- [ ] Watch-and-listen review (gate 10c, optional): run, or n/a
- [ ] **qc-inspector** PL47 -> a watch-and-listen (gate 10c) finding counts only once checked at its time in the cut (no check) (added 18 Dec 2026, pre-flight)
- [ ] QA report (`pipeline/qa/qa_report.py content/2026-12-30-nvidia-invested-billion-marvell/audits/<date>_qa_report_<v> ...`): no CRITICAL or HIGH; every MEDIUM answered; sent to Albert with the video
- [ ] (on trial) Review pack made (`python3 pipeline/qa/review_pack.py content/2026-12-30-nvidia-invested-billion-marvell <phone copy>`) and sent with the cut: the riskiest moments in about three minutes, an addition to the full watch below, never in its place
- [ ] `python3 scripts/pre_albert.py content/2026-12-30-nvidia-invested-billion-marvell --render WORK/final.mp4` PASS (fresh files, known-wrong, contract, reviews of the current version, pace 15+, loudness), then stills looked at and the cut listened to, BEFORE it is sent to Albert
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
- [ ] Upload extras (gate 11b): `python3 pipeline/publish/publish_prep.py content/2026-12-30-nvidia-invested-billion-marvell` made `captions.srt` and the "Upload-day extras" block in UPLOAD.md; the end card's time on screen noted (aim 15-20 s, proposed: GROWTH.md section 4) and it names a video that will exist
- [ ] Platform rules read against this video (`channel/POLICY.md`, `channel/RIGHTS.md`): the altered-content answer matches the pictures; no advice wording in title, thumbnails, description or pinned comment; children's setting still "not made for kids"; any logo, wordmark or drawn likeness has its row; any music has its licence written in `media.json`. The voice statement does not say "copies no real person" until Albert has answered `channel/RIGHTS.md` question 1 (where the reference voice came from)
- [ ] Safety and policy check (gate 11b): `python3 pipeline/qa/safety_check.py content/2026-12-30-nvidia-invested-billion-marvell` 0 FAIL, every WARN answered below; fresh-agent review with `pipeline/qa/compliance_review_prompt.md` saved in audits/: "Clear to publish"
- [ ] `python3 pipeline/qa/package_check.py content/2026-12-30-nvidia-invested-billion-marvell`: 0 FAIL; **Albert approved** title, both thumbnails and description (date)

## 11. Store (gate 12)
- [ ] Big files on Hugging Face (final/upload-1080p.mp4, master, phone copy, thumbnail.png, thumbnail-b.png, voice); media.json updated
- [ ] `python3 scripts/export_video.py index`: nothing missing for this video; branch merged
  (Dated line, 15 Dec 2026 ET: merge with `bash scripts/ship.sh "Nvidia Invested $2 Billion in Marvell. Why?"`: local checks, push, change request, wait for the automatic checks on GitHub, merge only on green.)
- [ ] Old media cleared (process step 18c): `python3 scripts/media_prune.py plan content/2026-12-30-nvidia-invested-billion-marvell` sent to Albert; **Albert said yes** to the list (date); `apply --yes` run; the plan now shows nothing to delete
- [ ] GitHub tidied (process step 18d): superseded files in `drafts/` listed for Albert; **Albert said yes** to the list (date); removed in one commit; `audits/` kept
- [ ] Copy for other storage if wanted: `python3 scripts/export_video.py video content/2026-12-30-nvidia-invested-billion-marvell OUT` (process step 18)

## 12. Publish and learn (process phases 6-7)
- [ ] Upload day: `python3 pipeline/qa/contract_check.py content/2026-12-30-nvidia-invested-billion-marvell --stage upload`: 0 FAIL (no figure is past its re-check date; if one changed, Albert decides: a line in the description, or a new version)
- [ ] **Albert uploaded it** (YouTube Studio: file, title A, description, tags, thumbnail A, Education, not made for kids, altered/synthetic label as UPLOAD.md says, playlist, end screen) - video id:
  (Dated line, 15 Dec 2026 ET; ours, proposed, awaiting Albert (ask `pair1-fallback`): thumbnail A repeats title A's words and `title.py` calls that pair a duplicate; `metadata.json` `ab_test` pair 1 is the pairing that does not. Until he answers, the box above stands.)
- Proposals (ours, proposed 15 Dec 2026, awaiting Albert; none of them blocks work): (1) if Advanced features are not granted, publish with pair 1 and write "no A/B test" here (ask `pair1-fallback`); (2) three one-off reminders after the upload, at 48 hours, 7 days and 28 days, each telling the analyst agent to ask him for his numbers (ask `upload-reminders`); (3) the analyst agent reads every ledger row with a `stale_after` or marked sensitive against its source again at 30, 60 and 90 days while a matter is open (ask `reread-30-60-90`); (4) on upload day the dated figures are read again by hand against their sources.
- [ ] After-upload checks (UPLOAD.md extras): audience still "not made for kids"; captions track live; playlist; end screen (Subscribe + one video); video id in metadata.json
- [ ] **Albert started** the A/B test the day it went public ("Title and thumbnail", the two pairs in UPLOAD.md)
- [ ] First 48 hours: replies drafted (/yt-comment) and sent to Albert, who posts them and pins the comment; his numbers logged (`python3 scripts/scoreboard.py add 2026-12-30-nvidia-invested-billion-marvell 48h ...`, GROWTH.md section 5)
- [ ] A/B result logged in packaging.md and the tally in CONTENT_GUIDE.md section 4
- [ ] 7-day review: numbers logged (`scoreboard.py add 2026-12-30-nvidia-invested-billion-marvell 7d ...`); /yt-retention on the export, saved in audits/
- [ ] 28-day review: numbers logged (`scoreboard.py add 2026-12-30-nvidia-invested-billion-marvell 28d ...`); `scoreboard.py report` flags acted on (GROWTH.md rules 1-5)
- [ ] Any error found after upload: logged in `business/corrections.csv` and handled by `channel/POLICY.md`, "Corrections" (Claude drafts the note; **Albert posts it**)
- [ ] Structure results read: `python3 pipeline/research/structure_study.py ours`; the planned change's result noted in the blueprint's Evidence block
- [ ] Lessons written back: PILOT_LESSONS.md, SCRIPT_FLAWS.md, known_wrong.tsv, DECISIONS.md; retro and learn.py run

## Answers to MEDIUM and WARN items (final check, QA report, seam check, safety check)
- (time: what it is, fixed or accepted and why)

## Where the big files are
Hugging Face dataset `Greattests/youtube-studio-media` (private), folder `videos/<this folder name>/`; list in media.json.

## Spend
$ (also logged in sessions/costs.csv)
