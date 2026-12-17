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
- [ ] A face showing a clear emotion, drawn in our own style (no real photos of famous people)
- [ ] Or one simple chart, ideally past vs now ("2008" vs "2026") with "we are here"
- [ ] One device at most: a split "vs", an arrow, or a big round number
- [ ] Red for danger, yellow for the key word, white or dark background chosen on purpose
- [ ] Same layout, font and character as our other thumbnails (during the A/B test, 13 Dec 2026: two thumbnails, A = layout 6 and B = drawn scene, both loaded into YouTube Studio A/B testing; channel/CONTENT_GUIDE.md section 4)

## Structure
- [ ] Every box in the structure checklist at the end of channel/STRUCTURE.md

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
- [ ] R13 Punchy but flowing: livelier takes picked together (pick_takes.py), gaps by meaning, speed-up at most 4%, key-word punches, sparse effects, no wrong numbers in the listen-back; the opening is tested on its own first
- [ ] R12 After every script change: every caption, card, chart label and source checked against its sentence; check stills of every scene reviewed against SCRIPT_FLAWS.md section E and by a fresh agent (pipeline/qa/visual_review_prompt.md); every named person drawn and labelled correctly; REAL findings fixed and re-shot
- [ ] Story outline (outline.md) reviewed before the script; script cold-review scorecard 85+ with fact integrity PASS; fact_diff.py after every rewrite shows only intended changes
- [ ] R11 Checked against channel/SCRIPT_FLAWS.md; cold review by a fresh agent (pipeline/qa/cold_review_prompt.md) saved in audits/; every REAL finding fixed; new flaws added to the list
  (Added 14 Dec 2026 (setup review): at most 3 scored rounds, then Albert decides; `python3 scripts/review.py launch` refuses the fourth without his word in the one written form.)

## Packaging (gate 1 and gate 11, channel/PACKAGING.md)
- [ ] Title A (Albert approved) and B from the research, both title.py 85+; thumbnail words 2-4 with the person's name on both, nothing else repeated from the paired title
- [ ] Thumbnail A (layout 6) and B (drawn caricature of the real person, never a photo); phone-size check
- [ ] Description's first two lines carry the three searches; 8-15 tags; exactly 3 hashtags; valid chapters; pinned comment
- [ ] package_check.py 0 FAIL; A/B test planned, then logged in packaging.md

## Safety and upload extras (gate 11b, on trial since 13 Dec 2026; channel/POLICY.md re-check)
- [ ] `pipeline/publish/publish_prep.py`: captions.srt from the voice timings; the "Upload-day extras" block in UPLOAD.md
- [ ] End card's time on screen noted (aim 15-20 s, proposed) and it names a video that will exist (channel/GROWTH.md section 4)
- [ ] `pipeline/qa/safety_check.py` 0 FAIL, every WARN answered: no advice, no promised returns, the narrator never an "expert", accusation words match the record, not made for kids, thumbnail numbers in the script
- [ ] Fresh-agent compliance review (`pipeline/qa/compliance_review_prompt.md`): "Clear to publish"

## First 30 seconds: the opening test (RULES R2; done straight after gate 4, before the body pictures and voice: PRODUCTION_PROCESS Phase 2b, status.md section 4b)
- [ ] `python3 scripts/pre_albert.py content/<folder> --opening WORK/opening-test.mp4` PASS, the contact sheet looked at and the piece listened to, BEFORE Albert sees it; his yes on the opening comes before any body work
- [ ] Not too fast either: a picture carrying a number or comparison holds ~2.5 s+ (P27, Albert 14 Dec 2026)
  (Correction, 14 Dec 2026 (setup review): the ~2.5 s figure is our reading, not a number Albert gave. His v3 note is in full in `channel/SCRIPT_FLAWS.md` P27. Checked by `NUMBER_HOLDS` in `visuals/hook_page.py` and `pipeline/qa/opening_check.py`; `pace_check.py` only warns on very fast runs.)
- [ ] `pipeline/qa/pace_check.py opening-test.mp4 --opening` PASS: 25+ visible changes a minute, no 4 s stretch without one; a fast montage that captivates (P26, Albert 14 Dec 2026)
  (Correction, 14 Dec 2026 (setup review): "a fast montage" is our fix, not his wording. Albert, opening v2, his words: "The opening, the graphics, the animation is too less, too slow, not interesting, not captivating. It needs heavy user engagement captivation.")
- [ ] Opens on a big number made concrete by 0:10, a surprise or a short story; twist and question by 0:30
- [ ] Says why it matters to the viewer's own money
- [ ] Says what the video will answer ("three reasons")
- [ ] One line of credibility: who is talking or where the numbers come from

## Before the render (gate 7b)
- [ ] seam_stills.py: hold map 0 HIGH; every MEDIUM answered; every seam sheet looked at
- [ ] Each chapter: bridge line in, a late step (`frac` ~0.6) on its last line, its first cards after the cut (`frac` ~0.15)
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 71) `python3 pipeline/qa/plan_holds.py content/<folder>` on the plan and the voice timings: 0 FAIL (no picture 8 s+ into a chapter break), every WARN fixed or answered, BEFORE any filming (render_video.py also stops on a FAIL)
  (Corrected 17 Dec 2026, agent audit: replaces "no picture 8 s+ into a chapter break" in the line above: `plan_holds.py` now FAILs at 4.5 s into a chapter break and WARNs at 3.5 s. Every hold number of every page and tool: `channel/AGENT_STANDARDS.md` section 3a.)
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 70) One render per work folder; to stop one: `python3 pipeline/render/engine/render_video.py --stop WORK`, never a kill of render_video.py alone (its children keep writing chunks)
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 72) No notes-only edit to script.md (header, Sources, Changes) between the last review and the full render: it changes the script's sha and makes every saved review stale; it waits until after the render or goes in with the next scored draft

