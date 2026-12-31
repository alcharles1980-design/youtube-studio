Script sha: 775ce511c986
Claims sha: afe55a415dd3
Revision: 0343db56
Claims blob: 692da08ba76499243e28e46bdab10ae820e9cdfa
Spoken sha: fec1996c631a
Screen sha: none
Scope: full

# Cold review: Larry Ellison, Oracle and OpenAI, draft 6, round 2

What I read: the frozen `script.md` (every spoken paragraph), the two tool outputs named in the brief, `SCRIPT_FLAWS.md`, `STORY_STANDARD.md`, RULES R2, R10, R11, R13, R16 and R27, and the source excerpts behind the main quotes and figures. I did not read earlier reviews, the outline or drafts. Two notes on inputs: I have no shell, so `rules.py` was not run and I read the rule pages instead; `STYLE_V7_CHECKLISTS.md` is not on this branch, so I read the copy in the main checkout.

## Part 1: the sweep, one flaw class at a time

**A. Spoken style**
- F1, F2, F3, F8, F15 to F19, F21, F23, F25: no instance found. The two FILLER hits are inside Ellison's quotes. The one self-answered question is the film's main question, answered in the payoff, and is allowed.
- F5, F22: "In 2016, speaking to a crowd of graduates" / "Back in 2016 ... those graduates" / "In that 2016 speech" (finding 11).
- F9, F12: "His wife divorced him. 'She told me I lacked ambition,' he told the graduates." (finding 5).
- F10, F13: ai_tells counts 18 spoken sentences over 25 words. Most can be followed. The lease sentence cannot (finding 4).
- F14: CV 0.43 passes; the longest flat run (5) and distinct first words (0.39) are both flagged. "In the year to May ..." feeds the second (finding 12).
- F20: "The experts said" is flagged by the tool. It is acceptable, because Ellison's own words say "computer experts" and the next line is his.
- F24: "Even so, its pile of orders shrank, from 664 billion to that 638." (finding 3).
- F27: "by our sum" is spoken three times and "our reading" once. Acceptable.
- F28: the quarter's 10.0 billion for renting out computing power is on a card only, beside a spoken 138 million (finding 9).
- F29: the tool's list is empty and I found no doubled date.

**B. Meaning**
- M2: "And while his company was losing money ..." (finding 7).
- M4, N8: the cause of the 1990-91 crisis is missing (finding 1); the shrinking pile is only half explained (finding 3).
- M6: "to be paid over 15 to 19 years" (finding 4).
- M10: building said three times (finding 8); what is not disclosed, said again and again (finding 6); the 1991 loss said three times (finding 7).
- M12: "to that 638" (finding 3).
- M14: chapter 5 goes from December 2026 back to May 2026 (finding 14).
- M19: chapter 5's opening (finding 10).
- M21: chapters 6 and 7 (finding 13).
- M1, M3, M5, M7 to M9, M11, M13, M15 to M18, M20, M22: no instance found, except that the divorce line also has the M20 fault of a setback told without its lead-up (finding 5).

**C. Facts**
- N9: customers' advance payments placed as if they filled the cash gap (finding 2).
- N17: one quote starts inside its source sentence (finding 15).
- Quotes compared with the held excerpts: the brick wall, stop trying, lacked ambition, 50 people, the hurricane, the experts, serious management problems, no choice, had to go, the number two company, gibberish, under construction in Texas, the most important project, the major part, fear of failure, can't stop working, translated into products, crazy, how it ends. All match.
- Figures compared: 59,324 of equipment and buildings; minus 29,814 of free cash flow; 29,786 of shares plus 9,951 of bonds; 9,924 plus 124,927 of borrowings; profit of 9,718; leases of 263 billion; 15 percent within twelve months; 42 billion of new contracts; the 8.65 percent bonds; 38.2 percent; 413 million shares pledged; no customer at a tenth of sales. All match.
- `fact_diff` compares with draft 3. The changes read as intended and carry Sources lines. The added "though they also eased its loan terms" is supported ("much-relaxed loan covenants").

## Findings

**The story (R27).** Told through the person: yes. Ellison speaks at the turning points in dated words, and the firing scene has a stake, a failure, a decision and an outcome. It thins out in chapters 6 and 7 (finding 13).
**Would I retell it:** yes. The moment is the man who called the cloud "complete gibberish" in 2008 staking his company on it, with "I had to fire people" close behind.

1. "Four years later, in 1990, Oracle's numbers stopped adding up."
   - Problem: the chapter never says why. We hear that profit was taken back out and cash ran short, but not what caused either. The payoff then compares today with a crisis whose cause we were never told. The source gives it: Jacobs's sentence runs on, "a near death experience because of its aggressive accounting", and the script stops before "because".
   - Flaw: M4 / N8. Label: REAL.
   - Rewrite: "Ken Jacobs, an early employee, later said the company had 'a near death experience because of its aggressive accounting', and that it needed cash just to meet payroll." If a row can be made for it, link chapter 2's goal too: Humphries says in the same oral history that growing 100 percent a year pushed people "right up to the edge" of the rules.

