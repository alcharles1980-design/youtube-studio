# Handoff: source-researcher to scriptwriter and the pictures stage (31 Dec 2026), on script draft 2

1. **Done:** the proposed says for 59 rows (81 phrases) were read against their saved sources: all applied whole, 0 cut, 0 refused; six rows go back to unspoken. Ten sales rows added for the chart (c276 to c285). `script.md` was not touched. Line numbers below are draft 2's.

## A. Card findings (the voice is right on both lines)
| Line | The card | Finding | Change to |
|---|---|---|---|
| 33 | Document sheet "ORACLE'S 1994 REPORT", lighting "INADEQUATE INTERNAL ACCOUNTING CONTROLS" and "DID NOT ALLEGE ANY FRAUD"; Source: Oracle 10-K for the year to May 1994 | REAL: those words are not in that report. They are in Oracle's quarterly report for the three months to 30 November 1993 (c68, c69, c70) | Sheet: ORACLE'S QUARTERLY REPORT, NOVEMBER 1993. Source: Oracle 10-Q for the quarter to 30 Nov 1993; Oracle 10-K for the year to May 1994 (for the shareholders' suit only) |
| 68 | "DEPLOY IT FOR OTHER CUSTOMERS", ORACLE | REAL: clipped so, it says again what was refused in the voice: that others will take the machines. c126 says what Oracle has shown | "WE'VE SHOWN OUR ABILITY TO ... DEPLOY IT FOR OTHER CUSTOMERS", CLAY MAGOUYRK, CHIEF EXECUTIVE, 14 DECEMBER 2026; or drop the card, as the Microsoft example carries it |

The other card figures: every dollar figure and percentage in the picture notes was set against its row and agrees after rounding. "$10.0B" on line 45 is c90 (10,037 million, September to November 2026), with the warning that the line has changed: it holds. Four figures stand in a row's quote or note, not as its value: $170M (c59), 359% (c235), 39% (c143), $90B to $95B (c179).

## B. The sales chart (line 46), years to 31 May
| Year | Billions | Row | | Year | Billions | Row |
|---|---|---|---|---|---|---|
| 1990 | 0.92 | c49 | | 2019 | 39.5 | c280 |
| 1991 | 1.03 | c55 | | 2020 | 39.1 | c281 |
| 1992 | 1.18 | c276 | | 2021 | 40.5 | c242 |
| 1993 | 1.50 | c277 | | 2022 | 42.4 | c282 |
| 1994 | 2.00 | c278 | | 2023 | 50.0 | c283 |
| 2017 | 37.8 | c241 | | 2024 | 53.0 | c284 |
| 2018 | 39.4 | c279 | | 2025 | 57.4 | c285 |
| | | | | 2026 | 67.4 | c243 |

Each from Oracle's own yearly report and equal to our SEC pull; filing dates are in the rows. 1995 to 2016 have no rows: keep the gap marked, with no line across it. 2017 and 2018 are the restated figures (first filed: 37.7 and 39.8), so never mix the two sets.

2. **Checks run:** `precheck.py --stage script` PASS, 0 FAIL of 6. `claims_sweep.py`: 13 sentences, answered in handoff 05. Oracle's 1994 yearly report and its November 1993 quarterly report were searched in full for "bankrupt" and "insolven": nothing about 1990 or 1991, so line 35 stands.
3. **Open doubts:** (a) line 7, "By his own account": the bankruptcy words are a reporter's (c254); his own are "there wouldn't be any Oracle left" (c74). It holds on the two together: name c74 beside c254 in Sources. (b) Lines 58 and 66, "we haven't found": the calls of December 2025, March and June 2026 are still unread. (c) Press only, not heard: c24, c76, c85, c87, c88, c238, c253, c254.
4. **For the next stage:** fix the two cards before any picture is made.
5. **Definition of done met:** yes.
6. **Suggestion:** NEW: no check reads a quotation on a card against the document that card names (`quote_ground.py` accepts the words from any saved source): line 33 passed that way.
