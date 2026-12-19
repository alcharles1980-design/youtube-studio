Script sha: 8d9a6c38a6a3
Claims sha: 1a8080dfbc01
Revision: 758ef32
Claims blob: 3cd37a4a1e877596f0f8a10e3ae4c554f19d6a34
Spoken sha: 74efc36c064e
Screen sha: c0531f7c6520
Scope: changed-lines of 2026-12-19_fact_review_draft3o_r6.md

Fact integrity: FAIL

Facts: Fix first, 2 REAL, both on newly drawn document pages (the voice is right). Read: the frozen copy; the screen diff 641db85..758ef32 (spec.py, charts.py only); the new chart images and the round-5 stills (WORK/pictures_review_r5, read only); the saved sources. Disclosure: I am an Anthropic model; no line naming Anthropic changed.

## Findings
1. REAL (R3, N1, N6). Line 28, entry 12 (P16): the new page drawn by charts.py `payslip` reads "NASA CONTRACT / COTS, 2006" beside "ONLY MONTHS LATER / NASA OFFERS WORK", under the voice "only a few months later, NASA offered some" and the source line NASA SP-2014-617, chapter 6. The work offered months after the September 2008 orbit was the cargo contract of 23 Dec 2008 (c12, c13; NASA lines 8222-8226), and COTS was not a contract: "COTS was not a procurement ... use a Space Act Agreement (SAA)" (1832-1838); "Unlike the COTS Space Act Agreements, CRS was a procurement; NASA was buying a definite service, with a contract" (8229-8232; c09). It also contradicts P9 ("NASA AGREEMENT") and P18 ("the 2006 agreement"). Rewrite: "NASA CONTRACT / CARGO FLIGHTS, 2008", or the heading alone.
2. REAL (R3, P16). Line 76, entry 50 (P54): the new 10-Q page (`doc` stage 5) is headed "NOTES TO THE FINANCIAL STATEMENTS" under the special-committee cards. The committee is not in the notes (10-Q 498-1417; their only Tesla line, 1209, is Megapack purchases); it is in Item 2, MD&A (1418), under "Evaluation of Potential Combination with Tesla, Inc." (1428-1429; c48's source: MD&A). The page shows the wrong part of the filing as the evidence. Rewrite: "MANAGEMENT'S DISCUSSION AND ANALYSIS", sub-line "EVALUATION OF POTENTIAL COMBINATION WITH TESLA, INC."
3. safe-but-noted (N19). Line 56, entry 34 (P38): "GOVERNMENT PROGRAMMES $0.64B" drops the filing's scope word, "government agency space programs" (10-Q 1495; c134); the voice keeps "space". Under ROCKETS it still reads right. Rewrite on two lines: "LAUNCHES $1.13B" / "GOVERNMENT SPACE PROGRAMMES $0.64B".
4. safe-but-noted (N19). Same chart: "BUSINESS, GOVERNMENT, PHONES $2.1B" for "Enterprise & Government revenue includes revenue from Starlink Mobile service offerings" (10-Q 580; c136). "PHONES" can read as handset sales. Exact: "BUSINESS, GOVERNMENT, PHONE SERVICE $2.1B".
5. safe-but-noted. Line 74, entry 48 (P52): "ALL OTHER HOLDERS: 17.7%" is our complement of 82.3% (424B4 22-25; c40; option exercised, c37), with no row or "our sum" tag; the old pie printed it too, and the title says "(ABOUT)".
6. cosmetic (R12, P6). Notes and Sources lag the redrawn screens: line 66's note, Sources chapter 6 and the Changes line "Line 66's 67%, $14.1B cloud and Starshield boxes are drawn, so they stay" (both boxes are gone); line 56 (SPACE, INCL. PHONE SERVICE, kits small print); lines 16, 46, 76 (certificate, desk, board-room); line 31 ("BY 31 MAR 2026"; the screen's "424B4, JUN 2026" fits the undated sentence, 424B4 811). Entry 42's source line still names the Q2 2026 release, which backs nothing drawn there now.

Findings: 6
REAL: 2

## Items
| Entry (line) | New or changed on-screen text | Source (saved copy, line) | Mark |
|---|---|---|---|
| 2 (16) | INCORPORATED 14 MARCH 2002; page 424B4, 11 JUN 2026, CORPORATE INFORMATION | 424B4 101, 1223-1225 (c01) | SOURCED |
| 12 (28) | PAYSLIP / WAGES; NASA CONTRACT / COTS, 2006 | NASA 1832-1838, 8222-8232 (c09, c12) | OVERCLAIM (1) |
| 15 (31) | FIRST CREW FLIGHT 2020; 78 CREW FROM 20 COUNTRIES (424B4, JUN 2026) | 424B4 808-811, 9896 (c17) | SOURCED |
| 24 (42) | three labels moved, words unchanged | as round 23 | SOURCED |
| 26 (46) | page 424B4, 11 JUN 2026, PROSPECTUS SUMMARY | 424B4 101, 584 | SOURCED |
| 34 (56) | $1.13B, $0.64B, $3.1B, $2.1B, $0.54B, $7.0B; "$0.77B of dish kits (not split)" in the source line | 10-Q 551-580, 1495, 1537 (c133-c139); sum 14,575 | SOURCED; 3, 4 |
| 41 (65) | +97% stamp moved; subtitle "Sales and building spend" | 10-Q 266, 447 | SOURCED |
| 42 (66) | 67% box alone; Q3 orders: 3 crew, 18 national security, Moon contract | 10-Q 584 (c83); 424B4 15621 (c84); Q3 release 359-361 (c150) | SOURCED |
| 45 (69) | NAMEPLATE COMPUTE, 30 SEP 2026, 1.7 GIGAWATTS; UP FROM 0.6 GW A YEAR EARLIER | Q3 release 661-662 (c94) | SOURCED |
| 45 (69) | ORBITAL AI COMPUTE SATELLITE: A PLAN; 2026 to 2028, AS EARLY AS | 424B4 446-449, 691 (c90) | SOURCED; quote word for word |
| 46 (72) | "A FIRST FOR AI" card removed; "+$431M FIRST OPERATING PROFIT" box stays | Q3 release 108-113; Q2 release AI table; c57 | SOURCED (N20: every earlier quarter, year and nine months a loss; voice says "that quarter") |
| 47 (73) | page 10-Q, Q3 2026, CONCENTRATION OF RISK | 10-Q 585, 593, 596 (c152) | SOURCED |
| 48 (74) | vote pie 82.3% / 17.7% | 424B4 22-25 (c40); c37 | SOURCED; 5 |
| 50 (76) | page 10-Q, Q3 2026, NOTES TO THE FINANCIAL STATEMENTS | 10-Q 498, 1209, 1418, 1428-1429 (c48) | OVERCLAIM (2) |
| 53 (81) | staircase title dropped; first step from stage 0 | c123, c129 | SOURCED |
| 54, 57 (82, 87) | calendar page, weekday names only; blank source line | none | no claim |

Spoken lines are unchanged since round 23 (same Script, Claims and Spoken sha); its changes since draft 3o, re-read: 34.5% (10-Q 593, 596), the Apollo-managed lessor and $51.3bn (8-K 4 Dec 2026, line 50), the Moon order, the six revenue lines: all SOURCED. Round 23's safe-but-noted items 4-8 stand.

## Tool runs
- ai_tells: KNOWN-WRONG, SAME FACT TWICE, TIME RUNS BACKWARDS empty. MONTH WITHOUT A YEAR holds two anchored lines ("in August": the Q3 2026 chapter; "that year": 2027), though AGENT_STANDARDS 5 lists it as must-be-empty (unchanged since round 22).
- fact_diff: same as round 23 (base: draft 3q); its quote WARNs are old "## Changes" wording; it shows no screen text, so I read the git diff.
- contract_check --stage script: 0 FAIL, 3 WARN; SCREEN-CHANGED (a01c07a90e09 -> c0531f7c6520) answered here; LEDGER-CHANGED PASS.
- facts_check: no data pulls; rows rest on research/sources/, re-read there.
- My sums: 2.219x, +97.48%, 3.47x, 12.1 / 36.0 / 51.9%, 17.7, 9,631, 9,962: as drawn.

## Handoff
1. Done: fact review round 24 of draft 3s (changed lines since draft 3o r6; every screen change since round 23); this file only.
2. Checks run: launcher outputs read (not re-run, per the brief); screen diff; chart images and stills viewed; sources re-read; sums recomputed.
3. Open doubts: finding 2 is a misnamed section, not a wrong figure; I count it REAL because the page is shown as the evidence.
4. For the next stage: art-director, findings 1-2 (charts.py `payslip`; `doc` stage 5), 3-4 optional; scriptwriter, 6 at the next script edit; then a changed-lines fact review of the new Screen sha.
5. Definition of done met: yes. Facts: Fix first (2 REAL).
Suggestion: NEW - have contract_check read the text charts.py draws for each paragraph (not only spec.py) and FAIL a drawn year or document heading that none of that paragraph's rows holds in its source, as_of or quote: "COTS, 2006" on p16 (rows c12, c13: 2008) and "NOTES TO THE FINANCIAL STATEMENTS" on p54 (c48: MD&A) would both have been caught.
