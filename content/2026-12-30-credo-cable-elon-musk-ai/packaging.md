# Packaging worksheet: The 7-Meter Cable Behind Elon Musk's AI   (process: channel/PACKAGING.md)

Start at gate 1 (title and thumbnail words, from the research gate); finish at gate 11 (images, description, tags,
hashtags, chapters). Every pick has its evidence here. `python3 pipeline/qa/package_check.py content/<folder>` must show
0 FAIL before Albert approves.

## 1. Evidence (from research/research.md and research/winners.csv)
| Rival video (link) | Views | Outlier (x channel median) | Title formula | Thumbnail: hero, words, style |
|---|---|---|---|---|
| Inside the World's Largest AI Supercluster xAI Colossus, ServeTheHome (https://youtu.be/Jf8EPSBZU7Y) | 1,447,147 | 9.5 | big number, world's largest | see `research/2026-12-30_credo-topic/thumbnails.jpg` |
| The Wire Problem Nobody In AI Is Talking About, Tiff In Tech (https://youtu.be/dytkmA61Fmg) | 614,930 | 13.7 | nobody is talking about | same |
| How Nvidia GPUs Compare To Google's And Amazon's AI Chips, CNBC (https://youtu.be/RBmOgQi4Fr0) | 2,409,968 | 6.2 | question | same |
| No Nvidia Chips Needed! Amazon's New AI Data Center For Anthropic Is Truly Massive, CNBC (https://youtu.be/vnGC4YS36gU) | 1,603,633 | 4.2 | claim | same |
| Tech Stocks on Sale? What CRDO's Numbers Tell Us?, Best of Us Investors | 60,131 | 24.1 | question | same |

The three searches this video should win (phrases people type): 1. xAI Colossus networking cables 2. copper vs optical AI data center 3. Credo stock.
(31 Dec 2026, showrunner helper: chosen from the queries of the 30 Dec topic study, `research/2026-12-30_credo-topic/winners.csv`; not re-run as a live results check. Demand is small: on one YouTube interest scale "credo stock" reads 0.1 and "xai colossus" 0.5, against "elon musk ai" 62.2 (`topics.csv`), which is too broad to win; the copper phrase has no reading. Search will not carry this video.)

## 2. Title candidates (lint: `python3 .claude/skills/yt-package/title.py titles.txt`)
| # | Candidate | Formula | Score | Notes (number sourced? name in first 40 chars?) |
|---|---|---|---|---|
| 1 | 11 candidates, listed with scores in `research/2026-12-30_credo-topic/packaging.md` | | | |
- **Title A (Albert approved, 30 Dec 2026, angle 1 answer):** The 7-Meter Cable Behind Elon Musk's AI (title.py 100)
- **Title B (for the title test, a different formula):** One Buyer, Half of Credo's Quarter: Is It Elon Musk's AI? (Albert, 30 Dec 2026 23:30 ET; title.py 84 on 31 Dec: long for a phone feed, no number)

## 3. Thumbnails
| | Words (2-4, with the person's name; nothing else from its paired title) | Shown with (title A or B) / lint | Hero / scene | Face | File |
|---|---|---|---|---|---|
| A (layout 6) | BRENNAN'S / PURPLE BET | title A; no repeated word | drawn Brennan with a thick purple cable | drawn | thumbnail/thumbnail.png |
| B (drawn scene) | BRENNAN'S / BIG RISK | title B; no repeated word | drawn scale: one huge buyer against many small | caricature of Brennan, drawn (R6) | thumbnail/thumbnail-b.png |
- B scene prompt used: <paste>; picked from <n> drafts because <reason>
- Checked at phone size (320 px): [ ] words readable [ ] hero recognisable [ ] nothing under the timestamp [ ] no fake lettering

## 4. Description, tags, hashtags, chapters
- First two lines (carry the three searches):
- Tags (8-15):
- Hashtags (exactly 3: person, company or event, subject):
- Chapters: from WORK/chapters.json; package_check PASS
- Pinned comment:

## 5. A/B test log (YouTube Studio > Content > the video > Title or Thumbnail > A/B Testing)
| Started | Test (titles / thumbnails / pairs) | Options | Ended | Result (Winner / Performed Same / Inconclusive) | Watch-time shares |
|---|---|---|---|---|---|
| | | | | | |
Copy the result to CONTENT_GUIDE.md section 4 (running tally) after the test.
