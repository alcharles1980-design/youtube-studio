Script sha: b590eac54fac
Claims sha: b0176c682553
Revision: 9b45790d
Claims blob: 67dd0a04ec639878b70df8396d8b8aa65a636b16
Spoken sha: d0936f748db0
Screen sha: none
Scope: full

# Cold review, script draft 12, round 5 (31 Dec 2026)

Score: 84/100
Fact integrity: PASS

Limits of this read: I had no shell, so `scripts/rules.py` was not run; I read RULES.md and SCRIPT_FLAWS.md directly. `channel/STYLE_V7_CHECKLISTS.md` is not in this work copy; I read it from the main copy. Facts were compared with the saved sources and ledger rows for the quotes and the lines most open to challenge; the other lines were compared with their Sources entries only. No web checks.

## Findings

Is the story told through the person? Yes. The adoption, the 1977 bet, the wall, the firings and "gibberish" all come in his dated words, with stake, failure, decision and outcome; chapters 6 and 7 lean on Oracle's reports, and his voice thins there.
Would you retell it? Yes: the man who drove his company into a brick wall at 150 miles per hour, fired people he had worked with for a decade, called the cloud gibberish, then told investors the world was running out of computers.

### REAL

1. "Its finance chief said new contracts replaced most of their value by the end of November, and the rest in early December, too late for this count. So an order can leave the pile without becoming a sale."
   - Problem: the "So" follows from the contracts taken out, two sentences earlier, not from their replacement. The paragraph also swings from new orders, to a shrinking pile, to replaced orders, and a listener loses which way it points just before the lesson.
   - Flaw: M12, M7, F12. Label: REAL
   - Rewrite: "Even so, its pile of orders shrank by about 26 billion dollars. Some of them turned into sales, as happens every quarter. But Oracle also took some contracts out, because a US rule of November 2026 restricts some advanced computing services for customers based in certain places. So an order can leave the pile without ever becoming a sale. Oracle's finance chief says that lost value has since been replaced, though part of it only in early December, too late for this count."

2. "Three things could change that answer. Oracle expects that in the second half of its year to May 2028, its business will bring in more cash than its building takes."
   - Problem: the first "thing" is only Oracle's forecast. The viewer is never told what would change the answer, or which way. This is the most useful passage of the ending.
   - Flaw: M4. Label: REAL
   - Rewrite: "Three things could change that answer. The first is cash. Oracle expects its business to bring in more than its construction takes in the second half of its year to May 2028, and if that slips, it will need other people's money for longer. The second is its orders. Its next results, expected on 11 March 2027, could show whether any are leaving because customers can't pay. And the third is OpenAI's papers for selling its shares, still confidential, which could show the real terms of the deal."

3. "But the next four years added only 7 percent. Our reading is that Oracle was paying for coming late to the cloud..." then "Then, in June 2024, Ellison put his name to a statement..."
   - Problem: the turn at the middle of the story is missing. We leave Oracle late to the cloud and flat in 2021, and three years later it has machines OpenAI needs. How the man who said "gibberish" came to own them is never told, and the sales recovery is only in small print on a card.
   - Flaw: NEW (a reversal shown by its two ends, with the change itself left out; near M19 and M20). Label: REAL
   - Rewrite, from rows already held (c245, our sum), added after the 7 percent passage: "Then sales picked up. Over the five years after that, by our sum, they grew 66 percent, and by 2024 Oracle was renting out the very thing its founder had laughed at." Do not say the cloud caused the 66 percent without a source. Better still, the source-researcher finds one dated decision or quote of Ellison's between 2014 and 2024.

4. "Even with some customers paying in advance, the building took far more cash than the business brought in." Also "It can do that while the building takes all that cash, because a building's cost is counted against profit bit by bit" and "more cash than its building takes".
   - Problem: "the building" means construction, but the ear hears one particular building. The second sentence uses the word in both senses within a few words.
   - Flaw: M15. Label: REAL (three places)
   - Rewrite: "Even with some customers paying in advance, construction and equipment took far more cash than the business brought in." / "It can do that while construction swallows all that cash, because a building's cost is counted against profit bit by bit, over the years it's in use." / third place: see finding 2.

5. "That's the size of a partnership between the two companies, and not the money Stargate intends to invest."
   - Problem: the voice never says Stargate intends to invest anything, so the line rules out a number the listener has not heard. The 500 billion is on a card only.
   - Flaw: M12. Label: REAL
   - Rewrite: "That's separate from the 500 billion dollars Stargate said it intends to invest over four years." (c114) Or cut the line and leave the distinction to the card.

