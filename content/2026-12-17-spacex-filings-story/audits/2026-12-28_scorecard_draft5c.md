Script sha: d08eee9097fa
Claims sha: ec073bf1ee64
Revision: 54d9b2bc
Claims blob: a52372f991b7d35d0bda710f3479617936c22048
Spoken sha: b8d567f12781
Screen sha: 994e245f526d
Scope: full

# Cold review: SpaceX, told from its own filings, draft 5c, round 10

Score: 87/100
Fact integrity: PASS

I read the frozen script, the two tool outputs, and the claims rows and saved sources behind the riskier lines. I opened no earlier review. I have no command tool, so I did not run `scripts/rules.py`; I read RULES R2, R10, R11 and R13 in part (search extracts) and SCRIPT_FLAWS in full. Paragraph numbers are p0 to p61.

## Findings

### Numbered findings, worst first

1. **p0. REAL. N9 (a money flow said too directly), with N12.**
   - Line: "That was more than the 14.6 billion dollars its customers paid it, so the difference had to come from somewhere else."
   - Problem: the source row (c51) is revenue, not money received. In the first nine months of 2026, unpaid customer bills used up 2.9 billion dollars of cash and upfront payments added 4.9 billion (10-Q cash flow statement), so sales and payments are different amounts. "The difference" also tells the listener the hole is about 5 billion. At p42 the script says "That's the number we started with", explains that cash is not the same as sales or profit, and gives the hole as about 10 billion. An attentive viewer hears two sizes for one gap, and a finance viewer can attack the second sentence of the video.
   - Rewrite: "That was more than its 14.6 billion dollars of sales, so part of the money had to come from somewhere else."
   - The number and the turn stay the same. The picture tag "$14.6 BILLION TAKEN IN" should become "OF SALES" with it.

2. **p49. Cosmetic. F12 / F10 (the longest and flattest passage).**
   - Line: from "Think of data centres full of chips..." to "...as early as 2028".
   - Problem: thirteen sentences carry four separate projects, and the middle is short statements in a row: "Two other plans are less certain. Terafab is a chip project with Tesla and Intel. Texas put its first phase at..."
   - Rewrite of the middle: "Two other plans are less certain. One is Terafab, a chip project with Tesla and Intel, whose first phase Texas put at more than 16.8 billion dollars. Musk called it "the most epic chip-building effort", but SpaceX's own prospectus had warned that it might not succeed."

3. **p46, p48, p49. Cosmetic. F5 / F14 (the same turn three times in four paragraphs).**
   - Lines: "There is work lined up, though, which..." / "Huge plans are riding on it, though." / "The biggest bill, though, is for AI."
   - Problem: the same mid-sentence "though" opens three of chapter 6's five paragraphs, straight after "Profit leaves something out, though" in p41. A voice will give each the same dip.
   - Rewrite: p46 "But there is work lined up, which SpaceX calls its backlog." p48 "Huge plans are riding on it." p49 keeps its "though".

4. **p57. Cosmetic. C (slight mismatch with p37).**
   - Line: "On our reading of the figures, the share sale's cash is paying the difference."
   - Problem: two sentences earlier the new money is "its shares and its bonds", and p37 puts bond money into the same period. The last line then credits the shares alone. It is labelled as our reading, so it is not a false fact.
   - Rewrite: "On our reading of the figures, that new money is paying the difference."

5. **p35. Cosmetic. M11 (tense).**
   - Line: "Days after publishing that prospectus, SpaceX had sold a slice of itself to outside investors."
   - Problem: "had sold" sounds like a flashback, but this is the next event. The prospectus was last mentioned four paragraphs earlier.
   - Rewrite: "Days after publishing its prospectus, SpaceX sold a slice of itself to outside investors."

6. **p39. Cosmetic. F26 / M6 (list item that does not join).**
   - Line: "More people were using Grok. Cursor helped too, an AI coding company it bought in August 2026."
   - Problem: the description hangs off the end, away from the name, and the three reasons arrive as three unlinked statements.
   - Rewrite: "More people were using Grok, and it had bought Cursor, an AI coding company, in August 2026."

7. **p1 to p2. Cosmetic. F9 / M2 (seam).**
   - Lines: "...so the difference had to come from somewhere else." then "Back in March 2006, on a Pacific atoll, its first rocket had failed..." then "Its own filings, with records from NASA..."
   - Problem: a jump of twenty years with no link, and "Its own filings" follows a sentence about a rocket.
   - Rewrite of p2's opening: "SpaceX's own filings, with records from NASA and from the FAA, the US launch regulator, let us follow the money."

8. **p52. Cosmetic. M12 (pointer with a weak anchor).**
   - Line: "Musk himself is on that list too."
   - Problem: no list has been spoken; p51 said only that the filings set out what could go wrong.
   - Rewrite: "Musk himself is one of the risks too." The last sentence of p52 could then read "The prospectus also names its dependence on him as a risk", without "Elsewhere".

9. **p33, p42, p43, p44, p57. Safe-but-noted. F27 (hedges).**
   - Lines: "by our arithmetic" (p33, p42), "as we read it" (p43), "On our reading" (p44), "On our reading of the figures" (p57), and p29.
   - Problem: p42 to p44 have one in each paragraph. Each is honest, and the fact side needs a label. If one goes, cut "by our arithmetic" at p42, where the on-screen stamp already says it.

