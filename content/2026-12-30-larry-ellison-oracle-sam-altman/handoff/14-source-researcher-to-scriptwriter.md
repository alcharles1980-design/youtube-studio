# Handoff: source-researcher to scriptwriter (31 Dec 2026), on script draft 7

1. **Done:** every changed sentence and card of draft 7 was read against its source. Says applied for 21 rows (20 whole, c143 less one sentence); the card rows c188, c221 and c222 are marked as used. Two cards must be cut (A, B). Rows c294 and c295 are new. Notes of c49, c60, c143, c167, c188, c221, c222, c287, c290 and c293 corrected. `script.md` was not touched.

## A. CUT: line 68, the rule card
- Right: "a US rule of November 2026". Oracle's report: "In November 2026, the U.S. government issued a rule". The rule is dated 19 November 2026 (c290). "Designated locations" is the report's own phrase (c287).
- Wrong: BASED IN, under a tag that says THE WORDS OF ORACLE'S REPORT. The report says "customers headquartered or with an ultimate parent company headquartered in designated locations". The card changes the words and leaves out customers owned from those places.
- Supported: A US RULE OF NOVEMBER 2026 RESTRICTS SOME ADVANCED COMPUTING SERVICES FOR CUSTOMERS WITH THEIR HEAD OFFICE, OR THEIR TOP PARENT COMPANY'S, IN "DESIGNATED LOCATIONS"; tag ORACLE'S REPORT, 15 DECEMBER 2026 (drop THE WORDS OF).
- It may add: COMMERCE DEPARTMENT RULE, NAMED BY ORACLE'S FINANCE CHIEF, 14 DECEMBER 2026 (c294). Name c294 in Sources then.
- The spoken "customers based in certain places" is true but has the same gap. It stands; "based in, or owned from, certain places" is fuller.

## B. CUT: line 67, the funding card
- The card says Oracle "is fully funded until May 2030". Oracle says that only of "its fiscal 2027 through fiscal 2030 investment cycle, excluding refinancing of existing debt" (c188).
- Supported: ORACLE SAYS ITS INVESTMENT PLAN IS FULLY FUNDED THROUGH THE YEAR TO MAY 2030, NOT COUNTING THE REFINANCING OF OLD DEBT; tag as it is. The last Sources lines repeat the old wording.

## C. MOVED: line 68, "Some orders left it as they turned into sales"
- True, but c143 does not say it (it is a forecast). c295 does. Name c295 for it in Sources, then give c295 that says. It is empty until then, only because the check fails on a row Sources does not name.

## D. Whose words, and what stands
| Line | Whose | Verdict |
|---|---|---|
| 75, "self-funded" from the year to May 2029 (c221) | Oracle, Investor Day release, 28 Oct 2026: "Confirmed that growth will be self-funded beginning in FY29" | Stands: under WHAT ORACLE SAYS COMES NEXT and its tag |
| 75, building peaks (c222) | The same release: "Following a period of peak capex in FY27-FY28"; its finance chief again on 14 Dec 2026 | Stands, same tag |
| 31, sales came back out (c49) | Two figures for the year to May 1990: 970.8 million first (a company history, c47), 916.4 million later (Oracle's 10-K, c49) | Stands as a fact. The rows do not say why the figures fell |
| 32, "aggressive accounting" (c60) | Ken Jacobs, employee 18, joined 1981; recorded by the Computer History Museum, 12 June 2007. Its own transcript, not press; read, not heard | Stands: his phrase, word for word. The cause is his view, so keep his name on it |
| 50, the 9 September call (c293) | Safra Catz, by a third party's transcript | Stands. The whole page was searched: OpenAI is named three times, once about a contract, with no figure |

## E. The cash passage, lines 59 and 60 (million dollars, six months to 30 November 2026)
- Business: 29,510 in, WITH the customers' 11,867 inside it. Building: 59,324 out. Gap: 29,814. Without the advances it would be 41,681.
- Investors: 29,786 of shares + 9,951 of bonds = 39,737. This is outside the gap, on the side that fills it.
- The new order says this correctly. Oracle must also refund part of its customers' advances because of the US rule (6.5 + 6.8 billion, same filing). The film does not say so; our view is that it need not.

2. **Checks run:** `precheck.py --stage script`: PASS, 6 of 6. `evidence_check.py`: 0 FAIL. `claims_sweep.py`: 12 sentences, plain words or absences, as in handoff 13; none turns on a missing row. Ledger: 295 rows, 208 primary (71 percent).
3. **Open doubts:** no check sees A or B: they are cards, and the precheck passes with them unfixed. c60, c293, c294 and c295 were read, not heard.
4. **For the next stage:** fix the two cards and the Sources entries for lines 67 and 68, then the says of c295. Line 19 can be misheard as "before the divorce, he told the graduates"; the facts are right.
5. **Definition of done met:** no: two cards still say more than their sources.
6. **Suggestion:** NEW: a card tagged "THE WORDS OF ..." should have its text checked word for word against the row's quote, as spoken quotations are.

Boxes for the showrunner: none to tick from this pass.
