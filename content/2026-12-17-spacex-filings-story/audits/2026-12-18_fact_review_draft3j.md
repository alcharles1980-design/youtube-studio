Script sha: e9e49ee94bcc
Claims sha: e80367bc2cce
Revision: 6ed10e3
Claims blob: 4cc8b16f75463d3ac3c1a38bad987dd96477b2be
Spoken sha: 5d21b6626e68
Screen sha: 4ab36934f413
Scope: full

# Fact review, draft 3j (round 8), 2026-12-17-spacex-filings-story

Reviewed cold and in full, from the frozen copy at `/tmp/review/2026-12-17-spacex-filings-story_2026-12-18_fact_3j/`. I read script.md, claims.yaml (135 rows) and the saved copies in research/sources/. I checked all 106 quoted rows against their saved copies, with whitespace, quote marks and table bars normalised. Every quote was found. For every spoken line, I re-read the source passage. The only spoken change since 3h is line 50 (row c132, re-opened as LEDGER-CHANGED asks).

Fact integrity: PASS

## Findings
There are no REAL findings. Worst first:

1. **safe-but-noted (c132, line 50, re-opened):** "That year, its sales came from advertising on X, and from subscriptions, data deals and access to its Grok AI models." The 424B4 (MD&A, Revenue - AI, saved lines 5386-5388) gives two sources of revenue: "(i) the sale of ad products displayed on its X platform, and (ii) providing AI solutions and infrastructure, which includes subscription-related offerings, data licensing arrangements, and API access to Grok models". The 2025 vs 2024 note (lines ~6290-6296) shows that 2025's sales came from those same parts: advertising up $116m, X and Grok subscriptions up $365m, data licensing up $88m.
   - The sentence holds. It is not an N19 widening, because "came from" covers both of the filing's sources.
   - "That year" (2025) is the needed scope word (N14). The Q2 2026 release says 2026 AI sales came mainly from cloud services agreements, so the line must not go back to the present tense of draft 3i.
2. **safe-but-noted (line 17, c129):** "SpaceX filed its first notice of a private share sale with the SEC in August 2002." The 2002 filing is a paper REGDEX notice (Rule 506, item 06). The saved list does not say what kind of security was offered. Only the 2009 Form D shows equity (`isEquityType: true`). The claim is very likely true, but "share" goes one word past the source. If you want it exact: "its first notice of a private sale of its securities".
3. **safe-but-noted (line 80, Payoff):** "it is the share sale's cash that is being spent". This says a money flow directly (N9). It is supported as a reading: $85.7bn of the $100.0bn pile at 30 Jun came from the IPO (c38, c78, c79), and the pile fell $10.15bn (c82). Line 60's wording ("the pile built up by the share sale was shrinking") is the safer form. "now" rests on the Q3 2026 figures, so re-check it once the Q4 release is out (c51, stale_after 2027-01-15).
4. **safe-but-noted (line 30, c128):** "which carried on through 2012". NASA SP-2014-617 gives no payment dates, only demonstration flights to May 2012. The ledger already says not to give exact payment dates.
5. **safe-but-noted (line 66):** "Starship made its first orbital flight". This is the release's own claim ("our first orbital Starship flight"). The attribution comes in the next sentence ("According to SpaceX, that was also..."). The risk is low.
6. **safe-but-noted (process):** fact_diff's baseline is the script "as the draft-3i review saw it", but no `2026-12-18_fact_review_draft3i.md` exists in audits/. I diffed drafts/script_draft3h.md and drafts/script_draft3i.md against script.md myself. The only differences are line 50, its Sources line and the header.
7. **safe-but-noted (tool):** both of fact_diff's "SOURCES QUOTES NOT IN THE SCRIPT" WARNs point at the Changes history (the draft 3 and draft 2 entries), not at live Sources lines. They are false positives.
8. **safe-but-noted (screen):** visuals/spec.py is still the starter template, with example cards only. I checked on-screen text from the bracket notes in script.md. The cards need this check again when the picture plan is written.
9. **cosmetic (line 100, Sources):** "97 of 131 rows are primary" is stale. contract_check counts 135 rows, 106 of them primary. The spoken "most of them" is still true.
10. **cosmetic (Changes):** there are no entries for drafts 3h, 3i and 3j. The c132 line and its "That year" scoping are recorded only in c132's note.
11. **cosmetic (line 68 card):** the source "8-K 1 Dec 2026" is the 8-K filed 4 Dec 2026, which reports an event of 1 Dec (c50). Write "8-K of 4 Dec 2026".
12. **cosmetic (line 38 card; also F4 at line 50):** "164 COUNTRIES AND MARKETS" drops the filing's "territories" ("164 countries, territories, and other markets"). Separately, the new line makes two sentences in a row start with "That" ("That year..." / "That business..."). This is a style point, not a fact.

Findings: 12

