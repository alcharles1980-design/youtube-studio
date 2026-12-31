---
name: yt-video-research
description: The research gate before any new Capital Unwrapped YouTube video: pick the topic from YouTube search activity and proven demand, study the titles, thumbnails and structure of the highest-viewed videos on it, then write our own version with our angle. Use for "research the next video", "is this a good topic", "what should we make next", or "best title or thumbnail for X".
version: 1.3
last_verified: 2026-12-14
---
> **Capital Unwrapped (local change, 14 Dec 2026, Albert):** before using this skill for the channel, read `channel/AGENT_STANDARDS.md`; our rules (`channel/RULES.md`), flaw list and benchmark win over anything this skill says.


# yt-video-research

Every new long video starts here, before `brief.md`, `outline.md` or a single sentence. The output is
`content/<slug>/research/research.md`, which feeds the brief, the outline, the title and both thumbnails.
The rules it applies are in `channel/CONTENT_GUIDE.md` (pillars, title formulas, thumbnail features). We study what
wins, then make it ours: our facts from primary sources (never from rival videos), our angle, our look (STYLE.md),
our rules (RULES.md R1-R13).

Tools (repo: `pipeline/research/`; elsewhere: this skill's `scripts/`): `prevideo.py` (free: yt-dlp list pages + Google Trends, no keys), `ytr.py` and `comp.py`
in the same folder. Install once: `pip install -r pipeline/research/requirements.txt`.
Optional paid checks: vidIQ (5 credits a call) and NexLev connectors. Ask Albert before more than a handful of calls.
**Albert, 14 Dec 2026: our own tools first** ("we already have our own independent YouTube research tool, so use that"): `prevideo.py` and `ytr.py` to find and rank, `watch_notes.py` to read inside a video. The connectors only when he asks.

## Where you are (read first)
- **In the youtube-studio repo** (Claude Code, a cloud session with the repo, or any AI with the repo): use
  `pipeline/research/` and the repo paths below. The repo's `channel/CONTENT_GUIDE.md`, `channel/RULES.md`,
  `channel/STYLE.md` and `channel/QUALITY_STANDARD.md` are the source of truth and override the summary at the end.
- **In a chat without the repo:** use this skill's own `scripts/` (the same tools):
  `python3 <this skill>/scripts/prevideo.py ...`. Outputs go to the current folder (or `$YTR_REPO`).
  Install once: `pip install -r <this skill>/scripts/requirements.txt` (add `--break-system-packages` in a cloud sandbox).
  If the repo can be attached (GitHub alcharles1980-design/youtube-studio), attach it and work there instead, so the
  research lands in `content/<slug>/research/`.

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
4. Pick one. Write the slug (`YYYY-MM-DD-topic`) and the content folder from `content/_template/`. For a topic in `content/topics/`, `python3 scripts/engine.py start <#>` makes the folder, fills the title and marks the topic's row (channel/ENGINE.md); if the engine already made the folder, use it.

## Step 2. Titles: what do the highest-viewed videos call it?
The full packaging process (title A and B, thumbnails A and B with the drawn caricature, description, tags, hashtags, chapters, the A/B test) is `channel/PACKAGING.md`; record the evidence and picks in `content/<slug>/packaging.md`.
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
  never a rival's exact wording; 94+ is the target when choosing, 85 is the gate's minimum in QUALITY_STANDARD). Lint each:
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
- **Our own watch route (first choice, repo only):** `python3 pipeline/research/watch_notes.py run <list.csv> --out content/<slug>/research/notes [--ask notes]` (parts of up to ten minutes; the free allowance is 20 parts a day and renews at midnight Pacific time; it picks up where it stopped).
- **Gemini watch by hand** (the same route without the runner, as the 12 Dec notes in `research/video-notes/README.md` were made): it shares the same 20 requests a day.
- **vidIQ connector:** `vidiq_video_transcript` or `vidiq_video_watch` on the video ID.
- **NexLev connector:** `get_video_transcript` or `watch_youtube_video_and_ask`.
Ask each video the same questions, and keep the answers as notes in `content/<slug>/research/notes/`:
> With timestamps: 1) the first 30 seconds: exact hook type and the promise; 2) the chapters in order, what turns in
> each, and where the twist lands; 3) how it ends (payoff, call to action); 4) the visuals (style, charts, drawn
> people, on-screen text) and how often the picture changes; 5) figures stated, with any that look wrong or undated;
> 6) what is weak, unclear or missing.
**Code each studied video (14 Dec 2026):** fill the fields of `research/structure/codebook.yaml` for it (closed lists; null where you cannot tell) and add the rows to `research/structure/videos.csv` with `python3 pipeline/research/structure_study.py add <file.json>`. Mark each `breakout` or `ordinary` by its multiple of the channel's usual views, and study at least one ordinary video beside the hits. The method, and why two coders: `research/structure/README.md`. Transcripts are read, never saved.
Then fill the beat table in `research.md` section 4: time, beat, what's on screen, for each video, and the pattern
they share (hook type, length, where the twist sits, pace).

