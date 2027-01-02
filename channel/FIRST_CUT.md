# First cut at benchmark quality: how to make v1 as good as the pilot's v6

The pilot needed six versions because most problems were found after a render, by Albert. Every one of them can now be
found earlier (`channel/PILOT_LESSONS.md` lists them all). This page is the playbook: **at each stage, what has to be
true before you move on, and which tool proves it.** The gates and their order are in `channel/QUALITY_STANDARD.md`;
this page doesn't replace them, it says how to pass each one first time. The target is `channel/BENCHMARK.md`.

**Rule of thumb:** a problem costs minutes at the outline, an hour at the script, a voice job at the lines, and a render
plus Albert's time after the cut. Push every check as early as it can go.

Stage order: written once, in `channel/AGENT_STANDARDS.md` section 2a (the sections of `content/_template/status.md`). [stage-order: 4 > 4b > 5 > 6 > 7 > 9]

## Before a sentence is written (gates 1-1b)
- [ ] Research gate done: `yt-video-research` skill, `content/<slug>/research/research.md` complete (topic verdict, winning titles, thumbnails, structure, our version) and Albert has said yes to the topic, title and angle.
- [ ] Watch the benchmark video (`previews/v6-phone-720p.mp4`) and read `BENCHMARK.md`, `PILOT_LESSONS.md` and `SCRIPT_FLAWS.md`.
  (Added 14 Dec 2026, setup review: `previews/v6-phone-720p.mp4` is not in git. It is on Hugging Face; the full path is in `channel/BENCHMARK.md`, "Files".)