## Items
| Item (line) | Row(s) | Mark |
|---|---|---|
| $19.6bn building, $14.6bn sales, Q3 2026 (6) | c71, c51 | SOURCED |
| March 2006, ~30 s, Pacific atoll; fuel leak (7, 18) | c03 | SOURCED |
| Promise shares 1/8, >1/3, ~1/2 (13) | c65, c64 (ours) | SOURCED |
| 14 Mar 2002, Musk founder (16) | c01, c02 | SOURCED |
| First Reg D notice, Aug 2002 (17) | c129 | SOURCED (finding 2) |
| 18 Aug 2006, $278m, milestones, steps (19-20) | c09, c10, c126, c127 | SOURCED |
| NASA added; SpaceX over half; Silicon Valley (21) | c11, c124, c123 | SOURCED |
| Shotwell, president; struggles; quote (22) | c08 (word for word, own sentence, N17) | SOURCED |
| Mar 2007, ~300 km, roll; Aug 2008; 28 Sep 2008; FAA "first" (23-25) | c04, c05, c06, c07 | SOURCED (attributed, N20) |
| 23 Dec 2008, $1.6bn, 12 flights (29) | c12, c13 | SOURCED |
| Milestones through 2012 (30) | c128 | SOURCED (finding 4) |
| 4 Jun 2010; berthed; first commercial cargo both ways; crew (31) | c14, c15, c17 | SOURCED |
| Dec 2015 landing, quote; 2017 reuse; 34 reflights (32-33) | c16 | SOURCED |
| Starlink 2019/2020; largest LEO (36-37) | c18 | SOURCED |
| Starlink $3.9bn to $11.4bn; $4.4bn profit > $4.1bn rocket sales (39-40) | c30, c29, c27 | SOURCED |
| Most mass to orbit 2025 (41) | c20 | SOURCED |
| Rockets grew slowly; $3bn Starship R&D; no paying mission yet (42) | c27, c28, c34, c87 | SOURCED |
| Prospectus Jun 2026; xAI 2 Feb 2026; recast (46-48) | c02, c35, c44 | SOURCED |
| ~34% a year; 2025 operating loss (49) | c112 (ours), c26 | SOURCED |
| AI sales sources, 2025 (50) | c132 | SOURCED (finding 1) |
| AI lost $6.4bn > Starlink profit (50) | c121, c29 | SOURCED |
| Share sale; option in full; 15 Jun; $85.7bn; use of proceeds (51-52) | c37, c38, c39 | SOURCED |
| Bonds later that month; bridge loan in full; rest general (55) | c45 (+10-Q: March 2026, $20,000m) | SOURCED |
| Q3 sales up, AI fastest (56) | c51, c54 | SOURCED |
| Nine-month sum $705m = reported (57-58) | c66 (ours), c58 | SOURCED |
| ~$10bn gap; pile fell about as much; 84% AI; $2.18 (59-61) | c122, c82, c72, c73 (ours) | SOURCED |
| 9M sales $13.7bn to $27.1bn; building faster (64) | c99, c98, c115, c119 | SOURCED |
| Backlog defined; $28.4bn to $63bn (65) | c83, c84 | SOURCED |
| Starship first orbital / first paying (66) | c87 | SOURCED (finding 5) |
| Louisiana 2029; 1.7 GW nameplate; 2028 quote (67-68) | c91, c94, c90 | SOURCED |
| Starlink Q3 profit up; AI first quarterly operating profit (71) | c56, c57: every published level checked (2023-25 years; Q1 2025-Q2 2026 quarters; 9M) | SOURCED (N20) |
| 20.9%; Musk titles; 82.3%; dependence risk (72-73) | c23, c02, c40, c41 | SOURCED |
| 35 vs 44 launches; ARPU lower than a year before (74) | c97, c86, c131 | SOURCED |
| 20 Oct committee; 7 Dec quote; dissolved; stand-alone (75-76) | c48, c49 | SOURCED |
| Payoff sequence; share sale's cash (80) | c123, c129, c10, c13, c21, c37, c38, c45, c122, c82 | SOURCED (finding 3) |
| Next results undated; H1 2027 airwaves; 12 Jun 2027 lock-up (81-82) | c51 note, c95, c43 | SOURCED |
| Two closing quotes (83) | c10, c39 | SOURCED |
| Screen figures (all brackets) | c11, c17, c19, c21, c24-c33, c36, c42, c50, c52-c62, c63, c68-c70, c76, c78-c81, c85, c88, c92, c96, c116-c118, c125 | SOURCED (findings 9, 11, 12) |

Dates match SpaceX's fiscal year, which is the calendar year: "three months to September 2026" = Q3, and "first nine months of 2026" = 9M. There are no accusation words.

## Tool runs
- **contract_check:** 0 FAIL, 10 WARN.
  - x01-x03 are secondary or not re-checkable; none is used in the script.
  - The 12 amounts written in words are counts and periods. "Three questions" and "three things" each list three items.
  - The NAMES warnings are for the voice stage.
  - REVIEWED-VERSION is answered by this review.
  - LEDGER-CHANGED c132 was re-opened: see finding 1.
  - Quotes 6/6 PASS; numbers 87/87 PASS; own sums all worked out again. I also re-did c64-c66, c72, c73, c82 and c122 by hand.
- **fact_diff:** 0 gone, 0 new; the Sources line edited for chapter 4 was c132's said-phrase (read). The two WARNs are explained in finding 7. On-screen leftovers: none.
- **facts_check:** "no saved pulls", because this video has no research/data pulls. All 106 quoted rows rest on saved copies in research/sources/, and every quote was found in its copy.
- **ai_tells:** the KNOWN-WRONG list is empty and SAME FACT TWICE (F29) is empty. There is one self-answered question (allowed). The same-opener hit is finding 12, and F12 holds.

Handoff (fact-checker, 18 Dec 2026): Facts: PASS, 0 REAL.
Draft 3j, script sha e9e49ee94bcc; only spoken change since 3h is line 50 (c132), checked against the 424B4's revenue description and its 2025 revenue note.
Next: the showrunner runs `review.py save fact`, then `engine.py next`.
Findings 2-5 are optional wording tightenings; 9-12 are cosmetic; re-check lines 80-81 when Q4 2026 results are out.
Report: content/2026-12-17-spacex-filings-story/audits/2026-12-18_fact_review_draft3j.md
Suggestion: NEW - have fact_diff skip the "## Changes" section when it lists SOURCES QUOTES NOT IN THE SCRIPT, and have it fall back to the newest drafts/ copy when the baseline review file it names is missing from audits/ (both seen this round, findings 6-7).