## After the render (gates 10b-10d, 13 Dec 2026)
- [ ] final_check.py on the master: no held picture running into a chapter start (HIGH), holds of 8 s+ (MEDIUM) answered, no frozen picture over 6 s while the voice talks, no black, no dead air, audio and video the same length, loudness -17 to -12 LUFS
- [ ] qa_report.py: one report in audits/ with no open CRITICAL or HIGH; it goes to Albert with the video
- [ ] `python3 scripts/pre_albert.py content/<folder> --render WORK/final.mp4` PASS, then stills looked at and the cut listened to, BEFORE it is sent to Albert
  (Added 17 Dec 2026, agent audit: it is sent only by the showrunner through `python3 scripts/deliver.py content/<folder> --file F --name full-vN-...`, which uploads it, lists it in media.json, runs pre_albert and refuses on a FAIL. The main chat ticks each status box from the stage's handoff note as the work happens.)
- [ ] Compared row by row with channel/BENCHMARK.md: nothing worse than the pilot's v6, or the reason written in status.md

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
- [ ] Documentary delivery, joined up and natural, not AI (Albert, 14 Dec 2026): passages read in one go, no pitch reset at
  each sentence join (V13); each line says a fact once (one date per line, F29)
  (Correction, 14 Dec 2026 (setup review): his words are recorded in `content/2026-12-14-nvidia-jensen-huang/handoff/10-sweep-to-scriptwriter.md`, not in `memory/CORRECTIONS.md`. "Passages read in one go" (V13) is our trial and stays on trial until he says yes; this box is not his rule yet.)
- [ ] Every chart to scale, inside the frame with headroom, making the voice's comparison (P22); no card clipped at an edge
  (P23); no placeholder or colour change on a number card (P25); real people from the approved reference drawings (P24)
- [ ] Listen-back: every UNCLEAR?, RUSHED END? and ENDS RISING/FLAT? flag listened to; bad takes swapped (V11, V12)
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 75; a PROPOSAL, ours, awaiting Albert, not in force) Before the render: re-voice or re-pick every UNCLEAR? on a name or number and every rushed or flat ending on the last sentence of a paragraph or chapter; the other flags go to Albert's watch as a list with times
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 73) Joined body voice: `launch_job.py --fetch JOB_ID PREFIX --into DIR` (downloads and unpacks the takes), `pick_takes.py` on the take folders (not their wav/), `assemble_joined.py body` writes sentences.json; sequence in pipeline/voice/README.md
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 76, V14) Every date in voice/lines.json `say` reads "the Nth of Month" (or "Month the Nth"), never a bare number before the month ("twenty-two January"): `contract_check.py --stage voice` DATES 0 FAIL; in the listen-back, listen to every date
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 77) The body listen-back saved in audits/ before the render, and every flagged line that holds a name, a product name (CUDA, DGX) or a date listened to in full for a cut-off or incomplete word; take swapped where one is heard
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 74) A render made while a rounds decision of Albert's is open is written as that fact in status.md (dated line: rendered for his review, the decision still open); the ask stays open and is never answered for him
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 78, V14) A date or a known name is proven by the close listen, never by Whisper small's text ("22 January" and "cootie" were small's writing of "the twenty-second of January" and "CUDA"): `pick_takes.py` keeps only takes heard (medium.en) saying the form and prints CLOSE-LISTEN where none is; then `listen_check.py voice/body.wav voice/body_sentences.json audits/<date>_listen_close.md --close`: every FORM? re-picked, re-voiced or answered in status.md
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 79) Both body listen reports saved in the video's audits/ (never left in /tmp): `audits/<date>_listen_body.md` (full pass) and `audits/<date>_listen_close.md` (--close), stamped with the current `voice/body_sentences.json`; `contract_check.py --stage render` LISTEN-BODY 0 FAIL before the render counts
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 80) A retake of a few passages of a joined body: `pipeline/voice/retake_passages.py subset` (rows or --grep words) -> four jobs -> `pick_takes.py` on the subset -> `retake_passages.py swap SUBSET FULL_PICK RETAKE_PICK NEW_PICK` (never over the previous pick) -> `assemble_joined.py body` -> voice_check -> both listen reports; every pick folder kept on Hugging Face (Greattests/youtube-studio-media `videos/<folder>/voice/picks/<name>/`)
- [ ] (added 17 Dec 2026 ET, PILOT_LESSONS 81) Albert's note times are VIDEO times: map each with `python3 pipeline/qa/at_time.py content/<folder> m:ss ...`, never by reading t0 in voice/sentences.json (body rows there are voice time, about the hook's length behind the video)
- [ ] Every chapter opens with a line that bridges from the last one (M19); seam sheets at each break (seam_stills.py): a clean cut, the last second ends on something new (P20, P21)
- [ ] Every list of three or more read aloud: each item joined, none sounds like a new sentence (F26); one name per company in a sentence (M16); actions given to who does them (M17)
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
