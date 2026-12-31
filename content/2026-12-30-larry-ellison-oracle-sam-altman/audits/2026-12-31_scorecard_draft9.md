Script sha: a2e686637c03
Claims sha: a49550665cf9
Revision: c2eaf2c6
Claims blob: 5809ac4c63cb6d8b384f36a93736b43f80b165e9
Spoken sha: b1677095b6ea
Screen sha: none
Scope: full

# Cold review, script draft 9, round 4 (31 Dec 2026)

Score: 81/100
Fact integrity: PASS

**The story (R27).** Told through the person? Mostly: his childhood, the four men, the firings and "gibberish" are his, in dated words. At the turning point in the title, the July 2025 agreement, he is missing (finding 1), so this is a partial no.
**Would you retell it?** Yes: the man who told the experts they were wrong became the expert who called the cloud gibberish. Also "if I couldn't make that decision, then I had to go". I would not retell chapters 6 and 7; I would remember only "19 cents then, 1 dollar 73 now".

**How it was read.** Script, SCRIPT_FLAWS A to C, RULES, STORY_STANDARD, claims rows and saved sources for the quotes and main sums, and both tool outputs. No shell in this run, so `rules.py` was not run; the rule pages were read directly. `STYLE_V7_CHECKLISTS.md` is not in this work copy; its two cold-review lines were read from the main copy.

## Findings

Ranked worst first. Rewrites keep the facts; where one needs a new claims row, it says so.

1. "That July, OpenAI and Oracle made the agreement behind the 300 billion, to build much more for Stargate." (and the paragraphs around it)
   - Problem: the title's bet is made without Ellison. Chapter 5 becomes a run of dated announcements (June 2024, 21 January, July, 9 September, 22 September, "the next day", end of 2025, December 2026, May 2026). The company and OpenAI act; he issues statements. The honest line that nobody has found him saying why comes a chapter late.
   - Flaw: M21, F12, R27. Label: REAL
   - Rewrite: "That July, with Ellison as chairman and technology chief, Oracle agreed with OpenAI to build much more for Stargate. The size of it came out in September. First, Oracle told investors its signed orders had jumped to 455 billion dollars, more than four times what they were a year before. Two weeks later, OpenAI put its own number on July's agreement, more than 300 billion." Then, straight after "That's why we call it a bet", move up "We haven't found Ellison saying why, in his eighties, he would build on this scale". Shorten the 22 September paragraph to his two sentences.

2. "In those six months, even with some customers paying in advance, the building took 29.8 billion dollars more cash than the business brought in." (and all of chapter 6 after his two quotes)
   - Problem: about a dozen figures in five paragraphs (638 billion, 15 percent, 143 per 100, 29.8 billion, 39.7 billion, 8.65 per 100, 19 cents, 1.73, nine times, 134.9 billion, "well over half", 9.7 billion), nearly all with a "November 2026" stamp. It sounds like a results call, and he does not speak again until the end of chapter 7. The best comparison, 19 cents against 1.73, has to fight for attention.
   - Flaw: F12, R15, NEW (figure load). Label: REAL
   - Rewrite: set the period once, "These figures cover the six months to November 2026", and drop the later stamps. Keep the 638 billion, the 143 dollars, the 19 cents and 1.73, and the profit. Leave the 39.7 billion and the 134.9 billion to the cards: "The building took far more cash than the business brought in, so investors had to put in the rest."  If that last clause is used, check it against c173 and c286; "so investors put in more" is the safer form.

3. "Its finance chief said new ones replaced most of their value by the end of November, and the rest in early December, too late for the 638 billion."
   - Problem: five sentences of order-pile accounting that a listener cannot follow. "Part of it" has no clear owner (the pile, or the fall?), "new ones" and "their" point back to "some contracts", and "certain places" is vague. The paragraph never says what it means for the wall question.
   - Flaw: M2, F20, R16. Label: REAL
   - Rewrite: "Even so, the pile shrank, from 664 billion to 638 billion. Some orders had turned into sales, and Oracle dropped some contracts because of a new US rule on who can use advanced computing. Oracle says other customers have since replaced the value of those contracts. But it shows that a signed order can leave the pile."

