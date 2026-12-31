# Handoff: source-researcher to scriptwriter (31 Dec 2026), on script draft 4

1. **Done:** each proposed says was read against its row's saved source, then applied, cut or refused. All five old says of c121 are withdrawn (promise, price, deal worth, handing), with one of c123 and two of c129. Rows c286 to c291 added. `script.md` was not touched. "Line" = the line in draft 4's `script.md`.

## A. Refused or cut
| Line | Words | Why | Wording the rows support |
|---|---|---|---|
| 11 | "That doesn't mean Ellison is handing 300 billion dollars to Sam Altman" and "so we can't say how much of that 300 billion OpenAI has to pay" | REFUSED, c121. The source gives the size of a partnership. It says nothing about who hands or owes what, and the second half assumes OpenAI owes part of it | "Ellison's side of it is to build. Oracle builds the data centres, great halls of computers, and OpenAI, which Sam Altman runs, is the customer that pays to use them. The terms aren't public, so we can't say who pays how much, or when." (c123) |
| 11 | "The money is meant to run the other way", and the card's arrow of light from OPENAI to ORACLE | No row. After "300 billion dollars", it says that sum flows from OpenAI to Oracle: round 1's finding 3, still alive. The voice doesn't call it a reading; only the card does | Drop the sentence. Card: ORACLE BUILDS / OPENAI IS THE CUSTOMER, no sum beside the arrow |
| 52 | "Ellison's Oracle was now building for a customer much smaller than the deal between them", and the card THE DEAL IS BIGGER THAN THE CUSTOMER | REFUSED, c132. It compares OpenAI's yearly sales with a yearly average. No row holds OpenAI's size or worth | "By our sum, then, Oracle was building for a customer that sold about a third of that in a year." Card: ONE YEAR OF THE PARTNERSHIP, OUR SUM: ABOUT THREE TIMES OPENAI'S YEARLY SALES PACE |
| 59 | "In those six months, 29.8 billion dollars more went out than came in", and the card $29.8B MORE OUT THAN IN | REFUSED, c286. With investors' money counted, Oracle's cash ROSE by 5.2 billion in those months (same cash flow statement) | "In those six months, the building took 29.8 billion dollars more cash than the business brought in." Card: $29.8B MORE FOR BUILDING THAN THE BUSINESS BROUGHT IN |
| 19 | "His first wife divorced him" | CUT to "divorced him", c16. He says "my wife"; nothing we hold says "first" | "His wife divorced him." |

## B. Applied, but please look again
| Line | Point |
|---|---|
| 61 | "it leaves out today's leases, which come next": what is left out is 10.5 billion dollars of finance leases already on the books. What comes next is 263 billion of leases not yet started. Say "and it leaves out today's leases." |
| 61 card | A FEW EQUIPMENT LEASES INCLUDED: the 1994 report puts capital leases inside debt, but gives no amount for 1991. Say CAPITAL LEASES INCLUDED, 1991 AMOUNT NOT STATED |
| 75 | "more cash to come in than go out" (c262) has the same fault as line 59. Say "Oracle expects its business to bring in more cash than its building takes" |
| 28 | "a company with thousands of people" before 1986 is his memory, told as our fact. The order is now right. Safer: "Ellison remembered running a company ..." |
| 26 | "Being first didn't pay the bills" rests on c24, not on c31 alone: name c24 beside it in Sources |
| 38 | "In 1993, Oracle settled" is c70: name it beside c69 in Sources |
| 68 | The rule now has a name (c290): the Commerce Department's "Addressing Remote Access to Advanced Semiconductors", 19 November 2026. Oracle's report doesn't name it, so the match is ours: card COMMERCE DEPARTMENT RULE, 19 NOVEMBER 2026, tag OUR MATCH. The spoken line stands (c287) |

## C. Round 1's five REAL findings
1. Leases card (line 61): gone. The notes of c65, c163 and c268 are corrected.
2. July, 22 and 23 September (lines 50 to 52): gone. The agreement is July's; the size was OpenAI's statement of 23 September; no link to the chief executives is stated.
3. The 300 billion as money promised: NOT gone, line 11 only (section A). Every other line and card calls it a partnership's size, and each yearly figure follows "by our sum".
4. The hurricane and 1986 (line 28): gone; the order is the speech's.
5. The closing line (78): gone; it no longer claims dates. The two undated sources: the Academy biography prints "last revised on September 11, 2025", now in its rows. The company directory's entry has no date; its text runs to 1998, and its rows say so. IBM's page was a third: published 10 November 2025.

## D. The firings, and the question before "I had no choice"
- c291: "It was a very painful realization in 1990 that I was going to have to change the management team." That dates his decision, not the firings, which no source we hold dates. Supported: "In 1990, he realised he'd have to change the people running it."
- The interviewer asked: "What kept you going through that time?" It is now in the saved page and in c74's note.
- OpenAI's July page prints its day: 22 July 2025 (c120). Neither page says which day the agreement was signed.

2. **Checks run:** `precheck.py --stage script`: FAIL, 1 of 6. Contract check 3 FAIL: "300 billion" (line 11), "29.8 billion" (line 59), and the count they cause (111 of 114). `quote_ground.py` and `evidence_check.py`: 0 FAIL. `claims_sweep.py`: read; "first wife" is the one that was wrong. Ledger: 291 rows, 205 primary (70 percent).
3. **Open doubts:** (a) press only, not heard: c24, c76, c85, c87, c88, c238, c253, c254. (b) "By his own account" (line 7) rests on c253, c254 and c74 together. (c) Not looked for: what a lender may do if pledged shares fall, and a yardstick for 8.65 percent.
4. **For the next stage:** change lines 11, 19, 52 and 59 with their cards, then send new says for c121 (if it is spoken there), c132, c286 and c16. The precheck closes with lines 11 and 59.
5. **Definition of done met:** no: two spoken numbers wait on the wording in section A.
6. **Suggestion:** NEW: `contract_check.py` passes "more went out than came in" on a free-cash-flow row. A WARN when a cash row is voiced without "business" or "building" would have caught lines 59 and 75.
