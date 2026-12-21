Script sha: f5277baf9362
Claims sha: 86c246408bd4
Revision: b3b115a
Claims blob: 26cc16b146eac433d2d19f6a72f5b25e09ff5d20
Spoken sha: ffa225f5754f
Screen sha: 6e269af37661
Scope: full

# Fact review, draft 4, round 32 (2026-12-17-spacex-filings-story), 20 Dec 2026

Fact integrity: FAIL

I read the text files from the frozen copy at /tmp/review/2026-12-17-spacex-filings-story_2026-12-20_fact_4/. Between round 31 (7b5aaf2) and this round (b3b115a), the only change to the video's text is three `sub=` strings in visuals/panels.py: `bridge`, `grew` and `cashin`. script.md, claims.yaml and spec.py are byte for byte what round 31 read (the Script, Claims and Screen shas match). Round 30 passed the spoken text and Sources, so this round does two jobs. First, it confirms the three fixes against the saved files in research/sources/. Second, it checks every drawn panel (the 120 `PN` names in spec.py) whose source line or kick names a document, and confirms that the named document holds each figure and quote on the card. The panel source lines in charts.py name no document.

## Findings

1. **REAL, wrong source on screen (carried, missed in rounds 29-31). P47, the third box of panel `flight` (panels.py 354, drawn at spec.py 326), small print "STARSHIP V3 (PLAN): 100 TONNES TO ORBIT, FULLY REUSABLE".** The card's source line reads only "SpaceX Q3 2026 release". The Q3 release (spacex-2026-10-20-ex99-1-q3-release.txt) has no 100-ton figure for Starship: its only "tons" hits are the launch table's payload rows, and "fully reusable" appears 0 times. The figure comes only from the 424B4, row c88: "Starship V3 is designed to deliver 100 metric tons to Earth's orbit in a fully reusable configuration". The scene's bottom line (spec.py 324) names the 424B4, but the card itself points at the wrong document. That is the same class as round 31's `bridge` finding. Spoken text: none (c88 is on screen only, with says: []). Fix: sub = "SpaceX Q3 2026 release; 424B4 (Starship V3 plan)".
2. safe-but-noted. In `bonds` (sub "SpaceX 8-Ks of 23 and 26 June 2026") and `buyers` (sub "SpaceX 424B4; 8-K 26 Jun 2026"), the total "$25B" is not printed in either 8-K. Both 8-Ks list the five series, $7.0 + $6.0 + $6.0 + $2.5 + $3.5 billion, "collectively, the Notes", and row c45 cites the 26 Jun 8-K for "25 billion ... in five series" (sum c63). A viewer who opens the named 8-K finds every part of the figure, so I do not class this as wrong. The Q2 release ("closed a $25 billion inaugural bond issuance") and the Q2 10-Q ("aggregate principal amount of $25,000 million") print the total. Optional: add "Q2 2026 release" to both source lines.
3. safe-but-noted. `times46` shows "$85.7B RECEIVED" (sub "Our arithmetic; SpaceX 424B4; 8-K"). The 424B4 prints "$85.7 billion if the underwriters exercise their option", and the 15 Jun 8-K says the extra shares were sold. The amount actually received, 85,675, is in the Q3 release (c38), which the scene line (spec.py 235) names. The card's sources hold the figure.
4. safe-but-noted. In `pays4`, the phrase "ITS PROFIT ABOUT DOUBLE A YEAR EARLIER" is our ratio, c169 (2,367 / 1,190 = 1.99). The card does not say "our arithmetic". Both figures are in the named Q3 release (row c56).
5. safe-but-noted (carried from round 31, findings 4-7; nothing has changed). The 67% box runs ahead of the voice in P46. The hook_page.py comments give the old seconds. The c170 / THIN list and "date not yet announced" (re-check on the upload day) still stand. Three MONTH WITHOUT A YEAR lines take their year from the sentence before. One addition on c170: the Q2 10-Q's own sentence, "Our primary sources of liquidity are ... cash and cash equivalents of $93,522 million ..., short-term marketable securities of $6,487 million", supports the `bothcash` card fully. Only the row's quote is THIN.

Findings: 5
REAL: 1

## Items

