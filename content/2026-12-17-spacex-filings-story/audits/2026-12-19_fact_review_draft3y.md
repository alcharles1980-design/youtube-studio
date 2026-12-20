Script sha: 2ccc99de7334
Claims sha: 638cf80cad2f
Revision: adfbccc
Claims blob: e13aa18f1b8d03558377adee3b7e2e11a25da24c
Spoken sha: 9694db7bab27
Screen sha: 1038e785b8d0
Scope: full

# Fact review, draft 3y, round 28 (2026-12-17-spacex-filings-story), 19 Dec 2026

Fact integrity: FAIL

Read from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-19_fact_3y/...). Its script.md and claims.yaml match the stamped shas. The working tree is at 825e43d, not adfbccc. That is other work beside this review and is only noted. All 93 LEDGER-CHANGED rows were re-opened against their saved copies in research/sources/. "Line" means the line in the frozen script.md.

## Findings

1. **REAL, UNSOURCED (line 55, sentence 4, plus the cards `pile` and `bondsheld`).** The script says "Those loans could be turned back into cash within days." The cards say "THOSE LOANS: BACK INTO CASH WITHIN DAYS" (panels.py 312) and "CAN BE SOLD WITHIN DAYS" (panels.py 337). c170's quote is a table row ("Government securities II 6,487"), and its note admits "our reading of level II". Level II is a fair-value input class. It says nothing about how fast the securities sell. No saved source gives a time to cash. What the filings do say: "short-term marketable securities" are among the "primary sources of liquidity" (Q2 10-Q line 1701; Q3 10-Q line 1821). Rewrite: "SpaceX's filings count those loans, with its cash, as short-term money it can draw on." Cards: "SHORT-TERM: COUNTED WITH CASH (10-Q)".
2. **REAL, OVERCLAIM (N13) on screen (line 57, sentence 5; spec.py line 270; panel `half3`, panels.py 400-401).** The screen still shows "3 MONTHS OF PAYMENTS: 3 x $1.25B = $3.75B ... ABOUT HALF OF A QUARTER OF AI SALES" with MEANS "ONE CONTRACT = ABOUT HALF A QUARTER OF AI SALES". Meanwhile the voice says "about 15 billion dollars a year". The script's own note says this comparison was removed in 3y. It is wrong on facts as well as out of sync. The contract terms are in the 424B4 (c141). The Q3 release and 10-Q name no cloud customer and give no Anthropic payment or revenue (c140 note). So no source says Anthropic paid 3.75bn in Q3, or that it made up half of AI sales. Fix: draw the c174 card the note describes, "12 x $1.25B = ABOUT $15B A YEAR, IF IT RUNS ITS COURSE, OUR ARITHMETIC", and drop `half3`.
3. **REAL, N19/N2 (line 22, sentence 2, plus the `hardest` card, panels.py 281-282, drawn at spec.py 117).** The script says "her hardest job had been finding investors", and the card says "HER HARDEST JOB: FINDING INVESTORS". The NASA book (SP-2014-617, saved lines 5424-5430) says she "described her biggest challenge as seeking investors and convincing potential customers to purchase launch services before SpaceX was able to demonstrate the capabilities of the Falcon vehicles". The paraphrase drops half of what she said and singles out one task. The picture note promises both stamps, but the live card (the later v2b `add`) shows investors only. Rewrite: "...that her hardest job had been finding investors, and customers willing to buy launches before the rockets had proved themselves." Draw both jobs again.
4. **REAL, wrong source on screen (line 69; panel `tx`, panels.py 403, drawn at spec.py 342).** The source line under "TEXAS ANNOUNCED ITS FIRST PHASE, OVER $16.8B" reads "SpaceX filings". The figure comes only from the Office of the Texas Governor's release of 6 Aug 2026 (c92; its note says "No SpaceX SEC filing we read gives the dollar amount"). The Close promises that every figure comes from "a dated source shown on screen". Fix: sub = "Office of the Texas Governor, 6 Aug 2026".
5. safe-but-noted (N19, line 48). "as if the three had always been one company": the filing says "retrospectively recast for all periods presented" (c44), and "always" widens that scope. No figure is wrong, because every figure shown falls in the periods presented. Better: "as if the three had been one company in every year it shows".
6. safe-but-noted (N13, line 69). "so the chip plan had become real": the Texas release says SpaceX "will construct" the plant, and a partner quoted there calls it a "proposed investment". The MEANS line "THE CHIP PLAN BECAME A PROJECT" is exact. Say "had become a named project" in the voice and on the card too.
7. safe-but-noted (N17/N15, line 31). The Sources line for "Dragon, by SpaceX's count, was the first commercial spacecraft..." cites c15, whose quote is NASA's berthing caption. The words are in the 424B4 (saved line 808: "the first commercial spacecraft to deliver cargo to and from the International Space Station"). Widen c15's quote or add a row so the claim and its source sit together.
8. safe-but-noted (THIN, line 55). For the bridge loan "taken out earlier that year", the Sources line gives only c45's bond quote. The March 2026 date, the $20,000m and "repaid in full" are in the Q3 10-Q (lines 798-801) and appear only in c45's note.
9. safe-but-noted (THIN, lines 75 and 83). For 35 launches against 44, c97's quote is the order-pipeline bullet, and the table ("Total launches (#) 35 38 44", release line 220) is only in the note. For 12 June 2027, c43's quote has no date. The 424B4 has it (lines 12739-12745, 13360-13363: "not subject to any early release provisions"). Both facts are right.
10. safe-but-noted (line 37). "switched on in 2020, and within three years SpaceX says it had the largest group": the filing counts the three years from the first launch in 2019, but the spoken order makes a listener count from 2020. The claim is still true (largest by 2022 means largest by 2023), and the card is exact.
11. safe-but-noted (line 6). "the 14.6 billion dollars its customers paid it" is revenue, not cash received. Deferred revenue rose (c151). The hook's conclusion holds, because operating cash was 9.6bn against 19.6bn of building.
12. safe-but-noted (N10, line 82). "on a date not yet announced" is true of every filing read (c51 note) but can go stale. Re-check it on the upload day.
13. safe-but-noted (N19, line 38). "Starshield, for US national security": the 424B4 says "for United States Government customers and national security applications". The script narrows it but says nothing false.
14. cosmetic (line 3). The header still says c173-c176 are "proposed in drafts/claims_proposed_draft3y.yaml". They are in claims.yaml.