2. "In those six months, the building took 29.8 billion dollars more cash than the business brought in." then "Some customers paid in advance, and investors put in 39.7 billion dollars."
   - Problem: the order says that advance payments helped to fill the 29.8 billion gap. In Oracle's cash flow statement, the 11,867 million of customer prepayments is already inside the 29,510 million the business brought in. Without it, the gap would be larger. Each sentence is true; the sequence misleads.
   - Flaw: N9. Label: REAL.
   - Rewrite: "In those six months, even with some customers paying in advance, the building took 29.8 billion dollars more cash than the business brought in. So Oracle went to investors, and they put in 39.7 billion."

3. "Even so, its pile of orders shrank, from 664 billion to that 638."
   - Problem: "that 638" points back to a figure from the previous chapter, which a listener has lost. The reason does not add up by ear either: 42 billion came in and most of the removed contracts were replaced, yet the pile fell by 26 billion. The missing step is that orders also leave the pile when they become sales.
   - Flaw: M12 / M4. Label: REAL.
   - Rewrite: "Even so, its pile of orders shrank in those three months, from 664 billion dollars to 638 billion. Some of that is normal, because orders leave the pile as they turn into sales. But some contracts came out because of a US rule of November 2026, which restricts advanced computing services for customers based in certain places."

4. "That's nearly three times what it expects to sell in its year to May 2027, to be paid over 15 to 19 years, while the partnership OpenAI announced covers five."
   - Problem: three comparisons in one breath, and "to be paid over 15 to 19 years" attaches to the sales. This is the chapter's key contrast, and it is lost.
   - Flaw: F10 / M6. Label: REAL.
   - Rewrite: "That's nearly three times what it expects to sell in its year to May 2027. The leases run for 15 to 19 years, and the partnership OpenAI announced covers only five."

5. "His wife divorced him. 'She told me I lacked ambition,' he told the graduates."
   - Problem: a wife appears for the first time in the sentence that ends the marriage, straight after a drive to California. It lands as a pasted fact, and the irony (this man, no ambition) goes unused.
   - Flaw: F9 / F12. Label: REAL.
   - Rewrite: "He married, but it didn't last. 'She told me I lacked ambition,' he told the graduates, and then she divorced him." The held excerpt does not show when they married, so check the full speech before saying "in California".

6. "... but gave no figure for OpenAI's part of the jump." / "The 300 billion is announced, but it isn't in the Oracle filings we searched." / "... but she didn't say how large a part it is."
   - Problem: chapter 5 makes one point, that Oracle won't say how much is OpenAI's, three times, after the promise has already said that the terms aren't public. It is honest, but it stalls the chapter that should be the most exciting.
   - Flaw: M10. Label: REAL.
   - Rewrite: end the 9 September paragraph at "named OpenAI among the customers it had signed." Then say it once: "Oracle has never said how much of that pile is OpenAI's. The 300 billion isn't in the filings we searched, and in December 2026 its finance chief, Hilary Maxson, would say only that OpenAI is counted in the orders." Scope "never" to what was searched.

7. "And while his company was losing money in the year to May 1991, it made a profit of 9.7 billion dollars in the six months to November 2026."
   - Problem: "his" has nobody to point to in that paragraph, and "while" sounds as if both happened at once. The big good-news turn is buried as an afterthought. The 1991 loss is told in chapter 3 and again in the payoff.
   - Flaw: M2 / M10. Label: REAL.
   - Rewrite: "And there's one big difference from 1991. Oracle is making money now, with a profit of 9.7 billion dollars in the six months to November 2026."

8. "This time, OpenAI is the customer, and Oracle has to build first." / "In that partnership, Ellison's side is to build." / "Oracle builds the data centres ..."
   - Problem: the same fact three times within five sentences, just when the viewer is deciding whether to stay. It returns empty at the end of chapter 5: "And the building for it was up to Ellison's Oracle."
   - Flaw: M10. Label: REAL.
   - Rewrite: open the promise with "The deal works like this. Oracle builds the data centres, great halls of computers, and OpenAI, which Sam Altman runs, is the customer that pays to use them." End chapter 5 on "But every one of those computers has to be bought before anyone can rent it."

9. "That summer, renting out computing power was still small, at 138 million dollars in three months."
   - Problem: to most viewers 138 million is not small. The comparison that makes it small is on the card and is not spoken.
   - Flaw: R16 / F28. Label: REAL.
   - Rewrite: "That summer, renting out computing power brought in 138 million dollars of sales in three months, out of 8.6 billion for the whole company."

