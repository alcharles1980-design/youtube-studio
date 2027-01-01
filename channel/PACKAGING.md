# Packaging: how we decide the title, thumbnails, description, tags, hashtags and chapters

Albert, 13 Dec 2026: every packaging choice is **research-based**, follows one process, and is ticked off in the video's
`status.md` like every other gate. This page is that process. It runs at **gate 1** (title and thumbnail words, from the
research gate) and is finished at **gate 11** (package), after the render. The worksheet for each video is
`content/<folder>/packaging.md` (copied from `content/_template/packaging.md`).

**YouTube's rules we design around** (checked 13 Dec 2026):
- Titles and thumbnails can be **A/B tested together**. YouTube Studio (desktop) tests up to 3 titles, 3 thumbnails, or
  3 title-and-thumbnail pairs. It shows the one with the **most watch time** to everyone after up to two weeks, with the
  result labelled Winner, Performed Same or Inconclusive. Needs "Advanced features" on the channel. Not for Shorts, made-for-kids,
  age-restricted or private videos. Changing the title or thumbnail during a test stops it.
- Hashtags: up to **three** from the description show next to the title. More than 60 hashtags and YouTube ignores
  them all. They must be relevant, or the video can be removed from search.
- Title: up to 100 characters. About 60 show in desktop search and about 40 on a phone feed.
- Description: the first two lines show above "...more" and are the search snippet.
- Tags: a weak signal (YouTube says so). Up to about 500 characters. For spellings, names and abbreviations only.
- Thumbnail: 1280x720, JPG or PNG, under 2 MB.

Sources: YouTube Help "A/B test titles & thumbnails" (answer 16391400), "Test & compare thumbnails" (13861714),
"Hashtags" (6390658).

## 1. Title (decided at gate 1, from evidence; checked again at gate 11)
1. **Evidence:** the research gate (`yt-video-research`, `research/winners.csv`) lists the highest-viewed and
   highest-outlier videos on the topic. Write down the 5 best titles and the formula each uses.
2. **Our proven formulas** (CONTENT_GUIDE.md section 3, all from the 13 Dec 2026 scan):
   - "How [famous name] [did a big thing with a sourced number]";
   - "[Topic] Explained Like You're 5";
   - "The ENTIRE History of [company] in [N] Minutes";
   - "How [name] Lost $[N]".
   A famous name always goes in the first ~40 characters. (CONTENT_GUIDE section 3 holds the full list in order of
   evidence; it is the list to use when the two pages differ.)
3. **Write 10 candidates.** Each has a famous name and either a sourced number or a clear promise. No clickbait the
   video doesn't pay off. Every number in a title is checked against the script's Sources.
4. **Lint every candidate:** `python3 .claude/skills/yt-package/title.py titles.txt` ranks them, flagging truncation,
   duplication with the thumbnail, vagueness and missing names or numbers. Keep scores of 85+.
5. **Pick title A and title B** (B uses a different formula, for the title test). Write both, their scores and the
   evidence in `packaging.md`. **Albert approves title A** at the research gate.

## 2. Thumbnails A and B (A/B test on every early long video)
**Since 30 Dec 2026 both thumbnails take the film's own look.** Albert, 20:43 ET: "No need thumbnail to match video images and style (same as spcx video style)"; 20:58 ET: "redesign them to match the video level of illustration quality and so on. Make it more real and modern, etc."; 21:55 ET, for SpaceX: "1.for spcx v3" (concept 3).
**Real people on it.** His recorded words cover painted portraits of three people: Elon Musk ("Yes for both", 27 Dec 2026), Gwynne Shotwell ("All are good of her", 28 Dec 2026), and Dario Amodei on the Anthropic thumbnail ("As for Anthropic number 2, can Claude pay?", 30 Dec 2026). For everyone else the written rules stay as they are (`channel/RULES.md`, the section on people, and `channel/POLICY.md`). Never a photograph.
What concept 3 looks like: `channel/STYLE_V7.md` v7.80 to v7.83 and `python3 scripts/style.py find "thumbnail"`. Its maker is the SpaceX film's own `make_concepts.py` (branch `video/spacex-v7-prep`, not on main yet); `make_thumbnail.py`, `make_thumbnail_b.py`, `brand.py thumb` and `thumb_b.py` still draw the old look.
The recipes "A, our layout 6" and "B, drawn scene" below are history. The words, the name, never a photo of a real person, the test and the phone-size check still hold.

The words are planned at gate 1; the images are made at gate 11 from the finished video. Both follow CONTENT_GUIDE.md
section 4 and STYLE.md.
- **Words (both):** 2-4 words, and **the person's name is on both thumbnails** (Albert, 13 Dec 2026), e.g. "BUFFETT'S
  SECRET / $176 BILLION". Apart from the name, they must **not repeat the title they are shown with**: they add what that
  title leaves out (a number, a stake, a feeling). Pair each thumbnail with the title it doesn't repeat (`metadata.json`
  `ab_test`). Lint each pair without the name: `python3 .claude/skills/yt-package/title.py --title "TITLE" --thumb "WORDS"`
  must show no `duplicate` (package_check.py does this).
- **A, our layout 6:** a lead line in caps, the key words on the yellow bar, the Analyst (one of 15 faces) on white, the
  label logo. Built by `content/<folder>/thumbnail/make_thumbnail.py` (pilot) or `brand.py thumb "LEAD" "KEY" FACE out.png`.
