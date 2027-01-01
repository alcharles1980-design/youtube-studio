# Video checklist (from the faceless finance study, 11 Dec 2026)

Source: research/2026-12-11_faceless-finance-study.md and the Claude Doc
https://claude.ai/artifact/AAjTiBRz7xBHWovSEMACUU. Tick every box before a video goes out; add lessons after each video.

## Albert's word on a status box (15 Dec 2026)
- [ ] One written form, for every box of his, in every `status.md`: `**Albert (D Mon YYYY):** "his words"` (his own words in straight or curly quotes; the date like `14 Dec 2026`). Only that ticks his box or closes gate 4 on his say-so; `python3 scripts/engine.py check` and `contract_check.py` (GATE-4) both read exactly this form. Pending notes ("Waiting for Albert to say ...", "Albert's yes pending", "Ask Albert for his yes ...", "(asked <date>)") are not his word, and a `[~]` reason of "not", "later", "pending", "undecided", "tbd" or "todo" alone is not a reason.

Stage order: written once, in `channel/AGENT_STANDARDS.md` section 2a (the sections of `content/_template/status.md`). [stage-order: 4 > 4b > 5 > 6 > 7 > 9]
(Dated line, 14 Dec 2026 ET (setup review): the heading above says 15 Dec 2026; that rule was written on the evening of 14 Dec 2026 ET. See `channel/QUALITY_STANDARD.md` section 2, "Dates".)

## Topic
- [ ] Answers one money question a normal person has, or explains a big name in the news
- [ ] Fits one of the nine winning formats (explain it simply, "if you don't understand X", the real math, what's happening now,
      history parallel, warning for retirees, numbered list, trading test, money lives)
- [ ] Proof it works: a similar video beat its channel's median at least 5x (/yt-viral or NexLev)
- [ ] We add something others don't: our own numbers, a clearer example, or a history parallel
- [ ] Written for one viewer (retirees and savers pay the most)

## Title
- [ ] About 10 words, with a clear payoff, a number or a question
- [ ] At most one word in capitals, for stress
- [ ] Title and thumbnail say different things that fit together (/yt-package)
- [ ] The promise is fully kept in the video

## Thumbnail
- [ ] One big idea, readable on a phone at a glance
- [ ] Five words or fewer (three is better), saying something the title doesn't
- [ ] A face showing a clear emotion (no real photos of famous people), in the film's own look since 30 Dec 2026
- [ ] Or one simple chart, ideally past vs now ("2008" vs "2026") with "we are here"
- [ ] One device at most: a split "vs", an arrow, or a big round number
- [ ] Red for danger, yellow for the key word, white or dark background chosen on purpose
- [ ] Two thumbnails, both in the film's own realistic look (since 30 Dec 2026, `channel/PACKAGING.md` section 2), both loaded into YouTube Studio A/B testing

## Structure
- [ ] Every box in the structure checklist at the end of channel/STRUCTURE.md
- R14 -> cover all revenue lines, future plans, investments and partnerships (RULES)

## Rules (channel/RULES.md, from the top videos, 12 Dec 2026)
- [ ] R1 Visual beat list written: at least 15 beats a minute (25+ in the opening 45 s); no static shot over 8 s
- [ ] R2 Big number made concrete by 0:10, twist and the question by 0:30; nothing promotional before the hook ends
- [ ] R3 Every figure dated, with unit and source on screen; second-pass number check done before render
- [ ] R4 Core mechanism explained step by step; top 1-2 videos watched; at least two of their gaps fixed
- [ ] R5 Contested claims flagged with both sides; later rulings mentioned
- [ ] (on trial) Every number, date and quote has its row in `claims.yaml`; `python3 pipeline/qa/contract_check.py content/<folder> --stage script`: 0 FAIL
- [ ] R6 Every person named on first appearance; drawn or carded, never photographed; quotes sourced
- [ ] R7 House visual language: newsprint charts, highlighted document crops, Analyst analogies, chapter cards
- [ ] R8 No sponsor before chapter 1; no abrupt ending
- [ ] R9 Facts from primary sources only; nothing reused from other videos
- [ ] R10 Narration sounds like one person talking: ai_tells.py R10 FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS and KNOWN-WRONG empty; every other flag read aloud; script read aloud as one passage
- [ ] R13 -> punchy but flowing: takes picked together, gaps by meaning, effects sparse (RULES)
- [ ] R12 -> after every script change, every caption, card and chart checked against its sentence (RULES)
- [ ] Story outline (outline.md) reviewed before the script; script cold-review scorecard 85+ with fact integrity PASS; fact_diff.py after every rewrite shows only intended changes
- [ ] R11 Checked against channel/SCRIPT_FLAWS.md; cold review by a fresh agent (pipeline/qa/cold_review_prompt.md) saved in audits/; every REAL finding fixed; new flaws added to the list
  (Added 14 Dec 2026 (setup review): at most 3 scored rounds, then Albert decides; `python3 scripts/review.py launch` refuses the fourth without his word in the one written form.)

