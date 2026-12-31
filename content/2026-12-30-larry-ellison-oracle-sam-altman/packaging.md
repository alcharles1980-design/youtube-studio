# Packaging worksheet: Larry Ellison: From Near Bankruptcy to a $300 Billion Bet   (process: channel/PACKAGING.md)

Start at gate 1 (title and thumbnail words, from the research gate); finish at gate 11 (images, description, tags,
hashtags, chapters). Every pick has its evidence here. `python3 pipeline/qa/package_check.py content/<folder>` must show
0 FAIL before Albert approves.

## 1. Evidence (from research/research.md and research/winners.csv)
| Rival video (link) | Views | Outlier (x channel median) | Title formula | Thumbnail: hero, words, style |
|---|---|---|---|---|
| [Larry Ellison: Billionaire Samurai Warrior of Silicon Valley](https://youtu.be/mB2V0BXH608) | 3,627,146 | 11.3 | name first | Ellison photo on a boat, Oracle sail behind; no words |
| [Oracle: How Larry Ellison Destroyed a $900B Tech Empire](https://youtu.be/9v2eZKsEJMI) | 745,267 | 20.1 | dollar figure | Ellison, unhappy, singed jacket; data centre, red falling arrow, burning Oracle building; no words of its own |
| [Strange Fall of Oracle, How a $300 Billion AI Deal Changed Everything?](https://youtu.be/5PyTHJGkYWk) | 2,195,541 | 2.2 | rise and fall, dollar figure | Half of Ellison's face, a fuse being lit; "Larry Ellison's Biggest Bet / Oracle's Debt Bomb?"; cream and red print look |
| [What does Oracle actually do?](https://youtu.be/KW80Yjib7RA) | 1,989,380 | 1.0 | question | The presenter, not Ellison; the Oracle name across the top on blue; no other words |
| [How Larry Ellison Built His Empire](https://youtu.be/GG6ITxfEE6g) | 976,591 | 3.1 | how built | Ellison photo on black, company logos behind; "CEO OF EVERYTHING" |
Thumbnail note (research.md section 6, top 12): Ellison's face in about 10, the red Oracle wordmark, red falling arrows, a debt bomb, 2 to 4 heavy words.

The three searches this video should win (phrases people type): 1. Larry Ellison story 2. Oracle AI debt 3. history of Oracle. (From the queries of `research/2026-12-30_oracle-topic/winners.csv`, 30 Dec 2026; not re-run live.)

Title state (31 Dec 2026, packager): both picked by Albert. Title A, his words 30 Dec 23:22 ET: "As for Larry Ellison and Oracle, B works for me." (B of the pair in `research/2026-12-30_oracle-topic/titles_life_story.md`). Title B, his words 31 Dec 18:15 ET: "3" (number 3 of the six below).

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

Earlier candidates, linted again 31 Dec 2026 (title alone); with the six above, 11 in all, every one 94 or 98:

| Title | Characters | Score | State |
|---|---|---|---|
| Larry Ellison: From Near Bankruptcy to a $300 Billion Bet | 57 | 94 | **picked, title A** (c254, c121; "bet" is our word) |
| Larry Ellison's Life Story: $300 Billion on Sam Altman | 54 | 94 | **REJECTED, not a live option:** not supported by the ledger. c121 is OpenAI's stated size of a five-year partnership, not money Ellison or Oracle put on Altman; OpenAI is the customer (c123). Handoff 11, section D |
| The Larry Ellison Story: His $300 Billion Bet on Sam Altman | 59 | 94 | not picked |
| Larry Ellison's Life Story and His $300 Billion OpenAI Bet | 58 | 94 | not picked |
| Larry Ellison Nearly Lost Oracle in 1990. Now: $300 Billion | 59 | 94 | not picked |

- **Title A (Albert, 30 Dec 2026):** Larry Ellison: From Near Bankruptcy to a $300 Billion Bet (94; 98 with its thumbnail)
- **Title B (Albert, 31 Dec 2026; a different formula):** Larry Ellison, 82, Is Building for OpenAI. Who Pays First? (98; 100 with its thumbnail)

**Title B against the ledger (31 Dec 2026):**
- "82": born 17 August 1944 (c01); Oracle's proxy of 25 September 2026 prints 82 (c96). He is 82 from 17 August 2026 to 16 August 2027, so it holds for a January 2027 upload. **Change the title before 17 August 2027.**
- "Is building for OpenAI": OpenAI says Oracle is developing the new Stargate sites (c292); Oracle names OpenAI as a customer (c123). "Ellison" stands for Oracle, which he chairs; Oracle does not build alone. c121 and c292 go stale on 30 January 2027: read OpenAI's page again on upload day.
- "Who pays first?": Oracle does, $143 on equipment and buildings for every $100 of sales, June to November 2026 (c165), for all its customers. The terms with OpenAI are not public, and the film says so.
- Shares only his name with title A.

## 3. Thumbnails
Words chosen 31 Dec 2026 (packager); images wait for gate 11.
| | Words (2-4, with the person's name; nothing else from its paired title) | Shown with (title A or B) / lint | Hero / scene | Face | File |
|---|---|---|---|---|---|
| A | ELLISON'S / ORACLE DEBT (3 words) | title B / 100, no duplicate | film's own look; to be made | not decided | thumbnail/thumbnail.png |
| B | ELLISON / THE SAME WALL? (4 words) | title A / 98, no duplicate | film's own look: the red-brick wall of the hook; to be made | not decided | thumbnail/thumbnail-b.png |
- Why A is true: Oracle owed $1.73 for each dollar of yearly sales at 30 November 2026, 19 cents in May 1991 (c163, our sum). The words say Oracle's debt; no dollar figure goes beside his name, so it cannot read as his own.
- Why B is true: the film's question and the hook's on-screen headline; the wall is his word as reporters heard it in 2007 (c253). The payoff answers "no", so the question mark stays.
- Look: `channel/PACKAGING.md` section 2 on main (30 Dec 2026): the film's realistic look, not layout 6 or the ink scene. No Oracle or OpenAI logo.
- Open for gate 11: his recorded words on painted portraits on a thumbnail cover Musk, Shotwell and Amodei, not Ellison. Settle it before a face is drawn.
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