Findings: 14
REAL: 4

## Items

| Item (line) | Mark |
|---|---|
| 19.6bn / 14.6bn, Q3 2026 (6, 60) c71, c51 | SOURCED |
| Kwajalein, March 2006, ~30 s; fuel leak (7, 18) c03 (saved line 122) | SOURCED |
| 1 in 8 / over a third / about half (13): 1,767, 5,248 and 7,560 over 14,575 = 12.1%, 36.0%, 51.9% | SOURCED (own, re-worked) |
| 14 Mar 2002; Musk founder (16) c01, c02 | SOURCED |
| Aug 2002 Reg D notice; Musk's own money (17) c129, c123 | SOURCED |
| 18 Aug 2006, $278m, milestones; NASA $396m, SpaceX over half (19-21) c09-c11, c124, c126 | SOURCED |
| Shotwell paraphrase (22) | OVERCLAIM (finding 3) |
| Shotwell quote, word for word, NASA book lines 5430-5434; card date 15 Jan 2013 (footnote 368) | SOURCED |
| Mar 2007 ~300 km; Aug 2008; 28 Sep 2008; FAA "first successful orbital flight..." (23-25) c04-c07 | SOURCED |
| 23 Dec 2008, $1.6bn, 12 flights (29) c12, c13 | SOURCED |
| Falcon 9 4 Jun 2010 (NASA lines 5074); Dragon 25 May 2012 / first commercial (31) | SOURCED / THIN (finding 7) |
| Dec 2015 landing; 2017 reuse; 34 reflights; ~650 / 540 (32-33) 424B4 lines 786-793 | SOURCED |
| 2019 / 2020 / largest LEO; 10.3m; 9,600 satellites; 164 countries; customers; T-Mobile; Starshield (36-38) | SOURCED (findings 10, 13) |
| Starlink 3.9 to 11.4bn (2.94x); 4.4bn profit > 4.086bn rocket sales; over 80% of mass; Starship R&D 3.004bn = 73.5%; -657m (39-43) | SOURCED |
| 2 Feb 2026 xAI; recast (47-48) c35, c44 | SOURCED (finding 5) |
| 34.1% a year; -2.589bn; AI -6.355bn > 4.423bn (49-50) | SOURCED |
| 85.675bn net; 4.59x; 15 Jun 2026; use of proceeds order (51-52) c37-c39, c167 | SOURCED |
| 11 days; bonds $25bn; bridge loan; ~100bn (55) | SOURCED / THIN (finding 8) |
| "back into cash within days" (55, cards) | UNSOURCED (finding 1) |
| Sales sources; three reasons; Anthropic $1.25bn a month, ends after 3 months on 90 days' notice (424B4 lines 1183-1191); 15bn a year (56-57) | SOURCED |
| half3 card (57) | OVERCLAIM (finding 2) |
| 705m = 5,211 - 1,211 - 3,295, equal to the filed nine-month total (58) | SOURCED |
| 84%; 9.631bn; 9.962bn; -10.154bn; 2.18 / 0.29 / 0.91 (59-62) | SOURCED (own, re-worked) |
| 13.7 to 27.1bn (+97.5%); building 3.47x; backlog 28.4 to 63.0bn, 67%, 72% yardstick; Moon order (65-66) | SOURCED |
| Starship Flight 14 in Q3: first orbital flight, 26 V3 satellites, first revenue mission (67). Release headline bullets for Q3, and 2 Starship launches in Q3 in the 10-Q table | SOURCED |
| Louisiana 2029; 60 per launch; 1.7 / 0.6 GW, 2.83x; Apollo up to $51.3bn, ~5 years, 8.28%; Terafab; Texas $16.8bn, 6 Aug 2026 (68-69) | SOURCED (findings 4, 6) |
| Quote "We expect to begin deploying our orbital AI compute satellites as early as 2028" (424B4 lines 690-691) | SOURCED |
| Starlink Q3 profit 2,367 against 1,190 = 1.99x (72) | SOURCED |
| AI "first operating profit" (72), N20 at every level: quarters Q1 2025 -936, Q2 2025 -1,524, Q3 2025 -1,722, Q4 2025 -2,173 (derived), Q1 2026 -2,469, Q2 2026 -1,257; years 2023-25 all losses. Unit said aloud | SOURCED |
| Customer B 34.5%; 82.3% of votes and control; dependence risk (73-74) | SOURCED |
| 35 / 44 launches; ARPU $69 against $83 (75) | SOURCED / THIN (finding 9) |
| 20 Oct 2026 committee; Tesla; 7 Dec 2026 quote, word for word (76-77) | SOURCED |
| 12 Jun 2027 lock-up; two airwaves deals in 2027 (H1 2027, release line 507; 30 Nov 2027 assumption); $11.1bn of $19.6bn in shares (83-84) | SOURCED |

