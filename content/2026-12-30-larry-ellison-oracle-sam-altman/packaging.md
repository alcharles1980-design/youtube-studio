# Packaging worksheet: Larry Ellison's Life Story: $300 Billion on Sam Altman   (process: channel/PACKAGING.md)

Start at gate 1 (title and thumbnail words, from the research gate); finish at gate 11 (images, description, tags,
hashtags, chapters). Every pick has its evidence here. `python3 pipeline/qa/package_check.py content/<folder>` must show
0 FAIL before Albert approves.

## 1. Evidence (from research/research.md and research/winners.csv)
| Rival video (link) | Views | Outlier (x channel median) | Title formula | Thumbnail: hero, words, style |
|---|---|---|---|---|
| [Larry Ellison: Billionaire Samurai Warrior of Silicon Valley](https://youtu.be/mB2V0BXH608) | 3,627,146 | 11.3 | name first | see note |
| [Oracle: How Larry Ellison Destroyed a $900B Tech Empire](https://youtu.be/9v2eZKsEJMI) | 745,267 | 20.1 | dollar figure | see note |
| [Strange Fall of Oracle, How a $300 Billion AI Deal Changed Everything?](https://youtu.be/5PyTHJGkYWk) | 2,195,541 | 2.2 | rise and fall, dollar figure | see note |
| [What does Oracle actually do?](https://youtu.be/KW80Yjib7RA) | 1,989,380 | 1.0 | question | see note |
| [How Larry Ellison Built His Empire](https://youtu.be/GG6ITxfEE6g) | 976,591 | 3.1 | how built | see note |
Thumbnail note (research.md section 6, top 12): Ellison's face in about 10, the red Oracle wordmark, red falling arrows, a debt bomb, 2 to 4 heavy words.

The three searches this video should win (phrases people type): 1. Larry Ellison story 2. Oracle AI debt 3. history of Oracle. (From the queries of `research/2026-12-30_oracle-topic/winners.csv`, 30 Dec 2026; not re-run live.)

Title state (31 Dec 2026): lead title picked, "Larry Ellison: From Near Bankruptcy to a $300 Billion Bet" (his words 30 Dec 23:22 ET: "As for Larry Ellison and Oracle, B works for me."). The old second title is to be replaced; six new candidates were sent 31 Dec, no pick yet. Earlier candidates with scores: `research/2026-12-30_oracle-topic/titles_life_story.md`. Thumbnail words: not chosen.

## 2. Title candidates (lint: `python3 .claude/skills/yt-package/title.py titles.txt`)
Second-title candidates of 31 Dec 2026 (title.py, title alone):

| # | Title | Characters | Score | Ledger rows | True because / watch for |
|---|---|---|---|---|---|
| 1 | Is Larry Ellison Heading for Oracle's 1991 Wall Again? | 54 | 98 | c253, c254, c54 | The film's own question, asked in the hook and answered in the payoff (no, with the differences). The wall is his own word as reporters heard it in 2007. |
| 2 | Larry Ellison's Life Story: Is 1991 Happening Again? | 52 | 98 | c01, c54, c163, c180 | Keeps "Life Story" from the old second title. The film starts at his birth and compares 1991 with 2026. |
| 3 | Larry Ellison, 82, Is Building for OpenAI. Who Pays First? | 58 | 98 | c96, c123, c292, c165 | Chapter 6 answers: Oracle spends first. "Ellison is building" is short for Oracle, and Oracle does not build alone (c292 note). |
| 4 | How Larry Ellison Almost Lost Oracle in 1991 | 44 | 94 | c254, c253, c54, c74 | Chapter 3. Close in meaning to the lead title's "near bankruptcy", so a weaker test, and it leaves out the AI half. |
| 5 | How Larry Ellison Started Oracle With $1,200 | 44 | 94 | c38, c28, c34 | His own money, by a 2007 press report. He had partners, and one put in $800 (c38 note). Chapter 1 only. |
| 6 | In 2008, Larry Ellison Called Cloud Talk Gibberish | 50 | 94 | c85, c87 | InformationWeek's transcript of a recording. "Cloud Talk", because he mocked the talk, not the machines. Chapter 4 only. |

- **Title A (Albert approved, date):** Larry Ellison: From Near Bankruptcy to a $300 Billion Bet (30 Dec 2026)
- **Title B (for the title test, a different formula):**

## 3. Thumbnails
| | Words (2-4, with the person's name; nothing else from its paired title) | Shown with (title A or B) / lint | Hero / scene | Face | File |
|---|---|---|---|---|---|
| A (layout 6) | | | | | thumbnail/thumbnail.png |
| B (drawn scene) | | | caricature of <name>, drawn (R6) | | thumbnail/thumbnail-b.png |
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
