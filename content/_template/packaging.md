# Packaging worksheet: <title>   (process: channel/PACKAGING.md)

Start at gate 1 (title and thumbnail words, from the research gate); finish at gate 11 (images, description, tags,
hashtags, chapters). Every pick has its evidence here. `python3 pipeline/qa/package_check.py content/<folder>` must show
0 FAIL before Albert approves.

## 1. Evidence (from research/research.md and research/winners.csv)
| Rival video (link) | Views | Outlier (x channel median) | Title formula | Thumbnail: hero, words, style |
|---|---|---|---|---|
| | | | | |
The three searches this video should win (phrases people type): 1. 2. 3.

## 2. Title candidates (lint: `python3 .claude/skills/yt-package/title.py titles.txt`)
| # | Candidate | Formula | Score | Notes (number sourced? name in first 40 chars?) |
|---|---|---|---|---|
| 1 | | | | |
- **Title A (Albert approved, date):**
- **Title B (for the title test, a different formula):**

## 3. Thumbnails
| | Words (2-4, with the person's name; nothing else from its paired title) | Shown with (title A or B) / lint | Hero / scene | Face | File |
|---|---|---|---|---|---|
| A (the film's own look, PACKAGING section 2) | | | | | thumbnail/thumbnail.png |
| B (the film's own look) | | | <name>, painted or ink: PACKAGING section 2; never a photo | | thumbnail/thumbnail-b.png |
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
