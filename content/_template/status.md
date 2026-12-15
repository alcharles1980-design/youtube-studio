# Status and checklist: <title>

**Now:** <stage>. **Waiting on:** <who / what>.
The boxes follow `channel/QUALITY_STANDARD.md` gates and `channel/PRODUCTION_PROCESS.md` steps, in order. Tick a box only
when the check has actually been run; write the date, what was found and the audit file. A box that does not apply, or
an exception Albert accepted: mark it `[~]` and write "n/a" or the exception and why (`[ ]` means still open: the engine,
`python3 scripts/engine.py board`, reads these marks). A box with **Albert** in bold is his: prepare it, ask, add "(asked <date>)" to the box, never tick it. **Albert's word on any box has ONE written form (15 Dec 2026, which is 14 Dec 2026 ET): `**Albert (D Mon YYYY):** "his words"`** (his own words in straight or curly quotes, at least one character, the date as `14 Dec 2026`); only that closes or ticks his box, and `engine.py check` and `contract_check.py` (GATE-4) read exactly it. "Waiting for Albert to say ...", "Albert's yes pending", "Ask Albert for his yes on ..." and "Albert accepted ..." are not his word. The same note parks any box that is waiting for something only he can give (his numbers after an upload).
Who is first to handle each section: `channel/TEAM.md` (`engine.py next` names the agent). Each stage ends with a note in `handoff/`; when a section is finished the showrunner logs it: `python3 scripts/evals.py log <folder> "<section>" <agent> rounds=N`.

## 0. Start
- [ ] Branch `video/<slug>` made and pushed (the push is the claim: channel/ENGINE.md section 3) and session started (`bash scripts/session.sh start`); this "Now" line set (process step 1); `python3 scripts/state.py show` read, and `python3 scripts/state.py write` run before every handover and at the end of every pass (it regenerates the session file, state.json, the "Now" block and the board; `state.py check` fails when they are stale)

