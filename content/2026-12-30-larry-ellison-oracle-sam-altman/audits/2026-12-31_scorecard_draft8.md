Script sha: 29e7697a6058
Claims sha: 83c81880a3e1
Revision: 757620d4
Claims blob: 017d4684a23b62dd529c8790e901669e1f632022
Spoken sha: d5c612f2130c
Screen sha: none
Scope: full

# Cold review, draft 8, round 3

Read from the frozen copy, with the attached ai_tells and fact_diff outputs. No earlier review was read. `channel/STYLE_V7_CHECKLISTS.md`, named on my card, is not in this work copy; the brief does not name it, so the review went ahead without it.

## Findings

**The story (R27).**
Told through the person? Yes: his dated words carry the doctor, the experts, the firings, "gibberish" and the fear of failure, each with a stake and an outcome. It thins from the signed orders to the pledged shares, where Oracle does almost everything and he is silent.
Would I retell it? Yes: he asks people he had worked with for a decade to leave, and says that if he couldn't make that decision, "then I had to go."

1. "Every quarter, Oracle says, part of that pile turns into sales. And a US rule of November 2026 restricts some advanced computing services for customers based in certain places, and Oracle took some contracts out because of it. Its finance chief said most of their value was replaced within those three months, and the rest in early December."
   - Problem: the listener has just heard 42 billion signed and the pile still down 26 billion, then hears that what left was mostly replaced. The explanation seems to cancel the fall it explains. The two reasons are not presented as reasons, "And... and" chains the rule on, and "Its" follows a rule and a company.
   - Flaw: M4, F12. Label: REAL.
   - Rewrite: "Part of the pile turned into sales, as Oracle says happens every quarter. Oracle also took some contracts out, because a US rule of November 2026 restricts some advanced computing services for customers based in certain places. Oracle's finance chief said most of those contracts' value was replaced by the end of November, and the rest in early December, too late to count in the 638."

2. "In the year to May 2026, no single customer, OpenAI included, made up a tenth of its sales."
   - Problem: offered as an "answer" to the risk that OpenAI can't pay, but it looks back at a year before most of the orders become sales. The chips answer gets its limit said aloud; this one doesn't, so it reassures more than it should.
   - Flaw: M4. Label: REAL.
   - Rewrite: keep the sentence, then add "But that looks back, and most of the signed orders haven't become sales yet." (c143 supports it.)

3. "By the year to May 2017, they had grown to 37.8 billion. Then growth all but stopped, and four years later, sales were only 7 percent higher."
   - Problem: "Then" dates the start of the stall to 2017. The data pull behind it (research/data/edgar_ORCL.csv, rows c241, c242, c244) starts in 2017, and the chart note says 1995 to 2016 is a gap. The figures match the ledger; when the stall began is not shown.
   - Flaw: NEW (a turning point placed where our data begins; near N18). Label: REAL.
   - Rewrite: "By the year to May 2017, they had reached 37.8 billion. But over the next four years, they grew only 7 percent in all."

4. "By its own count, OpenAI ended 2025 selling at a pace of more than 20 billion dollars a year, about a third of our figure."
   - Problem: this is the heart of the danger, and its meaning is only on the card. "Our figure" sends the listener back a sentence, and the line stops before saying why it matters.
   - Flaw: F28, R16. Label: REAL.
   - Rewrite: "By its own count, OpenAI ended 2025 selling at a pace of more than 20 billion dollars a year. So an average year of this partnership is about three times what its customer was selling in a year."

5. "On that day's call, by an outside transcript, its chief executive named OpenAI among the customers it had signed, but gave no figure for OpenAI's part of the jump."
   - Problem: "we don't know OpenAI's share or terms" is told here, in the promise ("The terms aren't public"), in the whole paragraph from "The 300 billion is announced, but it isn't in the Oracle filings we searched", in "Oracle doesn't say which lease is for whom", and at the end. The two passages in chapter 5 stall it just as the bet should build.
   - Flaw: M10. Label: REAL.
   - Rewrite: here, "On that day's call, its chief executive named OpenAI among the customers it had signed." Leave "by an outside transcript" and the missing figure to the card, and let the later paragraph make the point once.