| Item (screen) | Mark |
|---|---|
| `grew` fix: "SpaceX 424B4 (31 Dec 2025); 10-Q Q3 2026 (30 Sep 2026)": $28.4B = 424B4 "Backlog totaled $28,377 million as of December 31" (saved line 15621); $63B = Q3 10-Q "Backlog totaled $62,959 million as of September 30, 2026" (line 584) | CONFIRMED |
| `cashin` fix: "SpaceX 10-Qs for Q2 and Q3 2026; our arithmetic": $9.6B = c76 = 13,097 (Q3 10-Q: 4,120 + 8,977, line 1861) - 3,466 (Q2 10-Q: 351 + 3,115, line 1742) = 9,631 | CONFIRMED |
| `bridge` fix: "SpaceX 8-Ks of 23 and 26 June 2026; 10-Q Q2 2026": $25B (10-Q Q2 line 1709; the 26 Jun 8-K's series); bridge loan $20,000 million, March 2026 (10-Q Q2 line 792); repaid in full, remainder for general corporate purposes (23 Jun 8-K line 59; 10-Q Q2 line 1709) | CONFIRMED |
| `flight` 100 tonnes, fully reusable | SOURCED (c88), card source line wrong (finding 1) |
| `flight` first orbital flight, 26 Starlink V3, first revenue-generating mission; `louisiana` thousands of flights, 2029; `l35` 35 against 44 (release table "35 / 38 / 44") | SOURCED in the named release |
| `v3` up to 60 a launch (424B4); `lockup` June 12, 2027; `alone` 82.3%; `orbitq` quote; `anthropic` / `yearly` $1.25B a month, May 2029, 90 days; `terafab` "with Tesla and Intel" (424B4) and over $16.8B (Texas, 6 Aug 2026); `merge` 2 Feb 2026; `berth` / `reuse_how` / `lead3` / `launch_share` (170, over 80%) | SOURCED in the named documents |
| `founded`, `recast`, `landing`, `constellation`, `incr`, `struggle`, `shotq` / `who` (NASA interview, 15 Jan 2013, SP-2014-617 endnote), `dissq` quotes | word for word in the saved files |
| `lease` / `appol` $51.3B, about 8.28%, about five years (8-K filed 4 Dec); `custb` / `onethird` Customer B 34.5%, SI segment; `committee` 20 Oct 2026; `dissolved` stand-alone; `air2` first half of 2027 (release), 30 Nov 2027, $8.5B, $11.1B (10-Q) | SOURCED |
| `pile` $100B (Q2 release), $93.5B and $6.5B (10-Q Q2); `bondsheld` $51.3B (51,294) and $38.5B (38,487), Q3 10-Q; `sales2` 27,083 and 13,714 (Q3 release); `payhow` / `carried` $396M, 18 milestones, $454M (SP-2014-617); FAA cards (fuel leak, about 30 s, about 300 km, "expended first stage to collide with the second", "privately-developed") | SOURCED |
| `bonds` / `buyers` $25B; `times46` $85.7B; `pays4` about double | safe-but-noted (findings 2-4) |
| Dates against fiscal year ends: calendar year; Q3 = July to September; nine months to 30 Sep | correct |

## Tool runs

- ai_tells (2026-12-20_ai_tells_fact_draft4_round32.txt): KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. MONTH WITHOUT A YEAR has the same 3 lines as before (finding 5). The rest is style, the same as round 31.
- fact_diff (2026-12-20_fact_diff_fact_draft4_round32.txt): it compares against the pictures-review copy (3z), so it again lists 93.5bn and 6.5bn and three changed Sources lines. These are the draft-4 changes that round 30 re-read and passed. On-screen text left behind: none. It cannot see a card's source line (finding 1).
- contract_check (2026-12-20_contract_check_fact_draft4_round32.txt): 0 FAIL, 3 WARN. Every own sum shown is worked out again and passes. 98 of 98 spoken numbers are in the ledger, and 3 quotations match word for word. The amounts written in words are turns of phrase, and NAMES is a voice item. REVIEWED-VERSION warns that round 31 failed, which this round answers. LEDGER-CHANGED passes. The printed output starts at c62, so the lines for the rows before it are not in the file.
- facts_check (2026-12-20_facts_check_fact_draft4_round32.txt): "no saved pulls". This video uses no data pulls, and every figure checked here was found in research/sources/.
- My card asks me to run contract_check and facts.py myself. The brief says not to run tools and to read the launcher's outputs, so I followed the brief.

Handoff (six lines):
1. Stage: fact review (gate 4), draft 4, round 32, screens only (the spoken text is unchanged). Verdict: Fact integrity: FAIL.
2. The three round-31 fixes (`grew`, `cashin`, `bridge`) hold against the saved filings.
3. REAL: 1. `flight` (panels.py 354): "100 TONNES TO ORBIT, FULLY REUSABLE" is from the 424B4 (c88), but the card's source line names only the Q3 release.
4. Fix: sub = "SpaceX Q3 2026 release; 424B4 (Starship V3 plan)". Re-render `flight`. No script or ledger change.
5. Next: the art-director edits panels.py, then a short confirmation fact round on the new revision. Optional: add "Q2 2026 release" to the `bonds` and `buyers` source lines (finding 2).
Suggestion: have contract_check map each panel item's figure to its claims row and fail when the row's saved file is not one of the documents the panel's `sub` names (allowing "our arithmetic" for kind: own rows); this would have caught `flight` and round 31's three cards in one pass instead of four rounds.