Disclosure: c141 says it was written by an Anthropic model, and this reviewer is also one. I checked the Anthropic lines word for word against the 424B4. They match the filing and say nothing beyond it.

## Tool runs

- fact_diff (round 28): 12 gone, 19 new, against the value review's 3x. I read every changed sentence. The changes are intended rewrites, and every number matches its row. The new "always" is finding 5.
- contract_check (round 28): 0 FAIL, 4 WARN. 96 of 96 spoken numbers are in the ledger, 3 quotes match word for word, and 37 own rows re-worked PASS. I re-worked every own row myself (above), and all agree. The counts written in words are turns of phrase. NAMES is a voice matter. REVIEWED-VERSION is answered by this file. LEDGER-CHANGED: all 93 rows re-opened.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE are both empty. The three MONTH WITHOUT A YEAR lines are anchored by their paragraphs (2006; 2026).
- facts_check: no saved pulls. Every row used was found in its saved copy in research/sources/.

## Handoff
1. Done: fact review round 28 of draft 3y. I wrote this file only.
2. Checks run: read the four launcher outputs without re-running them; re-opened all 93 changed rows in their saved copies; re-worked every own sum; checked the 3 quotes word for word; read spec.py and panels.py cards.
3. Open doubts: finding 6 (the word "real") is a judgement call. Findings 2 and 4 are screen-only and may also belong to the pictures review.
4. For the next stage: the scriptwriter (Fix first). Findings 1 and 3 change spoken words, so the voice pass needs them. Findings 2 and 4 are panels.py and spec.py edits.
5. Definition of done met: yes. Facts: Fix first (4 REAL).
Suggestion: NEW: have contract_check compare each panel in the spec's step list against the script's picture note for that paragraph, and flag a panel the note says was removed (finding 2) and a card source line naming a document no row behind it cites (finding 4).
