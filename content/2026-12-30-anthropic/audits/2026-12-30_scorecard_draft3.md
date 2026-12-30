Script sha: 234881e3d5a4
Claims sha: f739e2bc2cd1
Revision: 75a76abf
Claims blob: 0d7dc7a21d6581138706a1047ce4293dc8f6a6c1
Spoken sha: 125f93be82ad
Screen sha: 7cd75fa53645
Scope: full

# Cold review: Where Does Anthropic's $17 Billion Go?, draft 3 (30 Dec 2026)

Score: 84/100
Fact integrity: PASS

Notes on this review:
- The reviewer is a Claude model, made by Anthropic, the company this film is about. Weigh the points on fairness (17, 18) with that in mind.
- No earlier scorecard was opened. The attached fact_diff output does show sentences from the previous draft, so this was not a fully blind read.
- `python3 scripts/rules.py` was not run: this run has no shell. RULES R1-R16 and R27, SCRIPT_FLAWS, STORY_STANDARD and the prompt were read directly.
- The caller's message said round 2, the brief says round 3. The brief was followed.

## Findings

**The story (R27).** Told through the person? Mostly yes: his dated words sit at the bankruptcy line, the Senate, the two podcasts, the staff note and the Hegseth meeting. Chapter 5 is the gap (finding 4). Would I retell it? Yes: under oath in 2023 he says Google's money "came with a commitment to spend on the cloud", and that string is now worth at least 121 billion.

### REAL

1. "Anthropic had told the regulator that, up to June 2026, its two main computer suppliers bought too little from it to matter, though another cloud company was a meaningful customer. And of Anthropic, the analyst Joey Brookhart told the news site TechCrunch that "Amazon doesn't need to prop them up anymore"."
   - Problem: it answers a charge nobody has made aloud. The line before is about pensioners left with the bill. That the suppliers' own money might be creating the sales is never said, so both facts float. "And of Anthropic, the analyst" is also not how anyone talks.
   - Flaw: M13, F9. Label: REAL
   - Rewrite: "There's another worry, that the sales are just the suppliers' own money coming back round. Anthropic had told the regulator that, up to June 2026, its two main computer suppliers bought too little from it to matter, though another cloud company was a meaningful customer. And the analyst Joey Brookhart told the news site TechCrunch that "Amazon doesn't need to prop them up anymore"." (The worry needs a Sources row; c220, already on screen in the paragraph before, is the nearest.)