6. "In that partnership, Ellison's Oracle builds the data centres, great halls of computers, and OpenAI, which Sam Altman runs, is the customer that pays to use them."
   - Problem: two sentences earlier the hook said "OpenAI is the customer, and Oracle has to build first". The first line after the big question tells the viewer the same thing again.
   - Flaw: M10. Label: REAL
   - Rewrite: "What Oracle has to build are data centres, great halls of computers, and Sam Altman's OpenAI will pay to use them. The terms aren't public, so we can't say how much it pays, or when."

7. "This time it's making money, and from June to November 2026 investors put more in, at a price."
   - Problem: this is a main support for the "no", and the voice gives neither the amount nor the price. Chapter 6 says only that Oracle was "selling new ones, and borrowing more". The 39.7 billion and the 8.65 percent are on cards only.
   - Flaw: F28, R16. Label: REAL
   - Rewrite, in chapter 6: "In six months, investors put in almost 40 billion dollars." (c173) Then in the payoff: "This time it's making money, and investors are still putting more in, though its costliest new bonds pay 8.65 percent a year." (c174) If only one figure can be spoken, keep the 40 billion.

8. Chapter 7: "Oracle's yearly report says...", "Oracle, it says,...", "Oracle itself says...", "Its yearly report says...", "Oracle says it resold them...", "Oracle gives two reasons", "as it says happens every quarter", "Its finance chief said..."
   - Problem: eight attributions in one chapter. It sounds like a filing being read out, at the point where the story needs its teller most.
   - Flaw: F27, F12. Label: REAL
   - Rewrite: keep the source spoken for the "locked into" quote and for the chip resale, which is Oracle's own boast. Elsewhere let the source line on screen carry it: "The leases and the customers' contracts typically don't line up." / "No customer made up a tenth of its sales in any of the three years to May 2026." / the rewrite in finding 1 removes two more.

### Cosmetic

9. "...a committee of its board sees no material risk, so none big enough to matter."
   - Problem: the gloss can be heard as our own verdict on the pledge. Flaw: M2. Label: cosmetic
   - Rewrite: "Some shareholders have told Oracle that this worries them. A committee of its board says the risk isn't material, meaning not big enough to matter."

10. "Ellison, at 80, was still Oracle's chairman and technology chief."
   - Problem: a biography card dropped between July's agreement and September's results; two sentences on he "stayed on" again. Flaw: F12, M10. Label: cosmetic
   - Rewrite: cut it here, and later say "On 22 September 2025, Oracle named two new chief executives, and Ellison, by then 81, stayed on as chairman and technology chief."

11. "OpenAI turned to them that month, but only by a side door, as extra room for Microsoft's."
   - Problem: ends on a possessive with its noun a sentence away. Flaw: M15. Label: cosmetic
   - Rewrite: "OpenAI turned to Oracle that month, but only by a side door, as extra room alongside Microsoft's computers."

12. "Now it wouldn't cover it once, and that leaves out today's leases." Also "several times over" in the sentence before.
   - Problem: two different "it"s, and a vague quantity where our own sum gives one. Flaw: M2, F20. Label: cosmetic
   - Rewrite: "Back then, a year of sales would have covered the debt about five times over. Now a year of sales wouldn't cover it even once, and that's before counting today's leases."

13. "So one average year of this partnership is about three times what OpenAI was selling in a year, at that pace."
   - Problem: the tail "at that pace" trips the line that carries the word "bet". Flaw: F10. Label: cosmetic
   - Rewrite: "So an average year of this partnership is about three times what OpenAI was selling in a year."

14. "His story starts with a young man giving up on what everyone wanted him to be." followed by "Larry Ellison was born in New York City in 1944."
   - Problem: the bridge promises one beginning and the chapter gives another; the adoption then leads to nothing before the doctor line. Flaw: M13, F12. Label: cosmetic
   - Rewrite: "His story starts with a boy who didn't become what everyone wanted him to be."

15. "'Humanity is investing enormous resources in the race to advance Artificial Intelligence,' he wrote that day. 'Oracle Cloud Infrastructure is playing a major part in that effort.'"
   - Problem: press-release language; the flattest of his quotes, just before the 300 billion returns. Flaw: F12. Label: cosmetic
   - Rewrite: keep only the second sentence: "Oracle's cloud, he wrote that day, was 'playing a major part' in the race."

16. "So is Larry Ellison heading for the same wall again?"
   - Problem: "the same wall again" says it twice, and the payoff asks it without "again". Flaw: F29 family. Label: cosmetic
   - Rewrite: "So is Larry Ellison heading for the same wall?"

17. "'...I have no idea how it ends,' he said. Every figure here comes from a source named on screen, or is our own sum. This video is for education only, not investment advice. Do you think Oracle will get paid in time?"
   - Problem: two lines of notices sit between the last quote and the last question and take the air out of both. Flaw: NEW. Label: cosmetic
   - Rewrite: put the two notices first, then the quote, then "Do you think Oracle will get paid in time?"