## Packaging (gate 1 and gate 11, channel/PACKAGING.md)
- [ ] Title A (Albert approved) and B from the research, both title.py 85+; thumbnail words 2-4 with the person's name on both, nothing else repeated from the paired title
- [ ] Thumbnails A and B in the film's own realistic look, a real person as `channel/PACKAGING.md` section 2 says, never a photo; phone-size check
- [ ] Description's first two lines carry the three searches; 8-15 tags; exactly 3 hashtags; valid chapters; pinned comment
- [ ] package_check.py 0 FAIL; A/B test planned, then logged in packaging.md

## Safety and upload extras (gate 11b, on trial since 13 Dec 2026; channel/POLICY.md re-check)
- [ ] `pipeline/publish/publish_prep.py`: captions.srt from the voice timings; the "Upload-day extras" block in UPLOAD.md
- [ ] End card's time on screen noted (aim 15-20 s, proposed) and it names a video that will exist (channel/GROWTH.md section 4)
- [ ] `pipeline/qa/safety_check.py` 0 FAIL, every WARN answered: no advice, no promised returns, the narrator never an "expert", accusation words match the record, not made for kids, thumbnail numbers in the script
- [ ] Fresh-agent compliance review (`pipeline/qa/compliance_review_prompt.md`): "Clear to publish"

## First 30 seconds: the opening test (RULES R2; done straight after gate 4, before the body pictures and voice: PRODUCTION_PROCESS Phase 2b, status.md section 4b)
- [ ] `python3 scripts/pre_albert.py content/<folder> --opening WORK/opening-test.mp4` PASS, the contact sheet looked at and the piece listened to, BEFORE Albert sees it; his yes on the opening comes before any body work
  (Dated line, 24 Dec 2026 ET, ops/topic-yes: for a video with his topic message on record, that yes is the message, recorded by `approve.py record-topic`; he is sent the opening for information. `channel/ENGINE.md` section 4.)
- [ ] Not too fast either: a picture carrying a number or comparison holds ~2.5 s+ (P27, Albert 14 Dec 2026)
  (P27 -> a picture with a number or comparison holds about 2.5 s or more (opening_check); our reading, not his number)
- [ ] `pipeline/qa/pace_check.py opening-test.mp4 --opening` PASS: 25+ visible changes a minute, no 4 s stretch without one; a fast montage that captivates (P26, Albert 14 Dec 2026)
  (P26 -> the opening is a fast montage, 25+ visible changes a minute (pre_albert); his words are in memory/CORRECTIONS.md)
- [ ] Opens on a big number made concrete by 0:10, a surprise or a short story; twist and question by 0:30
- [ ] Says why it matters to the viewer's own money
- [ ] Says what the video will answer ("three reasons")
- [ ] One line of credibility: who is talking or where the numbers come from

- [ ] PILOT_LESSONS 234 -> opening checked against the fault list in FIRST_CUT.md, and repaired, before a review round is used (opening_check)

## Before the first fact review of the screens (gate 6)
- [ ] PILOT_LESSONS 233 -> one audit of ALL screens by the source-researcher, saved in audits/, every fault fixed (precheck)
- [ ] PILOT_LESSONS 235 -> every label keeps the noun its figure measures (card_sources)
- [ ] PILOT_LESSONS 236 -> reading time measured on the plan with `legibility.py --plan`, crowded screens thinned (legibility)

