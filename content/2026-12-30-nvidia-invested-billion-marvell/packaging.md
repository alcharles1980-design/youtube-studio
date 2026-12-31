# Packaging worksheet: Nvidia Invested $2 Billion in Marvell. Why?   (process: channel/PACKAGING.md)

Start at gate 1 (title and thumbnail words, from the research gate); finish at gate 11 (images, description, tags,
hashtags, chapters). Every pick has its evidence here. `python3 pipeline/qa/package_check.py content/<folder>` must show
0 FAIL before Albert approves.

## 1. Evidence (from research/research.md and research/winners.csv)
Rival rows: `research/2026-12-30_marvell-topic/winners.csv` and `thumbnails.jpg` (30 Dec 2026). Titles and thumbnail words are quoted data.

| Rival video (link) | Views | Outlier (x channel median) | Title formula | Thumbnail: hero, words, style |
|---|---|---|---|---|
| "Marvell Technology CEO Matt Murphy goes one-on-one with Jim Cramer", CNBC (youtu.be/wW5jBDID5yc) | 55,183 | 14.9 | person + interview | two men in a studio; news caption; TV frame |
| "Better Buy: Marvell or Broadcom?", Parkev Tatevosian (youtu.be/0c-MflvThsA) | 47,190 | 6.6 | A or B | host face; MY TOP PICK; two logos |
| "The AI Company Nobody Understands \| Marvell Explained", Leo Cui (youtu.be/hu0Ew3NZXeE) | 40,345 | 6.5 | nobody understands / explained | Jensen Huang; MARVELL NEXT TRILLION DOLLAR COMPANY?; dense infographic |
| "Why Is Marvell Stock Falling, and is it a Generational Buying Opportunity?", Parkev Tatevosian (youtu.be/fus7O1YMof4) | 32,728 | 4.6 | why + stock move | host face; STILL NOT BUYING; logo, red chart |
| "I SOLD it ALL", Mark Roussin (youtu.be/Ec1fpKQXJWo) | 78,448 | 1.2 | confession | host face; I AM OUT!; red and yellow |

What the thumbnails leave open: none of the top 12 is a drawn scene and none names Murphy in its own words (the CNBC caption quotes him).

The three searches this video should win (phrases people type): 1. "why did Nvidia invest in Marvell" 2. "Marvell Google deal" 3. "Marvell Technology explained"
Run live on 31 Dec 2026, 180 rows: `research/2026-12-31_searches.md`. No title there tells our story; the searches show a gap, not proven demand. At gate 11 each phrase goes in a title or the first two description lines.

## 2. Title candidates (lint: `python3 .claude/skills/yt-package/title.py titles.txt`)
Scores run 31 Dec 2026, titles alone.

| # | Candidate | Formula | Score | Notes (number sourced? name in first 40 chars?) |
|---|---|---|---|---|
| 1 | Nvidia Invested $2 Billion in Marvell. Why? | event + number + question | 98 (100 with its thumbnail words) | $2 billion in script; Nvidia first |
| 2 | Marvell: The 10-Year Bet Behind Its Google Deal | company + bet + deal | 94 (98 with its thumbnail words) | 2016 to 2026 |
| 3 | How Marvell Makes Money in 2026 | how it makes money | 100 | rejected: repeats our SpaceX title |
| 4 | Marvell's 10-Year AI Bet, Explained | explained | 100 | |
| 5 | Marvell: The 10-Year Bet That Won Google | company + bet + result | 100 | replaced by 2 |
| 6 | Marvell's 10-Year Bet: From Barbie to Google | from X to Y | 94 | |
| 7 | Why Google Can Buy 59 Million Marvell Shares | why + number | 94 | |
| 8 | Marvell: Google Must Spend $120 Billion to Get It All | condition + number | 94 | |
| 9 | The Company Nvidia Put $2 Billion Into: Marvell | unnamed company | 94 | |
| 10 | Marvell's $115 Billion Bet on Light, Explained | explained + number | 94 | |

- **Title A (Albert approved, 30 Dec 2026, 21:05 ET, "2. Yes b is good"):** Nvidia Invested $2 Billion in Marvell. Why?
- **Title B (for the title test, a different formula; his "2. Ok", 30 Dec 2026, 21:55 ET):** Marvell: The 10-Year Bet Behind Its Google Deal

## 3. Thumbnails
| | Words (2-4, with the person's name; nothing else from its paired title) | Shown with (title A or B) / lint | Hero / scene | Face | File |
|---|---|---|---|---|---|
| A (layout 6) | MURPHY'S / ALL IN | title B / no duplicate (98) | layout 6, the Analyst | art-director picks | thumbnail/thumbnail.png |
| B (drawn scene) | MURPHY'S / GOOGLE DEAL | title A / no duplicate (100) | caricature of Matt Murphy, drawn (R6), handing over a blank ticket; a server hall behind; no logos, no lettering | art-director picks | thumbnail/thumbnail-b.png |

GOOGLE DEAL must not sit beside title B: title.py flags "deal, google" as repeated (80).
- B scene prompt used: (gate 11)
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
