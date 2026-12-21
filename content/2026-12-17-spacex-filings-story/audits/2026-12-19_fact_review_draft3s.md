Script sha: 8d9a6c38a6a3
Claims sha: 1a8080dfbc01
Revision: 88553c7
Claims blob: 3cd37a4a1e877596f0f8a10e3ae4c554f19d6a34
Spoken sha: 74efc36c064e
Screen sha: ae0940156848
Scope: full

Fact integrity: FAIL

Facts: Fix first. Read: the frozen copy (voice, Sources, spec.py, charts.py, hook_page.py), every changed cover and the Dragon pictures, every saved source. Disclosure: I am an Anthropic model; the Anthropic lines were checked like any other.

## Findings
1. REAL (N7, N1, R3). Line 56, entry 34, `q3seg` stages 3-4: "INCLUDES $0.77B OF DISH KITS" is printed under CONSUMER $3.1B and again under BUSINESS AND GOVERNMENT $2.1B, so each line seems to hold $0.77B of kits ($1.54B in all). The 10-Q has $771m of products in total, all Connectivity, not split between the lines (10-Q lines 551, 555; c137: "never add it to them"). Fix: one note spanning both lines, "THE TWO LINES TOGETHER INCLUDE $0.77B OF DISH KITS (NOT SPLIT)", in charts.py and line 56's note.
2. REAL (N6, N1). Line 33, entry 17: the new stamp "ONE BOOSTER, 34 FLIGHTS" lands on the `reuse` cover that says "34 REFLIGHTS", while the voice says "reflown 34 times". The 424B4 says "refly a first-stage 34 times" (line 793); c16's note forbids "flown 34 times" (34 reflights are 35 flights). Fix: "ONE BOOSTER, REFLOWN 34 TIMES".
3. safe-but-noted (R3). Entry 42, last step: its source line drops the Q2 2026 release while "$14.1B OF CLOUD CONTRACTS SIGNED IN Q2 2026" and Starshield's "OVER $6B" (c96, c149) stay on the panel. Keep "Q2 and Q3 2026 releases".
4. safe-but-noted (R3). Line 87, "Every figure ... comes from a dated source shown on screen": every figure has a source line, but most 424B4 lines outside SRC_424 carry no date (e.g. entries 2, 17, 19-21, 23, 27-29, 32) and entry 39 says only "SpaceX 10-Qs". Add "11 Jun 2026" and "for Q2 and Q3 2026".
5. safe-but-noted (N9, N19). Screen words wider than the voice: entry 15's "DEVELOPED WITH NASA MONEY" (voice: "helping to pay"; SpaceX put in over half, c124); entry 52's "...BLOCKED THE TESLA DEAL?" (8-K: a "potential combination"). Say "PARTLY WITH NASA MONEY" and "...STOPPED A TESLA COMBINATION?".
6. safe-but-noted (N19; round 21's #6, open). Line 36, "began launching cargo of its own in 2019": the 424B4 says "our first satellite launch in 2019" (c18). Say "satellites of its own".
7. safe-but-noted (N19). Line 56, "AI services" for the 10-Q's "SI Solutions & Infrastructure", which also holds X subscriptions and data licensing (10-Q line 1537). It follows the 424B4's own label (c132); the card lists the parts.
8. safe-but-noted (THIN). "Private share sale" (line 17): the 2002 paper notice's security type is not online. "BY 31 MAR 2026" (entry 15): the 78-crew sentence has no date (424B4 line 811). The screen's 9,600, 164, $0.47B and $2.0B are outside c21's and c30's quotes (424B4 lines 655-657, 4861-4865).
9. safe-but-noted (N10). Line 82: "has not yet announced their date" holds for every filing read; re-check before upload. "come first" puts the results before the first-half-2027 airwaves closing; no source dates the results.
10. cosmetic. Sources: chapter 2 says 2020 is on screen (it is not); chapter 5 cites c38 for the 15 Jun close (c37); the Promise cites "c65 note" (the 12% is in c65's fact; 1,767 / 14,575 = 12.1%, my sum). Entry 52's source line omits the 10-Q behind "CUSTOMER B"; hook_page.py's comment cites c124 for $396M (c11).

Findings: 10
REAL: 2

## Items
Round 21: #1-5, 7, 8, 11 fixed; #9 fixed on screen (date: 9); #13 fixed but the comment (10); #6, #10 open (6, 8); #12's fix caused finding 1. LEDGER-CHANGED c10, c23, c39, c50, c87, c133-c136, c138, c139, c147, c150, c152, plus c126, c129, re-read: all hold.

| Lines (entries) | Items | Rows | Mark |
|---|---|---|---|
| 6-9 (hook) | $19.6B, $14.6B; March 2006, ~30 s | c71, c51, c03 | SOURCED |
| 12-13 (0-1) | 12/36/52%, $ figures | c52-c54, c64, c65 | SOURCED; 10 |
| 16-25 (2-11) | 2002 dates; fuel leak; $278M; milestones (book 5402-5410, 5574-5576); $396M, $454M, 53%; Shotwell, 15 Jan 2013; Falcon 1 tries | c01-c11, c123-c127, c129 | SOURCED; 8 |
| 28-33 (12-17) | CRS $1.6B, 12; through 2012; 2010, 2012; Dragon first (424B4 808); 78 crew; 2015 quote; 2017; 34; 650/540 | c12-c17, c19, c128 | SOURCED; 2, 5, 8 |
| 36-43 (18-25) | 2019, 2020; LEO quote; subscribers; customers; Starlink sales, profit; 170, 80%; rocket sales, -$657M; $3B | c18, c20, c21, c27-c30, c34, c68, c144-c146 | SOURCED; 6, 8 |
| 46-52 (26-32) | xAI; recast; group, 34%; AI 2025; $135; $75.0/86.25/85.7B; uses, no amounts (424B4 4008-4019) | c02, c24-c26, c31, c35-c39, c44, c62, c69, c112, c121, c132 | SOURCED |
| 55-62 (33-40) | 11 days, $25B, $20B bridge (10-Q 790-798); +161%; six lines (10-Q 564-580); reasons, Anthropic (424B4 1185-1191), Cursor, $608M; 705; gap; cash; per dollar | c37, c45, c47, c51-c82, c122, c133-c141, c151 | SOURCED; 1, 7 |
| 65-69 (41-45) | nine months; backlog; $14.1B, $6B; Moon contract (release 359-361); Flight 14, revenue mission (16, 357); plans; Louisiana; GW; lease, 8.28% (8-K 50-51); Terafab; quote | c83-c99, c106, c107, c115, c119, c147-c150 | SOURCED; 3 |
| 72-78 (46-52) | $2.4B vs $1.2B; +$431M first (every published year, quarter, half and nine months a loss); Customer B (10-Q 592-596); 82.3%; risk quote; 35 vs 44 (10-Q 1455-1459); ARPU; Tesla | c02, c40, c41, c48, c49, c56, c57, c86, c97, c131, c152 | SOURCED; 5, 10 |
| 81-84 (53-56) | payers; bonds; results date; H1 2027 airwaves (release 507, 685); 12 Jun 2027 (424B4 12739-12742); EchoStar | c10, c13, c37, c38, c43, c45, c95, c122-c129, c142, c143 | SOURCED; 9 |
| 87 (57) | dated sources; 126 of 152 primary; card quotes | c10, c39 | SOURCED; 4 |

## Tool runs
- ai_tells: KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS empty; both MONTH WITHOUT A YEAR lines are anchored ("in August": Q3 2026, card 14 AUG 2026; "that year": 2027).
- fact_diff (against 3q): 6 gone, 10 new, all intended (34.5%, c152; $51.3B and Apollo, c50, c147; the Moon order, c150; the cut quote sentences; the rest are counts). Its quote WARNs are old wording in "## Changes"; its screen check ("none") cannot see findings 1-2.
- contract_check --stage script: 0 FAIL, 4 WARN; 85/85 numbers, 4 quotes; LEDGER-CHANGED re-read (above); REVIEWED-VERSION is this round; NAMES are for the voice.
- facts_check: no data pulls. My own search found all 126 ledger quotes in their saved files (76 exact, 50 table rows).
- My arithmetic: all 26 own rows recompute, as do c73's 0.29/0.91 and c151's quarter (3,644; 2,753; 9,631); the six revenue lines add to 14,575. Fiscal years are calendar years.

## Handoff
1. Done: fact review of draft 3s, round 22 (full scope); this file only.
2. Checks run: the four launcher outputs read; changed screens viewed; every source opened; quotes searched; sums recomputed.
3. Open doubts: finding 4 is a reading of "dated"; the figures hold.
4. For the next stage: art-director, entries 17, 34 and 42's source line; scriptwriter, line 56's note and the Sources in finding 10.
5. Definition of done met: yes. Facts: Fix first (2 REAL).
Suggestion: NEW - run known_wrong.tsv and each row's "never ..." wording over the text in spec.py, charts.py and hook_page.py, not only script.md: c16's note forbids "flown 34 times"; entry 17's new stamp says "34 FLIGHTS".