4. "Ellison put the blame on how the company was run."
   - Problem: it contradicts the hook, where he says "I" drove the company into the wall. Here he seems to blame his managers. The saved Network World report says he "also took blame". The chapter called The Wall never returns to the wall line, so the hook's best quote gets no payoff.
   - Flaw: N1, C (self-contradiction). Label: REAL
   - Rewrite: "Ellison has said that he was the one who drove the company into that wall. What had gone wrong, he said, was how it was run. 'We were having serious management problems all over the place.'"

5. "By a reporter's account of that 2007 conference, Ellison said his finance chief had told him the company was teetering on bankruptcy."
   - Problem: this is the title's "near bankruptcy" and the low point of the story, and it arrives as a report of a talk about a remark, alone in its paragraph. The attribution swallows the moment.
   - Flaw: F27, F28. Label: REAL
   - Rewrite: "It got so close that Ellison's own finance chief told him the company was teetering on bankruptcy. That's how one reporter heard him tell it, at that 2007 conference."

6. "Ellison's company is making money now, with a profit of 9.7 billion dollars in the six months to November 2026."
   - Problem: two minutes earlier the listener heard that Oracle spends 143 dollars for every 100 it sells and that building took 29.8 billion more than came in. Now it has a profit for the same six months. For a viewer with no finance background that is a contradiction, and nothing explains it. The final answer ("this time it's making money") rests on it.
   - Flaw: NEW (profit and cash left unexplained), R4, R15. Label: REAL
   - Rewrite: add "It can make a profit and still run short of cash, because the cost of a building is counted against profit bit by bit over the years, while the money goes out now." Needs a claims row from the 10-K's note on depreciation.

7. "By 30 November 2026, Oracle had signed 263 billion dollars of leases that hadn't started yet, nearly all for data centres."
   - Problem: for six chapters Oracle "builds" the data centres and rents out computing power. Now it is suddenly a tenant, and nobody has said so. A listener may well take these leases as rent coming in. The rented building comes before the fact it explains.
   - Flaw: M12, M19, NEW. Label: REAL
   - Rewrite: before "Think of a man", add "Oracle doesn't only build. It also rents data centres from others, for years at a time." Then: "By 30 November 2026, it had signed up to pay 263 billion dollars of rent on leases that hadn't started yet, nearly all for data centres."

8. "So an average year of the partnership is about three times its customer's sales pace."
   - Problem: this is the most important sum in the film, and it is said in abstract nouns. "Its customer's" points at the partnership, not at Oracle. The listener has to work out why it is a danger.
   - Flaw: M2, R16. Label: REAL
   - Rewrite: "So one average year of this partnership is about three times what OpenAI was selling in a year, at that pace. That's why we call it a bet."

9. "Before his wife divorced him, he told the graduates, "she told me I lacked ambition.""
   - Problem: by ear, he told the graduates something before his wife divorced him.
   - Flaw: M11, M15. Label: REAL
   - Rewrite: "His marriage didn't last either. His wife divorced him, and before she did, as he told those same graduates, "she told me I lacked ambition.""

10. "On the costliest new ones, it pays 8 dollars and 65 cents a year for every 100 borrowed."
   - Problem: no meaning beside it. Is that a lot? Compared with what? It ends the paragraph on an unexplained figure.
   - Flaw: R16. Label: REAL
   - Rewrite: use the ledger's own sum instead (c175, c176): "By our sum, the interest on what it owes came to about 16 million dollars a day." Keep the 8.65 percent on the board.