- [ ] Sources first: every number you plan to use is in a primary source, with its date, saved in `script.md` Sources.
- [ ] `outline.md` (template): main question by 0:30 (R2; the pilot's 37 s was a one-off), a misconception, chapters
      that each **turn**, a midpoint flip, an "other side" chapter, a planted ending. **Write each chapter's bridge
      line here** (M19).
- [ ] A fresh agent can say the main question and each chapter's turn from the outline alone.

## Writing the script (gates 2-4): pass the scorecard first time
- [ ] Write it as one person telling a story (R10): link lines with *when / and / so / but / which*; no headline
      fragments, no bullet-point runs, no announcer cues.
- [ ] Every chapter opens with its bridge line and ends on a line that can carry a new picture.
- [ ] One name per company in a sentence. Give every action to the person or firm that does it. Name the business, not
      the thing (M16-M18).
- [ ] Read every list aloud: its items must share one grammar (F26).
- [ ] `python pipeline/qa/ai_tells.py script.md`: FRAGMENTS, FILLER, CHANNEL-CONTEXT, TIME RUNS BACKWARDS, MONTH WITHOUT
      A YEAR and **KNOWN-WRONG** (every wording Albert ever corrected) all empty.
  (Added 14 Dec 2026, setup review: the one list of must-be-empty `ai_tells` lists is in `channel/AGENT_STANDARDS.md` section 5; it also holds SAME FACT TWICE, which `pre_albert.py` checks.)
- [ ] Read the whole script aloud as one passage, then check SCRIPT_FLAWS A, B and C line by line.
- [ ] Cold review (`pipeline/qa/cold_review_prompt.md`) by a fresh agent: aim for **85+ with facts PASS in round 1**.
      After every rewrite run `fact_diff.py`: only the intended changes.

## The opening: faults to avoid before the first film (31 Dec 2026, PILOT_LESSONS 234)
Anthropic's opening took seven films; each fault below was found by a review or by Albert. Draw without them, then look at every frame for them.
1. Anything that looks unfinished: an empty box, a "?", a blank coin or plate (P25).
2. A picture that does not show the thing the words name (P29), or one picture or setting used twice (P28).
3. A flat cartoon drawing in a realistic film.
4. A seal, badge or object cut off in a straight line.
5. Empty ground: a moment between two screens with no words or no picture.
6. A headline repeated in the tag below it, or a headline that runs ahead of the voice.
7. A quotation split over two cards, out of spoken order, missing one of its marks, or with a cut inside it.
8. More than one message on a screen, or one fact worded two ways on two screens.
9. A bar or figure without its unit or currency, or two forms side by side ("A TRILLION" beside "$800BN").
10. A list or small print that is complete for less than its reading time.
11. No pause after the last word: the last card must stay up after it is spoken.
12. A company, product or term used before the film has said in plain words what it is. Write for a viewer who has never used AI and has never heard of the company: at its first mention say what kind of thing it is and what it does ("its AI software, called Claude"), in the voice and on screen (Albert, 1 Jan 2027 15:35 ET, on "its AI, Claude").
13. A realistic invented person shown with a real person's name, even from behind: viewers take it for a real photo. Use a place, an object or the name card alone (reviewer of the Oracle opening, 1 Jan 2027; ours). Exception, his: the man from behind named Dario Amodei in the Anthropic opening stays (Albert, 1 Jan 2027 15:40 ET: "I'd rather keep that shot."); the AI disclosure question goes back to him with the finished film.

## Lines and pictures (gates 5-7b): find picture problems on the page, not in the render
- [ ] `prep_lines.py`, then `say.py --check`: every year, number and name reads right. A new name gets a one-line voice
      test first.
- [ ] Plan the spec with the voice in mind: a new overlay or picture at least every ~4 s, a second reveal (`frac`) in
      any sentence over ~5 s, **a step with `frac` ~0.6 on the last line of every chapter**, and **each chapter's
      first cards with `frac` ~0.15** so the chapter title shows alone at a clean cut (P20, P21).
- [ ] Every named person is drawn and labelled in the right era and at the right age. Backgrounds: no lettering, no
      border, the right era, none used more than twice. Charts and labels say exactly what the voice says.
- [ ] `render_video.py VIDEO WORK --stills` builds the pages from the real timings (use estimated timings from
      `stills_prep.py timings`, run on a `content/zz-` copy only, before the voice exists: SCRIPT_FLAWS "How to review the pictures"). Look at every still against SCRIPT_FLAWS E, then run the fresh-agent
      picture review (`visual_review_prompt.md`).
- [ ] **Gate 7b, `python pipeline/qa/seam_stills.py WORK`** (about 9 min; first on estimated timings, then again in the voice stage):
      - hold map: **0 HIGH** (no hold into a chapter); answer every MEDIUM (8 s+);
      - look at every seam sheet: the last second of each chapter ends on something new; a clean cut; the chapter title
        alone; no overlaps (P5, P19). Fix, rebuild `--stills`, run again.
  (Added 17 Dec 2026, agent audit: PL71 -> `plan_holds.py` before `seam_stills.py`, no filming (contract_check); hold numbers: `channel/AGENT_STANDARDS.md` section 3a.)

- [ ] **Relevance table before any picture is paid for** (1 Jan 2027: the Marvell and Credo bodies were drawn with eggs, a hiker, coffee cups, a lighthouse; many had to be made again). One line per picture: the words spoken while it is up, what it shows, and DIRECT (the thing named), SAID (a metaphor the words themselves use) or UNRELATED. Test: with the sound off, would a viewer guess the subject? No UNRELATED line goes to the picture maker. "No picture twice" is met with other views of the same story (the product, the people who make or use it, the place, the filing, a chart), never with a symbol.
- [ ] A loss, a fall or any minus number is drawn BELOW the line (1 Jan 2027, Credo: minus $48M stood as a bar going up). The picture behind a chart is from this story too, also when it is blurred.
- [ ] One full review pack per round, built in the cloud after every fix has been checked on stills (1 Jan 2027: six packs for Credo's body, half an hour each on the local machine).
- [ ] No "?" placeholder on a chart or card: what isn't known yet isn't drawn yet.
- [ ] Charts (1 Jan 2027, from the `chart-animation` skill): the chart's shape shows the point before a label is read; one thing moves at a time; slower at the turning point; the final state holds 2 to 3 s; a counted number eases to its end with digits of one width.
- [ ] No sound effects in the body or the opening for now (Albert, 1 Jan 2027: "don't add sounds for now").

## Voice (gate 8): no take Albert would catch
- [ ] Four takes a line at R13; `pick_takes.py` over all of them; hook gaps by meaning; at most 4% speed-up.
(30 Dec 2026, P117: the listen-back runs in the cloud; the main chat runs `python3 pipeline/cloud_checks.py listen content/<folder>`, not this machine.)
- [ ] `listen_check.py` on hook and body: **0 NUMBER?**; listen to every UNCLEAR?, RUSHED END? and ENDS RISING/FLAT?
      line, and swap the take where it sounds wrong (V11, V12). Fewer flags than the benchmark's 49.
- [ ] Then run `seam_stills.py` again on pages built from the real timings, if it last ran on estimates.
  (Added 17 Dec 2026, agent audit: V14, PL76-80 -> dates said in full, close listen, retakes only via `retake_passages.py` (contract_check).)

## Opening test, render and the cut Albert sees (gates 9-10d)
- [ ] 45-second opening test (`render_video.py VIDEO WORK --opening`); Albert approves.
  (Correction, 14 Dec 2026 (setup review): this opening test is not here in time. It runs straight after gate 4, before the lines, pictures and voice of the body above; see the stage order at the top of this page. Its checks: `python3 scripts/pre_albert.py content/<folder> --opening <file>`, then Albert's yes recorded with `scripts/approve.py record` (usage at the top of `content/_template/status.md`).)
  (Dated line, 24 Dec 2026 ET, ops/topic-yes: for a video with his topic message on record, his yes on the opening is that message, recorded by `approve.py record-topic` after the opening's checks and fresh review; he is sent the opening for information and body work does not wait for a reply. See `channel/ENGINE.md` section 4.)
- [ ] `render_video.py VIDEO WORK --chunks` (the final-file check runs at the end).
- [ ] `final_check.py`: 0 CRITICAL, 0 HIGH. Its holds should match the seam check's; if one is new, find out why.
- [ ] `qa_report.py` with the final check and both listen-backs: 0 CRITICAL, 0 HIGH. Answer every MEDIUM in `status.md`.
- [ ] Compare with `BENCHMARK.md` row by row. Anything worse than v6 gets fixed or explained before Albert watches.
- [ ] Send Albert the phone copy, the upload copy and the QA report.
  (Corrected 17 Dec 2026, agent audit: replaces "Send Albert" for every agent: the showrunner sends it, and only through `python3 scripts/deliver.py` (Hugging Face, `media.json`, `scripts/pre_albert.py`; it refuses on a FAIL). Before the render: `render_video.py` refuses without LISTEN-BODY; one render per work folder, stopped only with `render_video.py --stop WORK`.)

## Packaging (gates 1 and 11): `channel/PACKAGING.md`
- [ ] At gate 1: rival titles and thumbnails logged in `packaging.md`; title A approved by Albert, title B and both
      thumbnails' words chosen and linted, so the script's opening pays off the title.
- [ ] At gate 11: thumbnails A and B made from the finished video; description, tags, 3 hashtags, chapters, pinned
      comment; `package_check.py` 0 FAIL; Albert approves; the A/B test runs the day it goes public.

## After Albert watches
Each note becomes, the same day: a row in `PILOT_LESSONS.md` (or the video's own lessons), a flaw in SCRIPT_FLAWS, a
wrong wording in `known_wrong.tsv` where it is words, an automatic check where one is possible, and a checklist line.
A new version re-voices only the changed lines (one job, four seeds) and re-renders with `--chunks`.

## Added 20 Dec 2026 (Albert 04:52 ET: "get these pointers right first time"; after SpaceX v2)
- Pictures follow R17 from the first draft: a full-frame scene under every step, cards sized to their words, varied layouts and motion (variety_check), no bare background (frame_fill).
- Pace bar: 30+ changes a minute on the stricter count and no still over 5 s in the body (pace_targets.json; R1 dated addition).
- Card source lines come from the claims rows (card_sources); filing-page highlights are the filing's own words (docpage_quotes); no digits in ids.
PILOT_LESSONS 97 -> pictures start only on a script Albert accepted (test_script_accepted)
- contract_check blocks the render on every one of these for any video dated 2026-12-17 or later (tests/test_r17_scope.py).
PILOT_LESSONS 108 -> full renders only via scripts/render_fg.sh, in the foreground (test_render_fg)

## Added 20 Dec 2026 (Albert 16:10 ET: imagery rules, PILOT_LESSONS 150-156)
R18a -> 4-5 different images a paragraph, none twice, new background every 6 s (unique_images)
R18c -> changed 28 Dec 2026: no parallax or constant camera move (RULES)
P29, P30 -> relevant pictures, once each, tied text: RULES R1 (no check)
P28 -> no setting or picture style comes back (contract_check, shot_kind)
V15, V16, V17 -> varied, close, unprocessed voice, no breaths, a minute heard first (first_chapter)
V18, P31, P32, R27 -> clean joins, whole objects, one end label, the founder speaks (test_pipeline_scrap_check)
R27 -> before the outline, read `channel/STORY_STANDARD.md` and watch SpaceX v6 (contract_check, test_story_standard)
R18d -> 6+ layout types rotated, none over 20% of screen time (layout_variety)
R18b -> real subjects get licensed archive pictures with a sources row (archive_sources)
R18e -> size every card to its words so nothing overlaps (text_fit)
R18g -> AI jobs: allowed models only, logged, $3 a run, $5 a video (spend_check)
R18i -> realistic AI scenes or clips need the ai_disclosure flag (ai_disclosure)
The pack's map.md header shows UNIQUE, ARCHIVE, MOTION, LAYOUT and TEXTFIT: all PASS before any hand-off.

## Added 20 Dec 2026 (Albert 21:42 ET: R19 visibly different pictures, PILOT_LESSONS 180-183)
R19a -> 8+ different images a paragraph (aim 16), shown in multi-image layouts, never by cutting faster than 2.5 s (unique_images)
R19b -> no near-copies: every picture its own picture, not an edit of another (near_copy)
R19c -> different scenes: 12+ scene types, none over 15%, nothing alike within 30 s (scene_similarity)
R19d -> label every picture (framing, place, angle, kind, tone) in the plan; rotate framing and kind (shot_kind)
The pack's map.md header shows COUNT, NEARCOPY, SCENES and SHOTS: all PASS before any hand-off.

## Added 2 Jan 2027: the picture self-check before ANY pictures review (Albert, 2 Jan 2027 04:40 ET: "we must learn and implement straight away"; ours, from the reviews of Marvell, Credo and Oracle)
First reviews found 8, 13 and 7 REAL faults of the same few kinds. The art-director goes through the whole film for each kind, fixes what it finds, and puts the count beside each line in the hand-off. A review is not asked for without this list. Run `python3 pipeline/qa/screen_selfcheck.py content/<folder>` first; then do by eye what it cannot see.
1. **Source lines:** each one names the right company, document and event date for the facts on that screen (claims.yaml); the document exists. (Found in all three films: more than 20 wrong.)
2. **Who does what to whom:** read every label without the voice. "Right to buy Marvell" is not "right to buy Marvell shares". "He", "it" and "its" name the owner instead.
3. **Number and voice together:** no figure stands while the voice says another one or is already on the next thought; a headline starts with its own subject.
4. **Periods:** two bars side by side cover the same length of time, or the label says they do not ("a year then, 3 months now").
5. **Yellow highlight on a document card:** only the source's own words.
6. **Hands:** count them in every picture that has hands. Three hands, or hands nobody owns: redraw without hands.
7. **Lettering:** zoom in on banknotes, papers, clipboards, calendars, keyboards, calculators, cameras and screens. Ask for blank sheets and edge-on notes in the first place; the lettering check misses large invented words.
8. **Invented people:** nobody with a visible face, or posed as somebody, beside a real name or while the voice speaks about named people. Use hands, a place or an object.
9. **The same picture twice:** compare mirrored copies too.
10. **Cards:** no two single-line word cards in a row; no list that splits one fact in two; no label up for less than 1 s.
11. **The year:** no smartphone, flat screen or modern camera in a scene from before its time.
12. **The object itself:** is it what the words name, whole and real (a cable plug, not a pen tip; one handle on a magnifier; a real rocket or none)?
13. **Labels near the edge:** every line of a label, the small one too, is inside the frame and above the player bar (the bottom 8% of the height).
14. **The subject fills the frame:** no half-empty wall or floor, and the label never lies on the only subject.
15. **Dates on cards** say what they are: a day, a month or a whole year of business ("year to May 2025", never "May 2025").
16. **The product looks the same everywhere:** its colour, size and plug match the real one in every picture (Credo's cable is thin and purple with a flat metal data plug, never a mains lead).
The art-director answers these for EVERY picture in one table (id, time, words spoken, yes / no), because each reviewer notices something different: Credo's four reviews found 13, 4, 3 and 6 REAL faults, mostly new ones each time.