## Before the render (gate 7b)
- [ ] seam_stills.py: hold map 0 HIGH; every MEDIUM answered; every seam sheet looked at
- [ ] Each chapter: bridge line in, a late step (`frac` ~0.6) on its last line, its first cards after the cut (`frac` ~0.15)
- [ ] PILOT_LESSONS 71 -> run plan_holds.py on the plan before any filming: 0 FAIL, each WARN answered (contract_check)
  (Corrected 17 Dec 2026, agent audit: replaces the older "no picture 8 s+ into a chapter break" wording (archived 17 Dec, channel/archive/2026-12-17_consolidation.md): `plan_holds.py` now FAILs at 4.5 s into a chapter break and WARNs at 3.5 s. Every hold number of every page and tool: `channel/AGENT_STANDARDS.md` section 3a.)
- [ ] PILOT_LESSONS 70 -> one render per work folder; stop it with render_video.py --stop WORK (test_pipeline_render_guard)
- [ ] PILOT_LESSONS 72 -> no notes-only edit to script.md between the last review and the full render (no check)

## After the render (gates 10b-10d, 13 Dec 2026)
- [ ] final_check.py on the master: no held picture running into a chapter start (HIGH), holds of 8 s+ (MEDIUM) answered, no frozen picture over 6 s while the voice talks, no black, no dead air, audio and video the same length, loudness -17 to -12 LUFS
- [ ] qa_report.py: one report in audits/ with no open CRITICAL or HIGH; it goes to Albert with the video
- [ ] `python3 scripts/pre_albert.py content/<folder> --render WORK/final.mp4` PASS, then stills looked at and the cut listened to, BEFORE it is sent to Albert
  (Added 17 Dec 2026, agent audit: it is sent only by the showrunner through `python3 scripts/deliver.py content/<folder> --file F --name full-vN-...`, which uploads it, lists it in media.json, runs pre_albert and refuses on a FAIL. The main chat ticks each status box from the stage's handoff note as the work happens.)
- [ ] Compared row by row with channel/BENCHMARK.md: nothing worse than the pilot's v6 (numbers) or SpaceX v6 (story, quotes), or the reason written in status.md

## Body
- [ ] Delivers points in the order promised, each with one picture or chart
- [ ] Every number is right, dated and sourced; every chart checked against its label
- [ ] Worked example with real numbers, or two people making different choices
- [ ] Covers the strongest objection (what a sharp viewer would say we left out)
- [ ] One or two light jokes
- [ ] No "wait for the end" teasing
- [ ] Long videos 12-16 minutes (or the blueprint's range), nothing padded
  (Dated line, 15 Dec 2026 ET (setup review): this page says 12-16, `channel/CONTENT_GUIDE.md` says 11-17; no saved word of Albert's gives 11-17. See `channel/CONTENT_GUIDE.md` section 5.)

## Look and sound
- [ ] Simple, clean 2D animation and charts in our house style
- [ ] Lively but natural voice: sounds like one person telling a story, never rushed (R13)
- [ ] R13 -> the body voice is measured and its flat stretches heard (RULES)
- [ ] Documentary delivery, joined up and natural, not AI (Albert, 14 Dec 2026): passages read in one go, no pitch reset at
  each sentence join (V13); each line says a fact once (one date per line, F29)
  (V13 -> passages read in one go is our trial, not his rule yet (join_check); his words: handoff/10-sweep-to-scriptwriter.md)
  (Added 19 Dec 2026: Albert made joined passages the STANDARD, "It should be perfectly seamless" (RULES R13, dated line); the trial wording above is history.)
- [ ] Every chart to scale, inside the frame with headroom, making the voice's comparison (P22); no card clipped at an edge
- [ ] P28 -> each image and setting once, numbers shown many ways: `shot_kind.py`, `near_copy.py` (contract_check, shot_kind)
  (29 Dec 2026, scene films: P28 still binds; only rotation, chapter variety and missing shot labels of `shot_kind.py` advise.)
- [ ] P29 -> every picture shows what that phrase names; no loosely related metaphor; motion never stands in for it (added 28 Dec 2026)
- [ ] P30 -> headline stays, text tied to every picture, soft transitions, NVIDIA v2 reference (no check)
- [ ] P31 -> hands, papers, tools and vehicles whole and unbent, each looked at full size (no check)
- [ ] P32 -> no ILLUSTRATION label on pictures; one line at the end (scene_plan)
  (P23); no placeholder or colour change on a number card (P25); real people from the approved reference drawings (P24)
- [ ] Listen-back: every UNCLEAR?, RUSHED END? and ENDS RISING/FLAT? flag listened to; bad takes swapped (V11, V12)
- [ ] V15 -> not flat: `monotony_gate.py` read section by section, his ear decides (no check)
- [ ] V16, V17 -> unprocessed take, measure with `sound_check.py`, fix a fault by retake (first_chapter)
- [ ] V15-V17 -> Albert hears about one minute of a NEW voice or setting before the full narration is made (added 28 Dec 2026) (first_chapter)
- [ ] V15, V16, P89 -> chapter 1 of a new voice checked by `first_chapter.py` before the rest is voiced (advice, holds nothing); flatter or more distant: listen first (test_first_chapter)
- [ ] V18 -> no scrap of voice before a first word or at a join, measured on the sound (test_pipeline_scrap_check)
- [ ] PILOT_LESSONS 75 -> PROPOSAL, not in force: re-voice UNCLEAR? names and numbers and rushed endings before the render (test_review_1217_loop)
- [ ] PILOT_LESSONS 73 -> joined body voice: fetch, pick_takes.py, assemble_joined.py body; sequence in pipeline/voice/README.md (test_pipeline_voice_tools)
- [ ] V14, PILOT_LESSONS 76 -> every date in lines.json say reads "the Nth of Month"; listen to every date (contract_check)
- [ ] PILOT_LESSONS 77 -> body listen-back saved in audits/; every flagged name, product name or date listened to in full (listen_check)
- [ ] PILOT_LESSONS 74 -> a render made while his rounds decision is open is written as that fact; never answer the ask (no check)
- [ ] V14, PILOT_LESSONS 78 -> dates and known names proven by the close listen, never by Whisper small (test_pipeline_close_listen)
- [ ] PILOT_LESSONS 79 -> both body listen reports saved in audits/, stamped with the current body_sentences.json (contract_check)
- [ ] PILOT_LESSONS 80 -> retake a few passages with retake_passages.py subset and swap; keep every pick folder on Hugging Face (test_pipeline_retake)
- [ ] PILOT_LESSONS 81 -> his note times are VIDEO times: map them with at_time.py (at_time)
- [ ] PILOT_LESSONS 82 -> no drawn frame shows at a scene start or on a cover (border_check)
- [ ] PILOT_LESSONS 83 -> picture notes match the screens before a viewer test (note_screen)
- [ ] PILOT_LESSONS 84 -> his accept on the rounds box lets the voice stage move (no check)
- [ ] PILOT_LESSONS 85 -> a hold fix draws above any cover; the seam check proves it (seam_stills)
- [ ] PILOT_LESSONS 86 -> 6 GB free before a render or pack (no check)
- [ ] PILOT_LESSONS 87 -> a rounds word goes on the box of its kind (no check)
- [ ] PILOT_LESSONS 88 -> pace checked on the pack before filming (no check)
- [ ] PILOT_LESSONS 89 -> something to read on every screen, no blank pages (info_check)
- [ ] PILOT_LESSONS 90 -> every number with its context, in plain words (no check)
- [ ] PILOT_LESSONS 91 -> picture pace at the NVIDIA bar, checked on the pack (test_pace_invariant)
- [ ] PILOT_LESSONS 92 -> nothing written into a video folder while its review runs (no check)
- [ ] PILOT_LESSONS 93 -> every figure names its period when chapters share a business (no check)
- [ ] PILOT_LESSONS 94 -> every plain-word gloss has a ledger row and source (no check)
- [ ] PILOT_LESSONS 95 -> the Sources section is rebuilt with every draft (no check)
- [ ] PILOT_LESSONS 96 -> no earlier verdict in what a fresh reviewer reads (no check)
- [ ] PILOT_LESSONS 97 -> pictures start only on a script Albert accepted (test_script_accepted)
- [ ] PILOT_LESSONS 98 -> no overlay over text, edges, Analyst or charts (overlay_overlap)
- [ ] PILOT_LESSONS 99 -> pack refuses stale lines.json (pictures_pack)
- [ ] PILOT_LESSONS 100 -> every fix sentence quotes its source line first (fix_quotes)
- [ ] PILOT_LESSONS 101 -> flat stamps use r=-0.1 (no check)
- [ ] PILOT_LESSONS 102 -> no digits in panel or card ids (card_sources)
- [ ] PILOT_LESSONS 103 -> repeat short answers recorded with --again (approve)
- [ ] PILOT_LESSONS 104 -> each REAL review class becomes a check before next round (no check)
- [ ] PILOT_LESSONS 105 -> card source line comes from its claims rows (card_sources)
- [ ] PILOT_LESSONS 106 -> filing-page highlights are word for word from the source (docpage_quotes)
- [ ] PILOT_LESSONS 107 -> after any card change, run a fresh fact review by hand (no check)
- [ ] PILOT_LESSONS 108 -> renders run in the foreground through render_fg.sh (test_render_fg)
- [ ] PILOT_LESSONS 109 -> content fills the frame, no half-empty cards (frame_fill)
- [ ] PILOT_LESSONS 110 -> pace from full screens, not one card at a time (pace_check)
- [ ] PILOT_LESSONS 111 -> event scenes only where the words name that event (scene_events)
- [ ] PILOT_LESSONS 112 -> backup scenes subjectless and fixed per stage; scene map read (scene_events)
- [ ] PILOT_LESSONS 113 -> scenes and families counted: generic <=25%, one scene <=3x (variety_check)
- [ ] PILOT_LESSONS 114 -> no scene before its year, no plan shown as done (scene_events)
- [ ] PILOT_LESSONS 115 -> the pack copy holds every visuals data file (test_pack_copy)
- [ ] R16 -> every financial number followed by what it means and why it matters (ai_tells lists it, the reader judges)
- [ ] R17 -> full frame of documentary imagery, varied layouts and motion, no bare background (frame_fill)
  (29 Dec 2026, scene films: the frame_fill and still-area (motion_check) findings advise only; the pictures review may still call a bare background REAL when a viewer would.)
- [ ] M19 -> every chapter opens with a line bridging from the last (final_check); P20, P21 -> clean cut at each seam, last second ends on something new (contract_check)
- [ ] F26, M16, M17 -> lists read aloud joined; one name per company; actions given to who does them (no check)
- [ ] No music until Albert picks a licensed track (QUALITY_STANDARD section 1, item 8); then quiet under the voice
- [ ] AI disclosure box ticked if realistic AI footage is used

## Ending and after upload
- [ ] Closes with what to watch next, or the numbers that will settle the question
- [ ] Asks one specific question for the comments
- [ ] "Educational only. Not investment advice."
- [ ] Pinned comment with sources, and later a sponsor or free tool
- [ ] Scam-bot comments hidden in the first 48 hours
- [ ] Retention checked at 7 days (/yt-retention); the lesson added to this list
- [ ] After upload: audience still "not made for kids"; captions track live; end screen and playlist set
- [ ] Numbers logged at 48 hours, 7 days and 28 days (`scripts/scoreboard.py`); its flags acted on (channel/GROWTH.md section 5)

## Channel
- [ ] 2-3 uploads a week, steady
- [ ] One clear series name and look, so videos are recognised
- [ ] No investment advice, ever: explain, never tell people what to buy
- [ ] R10: `python pipeline/qa/ai_tells.py script.md` shows no "R10 FRAGMENTS" (narration sounds like a person, not headlines)
- [ ] PILOT_LESSONS 130 -> every chart bar and label drawn 0.3 s before the cut (chart_complete)
- [ ] PILOT_LESSONS 131 -> no text over text or past its card edge (card_overlap)
- [ ] PILOT_LESSONS 132 -> a pace cutaway never takes the cards away mid-explanation (no check)
- [ ] PILOT_LESSONS 133 -> empty space inside paper panels counts against frame fill (frame_fill)
- [ ] PILOT_LESSONS 134 -> map.md shows each picture card as words, not HTML (test_map_card_words)

## Speed-up tools (added 20 Dec 2026, PILOT_LESSONS 116-119; Albert 15:41 ET)
- [ ] PILOT_LESSONS 116 -> stills and a 2-minute sample sent to Albert before any full render (preview)
- [ ] PILOT_LESSONS 117: a look at the whole film is a draft (`render_video.py ... --draft`, 720p, own folder and cache), never a second 1080p render
- [ ] PILOT_LESSONS 118: `python3 scripts/precheck.py content/<folder> --stage <script|pictures|render>` PASS before `scripts/review.py launch` (it refuses without the stamp)
- [ ] PILOT_LESSONS 119: low on disk: `python3 scripts/media_prune.py clean` (dry run) and, when its list is right, `--apply`; only verified-on-Hugging-Face files go

## Documentary imagery, R18 (added 20 Dec 2026, PILOT_LESSONS 150-156; Albert 16:10 ET)
- [ ] R18a -> no scene image used twice, a new background at least every 6 s, 4+ distinct images a paragraph (unique_images)
- [ ] R18b -> every archive item has a visuals/sources.yaml row with an allowed licence and its credit line in the description; no NASA logo; at least 1 archive item in each real-subject chapter (archive_sources)
- [ ] R18c (changed 28 Dec 2026) -> no parallax, no constant push or pan; a picture that would sit still too long is cut to the next relevant one (motion_check reads STILL as "cut sooner")
- [ ] R18d -> 6+ named layout types, none over 20% of screen time, at most 2 in a row (layout_variety)
- [ ] R18e -> every text box inside its container and clear of other text, measured on the built page (text_fit)
- [ ] R18f/g/h -> at most 10 AI clips, key moments only; models from models_allowed.yaml; every job in sessions/costs.csv; $3 a run, $5 a video; a cloud render passes the same final_check (clips_check, spend_check)
- [ ] R18i -> a realistic AI scene or clip: ai_disclosure true in metadata.json and the altered-content line in UPLOAD.md (ai_disclosure)
- [ ] PILOT_LESSONS 170 -> no pictures, video or audio in git; media goes to Hugging Face (test_hooks)
- [ ] PILOT_LESSONS 171 -> under 6 GB free, ship and render stop at once and name what to clear (test_ship_fast)
- [ ] PILOT_LESSONS 172 -> run ship.sh --preflight-fast before any full ship; fix all failures together (test_ship_fast)

## Visibly different pictures, R19 (added 20 Dec 2026, PILOT_LESSONS 180-183; Albert 21:42 ET)
- [ ] PILOT_LESSONS 180 -> 8+ different images a paragraph, no near-copies (near_copy)
- [ ] PILOT_LESSONS 181 -> different scenes, not one scene re-drawn: embeddings checked (scene_similarity)
- [ ] PILOT_LESSONS 182 -> every picture labelled; framing and kind rotate (shot_kind)
- [ ] PILOT_LESSONS 183 -> R19 strict from 2026-12-21 and SpaceX v5 only; v4 gets WARN (test_r19_count)
- [ ] PILOT_LESSONS 184 -> spend counts actual job costs once; his approved amount is the cap (spend_check)

## Production machinery, R20 (added 21 Dec 2026, PILOT_LESSONS 200-214; Albert's approvals of 21 Dec 2026)
- [ ] PILOT_LESSONS 200 -> the render runs through the restart watchdog (test_watchdog)
- [ ] PILOT_LESSONS 201 -> an ETA is a measured median or 'no measurements yet' (test_stagetime; not yet called by a local step, R20r)
- [ ] PILOT_LESSONS 202 -> long steps save their parts; running needs a live pid (test_stepstate; not yet called by the pictures pack, R20r)
- [ ] PILOT_LESSONS 203 -> one spend function (test_spend_one_source)
- [ ] PILOT_LESSONS 204 -> hook key: every file beside the page; chunk key: named pictures, else all bg/ (test_chunks_key)
- [ ] PILOT_LESSONS 205 -> bundled fonts, none from the network (test_no_external_fonts)
- [ ] PILOT_LESSONS 206 -> pictures load per chunk (test_chapter_loading)
- [ ] PILOT_LESSONS 207 -> the plan gate runs before any long film (test_plan_gate)
- [ ] PILOT_LESSONS 208 -> cloud path hardening (cloud tests; the path is off, R20q)
- [ ] PILOT_LESSONS 209 -> path switch, local by default (test_render_path_switch)
- [ ] PILOT_LESSONS 210 -> every glyph is in the bundled fonts (glyph check in build.py; test_no_external_fonts)
- [ ] PILOT_LESSONS 211 -> ship status read from GitHub (ship_state.jq, ship.sh)
- [ ] PILOT_LESSONS 212 -> status is read from files, never inferred (test_status_now)
- [ ] PILOT_LESSONS 213 -> local films with the pinned playwright (test_chunks_key, test_local_render_smoke)
- [ ] PILOT_LESSONS 214 -> the cloud path is off unless YS_CLOUD_EXPERIMENTAL=1
- [ ] PILOT_LESSONS 215 -> the cloud orchestrator keeps one run record per work folder, caps hub calls, never launches while open (test_cloud_render, test_cloud_states, test_cloud_regressions)
- [ ] PILOT_LESSONS 220 -> save each code review with `review.py save code`; a frozen area needs a reviewed redesign or his recorded word (fix_rounds.py, test_fix_rounds)
- [ ] PILOT_LESSONS 221 -> a fix commit says `Fixes: <id>` and carries a test that failed without it (failfirst.py, test_failfirst)
- [ ] PILOT_LESSONS 222 -> progress lines are pasted from status_now.py with their evidence (evidence_lint.py, test_evidence_lint)
- [ ] PILOT_LESSONS 223 -> heavy jobs take the heavy lock; tests stay under the temp cap (heavylock.py, test_heavy_lock)
- [ ] PILOT_LESSONS 224 -> rule, lesson and INBOX ids are claimed with ids.py before they are written (test_ids)
- [ ] PILOT_LESSONS 225 -> one-minute voice sample to Albert first, then `monotony_gate.py` read (first_chapter)
- [ ] PILOT_LESSONS 226 -> pictures review: each picture names its phrase and shows that object (no check)
- [ ] PILOT_LESSONS 227 -> scene plan with headline and tied text before any build (no check)
- [ ] PILOT_LESSONS 228 -> take ends measured before joining (no check)
- [ ] PILOT_LESSONS 229 -> made objects judged full size (no check)
- [ ] PILOT_LESSONS 230 -> founder quotes and turning points told (no check)
- [ ] PILOT_LESSONS 231 -> one illustration line, at the end (no check)
- [ ] PILOT_LESSONS 232 -> last picture holds 8 s for the end screen (no check)
- [ ] R27 -> the story is told through the person, `channel/STORY_STANDARD.md` (contract_check, test_story_standard)
- [ ] PILOT_LESSONS 160 -> no headline text clipped by or over its own box or kicker (text_fit)
- [ ] PILOT_LESSONS 161 -> every new picture loaded before its first frame is filmed (preload in page_tmpl; tests/test_r18_imagery_tools.py)
- [ ] PILOT_LESSONS 162 -> a parallax far plate has no black holes behind a near object (tests/test_r18_imagery_tools.py)
- [ ] PILOT_LESSONS 163 -> pack probe kept and re-filmed after page change; finished render paced (pace_probe.py)
- [ ] PILOT_LESSONS 216 -> one job one tag; spend figures come only from spend() (test_spend_one_source)
- [ ] PILOT_LESSONS 217 -> every quote is word for word in its saved source (quote_ground)
- [ ] PILOT_LESSONS 218 -> a filing number that cites XBRL equals the saved fact (xbrl_match)
- [ ] PILOT_LESSONS 219 -> every claim row has its saved file with a recorded sha256 (evidence_check)
- [ ] R20z (22 Dec 2026) -> the full render films in the cloud by default; a cloud failure is fixed in the cloud and never falls back to local (test_cloud_switch_on)
- [ ] R21f (23 Dec 2026) -> cloud and local chunks are byte-identical (mbtree=0, CRF 19, --disable-lcd-text; whole-paragraph parity) (test_cloud_harden)
- [ ] R21g (23 Dec 2026) -> a failed cloud step stops with the cloud retry command; nothing suggests the local path (test_cloud_switch_on)