11. "That summer, renting out computing power brought in 138 million dollars of sales in three months, out of Oracle's 8.6 billion."
   - Problem: the figure closes the paragraph with no plain meaning, though it is the starting point of the whole bet.
   - Flaw: R16. Label: REAL
   - Rewrite: add "So the business he is betting on today was then less than 2 cents of every dollar Oracle sold." (c269's note gives 1.6 percent.)

12. "Almost a third of that profit was later taken back out, along with sales that Ellison's company had already counted."
   - Problem: Oracle becomes "Ellison's company" in the middle of a paragraph about Oracle, so it can be heard as a second firm. "Ellison's Oracle" and "Ellison's company" recur in the promise, chapters 3, 5 and 6, and sound like a name dropped in on purpose.
   - Flaw: M16. Label: cosmetic
   - Rewrite: "...along with sales it had already counted." Keep one "Larry Ellison's Oracle", in the hook.

13. "Ellison gave his own verdict to Forbes in 1991, and it was that you pay a price for growing too rapidly."
   - Problem: his best short line, turned into a clumsy paraphrase ("and it was that").
   - Flaw: F12. Label: cosmetic
   - Rewrite: "In 1991, Ellison gave Forbes his own verdict. "You pay a price for growing too rapidly.""

14. "The SEC alleged no fraud, Oracle said, and Oracle settled without admitting any wrongdoing."
   - Problem: the settling is told twice in two sentences, and chapter 3 ends on legal tidying after its rescue, with no pull into chapter 4.
   - Flaw: M10, F5. Label: cosmetic
   - Rewrite: "In 1993, Oracle settled with the SEC, the US markets regulator, without admitting any wrongdoing. The SEC had alleged that weak accounting controls made its reports inaccurate, though not, Oracle said, that there was any fraud."

15. "In 2008, he had called the talk of the cloud gibberish. Now he was putting his name to Oracle's own cloud, and to its part in the race."
   - Problem: chapter 4 already said he stopped fighting the word by 2012, so the contrast reopens a settled point. "Putting his name to" also repeats the chapter's first line.
   - Flaw: M13, F5. Label: cosmetic
   - Rewrite: "Seventeen years after he called the talk of the cloud gibberish, his own company's cloud was at the centre of his plans." If "centre of his plans" is felt to go too far, cut both sentences and leave the contrast to the card.

16. "They were about 1 billion dollars in the year to May 1991."
   - Problem: the story has reached 2014, then steps back to 1991, runs to 2021, and starts again in June 2024. The jump is marked, but it is a second walk through the same years.
   - Flaw: M14. Label: cosmetic
   - Rewrite: "To see what coming late had cost, we pulled Oracle's yearly sales out of its filings. From about 1 billion dollars in the year of the wall, they had grown to 37.8 billion by the year to May 2017. But the next four years added only 7 percent." Keep the closing "our reading" line as it is, and say "might have cost".

17. "And OpenAI's papers for selling its shares, once public, could show the real terms of the deal."
   - Problem: nobody has told the listener that OpenAI has filed anything.
   - Flaw: M12. Label: cosmetic
   - Rewrite: "And OpenAI has filed papers, still confidential, to sell its shares. Once they're public, they could show the real terms of the deal."

18. "In September 2026, about 36 of every 100 of his Oracle shares were pledged as security for his personal loans."
   - Problem: it doesn't say why that worries shareholders.
   - Flaw: R16. Label: cosmetic
   - Rewrite: add "That means a lender could take them if those loans went unpaid." Needs a source or a plain "in general".

19. "In 1991, Ellison had talked about the price of growing too rapidly, and here is what growing costs his company now."
   - Problem: the second half is an announcer's cue.
   - Flaw: F2. Label: cosmetic
   - Rewrite: "In 1991, Ellison had talked about the price of growing too rapidly, and this time the price is far bigger."

20. "Much of what Oracle sells is still support for software its customers already have."
   - Problem: it is 19.8 of 67.4 billion dollars, about 29 percent. "Much of" is loose.
   - Flaw: F20. Label: safe-but-noted
   - Rewrite: "The biggest single thing Oracle sells is still support for software its customers already have."

21. "Like any ongoing adventure, I have no idea how it ends," he said.
   - Problem: his sentence goes on, "but I know it will, for me", about his own life. The script keeps the year and the setting, so it is fair, but the cut changes the mood a little.
   - Flaw: N17. Label: safe-but-noted
   - Rewrite: none needed. Keep the dots on the card.

22. "Spread evenly, by our sum, that's nearly as much in a year as everything Oracle sold in the year to May 2026."
   - Problem: "in a year ... in the year" makes the comparison slower to hear than it should be in the first ten seconds.
   - Flaw: F5. Label: safe-but-noted
   - Rewrite: "Spread evenly, by our sum, each year of that is nearly as much as everything Oracle sold in the year to May 2026."

**Sweep, class by class.**
A: no fragments, no fake suspense, no stock AI words, one self-answered question (allowed). The tool shows sentence-length variation at 0.42 (passes), a flat run of 5 (at the flag), distinct first words at 0.39 (under 0.6) and 16 spoken sentences over 25 words.
B: findings 3, 7, 8, 9, 12, 14 to 17.
C: finding 4 is the only self-contradiction. The tool's "month without a year" hits all have their year close by.

**fact_diff.** Each number and quote it lists as new matches its row: 8.65 percent said as 8 dollars and 65 cents per 100 (c174), the 638 billion (c142), Stargate (c120, c121), three times (c132), "too late for the 638 billion" (c267). The press credits cut from the voice (CRN, InformationWeek, TechCrunch) are on the cards. OpenAI has 0 hits in the saved 10-Q of 15 December 2026, as the script says.

Findings: 22
REAL: 11

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 84 | "drove the company into a brick wall at 150 miles per hour": number, failure and question in under two minutes of nothing wasted; the sum in line 2 is slow to hear |
| 2 | Story engine | 75 | "That July, OpenAI and Oracle made the agreement": chapters 1 to 4 turn well, but he is absent from the bet itself and chapters 6 and 7 stack figures |
| 3 | Ear fit | 72 | "Its finance chief said new ones replaced most of their value by the end of November": pronouns, date stamps and long sentences pile up in the second half |
| 4 | AI-pattern load | 87 | "What he could do was write programs.": plain and human; one announcer's cue and one repeated flourish |
| 5 | Specificity | 88 | "Oracle owed 19 cents for every dollar it sold in a year": named people, dated figures, sums said aloud; "certain places" is the exception |
| 6 | Ending | 82 | "Of course, the other possibility is you're crazy.": a planted callback and a clear answer; the recap is long and the last quote runs straight into the disclaimer |
| 7 | Fact integrity | PASS | every quote and main figure checked matches its saved source or claims row |

Mean of 1 to 6: 488 / 6 = 81.

**Verdict.** The first half is a story worth staying for, but the bet happens without its main character and the last third turns into a results call, so it is not ready to voice. Send chapters 5, 6 and 7 back for a draft-level fix (findings 1, 2, 3, 6, 7, 8), and the rest for a line edit.

## Handoff (cold-reviewer to scriptwriter)
- **Done:** full cold review of draft 9; this file only.
- **Checks run:** read the attached ai_tells and fact_diff outputs; compared quotes and main sums with the saved sources. No command was run (no shell).
- **Open doubts:** finding 2's shorter cash line and finding 15's rewrite must be checked against their rows; findings 6 and 18 need a source row.
- **For the next stage:** fix 1, 2 and 3 first. They are mostly cuts, so the script should get shorter.
- **Definition of done met:** yes; every REAL finding has a rewrite. The script itself is below 85.

Suggestion: have the precheck count spoken figures and date stamps per chapter against the three-figures-a-chapter guide in AGENT_STANDARDS, and warn when a chapter runs past it; that would have caught finding 2 before a review round.
