Script sha: cf81da518f97
Claims sha: c18f97d18d6b
Revision: a200a44
Claims blob: d27a8cf63fb1a1ea1555eec583be1e99bcb3a32b
Spoken sha: ec300c84ed90
Screen sha: 4ab36934f413
Scope: full

# Fact review, draft 3g, round 5 (fact-checker, fresh context, 18 Dec 2026)

I read the frozen copy of script.md, claims.yaml and the saved sources in research/sources/. I opened the saved copy for every row the script uses and checked every row's quote in its saved file, word for word (all 131 quoted rows were found). I worked out every `own` row the script uses again from the filed figures. `visuals/spec.py` is still the starter template, so I judged the on-screen text from the bracketed notes in script.md.

Fact integrity: FAIL

Both REAL findings are on-screen labels in the bracketed notes. Every spoken sentence is sourced. Each fix is one card's wording, and no spoken word needs to change.

## Findings
1. **Line 37 (ch. 3 card), the tag `LARGEST CONSTELLATION OF ITS KIND IN LOW ORBIT (SPACEX'S WORDS)`.** The label calls this SpaceX's words, but the 424B4 (c18) says "had deployed the largest LEO constellation in existence". "Of its kind" is our hedge, not the filing's wording, so the tag passes off a paraphrase as a quote (rule 3; the same class as lesson i092). The spoken sentence is fine because it is reported speech ("SpaceX says"). Rewrite the tag as `LARGEST LEO CONSTELLATION IN EXISTENCE (SPACEX'S WORDS)`, or keep the paraphrase and label it `(SPACEX'S CLAIM)`.
2. **Line 68 (ch. 6 card), the tag `1.7 GW OF COMPUTING, 30 SEP 2026 (SPACEX'S COUNT)`.** The release (c94) says "Expanded nameplate compute to 1.7 GW". The card drops the scope word "nameplate" (N19), which is the same word the voice line got back in draft 3a. Without it, the card reads as computing actually running. Rewrite: `1.7 GW OF NAMEPLATE COMPUTE, 30 SEP 2026 (SPACEX'S COUNT)`.

Findings: 2

Safe-but-noted (no change required):
- Line 79 (Payoff): "it is the share sale's cash that is being spent". The figures support it: cash was $24.7bn at 31 Dec 2025 and cash plus current marketable securities was $100.0bn at 30 Jun 2026, mostly from the $85.7bn IPO. In Q3, building ran $9.96bn ahead of operating cash and the pile fell $10.15bn, and c39 names AI compute as a use of the proceeds. Cash is still fungible, though (N9). "it is the cash raised by the share sale that is being drawn down" would be tighter.
- Line 17: "its first notice of a private share sale ... August 2002". This is the earliest entry in EDGAR's index for CIK 1181412 (2002-08-19 REGDEX, a paper filing). It is a "first" taken from one index.
- Line 30 / 93: "carried on through 2012". NASA gives no payment schedule; the agreement ran six years and the last demonstration flight was in May 2012 (c128). "into 2012" would be safer.
- Line 65: "some of it already paid for". $17.52bn of the backlog is deferred revenue (c83), which means billed or received in advance. That is close enough for plain speech.
- Line 81: "has not yet announced their date". Re-check this before upload (N10); the Sources line already says so.
- Line 33: "reflown 34 times" keeps the filing's verb ("refly a first-stage 34 times"). The filing's own words are ambiguous; the row note says so.
- Several on-screen-only rows (c19, c24, c25, c42, c80, c88, c92, c96, c110) carry `used_in: [outline]` only. This is cosmetic.