6. "In September 2008, as InformationWeek transcribed it, Ellison said what he made of all the talk."
   - Problem: the voice stops to credit someone again and again: "By his own account", "reporters heard him", "By a reporter's account", "as InformationWeek transcribed it", "TechCrunch reported", "by an outside transcript", "By its own count", "as CRN reported it", "Oracle says" twice, "by our sum" three times, plus "our figure", "our reading" and "the word is ours". It sounds like footnotes read aloud.
   - Flaw: F27. Label: REAL.
   - Rewrite: "In September 2008, Ellison said what he made of all the talk." Move the InformationWeek, TechCrunch and CRN credits to the cards that already carry them. Keep "a reporter's account" for the bankruptcy line, where it matters, and "by our sum" once or twice.

7. "That sum covers all 134.9 billion dollars Oracle had borrowed, though, not the cost of one deal, and Oracle already owed well over half that much before OpenAI used its computers."
   - Problem: 31 words with "though" and "not" wedged in the middle, a new large figure and a new comparison, straight after the nine-times sum. By ear it can't be held.
   - Flaw: F10, F13. Label: REAL.
   - Rewrite: "That isn't the cost of one deal, though. It covers everything Oracle had borrowed, 134.9 billion dollars, and well over half that much was already there before OpenAI used its computers."

8. "The dearest of those new bonds cost it 8.65 percent a year."
   - Problem: the paragraph ends on a rate with no meaning. A viewer without a finance background can't tell what it costs, and "dearest" can be heard as "best loved".
   - Flaw: R16, M15. Label: REAL.
   - Rewrite: "On the most expensive of those new bonds, it pays 8.65 percent, so 8 dollars and 65 cents a year for every 100 it borrowed."

9. "That's more than everything it sold."
   - Problem: "143 dollars for every 100 dollars of sales" already says so, and "That's" points at 143 dollars.
   - Flaw: M10, M2. Label: cosmetic.
   - Rewrite: cut it, or "So the building cost more than everything Oracle sold."

10. "In 2008, he had called the talk of the cloud gibberish. Now he was putting his name to Oracle's own cloud, and to its part in the race."
   - Problem: chapter 4 settled this ("by 2012 he had stopped fighting the word"), so the 2025 turn is thirteen years late.
   - Flaw: M13. Label: safe-but-noted.
   - Rewrite: "The man who had once called the talk of the cloud gibberish now had Oracle's own cloud at the centre of its plans." If the plans can't be sourced that way, keep the present second sentence and change only the first: "He had long since made his peace with the word cloud."

11. "Years later, Ellison could say, "And in fact we did.""
   - Problem: the quote arrives before the fact it confirms, and as a stub it says little alone.
   - Flaw: F24. Label: cosmetic.
   - Rewrite: "Oracle brought out its database in June 1979, and IBM's first one didn't follow until February 1982. "And in fact we did," Ellison said years later, of beating IBM to market."

12. "We call building for that customer a bet, and the word is ours."
   - Problem: a lawyer's sentence at the chapter's peak; the card already says it.
   - Flaw: NEW (disclaimer in the voice). Label: cosmetic.
   - Rewrite: "That's why we call it a bet."

13. "On 22 September 2025, Oracle named two new chief executives, and Ellison stayed on as chairman and technology chief."
   - Problem: from January to September 2025 most paragraphs open on a date, so the chapter leans towards a timeline.
   - Flaw: F12. Label: cosmetic.
   - Rewrite: "Two weeks after that jump in orders, Oracle named two new chief executives, and Ellison stayed on as chairman and technology chief." The full date stays on the card.

14. "We haven't found Ellison saying why, in his eighties, he would build on this scale, or what happens if a customer can't pay."
   - Problem: the last chapter ends on "a growing bill to pay", and this one opens on what we failed to find; the bill waits two paragraphs.
   - Flaw: M19. Label: cosmetic.
   - Rewrite: "Before we get to that bill, there's a question we couldn't answer. We haven't found Ellison saying why, in his eighties, he would build on this scale, or what happens if a customer can't pay."

