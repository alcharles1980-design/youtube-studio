Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: b9f43c3
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: 85f78adc9502
Scope: full

Fact integrity: FAIL

Facts: Fix first. Read from the frozen copy: the voice, Sources, spec.py (59 entries), charts.py and hook_page.py. I opened every saved source the video uses.

## Findings
1. REAL (N6, N13). Payoff, line 81 (spec entry 53, step 5; the `payers` chart, stage 2). The voice says the share sale's cash is "paying the difference" between building and "the cash the business itself produces". The screen shows "$19.6B BUILDING" against "$14.6B TAKEN IN" under "BUILDING RUNS AHEAD OF CASH IN". But $14.6B is sales (c51). The reading rests on $9.6bn of operating cash, a gap of about $10bn (c76, c122; cash and securities fell $10.15bn, c82). So on screen "the difference" reads as $5bn. The stamp's own words are supported (c122, c82, c38); the figures under it are not. Rewrite: "$19.6B BUILDING" / "$9.6B CASH FROM THE BUSINESS (OUR SUM)" / "GAP ABOUT $10B", with the stamp "BUILDING RAN AHEAD OF CASH FROM THE BUSINESS".
2. REAL (N16). Chapter 4, line 48: entry 28's stamp "EVERY FIGURE FROM HERE INCLUDES XAI AND X" is untrue for the segment figures that follow (Starlink, rockets, $0.29 and $0.91 per dollar, launches, ARPU). c44 recasts only the group figures. Draft 3n cut this claim from the voice. Rewrite: "EVERY FIGURE FOR SPACEX AS A WHOLE INCLUDES XAI AND X".
3. REAL (N2, N16). Chapter 1, line 20: the voice says "The first steps were financial ...", and entry 6's cards read "FIRST / FINANCE", then "THEN, WITH TESTS / DESIGN REVIEWS". NASA SP-2014-617 says the financial markers came "early in the program" (saved text, 5408-5409). It calls the early benchmarks "financing rounds and design reviews" (5575) and sets "the first SpaceX System Requirements Review" for "early December" 2006 (7945-7954). The financial milestones were done only "By March 2009" (5402). So "first" claims more than the book, and "THEN" contradicts it; draft 3c removed this order ("NASA gives no order"). c126's `fact` field also says "first". Rewrite: "Some of the early steps were financial, with SpaceX showing it could raise its own part of the cost."; cards "EARLY STEPS / FINANCE" and "ALSO, WITH TESTS / DESIGN REVIEWS".
4. REAL (N19). Chapter 1, line 17: entry 3's note "Amount not shown in the notice" claims more than we know. The saved index lists the 19 Aug 2002 REGDEX only as a ".paper" document, and c129 says the amounts are "not online". The Form D we hold (c130) does carry "totalOfferingAmount" and "totalAmountSold". Rewrite: "A PAPER FILING: NO AMOUNT ONLINE". The Sources line ("with no amount or buyer") and c129's note ("not how much or from whom") overreach the same way.
5. safe-but-noted (N19). Entry 4, "FAA: A FUEL LEAK": the FAA wrote "thought to have been caused by" (2Q 2006 report, line 122). Suggest "FAA: THOUGHT TO BE A FUEL LEAK".
6. safe-but-noted (N20). The `good` chart and the stamp "A FIRST FOR AI" drop the note's "IN ITS PUBLISHED FIGURES" (c57). It is still true: every published AI quarter before was a loss (-936, -1,524, -1,722, -2,469, -1,257), and the 424B4 says "losses since inception" (3479).
7. safe-but-noted (N14). Entry 25, "THE ROCKETS LOSE MONEY", turns one year into a rule: +$21m in 2024 (c27), +$259m in Q3 2025. Suggest "IN 2025, THE ROCKETS LOST MONEY".
8. safe-but-noted. Entry 55, "LOCK-UP ENDS": only Musk's ends then; other holders have releases after 12 Jun 2027 (424B4, 12741-12750). Suggest "MUSK'S LOCK-UP ENDS".
9. safe-but-noted. Entry 44, "THOUSANDS OF FLIGHTS A YEAR": the release says "designed to support" (c91).
10. safe-but-noted. Entry 33, "11 DAYS AFTER THE SALE": counted from the close; say "THE CLOSE".
11. safe-but-noted. The `ipo` chart's "WITH EXTRA SHARES" drops the note's "(OUR SUM)" (c62).
12. safe-but-noted. The `words` chart's "NASA, 2006 DEAL", set beside "SPACEX PROSPECTUS, 2026", reads as words written in 2006; they are the 2014 history's. Suggest "NASA'S HISTORY OF THE 2006 DEAL".
13. safe-but-noted (THIN). Line 17, "a private share sale": the 2002 paper notice's security type is not online.
14. cosmetic. Entry 19 credits the quote to "424B4, Business"; it is in the Prospectus Summary (828).
15. cosmetic. Entry 56, "MOSTLY IN SPACEX SHARES / ABOUT $11.1B": all of the $11.1B is shares (c142).
16. cosmetic. Picture directions shown as text ("A PAYSLIP, NO NAME ON IT", entry 12; "BUILDING / DIFFERENT", entry 38); two code comments cite the wrong rows (`cots`; hook_page.py "c124" for NASA's $396M, which is c11).
17. cosmetic. The `_p02_424` source lines carry no date, while the Close says "a dated source shown on screen". Use SRC_424.
18. safe-but-noted, not on screen. The `q3seg` chart's stage 1 ties "$0.77B OF DISH KITS" to the business-and-government line, but c137 says the filing gives no split. spec.py uses only stage 0.

Findings: 18
REAL: 4

## Items
The six asked about (the brief's 31, 38 and 37 are script paragraphs 27, 34 and 33):
- "170 MISSIONS": c20, 424B4 7856-7857. Supported and right to show.
- "$12.7B OF $20.7B": c32, c33, 424B4 722-723 and 1800. Supported and right to show.
- "26 SATELLITES / STARLINK V3": c87, Q3 release 357. Supported and right to show; "STARSHIP V3 (PLAN)" is labelled apart.
- $1,767M / $5,248M / $7,560M: c52-c54, Q3 release 63-85. Supported and right to show.
- "OUR READING: THE SHARE SALE PAYS THE DIFFERENCE": the words are supported; the figures beneath them are not (finding 1).
- "1.8x" and "34% A YEAR": c69 (1.798) and c112 (34.08%), labelled as ours. Supported and right to show.

| Script paragraphs (spec) | Items | Rows | Mark |
|---|---|---|---|
| Hook | $19.6B, $14.6B; March 2006, Kwajalein, 30 s | c71, c51, c03 | SOURCED |
| 4-8 (0-4) | segment shares; 14 Mar 2002; Aug 2002 notice; fuel leak | c01-c03, c52-c54, c64, c65, c129 | SOURCED; findings 4, 5, 13 |
| 9-12 (5-8) | $278M, $118M, $396M, $454M, 53%; quotes; 15 Jan 2013 (NASA notes 239, 243) | c08-c11, c124-c127 | SOURCED; finding 3 |
| 13-21 (9-17) | Falcon 1 tries; $1.6B, 12 flights; 2010, 2012 dates; 78 crew; landing (upright: 424B4 9699); about 650, over 540; 34 | c04-c07, c12-c17, c19, c128 | SOURCED |
| 22-29 (18-25) | 10.3M, 9,600, 164 (424B4 654-657); Starlink and rocket figures (4865); 2.9x; 170; 80%; $3B | c18, c20, c21, c27-c30, c34, c68, c144-c146 | SOURCED (THIN in rows); findings 7, 14 |
| 30-36 (26-32) | xAI; recast quote; group sales, -$2.6B; AI 2025; IPO $135, $75.0B, $86.25B, $85.7B | c24-c26, c31-c39, c44, c62, c69, c110, c112 | SOURCED; findings 2, 11 |
| 37-44 (33-40) | $25B in bonds, $20B bridge loan (10-Q 798, 1826); 161%; Anthropic; Cursor $608M; sums; gap; cash; per-dollar figures | c37, c45, c47, c51, c58-c82, c140, c141 | SOURCED; finding 10 |
| 45-49 (41-45) | nine months; backlog; Starship; 2029; 1.7 GW; quote | c83-c91, c94, c98-c107, c115, c119 | SOURCED; finding 9 |
| 50-56 (46-52) | +$431M; 20.9%; 82.3%; risk quote (3616); launches; ARPU; Tesla | c02, c23, c40, c41, c48, c49, c56, c57, c97, c131 | SOURCED; finding 6 |
| 57 (53) | who paid; figures under the stamps | c51, c71, c122 | OVERCLAIM (finding 1) |
| 58-62 (54-58) | results date; 2027 dates; EchoStar; quotes | c10, c39, c43, c51, c95, c142, c143 | SOURCED; findings 8, 12, 15; re-check the results date before upload |
| Voice | 87 numbers, 6 quotes word for word | all | SOURCED except line 20 |

## Tool runs
- ai_tells: KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. Both MONTH WITHOUT A YEAR lines have a year nearby ("in August": the 14 AUG 2026 card; "that year": 2027). Safe.
- fact_diff: 0 gone and 0 new against draft 3n. Its two quote WARNs are in the "## Changes" history, so they are safe. Its screen check printed "none" and missed finding 2.
- contract_check --stage script: 0 FAIL, 3 WARN. The counts in words are true, the names are a voice matter, and SCREEN-CHANGED is why this round exists. QUOTES 6, CLAIMS 87/87, LEDGER-CHANGED PASS. It does not check figures on screen.
- facts_check: no data pulls; I opened every saved page.
- Our own arithmetic: all 26 `own` rows recompute; so do $0.29, $0.91, 17.7% and the 11 days.

## Handoff
1. Done: fact review of draft 3o, round 20 (the body screen text); this file only.
2. Checks run: read the four launcher outputs; opened the sources; recomputed our own arithmetic.
3. Open doubts: finding 3 rests on the NASA book's own dates (it has no full milestone table); nobody has seen the 2002 paper notice.
4. For the next stage: line 20 is a spoken change. Fix spec entries 3, 6 and 28 and the `payers` chart. Send c126 and c129's note to the source-researcher.
5. Definition of done met: yes. Facts: Fix first (4 REAL).
Suggestion: NEW - contract_check should list each spec.py or charts.py phrase missing from its paragraph's [note]; all four REAL findings were added beyond the note.