## Step 5. Our version (adapt, don't copy)
Fill `research.md` section 5, then copy the key lines into `brief.md`:
- **Type and blueprint:** which file in `channel/blueprints/` (6 for money disasters) and its version; read its Evidence block and the type's rows in `channel/EVIDENCE.md` first (most beats are grade D: a reasoned change is allowed, one per video).
- **After watching, the viewer can explain:** three questions a viewer would really ask (`channel/VALUE.md`).
- **Our own data and our own analysis:** what we pull ourselves (`python3 pipeline/facts/facts.py ...`; what may be shown: `data/SOURCES.md`) and the sum nobody handed us.
- **The one question** the video answers, and **our angle**: what the winners missed, got wrong, left undated or
  only sketched (the mechanism, the numbers, the other side). Our edge is correct, dated, sourced numbers and the
  mechanism explained properly (`research/video-notes/README.md`).
- **Title pick** and **thumbnail A and B briefs.**
- **Beats we keep** (what the winners all do) and **beats we change** (our structure from `channel/STRUCTURE.md`,
  the bridge lines and the planted ending from `FIRST_CUT.md`).
- **Sources to pull** (primary only): filings, court records, official reports.

**Rank the angles (30 Dec 2026).** Albert, 22:03 ET: "As for video angles, I need you to research the best angles in terms of what's most likely to gain the most traction. So what you did with linking Marvel to NVIDIA was smart. So you need to proceed. If I do not respond in a timely manner, such as an hour, to your request, and continue and build out the script." Write 3 or more angles in `research.md`, ranked by the traction each is likely to get (search demand, comparable videos' views), and test the link to a bigger name first (as Marvel to NVIDIA). A link the sources do not support is not used. The top-ranked angle is our angle.

## Step 6. Report and record
- Tell Albert in a few lines, standouts first: the topic and its verdict, the best rival video (views, multiple),
  our title pick, the A and B thumbnail ideas, our angle. Wait for his yes before `outline.md` if the topic is new; an angle-and-title ask unanswered for 60 minutes proceeds with the top-ranked angle (`scripts/approve.py proceed-angle`; angle and title only, and his later answer wins).
- `brief.md` "Why now / evidence it works" points to `research/research.md`.
- Log spend (vidIQ credits) in `sessions/costs.csv`; write the retro; add new gotchas to `LEARNINGS.md` here.
- If the topic is new, add its row to `content/topics/2026-12-12_first-30-topics.csv`.

## Keeping copies in sync
This folder is also the claude.ai account skill (so other chats and AIs without the repo can use it). `scripts/` here
is a copy of `pipeline/research/` (prevideo.py, ytr.py, comp.py, requirements.txt). After changing either, copy the
scripts across, then rebuild the account package with `bash scripts/package_skill.sh yt-video-research`
(writes `dist/yt-video-research.skill`) and give it to Albert to save in claude.ai.

## Gotchas
- Search interest compares only on one anchored scale: keep the anchor name first. A change % on a tiny base is
  noise, so the tool shows "-" below 0.5. (13 Dec 2026: "+225%" for OpenAI on a tiny base was really +18%.)
- Views from list pages are rounded; channel medians come from the last 15 uploads, so very old hits look inflated.
  Rank by the combined score in `winners.csv`, not by outlier alone.
- A winning formula alone doesn't carry a weak angle (Eraser Economics: Blackstone ELI5 346K, Enron ELI5 594 views).
- Rival videos are research on what viewers expect. Our facts come from primary sources, never from those videos.

## Channel rules in brief (only when the repo is not available; the repo files win)
- **Pillars (Albert, 13 Dec 2026):** company stories, founders and investors, money disasters; markets explained and
  economy news as small extras. Famous names only, 11-17 minutes, faceless, drawn visuals.
- **Title formulas that win:** "[Name] Explained Like You're 5"; "The ENTIRE History of [X] in [N] Minutes";
  "How [Person] Lost/Stole $[X] Billion, Explained Like You're 5"; "How [Company] Secretly ...". Famous name in the
  first three words, a sourced dollar figure, never a rival's exact title, under 60 characters.
- **Thumbnails:** drawn, never photos of real people. A/B test on early videos: A = layout 6 (lead-in line, key words
  on a yellow #FFD23F bar, the Analyst on white, Anton capitals); B = a drawn scene with a caricature of the real
  founder or victim, 2-4 Anton words, a red crash line for disasters, money symbols, the Analyst small in a corner.
  Words never repeat the title. Colours: press red #C8322A, ink #121212, newsprint #F7F5F0.
- **Facts:** every number from a primary source and dated; rival videos show what viewers expect, never our sources.
- **No advice:** explain; never tell anyone to buy, sell or short.
- **Launch order (13 Dec 2026):** Buffett pilot, NVIDIA, SpaceX IPO, Madoff, BlackRock, Berkshire after Buffett,
  Lehman, Costco, OpenAI, Enron, then Apple, GameStop, Medallion and the extras.
