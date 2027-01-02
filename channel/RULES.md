# Video rules (from the top videos Gemini watched, 12 Dec 2026)

Every long video MUST meet these. They come from Gemini watching the top proof video for each launch topic
(research/video-notes/: BlackRock, Costco, Enron, Buffett in full; stock market, index funds, US debt in part).
They sit on top of channel/STRUCTURE.md (the spine) and channel/CHECKLIST.md (the tick list); where a number
here is stricter, this file wins. Change a rule only with Albert's yes, and record it in memory/DECISIONS.md.

## R1 Pace: the picture changes every 2-4 seconds
- **Relevance and punch (dated line, 28 Dec 2026; it wins over the older lines it touches). Albert, 28 Dec 2026 02:06 ET: "the images per scene need to be more relevant and we need to be more punchy with the changes [...] the constant motion is not a substitute for punch and lively engaging video".** (a) Every picture shows the thing the phrase names; the plan writes those words beside it; no loosely related metaphor (a key for the SEC, sacks for a contract) and at most about 10 metaphors a video. (b) **Text and flow (Albert, 28 Dec 2026 02:51 ET: "there isn't enough text on the screen and it doesnt flow i dont need just pictures flashing I need relevance and smooth transitions a professional documentary style explained video that's engaging"):** scenes of one thought, 5 to 9 s, with a headline that stays; 2 or 3 pictures a scene (about 3 to 4 s each, our number); on every picture a text element tied to the spoken word (label with arrow, name, date, figure, phrase, quote, chart); soft dissolves and matched moves, hard cuts only as a rare accent; the NVIDIA video is the reference for text density. The opening still 25+ visible changes in 45 s, text events counted. (c) A number or comparison still holds about 2.5 s or more (P27). (d) Camera motion never counts as a change and never stands in for a cut.
- Average shot or graphic: 4 seconds or less. Montages: 1.5-2 s a cut.
- Nothing static for more than 8 seconds: no still chart, no Analyst pose, no text card. A long chart animates
  (bars grow, lines draw, a highlight moves) or cuts away.
- Slower beats (5-7 s) only for an analogy being built step by step, a key quote, or a chapter title card.
- Plan it: the visual beat list has at least 15 beats a minute (about 200-250 for a 14-minute video, more in
  montages). Write the beat list beside the script before anything is made.
- Condition: if the beat list is under 15 a minute, the video is not ready for production.
- The opening runs faster (13 Dec 2026): at least 25 changes a minute in the first 45 seconds, counting cuts,
  key-word punches and slammed phrases (R13).