## Items
| Item (line) | Row(s) | Mark |
|---|---|---|
| $19.6bn building, $14.6bn taken in, Q3 2026 (6) | c71, c51 | SOURCED |
| March 2006, atoll, about 30 s; fuel leak "the FAA thought" (7, 18) | c03 (FAA: "is thought to have been caused by a fuel leak") | SOURCED |
| 1 in 8 / over a third / about half (12) | c65, c64; 1,767 / 5,248 / 7,560 of 14,575 | SOURCED (own, re-done) |
| 14 Mar 2002, Delaware, Musk founder (16) | c01, c02 | SOURCED |
| Private share sale notice, Aug 2002 (17) | c129 | SOURCED (first: see note) |
| 18 Aug 2006, $278m, paid per milestone (19-20) | c09, c10 | SOURCED |
| Financial milestones first; reviews and tests (20) | c126, c127 | SOURCED |
| NASA added more; did not cover the whole cost; SpaceX over half (21, new clause) | c11, c124; 454 / 850 = 53% (c125) | SOURCED |
| Musk's own resources, Silicon Valley rounds (21) | c123 | SOURCED |
| Shotwell, president, interview of 15 Jan 2013; quote in its own sentence (22) | c08 (NASA SP-2014-617, n. 239/243) | SOURCED, N17 OK |
| March 2007, about 300 km, roll; Aug 2008 collision; 28 Sep 2008, FAA "first" (23-25) | c04-c07 | SOURCED |
| 23 Dec 2008, $1.6bn, 12 flights; "a few months later" (27-28) | c12, c13 | SOURCED |
| Milestones through 2012 (30) | c128 | SOURCED (see note) |
| F9 4 Jun 2010; Dragon 25 May 2012, first commercial cargo to/from ISS; crew (31) | c14, c15, c17 | SOURCED |
| Dec 2015 landing, "what many deemed impossible"; by 2017 routine; 34 (32-33) | c16 (424B4 passage read) | SOURCED |
| Starlink 2019 / 2020; largest constellation (36-37) | c18 | SOURCED speech; **card label: Finding 1** |
| Starlink $3.9bn to $11.4bn; profit $4.4bn > rockets $4.1bn (39-41) | c30, c29, c27; 2.9x (c68) | SOURCED |
| Most of world mass to orbit, 2025 (42) | c20 | SOURCED |
| Rocket sales grew slowly; $3bn Starship R&D; no paying mission yet (43) | c27, c28, c34, c87 | SOURCED |
| xAI 2 Feb 2026, owned X; recast, common control (47-48) | c35, c44 | SOURCED |
| About 34% a year; group lost money 2025 (49) | c112 (re-done 34.08%), c26 | SOURCED |
| AI lost $6.4bn > Starlink's $4.4bn (50) | c31/c121, c29 | SOURCED |
| Share sale, option in full, $85.7bn net on 15 Jun 2026 (51) | c37, c38 | SOURCED |
| Use of proceeds, order (52) | c39 | SOURCED |
| Bonds later in June; bridge loan repaid in full; rest general (55) | c45, 10-Q Q3 ("used to repay ... in full") | SOURCED |
| Q3 sales up, AI fastest (56) | c51, c54 (SI 7,560 vs 813) | SOURCED |
| 9M sum +$705m = reported total (57-58) | c66: 5,211 - 1,211 - 3,295 = 705 | SOURCED (own, re-done) |
| Building about $10bn ahead of operating cash (59) | c122: 19,593 - (13,097 - 3,466) = 9,962 | SOURCED (own, re-done) |
| Cash + marketable securities fell about as much (60) | c82: 100,009 to 89,855 (current securities) | SOURCED (own, re-done) |
| 84% AI; $2.18 per AI sales dollar (61) | c72, c73: 16,444 / 7,560 = 2.175 | SOURCED (own, re-done) |
| 9M sales $13.7bn to $27.1bn; capex 3.47x (64) | c98, c99, c115, c119 | SOURCED |
| Backlog $28.4bn to $63bn (65) | c84, c83; 2.2x (c85) | SOURCED |
| Starship first orbital flight, first paying mission, Q3 (66) | c87 (attributed) | SOURCED |
| Starbase Louisiana, 2029 (67) | c91 | SOURCED |
| 1.7 GW nameplate; orbital AI quote (68) | c94, c90 (424B4, word for word) | SOURCED speech; **card: Finding 2** |
| Starlink Q3 $2,367m vs $1,190m; AI first quarterly operating profit (71) | c56, c57; N20 checked: AI operating result 2023 -3,973, 2024 -1,561, 2025 -6,355; Q1-Q3 2025 -936 / -1,524 / -1,722 (Q4 2025 derived -2,173); Q1-Q2 2026 -2,469 / -1,257; 9M both years losses; Q3 2026 +431; unit said | SOURCED |
| Customer A 20.9% of consolidated revenue 2025 (72) | c23 | SOURCED |
| Musk's titles; 82.3% votes; dependence risk (73) | c02, c40, c37, c41 | SOURCED |
| 35 vs 44 launches; ARPU $69 vs $83; subscribers up (74) | c97, c131, c86 | SOURCED |
| 20 Oct 2026 committee; 7 Dec quote; stand-alone (75-76) | c48, c49 | SOURCED |
| Results date not announced; airwaves deal H1 2027; 12 Jun 2027 lock-up (81-82) | c51 note, c95, c43 | SOURCED |
| NASA and prospectus quotes (83) | c10, c39 | SOURCED |
| Screen: $75.0B / $86.25B / $85.7B; $25B bonds; 9,600 satellites, 10.3m, 164; 78 crew; 540 of 650; $14.1B; Terafab "Texas announced" $16.8B; Apollo $51.3B; segment growth +2% / +57% / 4.8x; capex per sales dollar 0.29 / 0.91 | c36, c62, c38, c63, c21, c17, c19, c96, c92, c50, c116-c118, c73 | SOURCED |

There are no UNSOURCED or THIN items. The OVERCLAIM items are Findings 1 and 2, both on screen only.

## Tool runs
- **fact_diff** (against the draft 3f text): 0 gone, 1 new. The "new" NASA mention is the extra "NASA's" in the new ch. 1 clause, which the tool files under its first line; it is intended. The Sources-line changes are the "said" wordings only, and I re-read each against its row. Both "SOURCES QUOTES NOT IN THE SCRIPT" warnings come from the draft 2 and draft 3 change logs, not from Sources (cosmetic). The on-screen leftovers list is empty.
- **contract_check (--stage script)**: 0 FAIL, 9 WARN. Every own sum is worked out again (I repeated c62-c66, c68, c69, c72, c73, c76, c82, c85, c112, c115, c119, c122, c125 by hand). 6 quotes match the ledger and 87 of 87 spoken numbers have rows. The x01-x03 warnings are rows never used. The amounts in words are periods and counts, not figures. The name warnings belong to the voice stage. REVIEWED-VERSION is answered by this review. LEDGER-CHANGED: PASS.
- **facts_check**: "no saved pulls" because this video has no research/data pulls. Every row rests on a saved copy in research/sources/, and I opened those copies.
- **ai_tells**: the KNOWN-WRONG list is empty and the SAME FACT TWICE list (F29) is empty. One self-answered question (allowed); F12 holds, with one storyteller.

Handoff: Fix first, to the scriptwriter. Two card wordings (lines 37 and 68) and nothing spoken changes. Then a short confirmation fact round on the new sha. No source needs re-reading for these fixes. Five notes above are optional. Report: content/2026-12-17-spacex-filings-story/audits/2026-12-18_fact_review_draft3g.md

Suggestion: have contract_check compare every bracketed tag carrying "(X'S WORDS)" or quote marks with its row's quote, and check that a card keeps the scope words (nameplate, LEO, in existence) of the row its spoken line uses (lessons i092 and N19).
