# Cold review, SpaceX v5, draft 5a, round 1 of at most 2 (27 Dec 2026)

STAMP: none was supplied. The brief did not come from `scripts/review.py launch`, and I have no shell to print the block, so `review.py save` will reject this file until it is launched and stamped. Reviewed: script.md at commit d43bd8e4 (as named in the brief); the writer's checks file gives the script sha as b3c55b375d11.
Tool evidence: the ai_tells and fact_diff sections of `audits/2026-12-27_scriptwriter_checks_draft5a.txt` (run by the writer, not by a launcher). I read part of the fact_diff list, not every line. No earlier review was opened.

Score: 83/100
Fact integrity: PASS
(PASS = the spoken lines match the Sources notes and the 20 or so claims rows I opened. It does not replace the fact-checker's review, which this draft does not have yet.)

## Findings

1. **p58 to p60. REAL, M4.** "Three things will show whether that can last." / "After that, he is free to sell some of them." / "All three will show who pays for SpaceX next."
   Problem: the reasoning breaks at the ending. If Musk sells his own shares, the money goes to Musk, not to SpaceX, so the lock-up cannot show who pays for SpaceX next. A viewer who followed the film will catch it.
   Fix: p58 "There are three things to watch from here." p59 "After that, he is free to sell some of them, though that money would go to him, not to SpaceX." p60, replacing the last two sentences: "One of them will be paid for mostly in new SpaceX shares, which uses less of the cash pile."

2. **p42. REAL, N1 as heard.** "After paying its running costs, its operations brought in 9.6 billion dollars of cash." ... "Cash isn't the same as profit, partly because it counts money some customers paid up front."
   Problem: about a minute earlier p40 said running the business left 705 million dollars over nine months. Now it brings in 9.6 billion in three. It sounds like a contradiction, and the voice gives only a small part of the reason; the larger part (equipment wearing out) is on a card.
   Fix, for the "Cash isn't the same" sentence: "That is far more than its profit, because profit also counts the wear on equipment bought earlier, and because some customers pay up front." Then "Even so, the business could not yet pay for its own building." (Fact-checker: confirm the wear point against the 10-Q cash flow statement.)

3. **p49. REAL, F12 and F10.** The whole paragraph, "For AI, building means data centres full of chips..." to "...AI takes by far the most money."
   Problem: about 170 words, ten sentences and five projects in one block: gigawatts, the Apollo lease, Terafab, Texas, orbit. "Then there is" and "Further out" are list joins, not story. This is where I stopped listening.
   Fix (about 148 words): "For AI, building means data centres full of chips, counted in the electricity they draw. In the year to September 2026, its computing capacity nearly tripled, to 1.7 gigawatts. And it won't pay for all the next machines up front. An investment vehicle linked to the firm Apollo Global Management has agreed to buy up to about 51.3 billion dollars of AI equipment and lease it to SpaceX. SpaceX pays rent over about five years instead. Two plans are less certain. With Tesla and Intel, SpaceX plans to make chips, in a project called Terafab. Texas put the first phase at more than 16.8 billion dollars, but SpaceX's own prospectus warned it might not succeed. The other is to put AI computers on satellites in orbit. In the words of its prospectus, 'We expect to begin deploying our orbital AI compute satellites as early as 2028'."

4. **p51. REAL, NEW (an obvious guess left hanging).** "One customer of the AI business, unnamed in the filing, accounted for 34.5 percent of SpaceX's sales in that quarter."
   Problem: p39 named Anthropic as an AI customer paying 1.25 billion a month. Every attentive viewer will now think "it's Anthropic", and p56 asks "Who is that one customer?" as if nobody had thought of it. The film leads people to a conclusion it cannot support.
   Fix: add after it, "We can't say whether it is Anthropic."

5. **p32. REAL, M12 and M2.** "Because the deals were between companies under the same control, SpaceX rewrote its past figures as if the three had always been one company."
   Problem: only one deal has been told, so "the deals" points at nothing. "The three" has meant rockets, Starlink and AI since p4; here it means SpaceX, xAI and X.
   Fix: "Because the same owner controlled both companies, SpaceX rewrote its past figures as if xAI and X had always been part of it." (Fact-checker: confirm "same owner" against the filing's "common control".)

6. **p57. REAL, NEW (half the promise not paid off).** "But building now costs more than the cash the business itself produces."
   Problem: p3 asks two questions, who has paid and what it is building. The payoff answers only the first; the word AI is never said in the ending.
   Fix: "But building, most of it for AI, now costs more than the cash the business itself produces."

Findings: 6

## Small things (none blocks recording)
- p38 "were far higher than a year earlier": vague where the number is the excitement (F28, cosmetic). Say "were more than two and a half times what they were a year earlier" (14.6 against 5.6).
- p19, p20, p21, p23, p28: "by SpaceX's count", "it says", "SpaceX says" three times in ten paragraphs (F27, cosmetic). Keep it on p20 and p28; let the source line carry one or two others.
- p20 "something that many, it says, had deemed impossible": the voice will trip. "something it says many had deemed impossible" (F10, cosmetic).
- p26 "Starlink was no longer a side project": stock line, and the closest thing here to an AI tell (F21, cosmetic). Cut.
- p30 "Inside was a third business": told as a reveal, but p4 already named it (M13, cosmetic).
- p15 "privately developed and operated liquid-fuelled rocket": a mouthful at the high point of the chapter; it is the FAA's wording, so leave the words and slow the read (safe-but-noted).
- p8 "first failure" straight after "failed in March 2006" (F5, cosmetic): "The FAA thought a fuel leak had caused it."
- p53 "Two softer spots show up": analyst talk. "Two numbers went the wrong way" (cosmetic).
- p60 airwaves its satellites "need to reach ordinary phones", though p25 says Starlink already reaches them through carriers (safe-but-noted).
- p41, p44 and p49 each end on "most of it is AI" (M10, cosmetic). Keep p44, the one with the sum behind it.

## Where the read is forced flat, and why
Tool numbers agree: sentence-length variation 0.40 (people are about 0.5 to 0.9), only 8 of 175 sentences have five words or fewer, a flat run of 5, distinct openers 0.60, right at the limit.
- **p32 to p33:** six accounting sentences in a row with no person and no event. The voice has nothing to react to. Let "Even so, in 2025, running the business cost more than it brought in" stand alone after a pause.
- **p35 to p37 (worst):** the tool's same-length run. Sale, use of money, bonds, bridge loan, pile, split of the pile, all at one length, all "SpaceX did X". The two questions ending p37 are the only lift. Cut one line in p35 (below).
- **p38 to p39:** p38 has no number to land on and ends in a list; p39 is reason, reason, reason, terms, sum.
- **p44 to p46:** ten figures in three paragraphs, each sentence starting from a ratio or a total. p44's 2 dollars 18 is the best line of the film's second half; give it space and say the other two quickly.
- **p47 to p49:** "For the rockets", "For Starlink", "For AI": a report's headings read aloud. Finding 3 fixes the longest part.
- **p52 to p55:** four separate news items, each a dated statement.
- **Root cause:** after Shotwell in p12 no human speaks or decides anything until Musk's votes in p52. Chapter 1 is alive because people are in trouble. Voice direction alone will not fix p35 to p49.
- **Reads well as written:** p0 to p3, p12 to p16, p20 to p21, p27, p29, p40, p43, p50.

Does it sound like a person? Mostly yes. Chapters 1 to 3 sound like a storyteller. Chapters 5 and 6 sound like a careful analyst, not like an AI. The opening is not wrong anywhere; leave p0 to p3 alone.

## The lines I would miss least
| Line | Words |
|---|---|
| p38 "Those sales came from launches and government space programmes..." (the third list of the same businesses; keep it on screen) | 19 |
| p48 "SpaceX expects a single Starship launch to be able to carry up to 60 of those satellites." | 17 |
| p35 "Outside investors put in cash, and got part of the company in return." | 13 |
| p49, rewrite in finding 3 (drops the last line) | about 21 |
| p56 "Which terms, beyond price, could the two sides not agree on?" (then "two questions", and change the card) | 11 |
| p26 "Starlink was no longer a side project." | 7 |
| **Total** | **about 88** |

The fixes above, with p38's number, add about 31, so the net is about 57. For a few more, cut p25's Starshield sentence (11), but check rule R14 first: it is one of the ways the business earns money.

## What I could tell a friend (from memory)
1. SpaceX's first three rockets failed; the fourth reached orbit in 2008.
2. NASA paid it step by step, but SpaceX put in more than half of that project's money itself.
3. Starlink is the part that makes the money: 4.4 billion dollars of profit in 2025, more than all rocket sales that year.
4. The rocket business loses money, largely while spending about 3 billion a year on Starship. (The "largely" is my guess; the film never quite says it.)
5. It sold shares in June 2026 and got about 86 billion dollars, over four times a year's sales.
6. It spends about 2 dollars 18 on building for every dollar of AI sales, and the pile fell by about 10 billion in three months.
7. One unnamed customer is about a third of all its sales.

**Still unclear:** how 705 million of profit and 9.6 billion of cash can both be true; what "the three" companies were in the recast; whether the unnamed customer is Anthropic; why Musk selling shares matters to who pays; what a gigawatt of computing gets you; how big the new debt was (the voice never says 25 billion).

## Scorecard
| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 88 | "so the difference had to come from somewhere else" |
| 2 | Story engine | 80 | Good: "Reaching orbit once doesn't pay anyone's wages, though." Weak: "Then there is Terafab" |
| 3 | Ear fit | 76 | p35 to p37 and p49; variation 0.40 |
| 4 | AI-pattern load | 84 | "Starlink was no longer a side project." |
| 5 | Specificity | 92 | "For every dollar of AI sales that quarter, SpaceX spent about 2 dollars and 18 cents" |
| 6 | Ending | 76 | "All three will show who pays for SpaceX next." |
| 7 | Fact integrity | PASS | spoken figures match the Sources notes and the rows opened |

Overall: 496 / 6 = 82.7, so 83. Pass mark 85.
Send back to line edit: p32, p42, p49, p51, p57, p58 to p60. No outline change is needed.

Verdict: a well-sourced film with a strong first half, held under the pass mark by one long block in p49, a cash-and-profit puzzle in p42 and an ending whose last claim does not follow. All six fixes are line edits, and with the cuts above the script still gets shorter by about 57 words.

Handoff note
- Done: cold review, round 1, draft 5a
- Result: 83/100, 6 REAL
- Next: scriptwriter fixes the six, then a fresh cold reviewer
- Open: fact review of the new draft; findings 2, 3 and 5 carry wording to check against the filings
- Risk: no launcher stamp, so this file cannot be saved as a gate record as it stands
- Suggestion: have ai_tells.py flag any paragraph over 120 spoken words, and any two different figures for profit and cash from operations spoken within three paragraphs of each other
Suggestion: have ai_tells.py flag any paragraph over 120 spoken words
