Script sha: 29e7697a6058
Claims sha: 83c81880a3e1
Revision: d1827dd9
Claims blob: 017d4684a23b62dd529c8790e901669e1f632022
Spoken sha: d5c612f2130c
Screen sha: none
Scope: full

# Fact review: Larry Ellison and Oracle, draft 8, round 3

Fact integrity: FAIL

One overclaim, in the verdict paragraph. Every quote, date and sum checked matched its saved source.

## Findings

1. **REAL (OVERCLAIM, N3/N10), script line 74, spoken:** "This time it's making money, and investors are **still putting more in**, at a price."
   - The row behind it (c173) is money raised from June to November 2026. No row shows more going in after that.
   - Oracle's results release of 14 Dec 2026, the source of the script's own row c188, says the opposite about now: "These offerings completed the $20 billion capital markets raise outlined at Investor Day." Its finance chief said the same day that this "completes the final capital raise". The 28 Oct release commits Oracle to limit further raises through its year to May 2030, refinancing aside.
   - The line carries the verdict, and Oracle's "fully funded" claim is never spoken, only shown on the line 67 card. So the viewer hears the opposite of what Oracle says.
   - Rewrite: "This time it's making money, and in the six months to November 2026 investors put more in, at a price." The board verdict "IT CAN STILL RAISE MONEY, AT A PRICE" may stay: it is tagged as our reading.

2. **Safe-but-noted, line 59** ("even with some customers paying in advance"; small print "$11.9B PAID IN ADVANCE"). True. But the same 10-Q (Note 1) says certain prepayments will be refunded because of the November rule, with 6.5 and 6.8 billion dollars of refundable prepayments on the balance sheet. The c167 note mentions the refund without the sums; the script does not mention it. Suggested small print: "SOME ADVANCES WILL BE REFUNDED AFTER THE US RULE".

3. **Safe-but-noted, line 62** ("all 134.9 billion dollars Oracle had borrowed"; card "ALL ORACLE'S BORROWINGS"). It matches the filing's "notes payable and other borrowings". The cash flow statement also shows 4.0 billion dollars, net, of "short-term financing related to capital expenditures" in the six months, reported on a separate line from the notes. "ALL ORACLE'S NOTES AND LOANS" would be safer on the card.

4. **Safe-but-noted, line 32** (debt due soon, $42.5M to $180.1M). Right. But long-term debt fell from $89.1M to $18.0M in the same year, so total debt rose by about half (131.6 to 198.1), not fourfold. The script says "had to repay soon", so it stands. Do not let a card call it total debt.

5. **Safe-but-noted (THIN), Sources.** "In 1993, Oracle settled" (line 38) names c68 and c69; the settlement is c70, as c69's own note says. "Nippon Steel, lent it money" (line 37) rests on an exhibit list, while the saved 1994 10-K states it outright: "in December 1991, the Company entered into an $80 million subordinated debt agreement".

Findings: 5
REAL: 1

## Items

