# Fact review, script draft 3 (14 Dec 2026): Facts: Fix first (1 REAL)

Fresh fact-checker, read-only; saved by the showrunner. Every kept source the script uses opened; 18 of 18 quotes word for
word; 104 of 104 spoken numbers in the ledger; own sums recomputed (31.25x, 55.6%/24.1%, 1.484, 1.53, 1.88). Both draft-2
REAL findings fixed. contract_check 0 FAIL; facts.py PASS; KNOWN-WRONG empty.

## REAL (1)
- **L62 "for the first time in the market figures NVIDIA has published since fiscal 2014"** (screen: "PUBLISHED FROM FISCAL
  2014"): the row carrying the date (c230) is about something else; the earliest kept market table is in the fiscal 2016
  10-K and covers fiscal 2014-16. Fix: "...for the first time in NVIDIA's market figures, which go back to fiscal 2014."
  Ledger: "since fiscal 2014" taken off c230; new value-less row c272 on the fiscal 2016 10-K table (done by the showrunner).

## Dates on neighbouring rows
c221 "23 August 2023": supported · c236 "22 February 2023" / "down on a year earlier": supported (the words are in c238's quote) ·
c262 "the year to January 2023": supported by the fiscal 2023 10-K extract.

## Cosmetic
L59 screen: "SOFTBANK KEEPS THE $1.25B PREPAID (OF $2B PAID AT SIGNING)" · L85 "On our chart" -> "In our figures" (buybacks are
not on the L78 chart) · two phrases sit on rows whose quote lacks them (true to the document).

## Safe-but-noted
L85 compares unlike pairs (also cold-review REAL 2); buybacks beat research every year fiscal 2023-26: cite c110-c113 vs c120-c123 ·
L83 "A good part of the money" has no row (buybacks 38% of fiscal 2017-26 profit) · L55 Huang's reason shortened, nothing false ·
L28 losses also in two 1998 quarters · L46 the 15.3% was "a variant of this model" · L96 "former or current" customer ·
L98 date from the 10-Q, "unanimously" from the 23 Nov release · L91 "three years" as of Feb 2026 · L79 "went on sale" rests on
planned June availability and the fiscal 2017 10-K · screen figures to be re-checked once spec.py is written.
