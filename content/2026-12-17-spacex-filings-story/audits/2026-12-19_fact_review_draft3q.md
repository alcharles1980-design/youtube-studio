Script sha: 146e7f49c396
Claims sha: fd75f6f9ba1f
Revision: 3257b57
Claims blob: c660cc92421a2b1ec03a57692c92d43fd59ce1b4
Spoken sha: 1f3912e939ca
Screen sha: 76bd71fdb0a2
Scope: full

Fact integrity: FAIL

Facts: Fix first. I read the frozen copy (the voice, Sources, spec.py, charts.py with seven drawn covers, hook_page.py) and opened every saved source. Disclosure: I am an Anthropic model; I checked the Anthropic lines like any other.

## Findings
1. REAL (N16, N7). Line 51, entry 31, `ipo` stages 1-2: the $86.25B bar is labelled "EXTRA SHARES (OUR SUM)" on "every extra share". The extra shares came to about $11.25B (83,333,333 x $135, c37); $86.25B is all the shares (c62). Round 20's fix dropped "WITH". Fix: "WITH THE EXTRA SHARES (OUR SUM)".
2. REAL (N3, R5). Line 73, entry 47: "One customer accounted for 20.9 percent of SpaceX's revenue in 2025." True (c23), but the Q3 10-Q (lines 592-596) shows Customer B, which "relates to the SI segment", at 34.5% of Q3 2026 revenue (24.2% of nine months), and Customer A at 16.6%. In the risks chapter, 2025's figure understates the dependence. Fix, with a new row from line 593: "In the third quarter of 2026, one customer of the AI business accounted for 34.5 percent of SpaceX's revenue." The open question stays true; never name or guess the customer (N13).
3. REAL (N19, N6). Entry 42: "NEW IN Q3: 3 STARFALL MISSIONS / AND A STARSHIP MOON LANDING". These are orders: "three commercial Starfall missions, as well as a contract to deliver a payload to the lunar surface with Starship" (c150; Q3 release 359-361). Without "contract", the landing reads as done. Starfall is unexplained, against c150's note, and the Sources say both were "left out". Fix: "NEW ORDERS IN Q3, E.G. A CONTRACT TO LAND A PAYLOAD ON THE MOON WITH STARSHIP", and make the Sources match.
4. REAL (R3, R12, N6). Entry 45, `compute` plate: its source line is "SpaceX 424B4; Q3 2026 release", but the lease figures (1 DEC 2026, $51.3B, 8.28%) come from the 8-K of 4 Dec 2026 (c50, c147) and $16.8B+ from the Texas Governor, 6 Aug 2026 (c92). So the Close's "Every figure ... comes from a dated source shown on screen" is untrue for them. Fix: add both, as the note does.
5. safe-but-noted (N20; round 20's #6). The `good` chart and "A FIRST FOR AI" drop "IN ITS PUBLISHED FIGURES". Still true: every published AI year (2023-2025), quarter (Q1 2025 to Q2 2026) and the nine months 2026 was a loss (424B4 segment table; Q2 and Q3 releases).
6. safe-but-noted (N19, N20). Line 36, "began launching cargo of its own in 2019": the filing says "our first satellite launch in 2019". The FAA reports have Falcon 1 carrying a "test payload" (2007) and a "dummy payload" (2008). Say "satellites".
7. safe-but-noted (N19). Entry 43's "FIRST REVENUE MISSION" is unattributed, while the voice says "According to SpaceX". The 10-Q says all Starship launches are "internal" (1461).
8. safe-but-noted (N19). "CHIP EQUIPMENT LEASE": the 8-K says "graphics processing unit pods ... for use at data centers". Next to Terafab it reads as chip-making equipment. Say "GPU".
9. safe-but-noted (N10). "THE PILE IS SHRINKING" (entry 39) is present tense, while the voice says "was". Line 82's unannounced results date holds for every filing read; re-check before upload.
10. safe-but-noted (THIN). "Private share sale" (line 17): the 2002 notice's security type is not online. "BY 31 MAR 2026" (entry 15): the 78-crew sentence carries no date.
11. safe-but-noted (Sources). Chapter 1 still says "no amount or buyer", though only "not online" is known. It also says "NASA's first award", but c09 says first "of the COTS competition". c129's note repeats the overreach, and c126's `fact` still says "first".
12. safe-but-noted (round 20's #18). `q3seg` stage 1 ties the kits to one line. It is not on screen.
13. cosmetic. The payers source line leaves out the Q2 filing behind the $9.6B. The Sources put the 2009 Form D figures and the 99% aim on screen; neither is. "124 of 150" is now 125 of 151. The hook_page comment still cites c124 for $396M (c11).

Findings: 13
REAL: 4

## Items
Round 20: #1-3, 5, 7-10, 12, 14, 15, 17 fixed; #4 and #16 fixed on screen (rest: findings 11, 13); #6, #13, #18 open (5, 10, 12); #11's fix caused finding 1. New screen items: 0.6 GW is in c94's quote; 60 per launch is c89 (424B4 850).

| Lines (spec) | Items | Rows | Mark |
|---|---|---|---|
| Hook 6-9 | $19.6B, $14.6B; 2006 failure | c71, c51, c03 | SOURCED |
| 12-13 (0-1) | 12/36/52% | c52-c54, c64, c65 | SOURCED |
| 16-25 (2-11) | 2002 dates; $278M-$454M, 53%; line 20 (c126; NASA 5402-5410); Shotwell quote, 15 Jan 2013 (endnotes 239, 243); Falcon 1 tries | c01-c11, c123-c129 | SOURCED; 10, 11 |
| 28-33 (12-17) | CRS; through 2012 (9587); 2010, 2012; 78 crew; 2015 quote; 34; 650/540 | c12-c19, c128 | SOURCED; 10 |
| 36-43 (18-25) | 2019, 2020; subscribers; phones (424B4 4613); Starlink and rocket figures; 170, 80%; $3B | c18, c20, c21, c27-c30, c34, c68, c144-c146 | SOURCED; 6 |
| 46-52 (26-32) | xAI; recast; 34%, 1.8x; AI 2025; IPO | c24-c26, c31, c35-c39, c44, c62, c69, c112, c121, c132 | SOURCED; 1 |
| 55-62 (33-40) | bonds, $20B bridge loan (10-Q 798); 161%; reasons; Cursor; 705; gap; line 60 (c151: Q3 10-Q 425-444, 1861; Q2 10-Q 422-440); cash; per dollar | c37, c45-c47, c51-c82, c122, c140, c141, c151 | SOURCED |
| 65-69 (41-45) | nine months; backlog; Flight 14 in Q3 (10-Q: two Starship launches); V3; Louisiana; 1.7 GW; lease; quote | c83-c94, c98-c107, c115, c119, c147-c150 | SOURCED; 3, 4, 7, 8 |
| 72-78 (46-52) | +$431M; 20.9%; 82.3%; launches; ARPU; Tesla | c02, c23, c40, c41, c48, c49, c56, c57, c86, c97, c131 | SOURCED; 2, 5 |
| 81-85 (53-57) | payers; 2027 dates; EchoStar; quotes | c10, c39, c43, c95, c122, c142, c143 | SOURCED; 13 |
| 88 (58) | "every figure ... dated source shown on screen" | none | OVERCLAIM (4) |

## Tool runs
- ai_tells: KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS empty; both MONTH WITHOUT A YEAR lines are anchored (14 AUG 2026 card; 2027).
- fact_diff (against draft 3p): 0 gone, 0 new; its quote WARNs are in "## Changes"; its screen check printed "none" and cannot see findings 1, 3 or 4.
- contract_check --stage script: 0 FAIL, 4 WARN (word counts are phrases; names are for the voice; REVIEWED-VERSION is this round). LEDGER-CHANGED: c126 and c151 reopened; both hold. QUOTES 6, CLAIMS 87/87 pass.
- facts_check: no data pulls. My own search found all 125 ledger quotes in their saved files.
- My arithmetic: all 26 `own` rows recompute, as does c151's quarter (3,644; 2,753; 9,631). Fiscal years are calendar years; the spoken periods match.

## Handoff
1. Done: fact review of draft 3q, round 21 (full scope); this file only.
2. Checks run: the four launcher outputs; every source opened; quotes searched; sums recomputed; covers viewed.
3. Open doubts: finding 2 is about which figure to use; the 20.9% itself is right. Nobody has seen the 2002 notice.
4. For the next stage: art-director, entries 31, 42, 45; scriptwriter, line 73 and the Sources; source-researcher, a Customer B row (10-Q line 593).
5. Definition of done met: yes. Facts: Fix first (4 REAL).
Suggestion: NEW - contract_check should list every charts.py label and spec.py stamp whose words appear in neither its paragraph's note nor a row's quote. Findings 1 and 3 came from screen-only edits.