2. "By the company's own estimate, 5 to 7 percent of sales came from customers who were breaking its rules." / "Claude itself could drive them away."
   - Problem: "them" lands on the rule-breakers, so it says Claude could drive the cheats away. The percentage also has no meaning beside it. The filing gives one: it cuts such customers off, expects their share to fall, and calls the effect on sales uncertain (424B4, the paragraph holding c54).
   - Flaw: M2, M12, R16. Label: REAL
   - Rewrite: "By the company's own estimate, 5 to 7 percent of sales came from customers who were breaking its rules, and it expects that share to shrink as it catches them. Claude's own behaviour could cost it customers too." (Add the filing's sentence to c54.)

3. "Two things are still unknown, whether the customers will keep paying, and how much of the computer money each of those companies gets. Anthropic doesn't say."
   - Problem: the script has just said Google is promised at least 121 billion and Amazon at least 110 billion, so to a listener this contradicts it. What is missing is what each has been paid so far. "Doesn't say" also attaches to whether customers will keep paying.
   - Flaw: N1. Label: REAL
   - Rewrite: "Two things are still unknown. One is whether the customers will keep paying. The other is how much each of those companies has actually been paid so far, because Anthropic only tells us what it has promised." (Check against the filing that no paid-to-date split is given; I found none in a keyword search, not a full read.)

4. "Amodei had told Jamie Dimon, the head of JPMorgan, why Anthropic was selling shares, six days before trading began. The biggest reason "goes back to these compute bets", the news site Dealroom reported."
   - Problem, three parts. (a) It can be heard as "selling shares six days before trading began". (b) This is his reason for listing the company, and the fragment doesn't explain it. The saved source does. (c) The chapter is called Listing day, but the day never happens: it runs November 2026, 13 November, June 2025, April 2026, the listing, January 2026, end of September 2026, with no scene and nothing at stake.
   - Flaw: M6, M14, R27. Label: REAL
   - Rewrite: "Six days before trading began, Jamie Dimon, the head of JPMorgan, asked Amodei why he was listing now. The biggest reason, Amodei said, "goes back to these compute bets". The news site Dealroom reported his explanation too, "the more cash we have on hand, the more buffer we have"." Put this straight after "It comes from the side door", then the sum raised, then the paper loss. His words at the opening bell that day are also in research/sources (TechCrunch, 19 Nov 2026) if a listing-day scene is wanted.

5. "Anthropic doesn't publish the stores' fee, so we set the rise in its fees to partners against the sales that went through those stores. By our sum, they kept about a third of each dollar sold there in the first nine months of 2026, roughly double the year before. The total may include other partners, so the clouds' own share could be lower."
   - Problem: a listener can't see why a rise gives a share, and the paragraph ends on a caveat without saying why a third matters.
   - Flaw: M4, R16. Label: REAL
   - Rewrite: "Anthropic doesn't publish the stores' fee, so we worked it out from how much its fees to partners grew. By our sum, about a third of each dollar sold through those stores never reached Anthropic in the first nine months of 2026, roughly double the year before. Some of that may have gone to other partners. So the investor at the side door is also taking a cut at the counter."

6. "...by the company's own accounts, he and his sister Daniela are the two who decide where its money goes. Anthropic signed. Its leases that hadn't started yet came to about 50 billion dollars at the end of 2025. Nine months later, they came to about 451 billion..."
   - Problem: the film's central decision is its foggiest moment. Signed what? Leases on what? The ninefold jump, which is the point, is never said. "By the company's own accounts" is heard as "by all accounts".
   - Flaw: M12, M15, R15, R16. Label: REAL
   - Rewrite: ""We have to decide how much compute to buy," Amodei had said, and the prospectus names him and his sister Daniela as the two who decide where the money goes. Anthropic signed lease after lease for computers. At the end of 2025, the ones that hadn't started yet came to about 50 billion dollars. Nine months later they came to about 451 billion, nine times as much, and half of everything on the receipt." (451.2 / 50.2 = 9.0; it needs an own-sum row. Check that "for computers" fits c206.)

7. "Its day-to-day business brought in 6.6 billion dollars of real cash."
   - Problem: "brought in" sounds like takings, but this is what was left after the day-to-day bills. The period is not said, and it follows a 104 billion loss with no word on what it means.
   - Flaw: F30, R16. Label: REAL
   - Rewrite: "Over the same nine months, after paying its day-to-day bills, the business was left with 6.6 billion dollars of real cash. So most of that loss was never money going out of the door."

8. "It had been using it since 2024, through its contractors." / "It named Anthropic a supply-chain risk..." / "...an appeals court ruled 2 to 1 against it, and Anthropic has asked it to hear the case again."
   - Problem: three unclear "it"s in one passage. The first line has two in five words, the second could be the court, and the third changes from Anthropic to the court mid-sentence.
   - Flaw: M2. Label: REAL
   - Rewrite: "The military had been using Claude since 2024, through its contractors." / "The department named Anthropic a supply-chain risk..." / "...an appeals court ruled 2 to 1 against Anthropic, which has asked for the case to be heard again."

9. "How much have they been promised?" then "To hear Amodei tell it, he's the careful one."
   - Problem: the chapter 3 question is dropped. Chapter 4 opens on his character and the receipt comes four paragraphs later. Amazon's share had already been given about a minute before.
   - Flaw: M19, M13. Label: REAL
   - Rewrite: end chapter 3 with "So how did the promises get this big?" and open chapter 4 with "It comes down to a bet, and to hear Amodei tell it, he's the careful one."

### Cosmetic

10. "Sales were 4.7 billion dollars that quarter and 11.6 billion the next."
    - Problem: "that quarter" follows a paragraph that has reached the court rulings, and the size of the jump is left to the listener.
    - Flaw: M12, R16. Label: cosmetic
    - Rewrite: "Sales in the first three months of 2026 were 4.7 billion dollars, and in the next three they more than doubled, to 11.6 billion."

11. "Amodei had told Jamie Dimon..." / "Amodei had written in January 2026..." / "Amodei had told the American network CBS..." / "Anthropic had told the regulator..." / "Amodei had half answered that..."
    - Problem: the "had told, had written" step back becomes a habit, and each one sends the listener backwards.
    - Flaw: NEW (pluperfect habit), near M14. Label: cosmetic
    - Rewrite: use the plain past with the date first, as in "In January 2026, Amodei wrote..."

12. "One of its backers came up in the US Senate."
    - Problem: can be heard as the backer turning up there.
    - Flaw: M15. Label: cosmetic
    - Rewrite: "The answer came out in the US Senate."

13. "In that Senate room in 2023, the string on Google's money led to the back door, and it still does."
    - Problem: the payoff made the same callback a minute earlier.
    - Flaw: M10. Label: cosmetic
    - Rewrite: keep the close and shorten the payoff to "Amodei half answered that in the Senate in July 2023. Google's reported 300 million dollars came with a promise to spend some of it back." ("Some of it back" goes beyond his words, so keep his quote if in doubt.)

14. "The first bills are close, with about 71 billion dollars due in the 12 months from 30 September 2026."
    - Problem: by upload, that 12-month period is already three months old, so "close" is stale.
    - Flaw: N10. Label: cosmetic
    - Rewrite: "The first bills are already falling due, about 71 billion dollars of them in the 12 months from 30 September 2026."

15. "So let's read the receipt." / "SpaceX, the rocket company, gets paid for computing too."
    - Problem: the receipt is promised, then one amount is spoken. The SpaceX line says almost nothing.
    - Flaw: F28. Label: cosmetic
    - Rewrite: "SpaceX, the rocket company, could be paid up to about 120 billion for computing." (c91)

16. "by our sum" (four times), "on our reading", "in our view", "Here is our reading".
    - Problem: attribution tic.
    - Flaw: F27. Label: cosmetic
    - Rewrite: keep it on the main sums and the payoff, and drop it from "By our sum, that makes about 68 billion", which is spoken arithmetic.

### Safe-but-noted

17. "One critic, Matt Scherer, argues that the promises Anthropic can't cancel are "effectively debts in a legal and practical sense"."
    - Problem: the other side (the accounts treat these as commitments, not debt) is on screen in the hook only.
    - Flaw: R5. Label: safe-but-noted
    - Rewrite: add "The accounts call them commitments, not debt."

18. "...after a judge wrote that it had downloaded over seven million pirated copies of books. The company disputes any wrongdoing."
    - Problem: accurate and answered. The same order's finding that the training itself was fair use is on screen only (c303).
    - Flaw: R5. Label: safe-but-noted
    - Rewrite: none needed if the card holds long enough to read.

19. "...roughly double the year before."
    - Problem: the filing says selling costs fell from 22 to 14 percent of sales during 2026, partly through changed partner terms, so the latest cut may be lower. That is small print only.
    - Flaw: N14. Label: safe-but-noted
    - Rewrite: keep the period in the sentence, as now, and keep the small print readable.

20. "Anthropic disputes the claims, and they remain unproven."
    - Problem: true for all of them, but the Sources line cites only the reply to the four states (c221). The filing's legal note (pages F-61 and F-62) covers the publishers, Reddit and the subscribers.
    - Flaw: N15. Label: safe-but-noted
    - Rewrite: add the F-61 and F-62 rows to that Sources line.

21. fact_diff lists 34 on-screen cards in SCENES.yaml holding words this draft no longer says.
    - Problem: outside a spoken-text score, but they may no longer match the voice.
    - Flaw: P6. Label: safe-but-noted
    - Rewrite: re-plan the cards from the final lines, before any picture work.

Findings: 21
REAL: 9

**Sweep results with nothing to report.**
- Section A: no fragments (F1), announcer cues (F2), list after a colon (F6), fake suspense (F16), mic-drop habit (F17), outlook cliches (F21) or AI vocabulary (F23). One self-answered question (F15), within the limit. SAME FACT TWICE (F29) is empty and I found none by eye. Triplets are real lists, not flourishes. Rhythm CV is 0.47, with one flat run of five.
- Section B: the hook, chapter 1 and chapter 2 join well; the seams are in chapters 3 to 6.
- Section C: I checked the ledger rows and saved excerpts for the main figures and quotes, not every row. All matched, including the filing's own two reasons for the third-quarter loss. The large fact_diff list fits an intended rewrite; I found no surviving number, date or quote that changed its meaning.

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 90 | "So when money goes into Anthropic, who ends up with it?" Concrete number first, question inside about 30 seconds. |
| 2 | Story engine | 78 | "How much have they been promised?" is asked, then dropped for four paragraphs; Listing day has no scene. |
| 3 | Ear fit | 78 | "It had been using it since 2024, through its contractors." |
| 4 | AI-pattern load | 88 | "Google rents out cloud computers." Plain and human; the tics are "had told" and "by our sum". |
| 5 | Specificity | 88 | "Computers took 58 of them, more than everything else put together." |
| 6 | Ending | 82 | "...what would you have asked Amodei next?" lands on the planted room, just after a contradiction and a repeated callback. |
| 7 | Fact integrity | PASS | Main figures and quotes match the ledger and the saved sources. |

Overall: (90 + 78 + 78 + 88 + 88 + 82) / 6 = 84.

Verdict: The hook, the Senate thread and the plain arithmetic are strong, and the facts I checked hold. It falls one point short because the second half loses the listener at its joins and at the film's biggest decision, and nine short fixes should cure that without new research beyond the rows named above.

Send back to: line edit for findings 1, 2, 3, 5, 6, 7, 8 and 9; a small re-order of chapter 5 for finding 4.

## Handoff note (cold-reviewer to scriptwriter)

1. Done: cold review of draft 3, this file only.
2. Checks run: none by me (no shell); read the attached ai_tells and fact_diff outputs, the ledger rows and the saved sources for the main figures and quotes.
3. Open doubts: whether the filing splits what each computer supplier has been paid (finding 3); whether the not-yet-started leases are all for computers (finding 6).
4. For the next stage: findings 1 to 7 add or reword facts, so each needs its ledger row before the fact review.
5. Definition of done met: yes, scorecard filled and every REAL finding has a rewrite.
6. The suggestion is the last line below.

Suggestion: NEW: add an ai_tells list for "it", "them" or "they" in the first five words of a sentence when the sentence before holds two or more possible owners, and a count of "had told / had written / had said" (findings 2, 8 and 11 all passed the current lists).
