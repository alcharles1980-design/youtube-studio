---
name: yt-video-research
description: >-
  The research gate before ANY new Capital Unwrapped video (QUALITY_STANDARD
  gate 1): pick the topic from YouTube search activity and proven demand, study
  the titles, thumbnails and structure of the highest-viewed videos on it, then
  write our own version with our angle. Use for "research the next video",
  "is this a good topic", "what should we make next", "find the best title or
  thumbnail for X", or before any brief.md is written.
version: 1.0
last_verified: 2026-12-13
---

# yt-video-research

Every new long video starts here, before `brief.md`, `outline.md` or a single sentence. The output is
`content/<slug>/research/research.md`, which feeds the brief, the outline, the title and both thumbnails.
The rules it applies are in `channel/CONTENT_GUIDE.md` (pillars, title formulas, thumbnail features). We study what
wins, then make it ours: our facts from primary sources (never from rival videos), our angle, our look (STYLE.md),
our rules (RULES.md R1-R13).

Tools: `pipeline/research/prevideo.py` (free: yt-dlp list pages + Google Trends, no keys), `ytr.py` and `comp.py`
in the same folder. Install once: `pip install -r pipeline/research/requirements.txt`.
Optional paid checks: vidIQ (5 credits a call) and NexLev connectors. Ask Albert before more than a handful of calls.

## Step 1. Topic: is it in demand right now?
1. List 5-12 candidates: the next rows of the launch order in `CONTENT_GUIDE.md` section 6, plus anything in the news
   that fits a pillar (company stories, founders and investors, money disasters; extras: markets, economy).
2. Run, with the most-searched name first (it anchors the interest scale):
   ```bash
   python3 pipeline/research/prevideo.py topics "nvidia" "spacex ipo" "bernie madoff" "costco" "openai"
   ```
3. Read the verdicts:
   - **GO (rising):** proven demand and YouTube searches up 20%+ in 4 weeks. Best.
   - **GO:** 1-8 videos over 500K in the top 15. Proven, room left.
   - **NEW ANGLE ONLY:** 9+ over 500K. Only with an angle the big videos missed.
   - **RISKY:** nothing over 500K and not rising. Skip unless the news makes it urgent.
   - **NO DATA (rerun):** the search failed. Run it again; never read it as zero demand.
4. Pick one. Write the slug (`YYYY-MM-DD-topic`) and the content folder from `content/_template/`.

## Step 2. Titles: what do the highest-viewed videos call it?
```bash
python3 pipeline/research/prevideo.py study <slug> "<topic> explained" "<founder> story" "history of <topic>" \
  "<topic> scandal" --n 30 --top 8
```
Use 3-5 queries a viewer would type (the topic, the founder, the event, the scandal). Output in
`content/<slug>/research/`: `winners.csv`, `research.md` (tables filled), `thumbnails.jpg`, `watchlist.json`.
In `research.md` section 2, write:
- The 3 title patterns that win for this topic (the formula tags and the top-20 counts help; Bloomberg/CNBC-style
  media titles win on brand, so weigh faceless explainer channels more).
- 3-5 of our own title options using `CONTENT_GUIDE.md` section 3 (famous name first, a sourced dollar figure,
  never a rival's exact wording). Lint each:
  `python3 .claude/skills/yt-package/title.py --title "..." --thumb "..."`. Keep 94+.

## Step 3. Thumbnails: what do the winners look like?
Open `content/<slug>/research/thumbnails.jpg` (Read it as an image). In `research.md` section 3 write:
- Common features of the faceless / drawn-style winners: style, the hero, words, colours, symbols, background.
  Note photo-based media thumbnails separately: we never use photos of real people (RULES.md R6).
- Our two briefs for the A/B test (`CONTENT_GUIDE.md` section 4): **A** = layout 6 (lead-in, key words on the yellow
  bar, which Analyst face); **B** = drawn scene (who is drawn, the scene, 2-4 Anton words, red crash line if a
  disaster, the Analyst small in a corner). Words must not repeat the title.

## Step 4. Structure: how are the winning videos built?
Study the top 2-3 videos in `watchlist.json` (pick by views and outlier, and include at least one faceless explainer).
From the cloud workspace YouTube blocks full video pages, so use one of:
- **Gemini watch** (as in `research/video-notes/README.md`): 5-minute parts, free tier 20 parts a day.
- **vidIQ connector:** `vidiq_video_transcript` or `vidiq_video_watch` on the video ID.
- **NexLev connector:** `get_video_transcript` or `watch_youtube_video_and_ask`.
Ask each video the same questions, and keep the answers as notes in `content/<slug>/research/notes/`:
> With timestamps: 1) the first 30 seconds: exact hook type and the promise; 2) the chapters in order, what turns in
> each, and where the twist lands; 3) how it ends (payoff, call to action); 4) the visuals (style, charts, drawn
> people, on-screen text) and how often the picture changes; 5) figures stated, with any that look wrong or undated;
> 6) what is weak, unclear or missing.
Then fill the beat table in `research.md` section 4: time, beat, what's on screen, for each video, and the pattern
they share (hook type, length, where the twist sits, pace).

## Step 5. Our version (adapt, don't copy)
Fill `research.md` section 5, then copy the key lines into `brief.md`:
- **Blueprint:** which file in `channel/blueprints/` (6 for money disasters).
- **The one question** the video answers, and **our angle**: what the winners missed, got wrong, left undated or
  only sketched (the mechanism, the numbers, the other side). Our edge is correct, dated, sourced numbers and the
  mechanism explained properly (`research/video-notes/README.md`).
- **Title pick** and **thumbnail A and B briefs.**
- **Beats we keep** (what the winners all do) and **beats we change** (our structure from `channel/STRUCTURE.md`,
  the bridge lines and the planted ending from `FIRST_CUT.md`).
- **Sources to pull** (primary only): filings, court records, official reports.

## Step 6. Report and record
- Tell Albert in a few lines, standouts first: the topic and its verdict, the best rival video (views, multiple),
  our title pick, the A and B thumbnail ideas, our angle. Wait for his yes before `outline.md` if the topic is new.
- `brief.md` "Why now / evidence it works" points to `research/research.md`.
- Log spend (vidIQ credits) in `sessions/costs.csv`; write the retro; add new gotchas to `LEARNINGS.md` here.
- If the topic is new, add its row to `content/topics/2026-12-12_first-30-topics.csv`.

## Gotchas
- Search interest compares only on one anchored scale: keep the anchor name first. A change % on a tiny base is
  noise, so the tool shows "-" below 0.5. (13 Dec 2026: "+225%" for OpenAI on a tiny base was really +18%.)
- Views from list pages are rounded; channel medians come from the last 15 uploads, so very old hits look inflated.
  Rank by the combined score in `winners.csv`, not by outlier alone.
- A winning formula alone doesn't carry a weak angle (Eraser Economics: Blackstone ELI5 346K, Enron ELI5 594 views).
- Rival videos are research on what viewers expect. Our facts come from primary sources, never from those videos.