## 1. Topic and research (gate 1)
- [ ] Research gate run (`yt-video-research` skill, `pipeline/research/prevideo.py`): research/research.md filled (demand, winning titles, thumbnails, structure of the winners, our version)
- [ ] Top 1-2 rival videos watched (Gemini watch tool or transcripts); at least 2 of their gaps fixed by our angle (rule R4)
- [ ] Packaging started (`packaging.md`, channel/PACKAGING.md): rival titles and thumbnails logged; 10 title candidates linted (title.py); title A and B picked; thumbnail A and B words (2-4, the person's name on both, nothing else repeated from the paired title); the three searches the video should win
- [ ] **Albert said yes** to the topic, title A and the angle (date) (his word: `python3 scripts/approve.py record content/<folder> --box "<box text>" --words "<his exact words>"`)
- [ ] Brief written (brief.md): the one question, the angle, the competitor gap, budget
- [ ] Type and blueprint named in brief.md; the blueprint's Evidence block and the rows for this type in `channel/EVIDENCE.md` read (what is proven, what is a guess)
- [ ] The rival videos studied in step 4 coded into `research/structure/videos.csv` with the codebook (`python3 pipeline/research/structure_study.py add <file>`) (the rivals are studied in the research gate, step 2 of channel/PRODUCTION_PROCESS.md, not step 4)
- [ ] brief.md (channel/VALUE.md): three "After watching" lines, our own data, our own analysis, two gaps of the top videos
- [ ] Our own data pulled and kept (`python3 pipeline/facts/facts.py ... --out content/<folder>`; `facts.py check content/<folder>` passes); `data/SOURCES.md` says it may be shown
- [ ] Claims ledger started (`claims.yaml`, on trial; source-researcher): a row for every number, date and quote the outline will use, each with a dated source, primary wherever one exists (channel/TEAM.md section 3)

## 2. Story outline (gate 1b)
- [ ] outline.md filled in (promise, main question, misconception, chapters that turn, midpoint flip, planted ending)
- [ ] Structure choices recorded in outline.md and in `metadata.json` (`structure`): the codebook's words, the blueprint version, one planned change
- [ ] A fresh agent read the outline and named the main question, each chapter's turn and the ending, before any sentence was written

## 3. Script (gates 2-3)
- [ ] Written from the approved outline; hook: biggest number by 0:10, twist and question by 0:30 (rule R2)
- [ ] Fairness on contested claims: the source's own counterpoint and any author conflict of interest disclosed (rule R5)
- [ ] Channel's own view present ("our arithmetic", "our view"; YouTube inauthentic-content policy); no advice; ends "Educational only. Not investment advice."
- [ ] `python pipeline/qa/ai_tells.py content/<folder>/script.md`: R10 FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS and KNOWN-WRONG lists empty; rhythm varied
- [ ] Every number, date, name and quote has its Sources line (document, date, figure or exact words; N15); VERIFY items resolved
- [ ] Read aloud as one passage; every channel/SCRIPT_FLAWS.md A/B/C entry checked (one storyteller whose sentences lean on each other: F12, V13; one fact once per line: F29)
- [ ] `python3 pipeline/qa/contract_check.py content/<folder> --stage script` (on trial): 0 FAIL **with `scope: all` in claims.yaml** (every spoken number has a row; each row's value agrees with its words; our own arithmetic worked out again; quotations are the source's words); every warning read: amounts written in words, new names

## 4. Script cold review (gate 4)
- [ ] Fresh agent with `pipeline/qa/cold_review_prompt.md`, saved in audits/: scorecard **85+** and **fact integrity PASS**; every REAL finding fixed; at most 3 scored rounds, then Albert decides (any departure written here; from the fourth round `scripts/review.py` needs his word in the one written form, and a `[~]` with a reason an agent wrote does not count); the reviewer writes its own report: `python3 scripts/review.py launch cold content/<folder>` builds its brief (stamps and tool outputs), then `python3 scripts/review.py save cold content/<folder>` checks it, logs the round and files the suggestion
- [ ] After every rewrite: `python pipeline/qa/fact_diff.py git:<rev>:content/<folder>/script.md content/<folder>/script.md` shows only intended changes (N11), AND every changed sentence read for new claims made in words (fact_diff sees only numbers; PILOT_LESSONS 50)
- [ ] Viewer test (`pipeline/qa/value_review_prompt.md`, a fresh agent): each of the three "after watching" lines answered from the script alone; what is ours named; nothing that reads as advice; saved in audits/ (this runs inside gate 4, BEFORE the opening test: `pre_albert.py --opening` needs it); the reviewer writes its own report: `python3 scripts/review.py launch viewer content/<folder>` builds its brief (stamps and tool outputs), then `python3 scripts/review.py save viewer content/<folder>` checks it, logs the round and files the suggestion
- [ ] Fresh fact-integrity review of the FINAL draft (after the last rewrite, not only the last scored round), by a fresh agent with `pipeline/qa/fact_review_prompt.md`: PASS, saved in audits/; the reviewer writes its own report: `python3 scripts/review.py launch fact content/<folder>` builds its brief (stamps and tool outputs), then `python3 scripts/review.py save fact content/<folder>` checks it, logs the round and files the suggestion

## 4b. Opening (hook only; gate 9, Phase 2b of channel/PRODUCTION_PROCESS.md)
- Order (14 Dec 2026): straight after section 4, on the hook alone; sections 5-7 (body lines, pictures, voice) start only after Albert approves the opening, so a note on the opening never makes body work stale.
- [ ] Hook lines prepared (`prep_lines.py`, `say.py --check`; one test line for each new name); `voice/lines.json` hook rows read right (numbers, years, names)
- [ ] Hook voiced: passages joined (V13, on Albert's yes), four takes picked together, `hook_gaps.json`, `hook_mix.wav` measured at -16 LUFS; `listen_check.py` on the hook: 0 NUMBER?
- [ ] `visuals/hook_page.py` built: a fast montage (R1, P26), a number or comparison picture held ~2.5 s or more (P27); stills of every hook chart at several moments: to scale, inside the frame, no placeholder number, one colour (P22, P23, P25)
- [ ] `python pipeline/render/engine/render_video.py content/<folder> WORK --opening` made `WORK/opening-test.mp4`
- [ ] Fresh opening review (`python3 scripts/review.py launch opening content/<folder>`, then `review.py save opening content/<folder>`): REAL findings fixed
- [ ] `python3 scripts/pre_albert.py content/<folder> --opening WORK/opening-test.mp4` PASS (fresh files, known-wrong, contract, reviews of the current version, pace, loudness; it also refuses a file that is not stored on Hugging Face and listed in media.json)
- [ ] Contact sheet (`WORK/opening-test-contact.jpg`, a still every second) looked at, and the piece listened to once, before it is sent
- [ ] **Albert approved the opening** (date; his own words only tick this box; record them with `python3 scripts/approve.py record content/<folder> --box "<box text>" --words "<his exact words>"`)

## 5. Lines (gate 5)
- [ ] `python pipeline/voice/prep_lines.py content/<folder>/script.md content/<folder>/voice/lines.json`
- [ ] `python3 pipeline/qa/contract_check.py content/<folder> --stage voice` (on trial): 0 FAIL before any voice job is paid for (the lines still say what the script says)
- [ ] `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check content/<folder>/script.md` read-back reviewed (years, names); numbers read naturally in voice/lines.json (R10)

## 6. Pictures (gates 6-7b)
- [ ] Backgrounds drawn (`visuals/background_prompts.py`); each looked at: no lettering, no empty halves, right era, drawn borders cropped
- [ ] No background used more than twice (QUALITY_STANDARD 1.6), except the plain paper page
- [ ] spec.py and hook_page.py written; at least 15 picture changes a minute (R1), 25+ in the first 45 s (a rate: 25 a minute over the opening, as `pace_check.py` measures it)
- [ ] Every named person drawn, labelled beside the right figure, right era and age (P3, P8; rule R6)
- [ ] Each chapter: bridge line in, a late step (`frac` ~0.6) on its last line, its first cards after the cut (`frac` ~0.15)
- [ ] Check stills (`render_video.py --stills`, `pipeline/qa/stills_prep.py`) of every scene and either side of every chapter break looked at against SCRIPT_FLAWS E (P20, P21); no card hidden behind a headline or name card
- [ ] Captions, cards, chart labels and sources match the script sentence by sentence (rule R12); on-screen words still match after every script edit
- [ ] `python3 pipeline/qa/contract_check.py content/<folder>` (on trial): 0 FAIL before the pictures review (one picture entry per paragraph; no step that is never shown; every number drawn is in the script or the ledger; a quote card's words are the source's; the TIMINGS line only warns until the voice exists)
- [ ] Pictures cold review by a fresh agent (`pipeline/qa/visual_review_prompt.md`) saved in audits/; REAL findings fixed and re-shot (`python3 scripts/review.py launch pictures content/<folder>`, then `save pictures`)
- [ ] Seam and hold check (gate 7b, `python pipeline/qa/seam_stills.py WORK`): hold map 0 HIGH, every MEDIUM answered below, seam sheets looked at

## 7. Voice (gate 8)
- [ ] One test line voiced for each new name or hard word before the full voice job (process step 8)
- [ ] Four takes a line at the R13 settings (`pipeline/voice/launch_job.py`, four seeds); cost logged in sessions/costs.csv
- [ ] Takes picked together (`pick_takes.py`): one performance, small pitch jumps, statements end falling (V6, V7)
- [ ] Joined-up delivery (V13, R13 addition 14 Dec 2026): passages that belong together voiced in one generation, split by
  word timings; pitch jump and gap at every sentence join measured and listed in audits/; no line says a fact twice (F29)
- [ ] Hook gaps follow the meaning (`voice/hook_gaps.json`); speed-up at most 4% (V8, V9); `assemble.py` with N = HOOK_PARAGRAPHS; -16 LUFS
- [ ] Listen-back (`listen_check.py` on hook and body, saved in audits/): 0 NUMBER? lines (V10); every UNCLEAR?, RUSHED END? and ENDS RISING/FLAT? line listened to, take swapped where it sounds wrong (V11, V12); fewer flags than the benchmark (49)
- [ ] Hook punches and effects (`voice/hook_punch.json`, `pipeline/audio/sfx.py` -> `voice/hook_mix.wav`): at most 2-3 slammed phrases; effects sparse, none over serious lines (R13)
- [ ] Seam and hold check run again on pages built from the real voice timings
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/<folder>` again, now with the voice timings: 0 FAIL and the TIMINGS line passes (the lines, the pictures and the voice still agree before anything is rendered)

## 8. Opening test (gate 9)
- The opening test is section 4b, straight after gate 4 (channel/PRODUCTION_PROCESS.md Phase 2b); nothing is repeated here. Sections 6-7 (body pictures, body voice) start only after Albert approves the opening in 4b.

## 9. Render and checks (gates 10-10d)
- [ ] (on trial) `python3 pipeline/qa/contract_check.py content/<folder>`: 0 FAIL on the day of the render (nothing changed since the voice: lines, pictures, numbers on screen and timings still agree)
- [ ] Full render (`render_video.py --chunks`, `voice/hook_mix.wav` copied over WORK/voice/hook.wav first)
- [ ] Frames spot-checked, including 0.5 s either side of every chapter break; sound in sync
- [ ] Final-file check (WORK/final_check.md, copied to audits/): no CRITICAL; every HIGH fixed; each MEDIUM fixed or answered below
- [ ] Watch-and-listen review (gate 10c, optional): run, or n/a
- [ ] QA report (`pipeline/qa/qa_report.py content/<folder>/audits/<date>_qa_report_<v> ...`): no CRITICAL or HIGH; every MEDIUM answered; sent to Albert with the video
- [ ] (on trial) Review pack made (`python3 pipeline/qa/review_pack.py content/<folder> <phone copy>`) and sent with the cut: the riskiest moments in about three minutes, an addition to the full watch below, never in its place
- [ ] `python3 scripts/pre_albert.py content/<folder> --render WORK/final.mp4` PASS (fresh files, known-wrong, contract, reviews of the current version, pace 15+, loudness; refuses a file not stored on Hugging Face and listed in media.json), then stills looked at and the cut listened to, BEFORE it is sent to Albert
- [ ] Compared with channel/BENCHMARK.md row by row: meets or beats the pilot's v6, or the reason here
- [ ] **Albert watched it in full** (date); his notes written into RULES / SCRIPT_FLAWS / PILOT_LESSONS the same day (gate 13) (his word: `python3 scripts/approve.py record content/<folder> --box "<box text>" --words "<his exact words>"`)

## 10. Package (gate 11, channel/PACKAGING.md)
- [ ] Thumbnail A (`thumbnail/make_thumbnail.py`, layout 6) and B (`thumbnail/make_thumbnail_b.py`, drawn caricature, never a photo, R6); 1280x720 under 2 MB; checked at phone size; no fake lettering
- [ ] Title A and B in metadata.json and UPLOAD.md (title.py 85+); every number in them in script.md Sources
- [ ] Description: first two lines carry the three searches; chapters, Sources, education-only and synthetic-voice lines
- [ ] Tags 8-15 under 500 characters; exactly 3 hashtags on the description's last line (person, company or event, subject)
- [ ] Chapters from the render's timings (WORK/chapters.json): 0:00 first, 3+, 10 s+ each
- [ ] Pinned comment written; A/B pairs in metadata.json `ab_test` (each thumbnail with the title it does not repeat)
- [ ] Upload extras (gate 11b): `python3 pipeline/publish/publish_prep.py content/<folder>` made `captions.srt` and the "Upload-day extras" block in UPLOAD.md; the end card's time on screen noted (aim 15-20 s, proposed: GROWTH.md section 4) and it names a video that will exist
- [ ] Platform rules read against this video (`channel/POLICY.md`, `channel/RIGHTS.md`): the altered-content answer matches what is in the pictures (drawn real people named; AI-made pictures) and is worded as UPLOAD.md says; the voice statement says "synthetic voice" and does not say "copies no real person" unless `channel/RIGHTS.md` row 1 is closed; no advice wording in the title, thumbnails, description or pinned comment; children's setting still "not made for kids"; any logo, wordmark or drawn likeness has its row in `content/<folder>/visuals/logos/SOURCES.md` or `content/<folder>/refs/SOURCES.md`; any music has its licence written in media.json
- [ ] Safety and policy check (gate 11b): `python3 pipeline/qa/safety_check.py content/<folder>` 0 FAIL, every WARN answered below; fresh-agent review with `pipeline/qa/compliance_review_prompt.md` saved in audits/: "Clear to publish"
- [ ] `python3 pipeline/qa/package_check.py content/<folder>`: 0 FAIL; **Albert approved** title, both thumbnails and description (date) (his word: `python3 scripts/approve.py record content/<folder> --box "<box text>" --words "<his exact words>"`)

## 11. Store (gate 12)
- [ ] Big files on Hugging Face (final/upload-1080p.mp4, master, phone copy, thumbnail.png, thumbnail-b.png, voice); media.json updated
- [ ] `python3 scripts/export_video.py index`: nothing missing for this video; branch merged only with `bash scripts/ship.sh "<title>"` (local checks, push, change request, wait for the automatic checks on GitHub, merge only on green, confirm main is green)
- [ ] Old media cleared (process step 18c): `python3 scripts/media_prune.py plan content/<folder>` sent to Albert; **Albert said yes** to the list (date); `apply --yes` run; the plan now shows nothing to delete (his word: `python3 scripts/approve.py record content/<folder> --box "<box text>" --words "<his exact words>"`)
- [ ] GitHub tidied (process step 18d): superseded files in `drafts/` listed for Albert; **Albert said yes** to the list (date); removed in one commit; `audits/` kept (his word: `python3 scripts/approve.py record content/<folder> --box "<box text>" --words "<his exact words>"`)
- [ ] Copy for other storage if wanted: `python3 scripts/export_video.py video content/<folder> OUT` (process step 18)

## 12. Publish and learn (process phases 6-7)
- [ ] Upload day: `python3 pipeline/qa/contract_check.py content/<folder> --stage upload`: 0 FAIL (no figure is past its re-check date; if one changed, Albert decides: a line in the description, or a new version); and every dated figure read again by hand against its source (every `stale_after`, and the "two things to watch" figures even where the ledger has no date)
- [ ] Upload sheet read before upload: the file reaches Albert on the device he named (`channel/LAUNCH.md` section 5); the pair he starts with is pair 1 from metadata.json `ab_test`; if Advanced features are not granted yet, there is no A/B test and the video goes out with pair 1
- [ ] **Albert uploaded it** (YouTube Studio: file, title A, description, tags, the thumbnail paired with title A in pair 1 of metadata.json `ab_test` (never the thumbnail that repeats the title's words), Education, not made for kids, altered/synthetic label as UPLOAD.md says, playlist, end screen) - video id: (his word: `python3 scripts/approve.py record content/<folder> --box "<box text>" --words "<his exact words>"`)
- [ ] After-upload checks (UPLOAD.md extras): audience still "not made for kids"; captions track live; playlist; end screen (Subscribe + one video); video id in metadata.json
- [ ] **Albert started** the A/B test the day it went public ("Title and thumbnail", the two pairs in UPLOAD.md) (his word: `python3 scripts/approve.py record content/<folder> --box "<box text>" --words "<his exact words>"`)
- [ ] After publishing, dated facts re-read: the analyst agent (`channel/TEAM.md`) reads every ledger row with a `stale_after` or marked sensitive against its source again at 30, 60 and 90 days while a matter is open, and writes what it found; if a status word changed, Claude drafts a dated line for the description and pinned comment and Albert posts it
- [ ] First 48 hours: replies drafted (/yt-comment) and sent to Albert, who posts them and pins the comment; his numbers logged (`python3 scripts/scoreboard.py add <folder> 48h ...`, GROWTH.md section 5)
- [ ] A/B result logged in packaging.md and the tally in CONTENT_GUIDE.md section 4
- [ ] 7-day review: numbers logged (`scoreboard.py add <folder> 7d ...`); /yt-retention on the export, saved in audits/
- [ ] 28-day review: numbers logged (`scoreboard.py add <folder> 28d ...`); `scoreboard.py report` flags acted on (GROWTH.md rules 1-5)
- [ ] Any error found after upload: logged in `business/corrections.csv` and handled by `channel/POLICY.md`, "Corrections" (Claude drafts the note; **Albert posts it**)
- [ ] Structure results read: `python3 pipeline/research/structure_study.py ours`; the planned change's result noted in the blueprint's Evidence block
- [ ] Lessons written back: PILOT_LESSONS.md, SCRIPT_FLAWS.md, known_wrong.tsv, DECISIONS.md; retro and learn.py run

## Answers to MEDIUM and WARN items (final check, QA report, seam check, safety check)
- (time: what it is, fixed or accepted and why)

## Where the big files are
Hugging Face dataset `Greattests/youtube-studio-media` (private), folder `videos/<this folder name>/`; list in media.json.

## Spend
$ (also logged in sessions/costs.csv)