- Added 14 Dec 2026 (Albert, video 2's opening: "too less, too slow, not interesting, not captivating. It needs heavy user
  engagement captivation."): pace is measured on the rendered video, not the plan: `pipeline/qa/pace_check.py` on every
  opening test (25+ visible changes a minute, no stretch over 4 s without one) and on every full render (15+ a minute, no
  stretch over 8 s). The opening is a fast montage, not one chart growing.
- Added 14 Dec 2026 (process audit row 7): after sentences are joined for the voice (V13), re-plan the picture steps from
  the word timings, not one step per sentence, so joining never slows the pictures.
- Added 14 Dec 2026 (Albert, opening v3: "At 7 to 11 seconds the animation is too fast it doesnt let the view process it
  the rest is good"; our reading: pace has a ceiling as well as a floor): a picture that carries a number or a comparison
  holds about 2.5 s or more, long enough to read aloud. See `channel/SCRIPT_FLAWS.md` P27.
  (Added 14 Dec 2026 (setup review): his v3 note is in full in `channel/SCRIPT_FLAWS.md` P27. The 2.5 s hold is checked by `NUMBER_HOLDS` in `visuals/hook_page.py` and `pipeline/qa/opening_check.py`; "8 seconds" above is the body's longest still, and the opening's longest gap is 4 s.)
- (Dated addition, 20 Dec 2026 04:46 ET, Albert: "Yes raise the minimum to 30 / And tighten the 8 second limit down to 5".) Body: at least 30 picture changes a minute on the stricter count (a change moves 25%+ of the frame), and nothing still for more than 5 seconds; it replaces the 8 s line above for the body. Numbers live in pipeline/qa/pace_targets.json.

## R2 Hook: a huge number made concrete, then a twist, all in 30 seconds
- By 0:10: one big number made concrete with a comparison people can feel ("$10.6 trillion, more than half a
  year of the whole US economy"; "$500 a second since year 1 still falls short").
- By 0:30: a twist or tension ("but it was all fake"; "and it's not who you think").
- By 0:30: the question the video answers, said out loud.
- Nothing before the hook ends: no sponsor, no "subscribe", no channel intro, no ad slot before the first chapter.

## R3 Every number on screen is right, dated and sourced
- Each figure shows its as-of date or fiscal year, its unit, and whether it is inflation-adjusted.
- Say "median" or "average" and use the right one (wealth and income: median).
- A small source line on screen for every chart and figure (e.g. "Source: Costco 10-K, FY2025").
- Every on-screen number is checked against its source by a second pass before render (one top video showed a
  BlackRock stake in Nvidia as 74.77%; a figure like that kills trust in the comments).
- Condition: a figure that cannot be sourced is cut or labelled "example".

## R4 Explain the mechanism properly: that is our edge
- The top videos skip or rush the "how" (Buffett's insurance float, Enron's mark-to-market and off-balance-sheet
  deals, Costco's membership fees, proxy voting at BlackRock). Each of our videos explains its core mechanism in a
  step-by-step visual a 12-year-old could follow.
- Gap rule: before scripting, Gemini watches the top 1-2 videos on the topic (research/video-notes/watchrun.py; since 14 Dec 2026: `pipeline/research/watch_notes.py`);
  list what they get wrong, leave out or rush. The script fixes at least two of them, and the video says so
  ("most videos skip this part").
  (Added 14 Dec 2026, setup review: the old `watchrun` script under research/video-notes is gone; use `pipeline/research/watch_notes.py`, named in the same line.)

## R5 Fair on anything contested
- If economists or courts disagree (common ownership, tariffs, private equity, inflation causes), say it is
  debated and give the strongest version of each side in one sentence each. Never present a contested theory as fact.
- Later rulings count: say when a conviction was overturned or vacated (Arthur Andersen 2005; Ken Lay's).

## R6 People: named, drawn, never photographed
- Anyone mentioned or shown gets a name label the first time (one top video showed Charlie Munger without naming him).
- Real people are never shown in photos or footage we do not own: draw them simply in our ink style, or show a
  name card, a quote card or a public document instead. No invented quotes: every quote has a source and date.

## R7 Visual language (what works, in our style)
- Charts on newsprint (#F7F5F0) with big bold Anton numbers; key number in press red or on the yellow highlighter.
- Document crops: a public filing, report or headline with the key line highlighted (filings and our own
  screenshots of public pages; no copied video footage).
- Acted-out analogies drawn with the Analyst: a lemonade stand for shares, a village of IOUs for national debt,
  a board game for common ownership.
- Chapter title cards (label logo style) between chapters.
- The Analyst reacts at each twist, using one of the 15 numbered faces.
- Added 14 Dec 2026 (Albert, video 2's opening): every chart is to scale, fully inside the frame and shows the comparison
  the voice is making; never a bar that runs off the screen (P22).

## R8 Clean structure and ending
- Sponsor or ad segments only after the first chapter, with a clear chapter break before and after.
- The video never ends mid-sentence or on a cut-off thought; the close follows channel/STRUCTURE.md.

## R9 Research is not copying
- Notes from other channels' videos (research/video-notes/) are only for learning what viewers expect and what is
  missing. Facts come from primary sources (filings, official data, court records, books cited by name).
  Never reuse another video's script, structure word for word, footage, charts or music.

## R10 Narration sounds like a person talking, not headlines read aloud (Albert, 12 Dec 2026)
- No headline fragments in the spoken script: every sentence has a subject and a verb. Wrong: "176 billion dollars.
  Other people's money." Right: "$176 billion of other people's money. That's what Berkshire was holding..."
  (a big number may open the video joined to its meaning, as one phrase).
- No lists read as separate one-line sentences ("About 20 million in 1967. 46 billion by 2004."): join them into one sentence.
- No announcer cues: "Now the clever part." "Third, trust." "The price of that money?" Say it as a person would:
  "The trick is in the pricing." "The third reason is trust." "So what did that money cost?"
- Short real sentences are fine and good for rhythm ("The building was closed." "The company was GEICO.").
- Link ideas the way people talk (when, and, so, but, which): "When researchers took his record apart, they found no magic",
  not "Researchers took his record apart. They found no magic." Read the hook aloud as one passage before voicing: every
  line should follow from the one before ("Warren Buffett, the man who built it, died..."). Don't start two lines running with "And".
- Tell it as a story, not as bullet points: a run of short flat statements sounds robotic even when each is a real
  sentence ("The coins arrive now. The storms arrive later."). Link cause and effect, vary the length, and say why each fact
  matters (SCRIPT_FLAWS F12).
- Headlines and fragments belong ON SCREEN (cards, stamps), not in the voice.
- No filler or labels ("Put simply", "In other words", "Our view:"); no list read out after a colon; keep the same
  "you" or "the insurer" all the way through an example; no unusual word or phrase repeated within a few lines.
- Check: `python pipeline/qa/ai_tells.py script.md` lists suspected fragments under "R10 FRAGMENTS" and filler under
  "FILLER / LABELS"; fix each, or leave it only if it is a real sentence. Then work through channel/SCRIPT_FLAWS.md.

## R11 Every script gets a cold review against the known-flaws list before it is voiced (Albert, 12 Dec 2026)
- `channel/SCRIPT_FLAWS.md` is the list of every flaw found so far, each with a real wrong/right example: spoken style,
  meaning slips, facts, voice, pictures.
- Before voicing: the writer's own pass, then a fresh-context reviewer agent that has not seen the script, using
  `pipeline/qa/cold_review_prompt.md`. Fix every REAL finding and save the review in `content/<video>/audits/`.
- Every flaw Albert or a reviewer finds that is not on the list gets added, with its example, in the same session.
  Then the same mistake is caught automatically the next time.
- (Dated line, 18 Dec 2026 ET (Albert, chat 15:32 ET: "Lets make a standing rule of 5 review rounds without my additional approval"): the limit is now **5 scored rounds**, then Albert decides, for every scored review (cold, viewer, pictures, opening): `max_fix_rounds` 5 in `ops/engine.json`. Rounds 4 and 5 run without asking him; from the sixth, `scripts/review.py launch` refuses without his word. Where this page says 3 rounds, read 5.)
- (Dated line, 18 Dec 2026 20:12 ET (Albert, chat: "Change the rule you can do 7 rounds without my go ahead automatically"): the limit is now **7 scored rounds**, then Albert decides (`max_fix_rounds` 7). Rounds 6 and 7 run without asking him; from the eighth, `scripts/review.py launch` refuses without his word. This replaces the 5 above.)

## R12 The pictures are checked against the script after every change, then by a fresh reviewer (Albert, 12 Dec 2026)
- After any script change, every on-screen word (captions, cards, stamps, chart labels, source lines, the hook page,
  and the script's own visual notes) is checked against the sentence it sits on. The same number, the same claim,
  the current wording. No caption keeps a fact the script has corrected.
- Every person the narration names in a scene is drawn, and each label sits next to its own person. Pictures match
  the era and the people's real ages.
- Check stills of every scene are rendered (estimated timings are fine before the re-voice) and reviewed against
  SCRIPT_FLAWS.md section E. Then a fresh-context reviewer agent reviews them with `pipeline/qa/visual_review_prompt.md`.
  Every REAL finding is fixed and re-shot before the full render.

## R13 Punchy, but it must flow (Albert, 13 Dec 2026)
- Energy comes from a livelier read (several takes per line), key words landing with a visual punch, and a few
  sound effects (pipeline/audio/sfx.py, made in code), never from rushing: speed-up at most ~4%.
- The read must sound like one performance: takes are picked together (pipeline/voice/pick_takes.py), statements end
  falling, and the gaps follow the meaning (short when the next line continues the thought, longer at a turn).
- Effects stay sparse and under the voice: a hit on the biggest numbers, a whoosh only where the story turns,
  nothing over sad or serious lines. Slammed key words appear as the phrase starts and leave before the scene cuts.
- **No sound effects for now** (Albert, 1 Jan 2027: "don't add sounds for now"): none is added to a new mix, recorded or made in code (`sfx.py`), until he says so; the punches on screen stay, and an opening he approved stays as he heard it.
- Added 14 Dec 2026 (Albert): "we need a smooth presentation, documentary style delivery that is natural and not AI".
  The narrator tells one joined-up story: sentences lean on each other in the writing (F12), and in the voice a passage
  that belongs together is read in one go, not sentence by sentence (V13). Albert's ear on the opening test decides.
  (Added 14 Dec 2026 (setup review): his words are recorded in `content/2026-12-14-nvidia-jensen-huang/handoff/10-sweep-to-scriptwriter.md`, not in `memory/CORRECTIONS.md`. "Joined passages" (V13) is our trial, not his rule, until he says yes.)
- Added 19 Dec 2026 (Albert, chat 04:28 ET; recorded with scripts/approve.py on the SpaceX video's status page, branch video/spacex-filings-story): joined passages (V13) are the STANDARD for every voice, hook and
  body: "let's go ahead and do it, and I'll see how it comes out." / "It should be perfectly seamless". Every sentence join inside a passage is
  measured (pitch jump and gap, listed in audits/), and a join a listener can hear is fixed before anything is sent to him.
- Added 24 Dec 2026 (Albert, chat 22 Dec 2026 22:49 ET): "The tonality is too monotonous. It's monotone. It doesn't have a varied change of pitch, tonality, and pace. We need this a more engaging and attention retaining content and presentation." The narration varies in pitch, pace, loudness and pauses from sentence to sentence (V15). After the listen-back `pipeline/qa/monotony_gate.py` measures it and lists the flat stretches with their times; the report is saved in audits/ before the narration is accepted, and a body not measured is a FAIL. It is a report, not a pass line: a flat result is a warning for the voice producer and for Albert's review. Its limits (`pipeline/qa/monotony.json`) are provisional, ours, 24 Dec 2026; none is a rule until he confirms it by ear (`tests/test_monotony_gate.py`).
- Added 29 Dec 2026 (ours, from P71 and P89; Albert: "too monotonous", "some kind of distant sounding voice", "like someone's taking a breath before speaking"): chapter 1 of a new voice is measured before the rest. `pipeline/qa/first_chapter.py` measures it against the recordings he accepted and refused and says whether it is clearly flatter (2 of 3: pitch movement between sentences, pace, loudness) or more distant (voice clarity); breaths before words and echo are shown and never decide. It is loud advice, recorded, and holds nothing (30 Dec 2026): the limits are ours, from very few recordings. A block switch in `first_chapter.json` is off until at least two more recordings are judged by Albert and he says yes. His ear decides. No audio is processed and no voice setting changed.

## R14 Every company story covers how it makes money now, its future plans and options, and its investments and partnerships (Albert, 18 Dec 2026)
- Albert, chat 18 Dec 2026 20:14 ET: "Note an updated rule i also want the content to cover all the ways the businesses make money currently and future plans and options" / "Along with various investments and partnerships they have made" / "Update our template rules and checklists".
- **Every way the business makes money today**: each revenue line or segment the filings report (what it sells, to whom, and its size in the latest
  period), not only the biggest one. A line left out needs a written reason in outline.md (e.g. too small to matter, under 2% of sales).
- **Future plans and options**: what the company says it will do next (products, capacity, markets, spending plans), each said as the company's
  plan or claim with its date, never as a forecast of ours (no investment advice).
- **Investments and partnerships**: the acquisitions, stakes, joint ventures, big contracts, leases and partners the filings name, each dated and
  sourced; contested or unfinished ones said as such (R5).
- Where it is checked: the claims ledger has a row for each item (source-researcher); the outline lists them and where each is told (story-editor);
  the viewer test lists them and names any the ledger has that the script leaves out (an item left out without a reason = FIX FIRST).

## R15 Every screen informs, and every number is explained for a viewer with no finance background (Albert, 19 Dec 2026, 17:52 ET)
From Albert's notes on the SpaceX full video v1 (his exact words: memory/CORRECTIONS.md, 19 Dec 2026).
- **Something to read on screen at every moment:** an infographic, a chart, a card with a figure and what it means, a labelled diagram. A drawn
  scene alone is a backdrop, never the whole picture; it carries a card or chart within the first second.
- **No blank document pages:** a page shown as a document carries the words that matter from it (a quote, a figure, a highlighted line), never
  grey placeholder lines alone.
- **Every number lands with context:** what it measures, compared with what, and why it matters to the story, in plain words, before or right
  after it is said. A run of figures without a sentence that ties them together fails.
- **Plain words for every term:** "building" says what is built; "investments" says in what; a time word ("months later") names its date.
- **The benchmark is the NVIDIA full video v2:** its picture density and pace (about 26 changes a minute on the fixed pace check) are the bar.
- Where it is checked: the scriptwriter's context check and the cold review (every number has its context); the art-director's checks
  (infographic on every step, no blank page); the pace check on the pictures pack before filming; the pictures review.

## R16 Every financial number is followed by its summary: what it means and why it matters (Albert, 19 Dec 2026, 18:01 ET; a standing rule for all videos)
His exact words: memory/CORRECTIONS.md (19 Dec 2026, 18:01 ET).
- After a financial figure (or a short run of related figures), the narration says in one plain sentence **what this means** and **why it is important**
  to the story, for a viewer with no finance background. No figure is left without it.
- On screen, the same summary appears as a short line on the card or chart (for example "MEANS: building costs more than the business earns").
- Where it is checked: the scriptwriter's linters and the cold review (a financial number with no summary sentence next to it is REAL); the
  pictures review (a figure card with no meaning line); R15 covers context, R16 the summary.

## R17 Documentary pictures, not presentation slides: variety and a full frame (Albert, 20 Dec 2026, 03:55 ET; a standing rule for all videos)
His exact words: memory/CORRECTIONS.md (20 Dec 2026, 03:55 ET). From his notes on SpaceX full video v2.
- **No spare space:** every frame is filled edge to edge with relevant imagery. A card or chart sits ON a picture (a scene, a photo-style
  image, a drawn diagram, a map), never on a bare background; a card is sized to its words, with no empty half.
- **Documentary imagery:** relevant photo-style scenes, drawings, maps, archive-style documents and animated diagrams carry the story; cards
  and charts are the captions on top, not the whole picture. Real people stay drawn (R8 and the house rules); scenes and objects may be
  photo-style generated images (licensed for commercial use).
- **Variety:** no picture type, card layout or motion repeats so often that it becomes a pattern. Mix full-frame scenes, maps, diagrams,
  charts, document close-ups, counters and camera moves; the same layout may not run more than twice in a row, and no one layout or motion
  may carry more than a quarter of the video.
- **Pace comes from full screens:** a picture change is a new picture or a new movement inside a full frame, never one small card added to
  an empty background (PILOT_LESSONS 110).
- Where it is checked: frame-fill and variety checks on the pictures pack (pipeline/qa/frame_fill.py, pipeline/qa/variety_check.py, added
  20 Dec 2026); the pictures review (a bare background, a half-empty card or a repeated pattern is REAL); Albert's watch.
  **Scene videos (29 Dec 2026):** the frame-fill check (`frame_fill.py`) only advises. He was asked: "Three picture checks (still areas, bare background, similar shots in a row): v7 still fails them, mostly because they misread this film style. May I stop using them on films like this?" Albert, 29 Dec 2026 19:03 ET: "4. Ok". His words name "bare background"; that half-empty cards, part of the same check, advise too is our reading. Scope: only videos filmed from their scene file (SCENES.yaml); the count is still shown; every other check and every other video: unchanged (`scene_plan.advisory`). The pictures review may still call a bare background REAL when a viewer would.

## R18 Documentary imagery: varied, moving, real; text that fits; made fast (Albert, 20 Dec 2026, 16:10 ET; a standing rule for all videos)
His exact words: memory/CORRECTIONS.md (20 Dec 2026, notes on SpaceX v3 at 16:05 ET and "And I want this all set up as rules and strict checks accordingly"); the plan: memory/DECISIONS.md (20 Dec 2026, 16:08 ET).
Research behind the lists: research/tools/2026-12-20_imagery_plan_research.md. **Every number is in `channel/imagery_targets.json`** (tune it there; the checks read it); allowed licences
`channel/licences_allowed.yaml`; allowed models `channel/models_allowed.yaml`; file schemas `channel/SOURCES_YAML.md`.
**Scope:** strict (a FAIL blocks) for videos dated 2026-12-21 or later and for every SpaceX render after v3 (opt-in: `scope.opt_in_videos`, or `R18: strict` in status.md, or `content/<folder>/visuals/imagery.json`);
WARN only for older videos (`contract_check.r18_video`).
- **R18a Unique pictures** (`unique_images.py`): no scene image used twice in a video; a new background at least every 6.0 s of narration; on average at least 4 distinct images a paragraph (FAIL under 3, WARN 3-4).
- **R18b Real archive** (`archive_sources.py`): every archive item has a row in the video's `content/<folder>/visuals/sources.yaml` (url, title, author, licence, credit line, date fetched); its licence is in `licences_allowed.yaml`
  (NASA / US-government public domain, CC0, Public Domain Mark, CC BY 4.0, CC BY 2.0; anything else FAILs until added there with a source); **CC BY-NC of any version is denied, and so is SpaceX's official Flickr**
  (CC BY-NC 2.0, checked 20 Dec 2026); a picture on nasa.gov credited to SpaceX or another third party is not NASA public domain unless its own row carries its own allowed licence; credit NASA; a NASA logo or insignia is never used
  as a picture and nothing may imply endorsement; every credit line appears in the package description; each chapter whose scenes carry a `real_subject` tag (rocket, Dragon, Starship, factory, launch, satellite ...) has at least 1 archive item.
- **R18c Nothing static** (`motion_check.py`): every background has motion (parallax, a camera move or moving elements); no region of the picture holds still more than 2.0 s (frame-difference pass on the pack's probe film); a numeric hold card stays legal under the number-hold rule.
  **Changed (28 Dec 2026, his words under R1; 21 Dec 2026: "I don't like that 3D depth parallax move [...] I don't like it completely"):** no parallax at all, and no constant push or pan. A picture may stand nearly still (a slow, light drift is fine); what keeps the screen alive is the text that builds on it and the next relevant picture. A slow move only at a big moment, about one a chapter. `motion_check.py` still asks for motion on every background: for a v5-style video its STILL lines are read as "cut sooner", until the tool is changed (follow-up P83).
  **Scene videos (29 Dec 2026):** still areas (`motion_check.py`) only advise. He was asked: "Three picture checks (still areas, bare background, similar shots in a row): v7 still fails them, mostly because they misread this film style. May I stop using them on films like this?" Albert, 29 Dec 2026 19:03 ET: "4. Ok". No 3D, no parallax, no push over the limit and no flashing still block (`scene_drawn.py`).
- **R18d Layout variety** (`layout_variety.py`): at least 6 layout types a video from the named list (card, chart, map, timeline, document-zoom, split-screen, photo-wall, quote, full-bleed photo, clip); none over 20% of screen time; the same type at most 2 in a row.
  **Scene videos (28 Dec 2026):** R18d does not apply. Albert, 28 Dec 2026 19:52 ET: "Yes to the V5 picture limits, yes run one more picture review, and close 173." Scope: only videos filmed from their scene file (SCENES.yaml). The limits are the text put to him and accepted: at least 3 different pictures a paragraph on average and no scene picture used twice; a normal picture up to 6 s, a chart that is still building up to 12 s (a new part drawn at least every 6 s, our number); no limit on the number of full-screen pictures (`scene_video` in the targets file; `pipeline/qa/scene_limits.py`). Every other check and every other video: unchanged.
  **PACE for these videos (28 Dec 2026, from the accepted picture limit; ours):** a still stretch inside ONE normal picture may last as long as the picture may; over two or more pictures the 5 s limit stays. A picture change of the plan counts when the frames really differ (our numbers: 25% of pixels, 0.6 s of cross-fade). The old drawing checks have scene versions (`pipeline/qa/scene_drawn.py`), with GRAPHIC-EMPTY: no graphic frame without a figure or line for over 1.0 s (our number).
- **R18e Text fits** (`text_fit.py`): a build-time browser measurement of the built page: for every step each text box sits inside its container and no two text boxes intersect; the FAIL names the paragraph, the step and both texts.
- **R18f AI video clips** (`clips_check.py`): at most 10 a video, only on scenes tagged `key_moment`, each with model, licence and cost recorded.
- **R18g Models and spend** (`spend_check.py`): models only from `models_allowed.yaml` (Z-Image-Turbo, FLUX.2 klein 4B, FLUX.1-schnell, Qwen-Image-Edit-2511, Depth Anything V2 Small and 3 Small / Base, Wan 2.2 5B; denied by name: Depth Anything V2 Base / Large, FLUX.2 klein 9B and dev,
  HunyuanVideo, LTX, SD3.5, Depth Pro); every GPU or cloud job has a row in `sessions/costs.csv`; FAIL when a run exceeds $3 or a video's total exceeds $5 unless Albert's word is recorded. Planning defaults (targets file): images about $1.0-1.3 a video on a100-large in 4 parallel jobs, Wan about $0.25 a clip, a render $0.05-0.20 on cpu-upgrade; avoid L4 (it waited up to 22 minutes).
- **R18h Cloud render:** allowed on Hugging Face CPU Jobs split by chunk; the result must equal a local render's checks (the same `final_check`; `spend_check.py` reads the recorded result).
- **R18i AI disclosure** (`ai_disclosure.py`): any realistic AI scene showing something that never happened, or altering a real event, sets `ai_disclosure: true` in the package (metadata.json) and the upload sheet carries the line telling Albert to tick YouTube's "altered or synthetic content" box; a video with such scenes or clips and no flag FAILs.
- Where it is checked: `contract_check --stage render` (R18 lines), `scripts/precheck.py` (pictures and render stages), the pictures pack's map.md header (UNIQUE / ARCHIVE / MOTION / LAYOUT / TEXTFIT lines); the pictures review; Albert's watch.
  Built as stubs so far (20 Dec 2026): the GPU image batch, depth pass and clip jobs, and `scripts/archive_fetch.py` (search only, downloads nothing).

## R19 Visibly different pictures, about twice as many (Albert, 20 Dec 2026, 21:42 ET; a standing rule for all videos)
His exact words: memory/CORRECTIONS.md (20 Dec 2026, the 21:42 ET note on image count and variety, option B and "increase the rule to 8 as a minimum"); the decision: memory/DECISIONS.md (20 Dec 2026, 21:42 ET).
**Every number is in `channel/imagery_targets.json` under "r19"** (tune it there). R19 builds on R18 (it never replaces a part of it).
**R18a raised (dated line, 20 Dec 2026 21:42 ET):** the per-paragraph target of R18a goes from 4 to 8 different images (`unique.per_paragraph_warn_below` = 8; the FAIL line of R18a stays at 3 for videos not under R19; for R19 videos R19a below is the FAIL).
**Scope:** strict (a FAIL blocks) for videos dated 2026-12-21 or later and for any SpaceX version AFTER v4 (opt-in key `r19.scope.r19_from_version`: SpaceX folder "v5"; the video says its version in `content/<folder>/visuals/imagery.json` as `"version": "v5"`). SpaceX v4, which is rendering, and every older video get WARN only, never a FAIL
(`imagery_plan.r19_video`; `contract_check.r19_video`). Opt in: `R19: strict` in status.md or `{"r19": "strict"}` in `content/<folder>/visuals/imagery.json`.
- **R19a Count** (`unique_images.py`, the COUNT lines): at least 8 DIFFERENT images per paragraph on average and no paragraph under 6: FAIL; the target is 16 a paragraph (about 1,200 a video): WARN under 16. The pictures are shown through multi-image layouts (photo wall, split screen, collage,
  picture-in-picture, a background change behind a card that stays), never by cutting faster: the front picture may not change sooner than 2.5 s after the last change (the number-hold rule of `pace_targets.json`; `pace_check.py` still binds).
  **Changed (28 Dec 2026, his words under R1):** the 2.5 s floor holds for a picture with a number or a comparison only; other pictures change about every 3 to 4 s, with text arriving in between.
  **Scene videos (28 Dec 2026):** the count of R19a is replaced; see the dated line under R18d (his yes of 28 Dec 2026 19:52 ET).
- **R19b Near-copies** (`near_copy.py`): a perceptual hash (pHash and dHash, 64 bits each, numpy and PIL) of every picture the video uses; FAIL when two are within 10 of 64 bits by either hash, naming both files and the times they are shown; a picture whose file is not on disk FAILs (strict: fetch it from the media manifest first).
- **R19c Same scene** (`scene_similarity.py`): each picture is embedded with DINOv2 small (facebook/dinov2-small, Apache-2.0, in `channel/models_allowed.yaml`; CPU, or inside the GPU batch job; cached by image sha256 in `.cache/r19_embeddings`, untracked). FAIL when two pictures shown within 30 s of each other have cosine similarity above 0.85;
  the pictures also cluster into scene types: at least 12 types, no type over 15% of the pictures. The thresholds are first values, NOT yet calibrated on real pictures (`r19.scene.calibration`). The real model runs only from the command line (`--embed`); tests inject vectors.
- **R19d Shot kind** (`shot_kind.py`): the art-director labels every picture in the picture plan (framing wide|medium|close, place inside|outside, angle aerial|ground, kind photo|illustration|map|document|chart, tone warm|cool; `channel/SOURCES_YAML.md` "shots"); the same framing+kind at most 2 in a row;
  each chapter uses at least 3 framings and 3 kinds; a missing label FAILs in strict scope.
  **Scene videos (29 Dec 2026):** of `shot_kind.py`, only the rotation, variety-per-chapter and missing-label findings advise (his words name "similar shots in a row"; chapter variety and labels are our reading of the same check). He was asked: "Three picture checks (still areas, bare background, similar shots in a row): v7 still fails them, mostly because they misread this film style. May I stop using them on films like this?" Albert, 29 Dec 2026 19:03 ET: "4. Ok". The v5 findings (P28: one setting a passage, at most 2 office passages, no white card, 6+ number styles) still BLOCK, as do NEARCOPY and SCENES.
- Where it is checked: `contract_check --stage render` (NEARCOPY, SCENES, SHOTS lines; the COUNT is in the UNIQUE line), `scripts/precheck.py` (pictures and render stages), the pictures pack's map.md header (COUNT, NEARCOPY, SCENES, SHOTS lines after TEXTFIT); the pictures review; Albert's watch.
  Cost note: option B's GPU time (about $5 a video) can take a video to about $8, above the $7.50 limit: flag it per video (`spend_check.py` still enforces the limit).

## R20 Production machinery: restart-proof, measured, content-keyed, two paths (Albert's approvals of 21 Dec 2026, ~00:44 ET; a standing rule for all videos)
His exact words: memory/CORRECTIONS.md (21 Dec 2026, Hugging Face build lines); the approvals: memory/DECISIONS.md (21 Dec 2026, 00:44 ET). Dated 21 Dec 2026; every line below is append-only. Automatic cloud-to-local fallback was NOT approved.
- **R20h Restart watchdog** (21 Dec 2026, PILOT_LESSONS 200): The machine restarted four times in one night and nobody could say what was running or how much memory it held. R20h: every heavy step runs through `scripts/watchdog.py run` and a restart is proved by the boot id (`watchdog.py check` names it with the last memory reading); check: `tests/test_watchdog.py`.
- **R20e Stage timing** (21 Dec 2026, PILOT_LESSONS 201): ETAs were guessed ("about 50 minutes") with no measurement behind them. R20e: an estimate is the median of measured seconds per unit with its run count, or the words "no measurements yet" and no number (`scripts/stagetime.py`; check: `tests/test_stagetime.py`).
- **R20d Saved step state and resume** (21 Dec 2026, PILOT_LESSONS 202): The pictures pack deleted its work folder at every start, so each restart began at zero. R20d: long steps save their finished parts and resume; "running" needs a live pid on this boot (`scripts/stepstate.py`; check: `tests/test_stepstate.py`).
- **R20p One spend function** (21 Dec 2026, PILOT_LESSONS 203): Three different sums of costs.csv. R20p: `pipeline/qa/spend.py` spend() is the only sum (estimate yields to actual, duplicates once, tooling never to a video); job tags are unique and the intent is saved before launch (check: `tests/test_spend_one_source.py`).
- **R20a One content fingerprint for chunks** (21 Dec 2026, PILOT_LESSONS 204): The chunk key hashed one picture file per paragraph and named the rest by name: an archive picture read as missing, depth layers, faces, the logo, noise and fonts never re-filmed. R20a: a chunk is reused only when every input is byte-identical (`pipeline/render/engine/fingerprint.py`; a missing named file raises); check: `tests/test_chunks_key.py`, `tests/test_upscale_deterministic.py`.
- **R20n Bundled fonts, no network fonts** (21 Dec 2026, PILOT_LESSONS 205): Pages loaded Anton and Inter from Google Fonts. R20n: Anton and Inter (OFL) are bundled in `env/fonts` and every page, hook pages included, links `fonts/fonts.css`; no page loads a font from the network (check: `tests/test_no_external_fonts.py`).
- **R20i Per-chunk picture loading** (21 Dec 2026, PILOT_LESSONS 206): Every picture of the video was decoded at page load, twice over with two filming processes. R20i: a chunk decodes only the pictures of its own paragraphs; film workers follow memory; peak RSS is measured (`pipeline/qa/mem_check.py`; 1290 MB a film process against 1526 MB load-all; marks 2.0 / 5.0 GB; check: `tests/test_chapter_loading.py`).
- **R20c Plan gate before filming** (21 Dec 2026, PILOT_LESSONS 207): Repeated pictures and layout failures were found only after the 50-minute stills film. R20c: `pipeline/qa/plan_gate.py` runs the cheap plan checks before any long film and refuses on a strict FAIL; the pack copy links visuals/archive (check: `tests/test_plan_gate.py`).
- **R20j Hardened cloud render** (21 Dec 2026, PILOT_LESSONS 208): The first cloud render died at once (the `hf` command was not on the path), could not resume, sent every picture and had no failure rule. R20j: cloud_render uses the Python API, sends each job only its pictures, saves the intent and ESTIMATE rows before launch, labels and resumes, holds the $3 run limit on the estimate, and a failed job STOPS with the local command (no automatic fallback; Albert, 21 Dec 2026) (check: `tests/test_cloud_render.py`).
- **R20k Path switch, with R20l parity** (21 Dec 2026, PILOT_LESSONS 209): No way to choose where chunks are filmed. R20k: `render_video.py --path local|cloud` (default local; cloud never films locally by itself) and `cloud_render.py parity` (PSNR >= 38 dB and SSIM >= 0.98 on a sample chunk; local films with the pinned ~/.venvs/render python) (check: `tests/test_render_path_switch.py`).
- **R20f Fonts cover every glyph** (21 Dec 2026, PILOT_LESSONS 210): A glyph missing from the bundled fonts falls back to a system font that differs between machines. R20f: every non-ASCII character of the templates is in a bundled font's cmap (check: `tests/test_no_external_fonts.py` glyph coverage).
- **R20m Ship status from GitHub** (21 Dec 2026, PILOT_LESSONS 211): ship.sh printed "pending" after the PR had merged and was green (PR 124): it read runs by head SHA, not the newest run of each event. R20m: the verdict comes from the newest run of each event by run id (`scripts/ship_state.jq`); a cancelled or superseded run is named, never pending (check: `tests/test_ship_status.py`).
- **R20g Live status is read, not remembered** (21 Dec 2026, PILOT_LESSONS 212): Status lines were inferred from a process existing or from memory. R20g: `scripts/status_now.py` is the only source of a status line; PROGRESS.json files come from the render, the pre-film and the pack; running needs a live pid on this boot and recent progress (check: `tests/test_status_now.py`).
- Where it is checked: the tests named on each line (`python3 tests/<name>.py`, each with an `if __name__ == '__main__':` runner), `python3 scripts/rules.py` (the pointer lines), `bash scripts/ship.sh --preflight-fast`.
- **R20l Pinned render environment** (21 Dec 2026, PILOT_LESSONS 213): body chunks are filmed only with the playwright named in `render_env.json` (`~/.venvs/render`, rebuilt by `bash scripts/setup_render_env.sh` from `requirements-render.txt`); a missing or wrong one stops the film with that command (only a draft may go on, with a warning) and the actual playwright and Chromium revision are part of every chunk key; check: `tests/test_chunks_key.py`.
- **R20q Cloud path disabled pending rewrite** (21 Dec 2026, PILOT_LESSONS 214): added as a dated line; R20j, R20k and the cloud halves of R20l and R20p are not in use until the rewrite passes review. `--path cloud` and `cloud_render.py` refuse unless `YS_CLOUD_EXPERIMENTAL=1` (tests set it); local stays the default (check: `tests/test_render_path_switch.py`).
- **R20s Minimal cloud orchestrator** (21 Dec 2026, PILOT_LESSONS 215): one run record per work folder; `start` only when none is open; `wait` never launches; `fetch` verifies and marks each chunk ok / bad / failed; the record closes when every job is terminal and fetched, or by `abandon`; what is not ok is listed, never relaunched by itself; a chunk that failed twice for the same reason is refused; an unknown stage is never assumed deleted (check: `tests/test_cloud_render.py`, `tests/test_cloud_states.py`). R20q (the switch) stays until it passes review.
- **R20u The encoder is pinned** (21 Dec 2026, PILOT_LESSONS 204, 213 and 215; a dated line, no line above is changed): `shoot.py` names x264's thread count (`X264_THREADS`, 2), `lookahead-threads=1` and the veryfast partitions (`X264_PARTITIONS`), so no ffmpeg default and no launcher decides the encode. Before, local and cloud chunks of the same frames differed (worst-frame SSIM 0.980-0.985): ffmpeg chose 3 threads here and 34 in the cloud, and this sandbox's ffmpeg launcher swapped the partitions. Now a cloud chunk is bit-identical to the local one (parity paragraph 36: every frame hash equal, PSNR inf, SSIM 1.000000). shoot.py is part of every chunk key, so every chunk re-keys exactly once; `parity` passes only on identical frames (38 dB / 0.98 is a fallback warning). Check: `tests/test_cloud_regressions.py` test_V5_the_encoder_is_pinned_threads_partitions_and_lookahead_are_named_in_the_command.
- **R20v The pin also covers stitchable, movflags and the encoder versions** (21 Dec 2026, PILOT_LESSONS 204, 213, 215; a dated line, R20u above is not changed and its words "bit-identical" meant the frames): this sandbox's ffmpeg launcher adds `stitchable=1` and `+faststart` to a local encode and the cloud's stock ffmpeg does not, so the chunk files differed in their headers and layout although their frames were equal. `shoot.py` now names `stitchable=1` and `-movflags -faststart` (not for ultrafast drafts, which keep their speed), so local and cloud chunk FILES are byte-identical (parity paragraph 36: sha256 equal, 54e62578...). `render_env.json` pins `ffmpeg_version` and `x264`; each cloud job records both in env.json and a mismatch is not cached (counted as 'env'). Every chunk re-keys once more. Check: `tests/test_cloud_regressions.py` test_V5_row6_a_job_that_ran_another_ffmpeg_or_x264_is_not_cached_and_is_noted_as_env.
- **R20w One chunk key means one encoder** (21 Dec 2026, PILOT_LESSONS 204, 213, 215; a dated line, R20v above is not changed): the ffmpeg version of a cloud job is compared as a whole token (6.1.1-3ubuntu5.1 is not the pin 6.1.1-3ubuntu5). The LOCAL ffmpeg version and libx264 build are read once per process, checked against `render_env.json` and warned about on a mismatch; the chunk key holds `pinned` when both match (equal to a cloud chunk's) and the exact local builds when not, so a local chunk of another encoder never shares a key with a cloud one; the cloud path refuses to start while local is not the pinned encoder (`fingerprint.encoder_state`). Check: `tests/test_cloud_regressions.py` test_V6_row1_the_ffmpeg_version_is_compared_exactly_not_by_prefix and test_V6_row2_the_local_ffmpeg_and_x264_are_checked_against_the_pin_and_key_the_chunks. Every chunk key changes once more.
- **R20r Which of R20h, R20e, R20d the local path runs** (21 Dec 2026, PILOT_LESSONS 200-202, fresh review 7 row 5; a dated line, the lines above are not changed): R20h runs on the local render: `scripts/render_fg.sh` starts `render_video.py` through `scripts/watchdog.py run render --`. R20e (`scripts/stagetime.py`) and R20d (`scripts/stepstate.py`) are tools that no local step calls yet (stagetime was fed only by the cloud settle, now off; the pictures pack still clears its work folder at a start); until a local step calls them they are NOT enforced, and the "Auto" in PL201 and PL202 means the tool and its test exist, not that a step uses them.
- **R20x One job, one tag; spend is never carried by hand** (21 Dec 2026, PILOT_LESSONS 216; a dated line, the lines above are not changed): a spend figure or base is taken only from `pipeline/qa/spend.py` spend(), never added up or carried forward by hand; one tag never covers two jobs (tags come from `jobids.new_tag`); a job is counted by its Hugging Face id whenever its row has one (check: `tests/test_spend_one_source.py`).
- **R20y Facts are matched by script** (21 Dec 2026, PILOT_LESSONS 217-219): every quote (ledger, spoken, on screen) is word for word in a saved source; a filing number that cites XBRL equals the saved XBRL fact; every claim row has its evidence file on disk with a recorded sha256. FAIL for videos dated 2026-12-21 or later, WARN for older ones (check: `tests/test_quote_ground.py`, `tests/test_xbrl_match.py`, `tests/test_evidence_check.py`).

## R21 Quality system: stop error loops (Albert, 21 Dec 2026; a standing rule for all work in this repo)
Spec: `docs/QUALITY_SYSTEM.md`; dated 21 Dec 2026; every line below is append-only.
- **R21a Two failed fix rounds, then redesign** (21 Dec 2026, PILOT_LESSONS 220): Review and patch loops: the cloud path went through six review rounds, each fix opening the next finding; the three-round words did not stop it. R21a: after 2 failed fix rounds on one area, ship refuses further patches to that area until a reviewed redesign spec or Albert's recorded word exists (`scripts/fix_rounds.py`; check: `tests/test_fix_rounds.py`).
  (Corrected 29 Dec 2026, Albert's words of 23 Dec 22:09 ET in `memory/CORRECTIONS.md`: counted per change, limit 5. Replaces "after 2 failed fix rounds on one area" and "Two failed fix rounds" above.)
- **R21b Fail first** (21 Dec 2026, PILOT_LESSONS 221): Tests were added with fixes without ever being shown to fail (a commented-out assertion, fakes kinder than the hub, tests named for flaws they do not check). R21b: a `Fixes:` commit's test fails on the parent code and passes on HEAD, run by `scripts/failfirst.py` in ship.sh (check: `tests/test_failfirst.py`).
- **R21c No claim without evidence** (21 Dec 2026, PILOT_LESSONS 222): Progress was stated from a process or a memory; status_now.py read cloud_runs.json while cloud v2 writes cloud_run.json. R21c: every status line quotes file, time and value; a progress claim without them fails; both cloud record names are read (`scripts/status_now.py`, `scripts/evidence_lint.py`; check: `tests/test_evidence_lint.py`).
- **R21d One heavy job, disk floor, temp caps** (21 Dec 2026, PILOT_LESSONS 223): Heavy jobs overlapped on one small machine and one test held 2.9 GB of temp files. R21d: one heavy job at a time under a shared lock with a 6 GB floor; every test file has a capped temp folder (`pipeline/render/engine/heavylock.py`, `scripts/tempcap.py`; check: `tests/test_heavy_lock.py`).
- **R21e One id allocator** (21 Dec 2026, PILOT_LESSONS 224): parallel branches minted the same ids. R21e: claim rule, lesson and INBOX ids with `python3 scripts/ids.py claim`; ship refuses a duplicate, unclaimed or foreign id (check: `tests/test_ids.py`).

## R27 A company story is told through its founder: own words, milestones, successes and key points (Albert, 28 Dec 2026; a standing rule for company stories)
- Albert, 28 Dec 2026 23:23 ET, on SpaceX v5: "That storytelling element is missing." (all his words: `memory/CORRECTIONS.md`). The NVIDIA film, with its founder quotes, is the example he named. Numbers R22 to R26 were left free: older reviews and tests use them for findings.
- **The founder speaks.** Short quotes, spoken and on screen, each with its date and setting, placed at the turning point they belong to. Ours, proposed: at least four, spread over the film, one in the first two minutes.
- **The turning points are told as scenes** (ours, with the failures too)**:** what was at stake, what went wrong, what was decided, what came of it. A company told only in figures and filings is not finished.
- **Never invented (R6, R20y):** the exact words from a dated source we hold; no rebuilt dialogue, no quote sites. If the founder left no usable words, the outline says so and who speaks instead.
- Where it is made and checked: the quotes are ledger rows (source-researcher); the outline names each turning point and its quote (story-editor); the script cold review and the viewer test ask whether the founder's story is told (no check yet).
- **29 Dec 2026, now the standing standard** (Albert, 21:19 ET, on SpaceX v6: "1. V6 is excellent the story telling approach made all the difference and so did the quotes / We need to set this as our new standard and approach / Lock this into our rules"). It holds for every company and person story; for other types the story is told through the lead person or the people it happened to (ours). What to do, with examples: `channel/STORY_STANDARD.md`. The limits are ours and replace "at least four" above: at least 6 paragraphs with a spoken quote of the lead, one in the first 320 words, no stretch over 900 words without, every spoken quote dated in the ledger; no usable words: the outline says so and who speaks instead (WARN). Check, replacing "(no check yet)" above: `contract_check.py` STORY (`pipeline/qa/story_check.py`), videos dated 29 Dec 2026 or later; `tests/test_story_standard.py`.

## Cloud render (ops/cloud-on, 22-23 Dec 2026; added at the merge with the quality system)
- **R20z Cloud first; a cloud failure is fixed in the cloud** (22 Dec 2026, Albert 20:48 and 21:22 ET, memory/CORRECTIONS.md; a dated line, the lines above are not changed): the full render films its body chunks on Hugging Face by default (ops/engine.json "default_path": "cloud"; R20q is superseded: smoke OK and parity byte-identical on SpaceX paragraph 10, 22 Dec 21:18 ET, docs/PIPELINE.md). When any cloud step fails, the fix is made in the cloud path and the step is run in the cloud again; nothing falls back to local and no failure message suggests it. Work that saves time moves to the cloud first (MASTER_PLAN "Cloud first").
- **R21f Same frames on any machine** (23 Dec 2026, cloud parity work on ops/cloud-on; a dated line, R20u-R20w above are not changed): x264 runs with `mbtree=0` at CRF 19 (CRF 19 without mb-tree keeps quality: chunk 10 PSNR 40.83 dB vs 40.64 before) and Chromium with `--disable-lcd-text`, on both the cloud and the local path, because mb-tree and LCD text smoothing gave different bytes on Intel (AVX-512) and AMD EPYC. `cloud_render.py parity` compares the whole paragraph, never the first 30 frames only. 8 SpaceX chunks (2,378 frames) were byte-identical after the change.
- **R21g A failed cloud step stops with the cloud retry command** (23 Dec 2026, rules-KB review 5; a dated line, R20j, R20s and PILOT_LESSONS 208 above are not changed): R20j's and PILOT_LESSONS 208's "a failed job STOPS with the local command" no longer holds since R20z (Albert, 22 Dec 2026 21:22 ET): a failed cloud step stops the render with the cloud retry command and no message suggests the local path (`pipeline/render/engine/render_video.py` cloud branch; `pipeline/render/cloud_render.py`); R20s's "R20q (the switch) stays until it passes review" ended when R20z superseded R20q (check: `tests/test_cloud_switch_on.py`).