### Safe-but-noted

18. "'Like any ongoing adventure, I have no idea how it ends,' he said."
   - His sentence goes on "but I know it will, for me...". The voice says it was about his years in Silicon Valley and the card carries an ellipsis, so it is fair. Flaw: N17. Label: safe-but-noted
   - Rewrite: none needed; keep the ellipsis on the card.

19. "...'is going to have to be translated into products that are sold'."
   - His sentence goes on "which is all inferencing", and he was arguing that demand would be large. We use it as the condition everything hangs on. The words are exact and the reading is fair, but the context is his optimism. Flaw: N17. Label: safe-but-noted
   - Rewrite, if wanted: "On that same call in September 2025, making the case for demand, he told investors that..."

20. "Ellison remembered running a company with thousands of people... Then, in 1986, Oracle sold its shares to the public for the first time."
   - The order is his own ("Then we went public"), but we hold no headcount for 1986. "Ellison remembered" covers it. Flaw: N7. Label: safe-but-noted
   - Rewrite: none needed.

Findings: 20
REAL: 8

### Part 1 sweep, class by class
- **A, spoken style.** F1, F2, F3: none; the two "filler" hits are inside his quotes. F4: none. F5: "remembered" twice in chapter 2, passes by ear. F7, F8, F16, F17, F19, F21, F23, F25, F26: none. F10: finding 13. F12: 1, 8, 10, 14, 15. F14: CV 0.41 passes; distinct first words 0.39 is under the 0.6 flag, and "Oracle", "Its" and "In" open too many lines in chapters 6 and 7. F15: one, allowed. F20: 12. F22: the "same wall" and "growing too rapidly" repeats are deliberate and work. F27: 8. F28: 7. F29: 16; the SAME FACT TWICE list is empty. F30: none; sales are called sales.
- **B, meaning.** M2: 9, 12. M4: 2. M7: 1. M10: 6, 10. M12: 1, 5. M13: 14. M14: none; jumps back are marked. M15: 4, 11. M19: every chapter opens on a link except into chapter 5 (3). M20: 3. M21: none. Others: none.
- **C, facts.** N1, N5, N6, N8, N13, N18: none; "coming late to the cloud" is marked as our reading. N7: 20. N10: months without a year all sit beside a named year. N17: 18, 19. N19: none.
- **fact_diff.** Its listed changes read as intended cuts, moves to cards or rewordings. Those holding a number or a quote match their Sources lines: less than 2 cents (1.605), about 26 billion (664 less 638), 10 buildings to 20, "she told me I lacked ambition", "you pay a price".

## Scorecard

| # | Criterion | Score | Deciding line |
|---|---|---|---|
| 1 | Hook and promise | 88 | "drove the company into a brick wall at 150 miles per hour": number, failure and question all land; the promise then repeats the hook (6) |
| 2 | Story engine | 80 | "I had to ask people who I had worked with for a decade to leave." The first half turns well; the change from "gibberish" to supplier is missing (3) |
| 3 | Ear fit | 78 | "It can do that while the building takes all that cash, because a building's cost..." (4), and the orders paragraph (1) |
| 4 | AI-pattern load | 87 | "Being first didn't pay the bills, though." Plain and human; the attribution run in chapter 7 is the one habit (8) |
| 5 | Specificity | 90 | "Oracle owed 19 cents for every dollar it sold in a year... it owed 1 dollar and 73 cents." The money raised is left unspoken (7) |
| 6 | Ending | 80 | "On this record, our answer is no." A clear, earned answer; then the first of the "three things" does not say what would change it (2) |
| 7 | Fact integrity | PASS | No fact, number, name, date or quote I compared differs from its source |

Overall: (88 + 80 + 78 + 87 + 90 + 80) / 6 = 83.8, so 84.

**Send back to line edit:** 1, 2, 4, 5, 6, 7, 8. **Send back to outline or research, then draft:** 3.

**Verdict:** The first half is a story I would retell and the facts hold, but the second half loses the listener in a few places that matter: the missing turn into the cloud, the tangle over orders and an ending that does not say what would change its answer. It falls just short of 85, and the fixes are local rather than structural.

Handoff note:
From: cold-reviewer, to: scriptwriter (finding 3 also to source-researcher)
Done: cold review of draft 12, round 5; 84/100, fact integrity PASS, 8 REAL, 9 cosmetic, 3 safe-but-noted
Fix first: 1, 2, 3; then 4 to 8
Watch: findings 2 and 7 bring figures and a condition back into the voice; recount the figures per chapter after the edit
Next: scriptwriter's draft 13, then ai_tells, fact_diff and a fresh review
Suggestion: have ai_tells.py count spoken attributions per chapter ("says", "said", "its report") and warn above five, and flag "the building" or "its building" used without a noun after it.
