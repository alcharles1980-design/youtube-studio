# Packaging worksheet: NVIDIA and Jensen Huang (working title "How Jensen Huang Turned $40,000 Into NVIDIA")   (process: channel/PACKAGING.md)

Started 14 Dec 2026 by the scout at gate 1. Images, description, tags, hashtags and chapters are for gate 11.
Option letters (a), (b), (c) are the angle options in `brief.md`. The proposal below fits (a) and (b).

## 1. Evidence (from research/research.md and research/winners.csv, 14 Dec 2026)
| Rival video | Views | Multiple (x channel usual) | Title formula | Thumbnail: hero, words, style |
|---|---|---|---|---|
| Bloomberg Originals, The Rise and Reckoning of Jensen Huang (45 min) | 6.73M | 11.3 | rise-and-fall | photo of two people in a room; personal-life framing; we do not copy |
| Cleo Abram, How NVIDIA's Jensen Huang Wants to be Remembered (63 min) | 5.99M | 1.8 | question ("how he wants") | photo of two people, "WHAT COMES NEXT" |
| CNBC, How Nvidia Grew From Gaming To A.I. Giant, Now Powering ChatGPT (18 min) | 5.10M | 18.2 | how-built question | chip photo, company logo, "HOW NVIDIA POWERS CHATGPT" |
| Crayon Capital, NVIDIA Explained Like You're 5 (14.5 min) | 2.57M | 8.0 | ELI5 | drawn grinning Huang, dark city, logos, red lines |
| CEOzoned, The ENTIRE History of NVIDIA in 14 Minutes (13.6 min) | 1.54M | 19.0 | ENTIRE-history | storybook Huang, arms crossed, "NVIDIA 1993-2026" |
| Guardian News, Top moments from heated Nvidia CEO Senate hearing (3 min) | 1.44M | 27.1 | news | photo; news |
| Crayon Capital, NVIDIA Scandal Explained Like You're 5 (14.5 min) | 0.82M | 2.5 | ELI5 | not seen; date unchecked |
Titles that name a private matter exist at 0.4M to 2.2M views; they are logged in `winners.csv` and **not used or copied** (POLICY D).
**The three searches this video should win** (phrases people type; from the query wording that returned the winners; search
volume could not be measured tonight): 1. "nvidia history" / "history of nvidia"  2. "jensen huang story"  3. "how nvidia makes money"

## 2. Title candidates (lint: `python3 .claude/skills/yt-package/title.py research/titles.txt`, 14 Dec 2026)
Rules applied: not the Buffett title's form ("How [Name] Turned X Into $Y"); not "Explained Like You're 5" (Crayon owns it for NVIDIA and
it may be read as for children); not CEOzoned's exact title; no private-life word; no allegation; no advice; a figure that cannot
go stale (a filed history, not "latest"). Figures: sales $6.91 billion (fiscal 2017) and $215.94 billion (fiscal 2026) are in
`research/data/edgar_NVDA.csv`; 31x is our own sum ($215.938 / $6.910 = 31.25).
| # | Candidate | Formula | Score | Notes |
|---|---|---|---|---|
| 1 | How NVIDIA Grew 31 Times in 9 Years: The Three Bets | how-grew + number + list | 98 | name in first 40 chars is NVIDIA, not Huang; 31 is ours |
| 2 | NVIDIA: $6.9 Billion to $215.9 Billion in 9 Years | A-to-B in N years | 98 | both figures filed; dated history, never "latest" |
| 3 | How Jensen Huang Built NVIDIA Into a $215.9 Billion Company | how-built | 98 | same family as the Buffett title; "$215.9B" reads as latest, and the 10-Q already shows more |
| 4 | Jensen Huang and NVIDIA: One Founder, 31 Times the Sales | name and number | 98 | leans to option (b) |
| 5 | How NVIDIA Makes Money: From Video Games to $215.9 Billion | hidden-machine | 98 | searchable ("how nvidia makes money"); figure dated |
| 6 | **Jensen Huang's Three Bets: How NVIDIA Grew 31 Times** | name + list + number | 98 | **proposed title A**; Huang first; both searches ("jensen huang", "how nvidia grew") |
| 7 | The ENTIRE History of NVIDIA in 15 Minutes | ENTIRE-history | 98 | **rejected, R9**: CEOzoned's title for NVIDIA |
| 8 | How a Graphics Chip Company Became a $215.9 Billion Giant | how-became | 94 | fine, no name |
| 9 | Where NVIDIA's $215.9 Billion Really Comes From | hidden-machine | 94 | mechanism angle; "Really" mildly teasing |
| 10 | Jensen Huang Left NVIDIA for 11 Days. What Do the Filings Say? | question | 84 | **option (b) only**; 62 characters (cut on desktop); 11 days is our sum from two filings (the 10-Q dates differ by a day, same 11); puts the controversy in the title; reads close to the news videos |
| 11 | NVIDIA's Three Bets: Graphics, CUDA and Data Centres | list | 80 | no number |
| 12 | The Three Bets That Built NVIDIA, From Its Own Filings | list | 80 | no number |
| 13 | What Jensen Huang Bet NVIDIA On, Three Times | list | 80 | short; no number |
| 14 | Why NVIDIA Needs Jensen Huang: Nine Years of Filed Numbers | question | 80 | claims "needs": an opinion about a living person; avoid |
Every title above is under 60 characters except #10. "Bets" is the business meaning (what the company chose to build); no
reading as a recommendation to bet on the shares.
- **Title A (proposed; Albert approves at gate 1):** Jensen Huang's Three Bets: How NVIDIA Grew 31 Times (98). If Albert prefers to keep the person out of the title while the news runs: #1.
- **Title B as first proposed (replaced 31 Dec 2026, section 6):** NVIDIA: $6.9 Billion to $215.9 Billion in 9 Years (98). Re-check before upload: the
  figures are history so they do not go stale, but the 10-Q shows fiscal 2027 sales will pass them.
