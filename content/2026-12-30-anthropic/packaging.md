# Packaging worksheet: Where Does Anthropic's $17 Billion Go?   (process: channel/PACKAGING.md)

Gate 1 part filled 30 Dec 2026 (scout). Gate 11 drafts made the same day, before the film (packager): thumbnails, description, tags, hashtags, chapter names, pinned comment.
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

| | Words | Shown with | Picture (portrait made for the thumbnail, object from the film) | File |
|---|---|---|---|---|
| A | AMODEI: / WHO KEEPS IT? | title A | Dario Amodei painted as he looks now (pics/tn_v2_1a.png), the film's data centre aisle (an_p14_07) | thumbnail/thumbnail.png |
| B | AMODEI: / CAN CLAUDE PAY? | title B | the same painted face, another view (pics/tn_v2_1b.png), a data centre aisle made for it (pics/tn_dc1.jpg) | thumbnail/thumbnail-b.png |

**Remade again 30 Dec 2026, late, in concept 3 (as SpaceX), after Albert (22:01 ET): "for Anthropic, the likeness to the founder is not very familiar, so you need to use a more recent picture and change the background to more of a data center setting."** Three likenesses in thumbnail/seen/concepts_v2.jpg, number 1 used; older, fuller face than before. Painted from a written description (no photo was used or opened), so the likeness is not checked against a photo: Albert judges it. NOT yet approved. The paragraph below is about the pair this one replaces.

**Remade 30 Dec 2026 after Albert's no (20:43 ET: "No need thumbnail to match video images and style (same as spcx video style)").** The first pair (flat red ground, torn edge, till of gold, receipt) is replaced. Both now follow MUSK'S PROFIT ENGINE: one loose two-colour oil ground, the painted founder at the left looking to the words, one real object at the lower right, white line then yellow line. Four portraits made with the film's tool and portrait style ($0.08; prompts in thumbnail/pics/prompts.yaml), two used. Beside the SpaceX pair and at 168 px: thumbnail/seen/four-up.jpg. No logo, no dollar figure, no photo of a person; he touches nothing. NOT yet approved.
- **True to the film:** A: "who ends up with it?" (hook) is answered in the payoff, the companies that own the computers. B: whether the customers will keep paying is chapters 4 to 6, and the payoff says it is still unknown.
- **Look:** the painted style of the SpaceX pair Albert approved on 29 Dec 2026, not layout 6 with the cartoon Analyst (PACKAGING section 2, STYLE.md): his later words won there, and we follow the same reading here.
- **Doubt on A, answered 30 Dec:** beside gold the words could read as "he keeps it"; the object is now a computer, which is where the film says the money goes. A till with one coin was tried and read as a sink.
- Checked at 168 and 180 px high: [x] words readable [x] face clear [x] nothing that matters under the timestamp [x] no lettering in the pictures

## 4. Description, tags, hashtags, chapters
- Description draft: metadata.json and UPLOAD.md. First two lines carry the three searches.
- Fixed lines: "Educational only. Not investment advice." and the standard synthetic-voice and AI-illustration line. No line about which AI or company made the video (Albert, 30 Dec 2026 03:28 ET: "Remove it"), and nothing claiming or suggesting independence from Anthropic.
- Tags: 13, in metadata.json
- Hashtags: #DarioAmodei #Anthropic #Business
- Chapters: eight names proposed (metadata.json `chapters_planned`); times wait for the film
- Pinned comment: If you had been the senator in that room in July 2023, what would you have asked Dario Amodei next?

## 5. A/B test log
| Started | Test | Options | Ended | Result | Watch-time shares |
|---|---|---|---|---|---|
| | | | | | |