| Item (script line) | Mark | Checked against |
|---|---|---|
| Card: US rule of November 2026 (68) | SOURCED | 10-Q, 15 Dec 2026: "customers headquartered or with an ultimate parent company headquartered in designated locations". Card keeps both halves, quotes only "designated locations", tagged Oracle's report. The spoken "based in certain places" is looser; the card completes it |
| Contracts taken out; replaced (68) | SOURCED | 10-Q; call, 14 Dec 2026 |
| Card: "investment cycle" fully funded (67) | SOURCED | 8-K and call. Says ORACLE SAYS, tagged ORACLE'S CLAIM, refinancing exclusion kept |
| Card: self-funded from the year to May 2029; building peak (75) | SOURCED | Release, 28 Oct 2026. Headed WHAT ORACLE SAYS COMES NEXT, tagged plans and forecasts |
| "Every quarter, Oracle says, part of that pile turns into sales" (68) | SOURCED | Call: "Every quarter also, a lot of our RPO translates into revenues". "Part" is weaker than the source |
| The $300 billion, every mention | SOURCED | OpenAI, 23 Sep 2025. Always a partnership's size in OpenAI's words. Never promised, owed or paid. $60B a year is said as our sum, "an average, not a schedule" |
| July, 22 September, 23 September 2025 (50 to 52) | SOURCED | Dates right, order only, no causal link |
| Near bankruptcy (6, 33) | SOURCED | Network World, November 2007; said as a reporter's account of his talk |
| "aggressive accounting" (32) | SOURCED | Ken Jacobs, Computer History Museum, 12 Jun 2007, word for word, named and dated. Ellison's own cause (management) is given separately |
| 1990 and 1991 figures (31, 32, 36) | SOURCED | 1994 10-K table; company history for the first-reported profit, credit line and first losing year |
| SEC settlement (38) | SOURCED | 10-Q for November 1993; "alleged", no fraud alleged, no wrongdoing admitted, Oracle's account |
| Ellison on Oracle's debt or OpenAI's ability to pay | None found | Line 57 says we found nothing; his words come from 1997, 2016 and the September 2025 call |
| Then and now, 19 cents and $1.73 (61) | SOURCED | (180.065 + 17.991) / 1,027.949 = 0.193; 134.851 / 77.808 = 1.733; ratio 9.0. Same units, twelve months each; the lease difference is on the card |
| 77% and $18.1B; 7%; 66%; 31%; 143; 29.8; 39.7; 92.6; 2.9 times; 36 of 100; about 46 | SOURCED | Reworked; all agree |
| $138M of $8.6B (44) | SOURCED | 8-K, 18 Sep 2014; same quarter; card warns the line's make-up changed |
| Call of 9 Sep 2025 (50) | SOURCED | Third-party transcript, said as "an outside transcript"; no OpenAI figure in it |
| Oracle filings and OpenAI (53) | SOURCED | Searched: 0 mentions in the December 10-Q and the June 10-K |
| Lease, tenth-of-sales, Microsoft and pledge lines (65 to 69) | SOURCED | 10-K, 10-Q, call, proxy; scope words kept |
| Shareholder suit card (69) | SOURCED | 10-Q: "alleging"; Oracle's answer word for word; NO FINDING shown |
| Ellison, Altman, Jacobs and Maxson quotes | SOURCED | Word for word in the saved copies |
| "still putting more in" (74) | OVERCLAIM | Finding 1 |

Deals: OpenAI files nothing public (its S-1 is confidential). For the Google and Meta contracts, the ledger records that their latest filings came before the quarter ended and do not name Oracle. I relied on the ledger for that; those filings are not saved. Microsoft's side is unchecked, and the script says "Oracle says".

## Tool runs

- **contract_script:** 0 FAIL, 59 WARN. I opened the source for the 23 changed ledger rows and the 5 changed notes. The three CLAIM-WORDS lines are fine: c143 follows its stated date, c150 covers contracts cancelled or no longer to be served, c183 concerns buildings.
- **facts_check:** PASS, 121 rows, no pull edited.
- **fact_diff:** 8 gone, 7 new; each change matches its source. It could not see finding 1, which is a claim in words.
- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are empty.
- As the brief orders, I read these outputs and did not run the tools myself. There is no spec.py yet, so cards were read from the script's notes.

## Handoff note

1. Done: full fact review of draft 8; this file only.
2. Checks run: the four attached outputs read; sources opened; sums reworked by hand.
3. Open doubts: findings 2 to 5, none blocking.
4. For the next stage: change line 74 and its Sources line, then a short confirmation review.
5. Definition of done met: yes for the review. Facts: Fix first.
6. Suggestion: see the last line.

Suggestion: have contract_check flag present-tense words ("still", "now", "keeps") on a row whose period has closed, and print any later row on the same subject beside it (here c173 beside c188).