- **Under option (b)** title A would be #10 (84, over length; shorten to "Huang Left NVIDIA for 11 Days. What Do the Filings Say?" and re-lint) or
  #4.

## 3. Thumbnails (words 2-4, the person's or company's name on both, drawn people only, no logos: POLICY E)
Lint is run without the name (PACKAGING section 2). Each thumbnail goes with the title it does not repeat.
| | Words | Shown with / lint | Hero / scene | Face | File |
|---|---|---|---|---|---|
| A (layout 6) | JENSEN HUANG / 3 BETS (key bar: "3 BETS") | title B / lint "3 BETS": PASS, 100 | the Analyst on white, three simple drawn objects: a graphics card, a code window, a server rack; no logo | 7 thinking | thumbnail/thumbnail.png |
| B (drawn scene) | HUANG: GAMES TO AI (lint "GAMES TO AI") | title A / PASS, no repeated word | caricature of Jensen Huang, drawn in our ink style, arms crossed, with a drawn gaming card at one side turning into a server rack; the Analyst small in a corner; **no NVIDIA logo, no photo (R6, POLICY E)** | 2 excited | thumbnail/thumbnail-b.png |
Under option (b) the thumbnail words would be "HUANG / 11 DAYS" (A) and "ONE FOUNDER" (B). Nothing about private matters, spies or
courts on any thumbnail. No red "crash" line (this is not a disaster story).
Phone-size check and fake-lettering check: at gate 11.

## 4. Description, tags, hashtags, chapters (gate 11; first thoughts only)
- First two lines: carry "nvidia history", "jensen huang story", "how nvidia makes money".
- Tags: nvidia, nvda, jensen huang, nvidia history, how nvidia makes money, cuda, gpu, nvidia ceo, ai chips.
- Hashtags (3): #JensenHuang #NVIDIA #Business.
- Chapters and pinned comment: from the render.
- **Date line (option a or b):** a dated line in the description, "Facts as of <date>; the investigation is not finished", re-read on upload day.

## 5. A/B test log
| Started | Test | Options | Ended | Result | Watch-time shares |
|---|---|---|---|---|---|
| (when public) | title and thumbnail pairs | 1 = title A + thumbnail A; 2 = title B + thumbnail B (section 6) | | | |

## 6. The finished package (gate 11, packager, 31 Dec 2026)
Where this differs from sections 2 to 4, this section is the current one.
- **Title B:** "How Did Jensen Huang Build NVIDIA?" (34 characters, title.py 98). It is the film's own question with the founder's name (STYLE_V7 v7.84), a different form from title A, and it shows whole on a phone. The film answers it with the three bets. The first proposal, "NVIDIA: $6.9 Billion to $215.9 Billion in 9 Years", does not say the figures are sales, so it could be read as the company's value.
- **Other B candidates linted the same day:** "How Jensen Huang Built NVIDIA: The History in 13 Minutes" 100; "Which 3 Bets Built Jensen Huang's NVIDIA?" 100 (too close to A); "What Did Jensen Huang's Three Bets Cost NVIDIA?" 88; "How NVIDIA Makes Money: Jensen Huang's Three Bets" 84.
- **Thumbnail A:** HUANG / GAMES TO AI, with title A. The film's opening data centre (`packed_datacentre`) and its drawn Huang (`refs/huang_63`). True to the film: the first bet was a chip for games; 90 percent of sales in the year to January 2026 came from data centres (c82).
- **Thumbnail B:** HUANG'S / 3 BETS, with title B. The three cards of the film's promise and payoff (`three_cards_v3`) and the same drawn Huang.
- **The look:** laid out like SpaceX concept 3 (one film scene fills the frame, the founder large on the right, words on the left, no Analyst, logo or chart). The pictures are this film's own ink drawings, so they match this film. They are NOT the realistic painted look of SpaceX: this film has no such pictures, and no recorded words of Albert's cover a painted portrait of Huang. His to accept or change.
- **Phone size:** both looked at 320 px wide: words and face read, the bottom right corner is clear of words, no lettering in the drawings. Repairs: the stray marks on the first card and one on the cheek are painted out.
- **Cost:** $0, nothing generated.
- **Files:** `packaging.md` (this), `metadata.json`, `UPLOAD.md`, `captions.srt`, `thumbnail/`.