10. **p26, p40, p42, p50. Safe-but-noted. F22.**
    - Line: "paying its own running costs" and close variants, four times.
    - Problem: it is the script's plain word for operating profit, so the repeat teaches a term. No change needed.

11. **p39. Safe-but-noted. N19.**
    - Line: "though after the first three months, either side may walk away."
    - Problem: the prospectus requires 90 days' notice. The card on screen says so. If touched: "either side may end it with 90 days' notice".

Findings: 11
REAL: 1

### Part 1: the sweep, class by class

- **A, spoken style.** Fragments, filler, fake suspense, formula closers, channel-context phrases and AI vocabulary: none found by ear, and the tool lists are empty. F5/F14: finding 3. F9: finding 7. F12/F10: finding 2. F15: one self-answered question (p57), which is allowed. F18: five participial tails, none decorative. F22: finding 10. F26: finding 6. F27: finding 9. F29: list empty, none heard.
- **A, not-X-but-Y and triplets.** The one flagged line (p53) is a plain statement. The triplets are real lists.
- **B, meaning.** M2 and M9-type confusion: findings 1 and 7. M11: finding 5. M12: finding 8. M14: the step back to February 2026 at p31 is marked by "Months earlier". M19: every chapter opens with a link. M20: the failed launches and the Tesla talks are told as attempts. M21: the company is the subject, and Musk acts where he is named.
- **C, facts.** N9: finding 1. N19: finding 11. N10: the "Later that year, on 18 August" flag is cleared by March 2006 in the line before. N13/N18: the links the filings do not make are labelled as our reading. The unnamed customer is not tied to Anthropic.
- **fact_diff.** Nothing gone and two new name mentions. The changed sentences match their rows: p5 now points to c199 and c64/c65; p37 to c200; p43 "Together"; p44 "most of the pile" is supported by AI's 84 percent share of building spend; p59 to c43 and c201.
- **Checked against the saved source text:** the 30-second failure, Shotwell's quote and hardest job, 34 reflights, the Anthropic price and exit, Q3 AI growth reasons, 1.7 against 0.6 gigawatts, the 51.3 billion lease, the Tesla quote, Terafab's 16.8 billion, Customer B's 34.5 percent. For the airwaves payment split and the lock-up date I read the quoted text in claims.yaml only.

### Why fact integrity is a PASS

Every number, date, name and quote I checked matches its source. Finding 1 is a loose gloss on a correct number, not a wrong number, but it should be corrected before recording.

### The flattest passages

- p49: four AI projects in one breathless block.
- p39: three reasons, then a contract, then a condition.
- p24: a customer list that runs from airlines to national security.
- p45 to p46: five figures close together, with little story between them.

### What I can repeat from memory

- SpaceX's first three rockets failed, and the fourth reached orbit in September 2008.
- NASA paid only when a step was finished, and SpaceX still put in more than half.
- One rocket stage has been reused 34 times.
- In 2025, Starlink's profit alone was bigger than everything the rocket business sold.
- The share sale brought in about 85.7 billion dollars, more than four years of sales.
- For each dollar of AI sales, SpaceX spends about 2 dollars 18 building for AI.
- One customer nobody has named is about a third of sales.
- Talks with Tesla started in October 2026 and were dead by 7 December.

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 84 | "SpaceX spent 19.6 billion dollars building data centres, rockets and satellites." Concrete at once and the question is clear, but the next sentence misstates the comparison and the 2006 jump is bare. |
| 2 | Story engine | 87 | "Here was the part of SpaceX that could pay for the rest." It sets up a turn that AI's loss then breaks; chapter 6 is closer to a list. |
| 3 | Ear fit | 85 | "Reaching orbit once doesn't pay anyone's wages, though." Natural and varied (CV 0.43), pulled down by p49 and the repeated "though". |
| 4 | AI-pattern load | 89 | "Nothing came of it." Plain, with no fake suspense; only small tics remain. |
| 5 | Specificity | 93 | "For every dollar of AI sales that quarter, SpaceX spent about 2 dollars and 18 cents building for AI." |
| 6 | Ending | 86 | "Once again, its shares would be paying for the next step." It lands the planted question, after a short recap. |
| 7 | Fact integrity | PASS | "A single customer of the AI business accounted for 34.5 percent of SpaceX's sales in that same quarter." |

Overall: the mean of 1 to 6 is 87.3, given as 87.

Verdict: The script passes the 85 mark, holds together as one story and gives a viewer several things to repeat to a friend. Correct the sales line in p0 before recording; the other ten findings are small and optional.

Handoff:
- To: scriptwriter, for a line edit of p0 only (one REAL finding).
- Score 87, fact integrity PASS, 11 findings, 1 REAL.
- p0's on-screen tag "$14.6 BILLION TAKEN IN" must change with the voice.
- If p0 is already voiced, it needs a new take.
- Optional in the same edit: findings 2 to 8.

Suggestion: add a check that flags a spoken "paid", "took in" or "received" when the claims row behind it is revenue rather than cash.