10. "Then, in June 2024, Ellison put his name to a statement that began ..."
    - Problem: chapter 5 opens cold, three years after the last date and with no link to the late start in the cloud. Chapter 2 also ends flat, on the share sale.
    - Flaw: M19. Label: cosmetic.
    - Rewrite: "What gave Oracle a second chance was artificial intelligence. In June 2024, Ellison put his name to ..." (mark "second chance" as our reading).

11. "Back in 2016, talking about his first big idea, Ellison gave those graduates a warning." / "In that 2016 speech, Ellison looked back on his own years in Silicon Valley."
    - Problem: the same speech is introduced twice in the last two minutes.
    - Flaw: F5. Label: cosmetic.
    - Rewrite for the close: "Ellison ended his look back at Silicon Valley without an answer either." Check the order of the speech before saying "ended".

12. "In the year to May ..."
    - Problem: about 13 spoken uses, four of them in chapter 4. It is accurate but it becomes a tic.
    - Flaw: F14. Label: cosmetic.
    - Rewrite: where the paragraph has already set the period, say "that year" or "four years later". For example: "By 2017, they had grown to 37.8 billion", with the exact year-end on the card.

13. Chapter 6 from "By 30 November 2026" to chapter 7's "Ellison has his own fortune riding on this."
    - Problem: a long run (roughly 600 words, my estimate) in which only "Oracle" acts. It is within the 900-word limit, but it is where I would drift.
    - Flaw: M21. Label: safe-but-noted.
    - Rewrite: move the pledged-shares paragraph up to follow the 1 dollar 73 result, so that his own stake sits in the middle of the figures.

14. "Oracle's report of December 2026 never mentions OpenAI ..." then "In the year to May 2026, sales from renting out computing power rose 77 percent ..."
    - Problem: the story stands in September 2025, jumps to December 2026, then goes back to May 2026.
    - Flaw: M14. Label: cosmetic.
    - Rewrite: put the 77 percent growth first and the filings point after it.

15. "I had to ask people who I had worked with for a decade to leave. I had to fire people."
    - Problem: the source sentence begins "That means I had to ask people ...". The words and the meaning are unchanged.
    - Flaw: N17. Label: safe-but-noted.
    - Rewrite: none needed.

Findings: 15
REAL: 9

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 88 | "drove the company into a brick wall at 150 miles per hour": a figure, a failure and the question, all quickly. The promise then repeats who builds. |
| 2 | Story engine | 79 | "The man who had made his name by ignoring the experts was now the expert himself." is a true midpoint flip, but the wall has no cause and chapters 5 to 7 lose the man. |
| 3 | Ear fit | 78 | "That's nearly three times what it expects to sell in its year to May 2027, to be paid over 15 to 19 years, while ..." |
| 4 | AI-pattern load | 87 | "But Oracle lived.": plain, with no fake suspense; the uniform sentence openers are the only pattern. |
| 5 | Specificity | 90 | "for every 100 dollars of sales, Oracle spent 143 dollars on equipment and buildings" |
| 6 | Ending | 84 | "On this record, our answer is no.": a direct answer to the planted question; the close then re-introduces the same speech. |

Fact integrity: PASS

Mean of 1 to 6: 506 / 6 = 84.3.

Score: 84/100

**Verdict:** NOT A PASS, one point short of 85, with the facts sound: the hook, the firing scene and the "gibberish" turn are strong, and the ending answers the question it asked. The nine REAL findings are all line edits, and the ones that matter most are the missing cause of the 1990-91 crisis, the customer prepayments placed as if they filled the cash gap, and the repeated "Oracle doesn't say" in chapter 5.

**Send back (line edit):** promise paragraph 1; chapter 1 (the divorce); chapter 3 (the cause); chapter 4 (138 million); chapter 5 (9 September, the filings and the last paragraph); chapter 6 (advance payments, the profit paragraph); chapter 7 (leases, the shrinking pile). Nothing goes back to the outline.

## Handoff: cold-reviewer to scriptwriter (31 Dec 2026)
- **Done:** cold review of draft 6, round 2; this file only.
- **Checks run:** none by me (no shell); I read the attached ai_tells and fact_diff outputs and compared the main quotes and figures with the held excerpts.
- **Open doubts:** the quotes proposed in finding 1 need their own ledger rows; finding 5 needs the full speech for when he married.
- **For the next stage:** finding 2 is about the order of two true sentences, so a fact check of each line alone will not show it.
- **Definition of done met:** yes; every REAL finding has a suggested fix.

Suggestion: have `fact_diff.py` or `contract_check.py` warn when a spoken quote stops just before "because" in its source row, and when a cash item already counted inside operating cash is spoken after the free cash flow gap (NEW; findings 1 and 2).