- **B, drawn scene:** the real founder or victim as the hero, as a **caricature drawn in our ink style. Never a
  photo** (RULES.md R6). The company's world, or the disaster, is drawn behind them. Then 2-4 Anton words, the red crash
  line on disasters, money symbols, and the Analyst small in a corner reacting.
  1. Draw the scene with `pipeline/cf_image.py klein4`, using a style reference from `visuals/backgrounds/`. Prompt
     recipe: *"Storybook editorial illustration, ink outlines with flat warm watercolour, newspaper-cartoon style. On the
     left third, a friendly caricature of [NAME] as [age, hair, glasses, clothes, expression], arms crossed. Behind on the
     right, [the company's world or the disaster as one big drawn object]. Clean empty sky in the upper right. No text, no
     letters, no words, no signs."* Make three, pick the most recognisable one, and save it as
     `visuals/backgrounds/thumb_b_scene.jpg`.
  2. Compose: `python3 pipeline/thumbnail/thumb_b.py visuals/backgrounds/thumb_b_scene.jpg thumbnail/thumbnail-b.png
     "TOP LINE" "KEY" FACE --side right`. The words go on the side away from the hero. Rebuild with
     `thumbnail/make_thumbnail_b.py`.
- **Check both at phone size** (320 px wide): the words can be read, the hero is recognisable, nothing important is
  hidden by the timestamp in the bottom right. Look for fake lettering in the drawn scene and paint it out (P1).
- **Run the test:** in YouTube Studio, under Thumbnail (or Title), choose A/B Testing, then "Title and thumbnail" with
  the two pairs from `metadata.json` `ab_test` (each thumbnail with the title it doesn't repeat), or Thumbnail only if
  there is no title B. Upload A and B and log the start date in `packaging.md`. After the test, log the
  result (winner, watch-time shares) in `packaging.md` and the running tally in CONTENT_GUIDE.md section 4. **After about
  five videos, keep the style that wins most** (decision for Albert, logged in `memory/DECISIONS.md`).

## 3. Description (gate 11)
1. **The three searches the video should win:** take them from the research gate (the phrases the winning videos rank
   for, `ytr.py` search phrases). Optionally check vidIQ keyword volume (5 credits a keyword).
2. **Lines 1-2** (the snippet): say what the viewer gets, using the words of those searches, in one or two plain sentences.
   Line 1 answers the main search. No "In this video...".
3. Then a short paragraph (what is covered), **Chapters** (section 6), **Sources** (every source from script.md, in plain
   words), our own arithmetic if any, then the fixed lines: *"Educational only. Not investment advice."* and *"Narrated
   with a synthetic voice. Research, script, illustration direction and editing by Capital Unwrapped."* (since 13 Dec 2026 the line reads *"Narrated with a synthetic voice and illustrated with AI tools. Research, script, ..."*: the pictures are AI-made too, and the description is where YouTube puts labels for non-realistic AI content)
4. **Hashtags last** (section 5).
5. Test: each of the three searches appears in the title or the first two lines (the yt-seo query test). Write the result
   in `UPLOAD.md`, "The three searches this video should win".

## 4. Tags (gate 11)
- 8-15 tags, about 400 characters at most: the people's and companies' names and their common misspellings, the
  topic's key phrases (from the three searches), and the abbreviations people type (e.g. "nvda", "s&p 500").
- No unrelated or trending tags (against YouTube's rules) and no channel-name padding.
- Written as one comma-separated line in `metadata.json` `tags` and `UPLOAD.md` "Tags".

## 5. Hashtags (gate 11)
- **Exactly 3**, at the very end of the description, so all three can show by the title:
  1. the person, e.g. #WarrenBuffett;
  2. the company or event, e.g. #BerkshireHathaway;
  3. the subject, from a fixed set: #Investing, #Business, #Finance, #Economy, #Stocks.
- CamelCase, no spaces or punctuation, nothing misleading. No #Shorts on long videos.

## 6. Chapters and pinned comment (gate 11)
- Chapters come from the render's own timings (`WORK/chapters.json`, or the hook length plus each chapter's first
  sentence). The first is at 0:00, there are at least 3, each lasts 10 seconds or more, and the names are short and
  searchable. Check with `.claude/skills/yt-chapters/chapters.py`.
- Pinned comment: one question that invites an opinion on the video's main question, e.g. *"Which mattered more: the
  stocks he picked, or the money he picked them with?"*. No links or advice.

## 7. Where it all goes, and the checks before Albert approves
- **`metadata.json`:** title, title_b, thumbnail_text, thumbnail_b_text, name_in_thumbnails, ab_test (the two pairs), description (with chapters, sources and hashtags),
  tags, chapters, category 27 (Education), made_for_kids false, language en.
- **`UPLOAD.md`:** the copy-ready version of the same, plus the A/B test plan and the three searches.
- **`thumbnail/`:** `thumbnail.png` (A), `thumbnail-b.png` (B), and their make scripts. Both are also uploaded to Hugging Face
  (`final/thumbnail.png`, `final/thumbnail-b.png`) and listed in `media.json`.
- **`packaging.md`:** the evidence, the candidates, the scores, the picks, and the A/B test log.
- **The export** (`scripts/export_video.py`) turns these into `02 Publish/` (Title, Description, Tags_and_Hashtags,
  Chapters, Pinned_Comment, Publishing_Instructions.pdf) and `01 Final/` (thumbnails, title slide, chapter stills).
- **Final checks:**
  - every number in the title, thumbnails and description is the same as in the script and its Sources;
  - the title and thumbnail lints pass;
  - the three searches are covered;
  - 3 hashtags;
  - chapters are valid;
  - no advice anywhere;
  - gate 11b (on trial since 13 Dec 2026): `pipeline/publish/publish_prep.py`, `pipeline/qa/safety_check.py`, then the
    fresh-agent compliance review, all before the package goes to Albert (QUALITY_STANDARD gate 11b);
  - Albert approves the title, both thumbnails and the description.
