# Packaging worksheet: Where Does Anthropic's $17 Billion Go?   (process: channel/PACKAGING.md)

Gate 1 part filled 30 Dec 2026 (scout). Images, description, tags, hashtags and chapters are gate 11.
**Albert, 29 Dec 2026 21:19 ET:** "Yes for Anthropic", to title A, title B, the angle and a painted portrait of Dario Amodei. The thumbnail words below are NOT approved by him.
**Albert, 30 Dec 2026 03:28 ET:** "Remove it": the line saying the video is made with an AI from the company it covers is left out of the film and the description.

## 1. Evidence (research/research.md, research/winners.csv; thumbnails looked at 30 Dec 2026)
| Rival video | Views | Times its channel | Title formula | Thumbnail: hero, words, style |
|---|---|---|---|---|
| [Inside Anthropic, the $965 Billion AI Juggernaut](https://youtu.be/v1wZwxY3CMg) (Bloomberg Originals) | 4.21M | 13.1 | Inside [company], the $[n] giant | photo of Amodei walking with the host; "Anthropic's Bet" |
| [Anthropic Opened Its Books. What Is It Really Worth?](https://youtu.be/Ic1Jf7VlXRM) (Patrick Boyle) | 1.77M | 1.2 | event, then a question | host and a stack marked S-1; company mark |
| [The Rise of Anthropic Explained Like You're 5](https://youtu.be/H5GYXhpE5yI) (Crayon Capital) | 1.59M | 3.6 | ELI5 | drawn figures, a glowing Claude mark; "Anthropic" |
| [The Numbers Behind Anthropic](https://youtu.be/6ZrgRjdJs3o) (The Plain Bagel) | 1.19M | 2.8 | the numbers behind | host, filing page, Claude mark |
| [Dark Side of Anthropic's IPO](https://youtu.be/kT6Yq0PevPI) (Think School) | 1.19M | 1.2 | dark side | photo-style Amodei with a lit bomb; "IPO TIME BOMB!" |
| [Anthropic's finances are wilder than you think](https://youtu.be/giokryTGj_A) (Sky News) | 687K | 23.7 | wilder than you think | presenter at a revenue chart; "THIS IS NOT NORMAL" |
| [The Anthropic IPO Was Never About the Money](https://youtu.be/jAqT7bZdIbE) (Casual Finance) | 647K | 0.8 | never about X | stick figure, two bars; "$587B Missing" |
| [Who Really Gets Paid in Anthropic's IPO?](https://youtu.be/_Tt4wpAwGOM) (The Money Timeline) | 71K | 3.2 | who really gets paid | photo-style man, logos with ticks; "YOU'RE LAST" |

What they share: most carry the Claude or Anthropic mark and a face; several use alarm words. Ours differs: a painted portrait, a receipt, no logo, no alarm word.
The three searches to win (our picks, no keyword volume bought): 1. how does anthropic make money 2. anthropic ipo explained 3. anthropic explained

## 2. Title candidates (title.py, 30 Dec 2026, scored alone; every one passes 85)
| # | Candidate | Formula | Score | Notes |
|---|---|---|---|---|
| A | Where Does Anthropic's $17 Billion Go? | question with a sourced figure | 100 | $17.0bn is one quarter's sales, Jul-Sep 2026 (c48); said in the first sentence |
| B | Anthropic's $900 Billion Bet, Explained | [name's figure], Explained | 100 | $900.9bn of promised spending (c81); "Bet" is also on Bloomberg's card |
| 3 | Anthropic's $900 Billion Computer Bill | the bill | 100 | spare |
| 4 | Anthropic: The $900 Billion Promise | the promise | 100 | spare |
| 5 | Who Ends Up With Anthropic's $17 Billion? | the film's question | 98 | cut off on a phone |
| 6 | How Anthropic Made $17 Billion in 3 Months | how [company] made | 94 | cut off on a phone |
| 7 | How Anthropic Makes $17 Billion a Quarter | how [company] makes | 94 | one quarter is not every quarter |
| 8 | How Anthropic Plans to Pay a $900 Billion Bill | how it plans | 94 | spare |
| 9 | Who Gets Paid When You Pay for Claude? | who gets paid | 94 | close to The Money Timeline's title |
| 10 | Anthropic Explained: $17 Billion In, $900 Billion Due | explained | 94 | too long |
| 11 | How Dario Amodei Bet $900 Billion on Claude | how [person] | 94 | not used: the company's money, not his |
| 12 | Anthropic Must Pay $900 Billion. For What? | warning | 98 | not used: "must" overstates, part can be ended |

- **Title A (Albert approved, 29 Dec 2026):** Where Does Anthropic's $17 Billion Go?
- **Title B (for the title test):** Anthropic's $900 Billion Bet, Explained
- Old working title "How Anthropic Makes Money (and Spends It)" scored 80: replaced.

## 3. Thumbnails (words: three choices each; title.py lint: no repeat of the paired title, 100)
| For | Choice | Verdict |
|---|---|---|
| A | **AMODEI: WHO KEEPS IT?** | pick: the angle in four words; "it" is the title's money. Risk: read as "he keeps it"; the question mark and the film answer it; compliance to read |
| A | AMODEI: WHO CASHES IN? | accuses more than we show |
| A | AMODEI'S MONEY TRAIL | reads as his own money |
| B | **AMODEI: CAN CLAUDE PAY?** | pick: puts the bill on the product and the company, not on the man |
| B | AMODEI'S LONG RECEIPT | reads as his own debt |
| B | AMODEI: WHO PAYS? | too close to A's question |

Dropped from 29 Dec: "BOLD BUT SANE?" (beside his name it can read as asking whether he is sane, and the phrase is from a letter signed by seven) and "WHO GETS PAID?" (The Money Timeline's phrase).

| | Words | Shown with | Hero / scene | Face | File |
|---|---|---|---|---|---|
| A (layout 6) | AMODEI: / WHO KEEPS IT? | title A | painted portrait of Dario Amodei, head and shoulders, plainly a painting; a dollar on a shop counter | Analyst, puzzled | thumbnail/thumbnail.png |
| B (drawn scene) | AMODEI: / CAN CLAUDE PAY? | title B | the same painted Amodei beside (not holding) a very long till receipt running out of frame | Analyst small in a corner | thumbnail/thumbnail-b.png |

Both: no company or Claude logo, no dollar figure in the picture, no photo.
- B scene prompt used: (gate 11)
- Checked at phone size (320 px): [ ] words readable [ ] hero recognisable [ ] nothing under the timestamp [ ] no fake lettering

## 4. Description, tags, hashtags, chapters
- First two lines (carry the three searches): (gate 11)
- Fixed lines: "Educational only. Not investment advice." and the standard synthetic-voice and AI-illustration line. No line about which AI or company made the video (Albert, 30 Dec 2026 03:28 ET: "Remove it"), and nothing claiming or suggesting independence from Anthropic.
- Tags (8-15): (gate 11)
- Hashtags (exactly 3): (gate 11)
- Chapters: from WORK/chapters.json
- Pinned comment: (gate 11)

## 5. A/B test log
| Started | Test | Options | Ended | Result | Watch-time shares |
|---|---|---|---|---|---|
| | | | | | |