15. "In September 2026, about 36 of every 100 of his Oracle shares were pledged as security for his personal loans."
   - Problem: the stake is named, but not what a pledge could cost him.
   - Flaw: R16. Label: safe-but-noted.
   - Rewrite: add "So if he couldn't repay, his lenders could have a claim on them." The fact-checker should confirm the wording.

16. "Every figure here comes from a source named on screen, or is our own sum. This video is for education only, not investment advice. Do you think Oracle will get paid in time?"
   - Problem: the planted line "I have no idea how it ends" is the natural landing, and the notices sit on top of it. "In time" for what is left open.
   - Flaw: F9. Label: cosmetic.
   - Rewrite: put the two notices first, then the quote, then "Do you think Oracle will get paid before its own bills come due?"

Findings: 16
REAL: 8

**Part 1 sweep, class by class** (numbers in brackets are the findings above)
- A, spoken style. F1, F2, F3, F6, F7, F11, F16, F17, F19, F21, F23, F25, F26, F29, F30: none. The two FILLER hits sit inside Ellison's own quotes. F5: "experts", "leases", "failure" and "cents" repeat by need. F8: the listed triplets are plain content. F10, F13: 18 sentences over 25 words; (7) is the one that fails by ear. F12: (1), (13). F14: CV 0.42 passes; distinct first words 0.39 is low. F15: one, the title question answered in the payoff, allowed. F18: four hits, all ordinary clauses. F20: "The experts" is Ellison's own phrase, answered by his quote. F22: repeats are the planted question and fixed terms. F24: (11). F27: (6). F28: (4).
- B, meaning. M1, M3, M5 to M9, M11, M12, M14, M16 to M18, M20 to M22: none. M2: (9). M4: (1), (2). M10: (5), (9). M13: (10). M15: (8). M19: (14). M14 checked at "Then, in 1986": the speech itself says "Then we went public" straight after the hurricane, so the order is his.
- C, facts. N1 to N17, N19, N20: none found. N18: (3), near miss. Months without a year in the ai_tells list all have their year in the same passage.
- fact_diff: the changed figures, dates and quotes agree with their Sources lines. The Jacobs quote is now longer and matches c60; "8.6 billion" matches c269.

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 90 | "Spread evenly, by our sum, that's nearly as much in a year as everything Oracle sold in the year to May 2026." |
| 2 | Story engine | 82 | Up: "And if I couldn't make that decision, then I had to go." Down: "The 300 billion is announced, but it isn't in the Oracle filings we searched." |
| 3 | Ear fit | 79 | "That sum covers all 134.9 billion dollars Oracle had borrowed, though, not the cost of one deal, and Oracle already owed well over half that much..." |
| 4 | AI-pattern load | 84 | "In September 2008, as InformationWeek transcribed it, Ellison said what he made of all the talk." |
| 5 | Specificity | 91 | "At the end of May 1991, with Ellison as chief executive, Oracle owed 19 cents for every dollar it sold in a year." |
| 6 | Ending | 84 | "Like any ongoing adventure, I have no idea how it ends," followed by two notices |
| 7 | Fact integrity | PASS | No spoken figure, name, date or quote I compared with its Sources line differs from it; finding 3 is about the word "Then", not a figure. |

Mean of 1 to 6: (90 + 82 + 79 + 84 + 91 + 84) / 6 = 85.0

Score: 85/100
Fact integrity: PASS

The script reaches the pass mark with nothing to spare, on a strong hook, a real founder story in chapters 1 to 3 and a payoff that answers its question. Eight REAL findings, nearly all in chapters 5 to 7, should go back to the scriptwriter for a line edit before voicing; no outline change is needed.

Stage: gate 4, cold review, draft 8, round 3
Done: full sweep of A, B and C, scored read, Sources and ledger rows compared for the main claims
Result: 85/100, fact integrity PASS, 16 findings, 8 REAL
Open: findings 1 to 8; the wording of 10 and 15 needs a source check if used
Next: scriptwriter, line edit of chapters 4 to 7, then fact_diff
Suggestion: have the precheck warn when a spoken "then", "stopped" or "began" sits on the first year of a data series, because the turn may only be where our data starts.
