Script sha: 75434a332fba
Claims sha: c18f97d18d6b
Revision: c2feb16
Claims blob: d27a8cf63fb1a1ea1555eec583be1e99bcb3a32b
Spoken sha: ec300c84ed90
Screen sha: 4ab36934f413
Scope: full

# Fact review, draft 3h, round 6 (fact-checker, fresh context, 18 Dec 2026)

I read the frozen copy of script.md, claims.yaml and research/sources/, plus SCRIPT_FLAWS section C and RULES R3, R5 and R9. Draft 3h differs from draft 3g only in on-screen notes, on lines 37, 38, 65, 66, 68 and 81 (I diffed drafts/script_draft3g.md against script.md), and in the header. The spoken text (Spoken sha unchanged) and the ledger (LEDGER-CHANGED: PASS, same blob) are the same as last round. Because the scope is full, I still checked the whole script again:
- With my own throwaway script in /tmp, I matched every quoted row (105 of 105) against its saved file. All of them matched.
- I worked out the `own` sums the script uses again by hand.
- I checked every changed card against the words in its source.

Fact integrity: PASS

## Findings
No REAL findings. Both REAL findings from round 5 are fixed:
- Line 37 now reads `"LARGEST LEO CONSTELLATION IN EXISTENCE" (SPACEX'S WORDS)`. These words appear in the 424B4 exactly ("had deployed the largest LEO constellation in existence", c18).
- Line 68 now reads `1.7 GW OF NAMEPLATE COMPUTE`. This keeps the release's scope word ("Expanded nameplate compute to 1.7 GW as of September 30, 2026", c94; N19).

Findings: 0

Safe-but-noted (no change required):
- Line 68 card, `AN AVERAGE RATE OF ABOUT 8.28%`: the 8-K of 4 Dec 2026 says "weighted-average rate of approximately 8.28%". The card drops "weighted", which is cosmetic. `CHIP EQUIPMENT` is a plain gloss of "graphics processing unit pods and related equipment", which is fine.
- Line 38 card, `164 COUNTRIES AND MARKETS`: the 424B4 says "164 countries, territories, and other markets". The card shortens this without widening it, which is cosmetic.
- Line 80, "it is the share sale's cash that is being spent": the figures support it (c122, c82 with c38), but cash is fungible (N9). "the cash raised by the share sale that is being drawn down" would be tighter. This was noted last round.
- Line 30, "carried on through 2012": NASA gives no payment dates (c128). "into 2012" would be safer.
- Line 81, "has not yet announced their date": re-check this before upload (N10), as the Sources line says.
- Line 17, "first notice of a private share sale ... August 2002": this "first" rests on one index, EDGAR's (c129).

## Items
| Item (line) | Row(s) | Mark |
|---|---|---|
| $19.6bn building vs $14.6bn sales, Q3 2026 (6) | c71, c51 | SOURCED |
| March 2006, atoll, about 30 s; fuel leak "the FAA thought" (7, 18) | c03 | SOURCED |
| 1 in 8 / over a third / about half (13) | c65, c64: 1,767 / 5,248 / 7,560 of 14,575 = 12.1 / 36.0 / 51.9% | SOURCED (own, re-done) |
| 14 Mar 2002, Delaware, Musk founder (16) | c01, c02 | SOURCED |
| First Reg D notice, Aug 2002 (17) | c129 | SOURCED (note) |
| 18 Aug 2006, $278m, paid per milestone; financial milestones first; reviews and tests (19-20) | c09, c10, c126, c127 | SOURCED |
| NASA added $118m; SpaceX over half, 454 / 850 = 53% (21) | c11, c124, c125 | SOURCED (own, re-done) |
| Silicon Valley rounds; financial struggles; Shotwell quote, in its own sentence (21-22) | c123, c08 | SOURCED, N17 OK |
| Falcon 1 attempts 2007 / Aug 2008 / 28 Sep 2008; FAA "first" (23-25) | c04-c07 | SOURCED (attributed) |
| 23 Dec 2008, $1.6bn, 12 flights (28-29) | c12, c13 | SOURCED |
| F9 4 Jun 2010; Dragon 25 May 2012; crew; 78 crew (31) | c14, c15, c17 | SOURCED |
| 2015 landing quote; by 2017 routine; 34; 540 of about 650 (32-33) | c16, c19 | SOURCED |
| Starlink 2019 / 2020; largest LEO constellation, speech and card (36-37) | c18 | SOURCED (card fixed) |
| About 9,600 satellites, about 10.3m subscribers, 164 (38 card) | c21, 424B4 text | SOURCED |
| Starlink $3.9bn to $11.4bn, 2.9x; profit $4.4bn > rockets $4.1bn (39-40) | c30, c29, c27, c68 (11,387 / 3,869 = 2.94) | SOURCED |
| Most mass to orbit 2025; 170 missions (41) | c20 | SOURCED (attributed) |
| Rocket sales slow; $3bn Starship R&D; no paying mission yet (42) | c27, c28, c34, c87 | SOURCED |
| xAI 2 Feb 2026; common control recast; about 34% a year; 2025 group loss (47-49) | c35, c44, c112 (34.08%), c26 | SOURCED (own, re-done) |
| AI lost $6.4bn > Starlink $4.4bn (50) | c121, c31, c29 | SOURCED |
| $85.7bn net, 15 Jun 2026; option exercised; use of proceeds order (51-52) | c37, c38, c39 | SOURCED |
| Bonds, bridge loan repaid in full (55) | c45 | SOURCED |
| Q3 sales up 161%, AI fastest (56) | c51, c54 | SOURCED |
| 9M sum 5,211 - 1,211 - 3,295 = 705 = reported (57-58) | c59-c61, c58, c66 | SOURCED (own, re-done) |
| About $10bn gap: 19,593 - 9,631 = 9,962 (59) | c71, c74-c76, c122 | SOURCED (own, re-done) |
| Cash + securities 100,009 to 89,855, -10,154 (60) | c78, c79, c82 | SOURCED (own, re-done) |
| 84% AI; 16,444 / 7,560 = $2.18 (61) | c72, c73 | SOURCED (own, re-done) |
| 9M sales $13.7bn to $27.1bn; capex 3.47x (64) | c98, c99, c106, c107, c115, c119 | SOURCED |
| Backlog $28.4bn to $63bn; 2.2x; about 67% "expected as revenue within a year" (65 card) | c84, c83 ("expected to be recognized within one year"), c85 | SOURCED |
| Starship first orbital flight, first paying mission; 99% aim "against the historical average" (66 card) | c87, c88 note (424B4: "relative to the historical average launch cost") | SOURCED |
| Starbase Louisiana, 2029 (67) | c91 | SOURCED |
| 1.7 GW nameplate (speech and card); orbital AI quote; lease up to $51.3bn, 8.28%; Terafab "more than $16.8bn of capital investment", Texas (68) | c94, c90, c50, c92 | SOURCED |
| Starlink Q3 $2,367m vs $1,190m; AI first quarterly operating profit +$431m (71) | c56, c57 (N20 checked last round, ledger unchanged; unit "operating profit", "in that quarter on its own") | SOURCED |
| Customer A 20.9% (72); Musk's titles, 82.3%, dependence risk (73) | c23, c02, c40, c41 | SOURCED |
| 35 vs 44 launches; ARPU lower than a year before (74) | c97, c131, c86 | SOURCED |
| 20 Oct 2026 committee; 7 Dec quote; 180-day lock-up 8 Dec (75-76) | c48, c49, c42 | SOURCED |
| Results date not announced; airwaves deal "expected to close" H1 2027 (81 card) | c51 note, c95 (release: "expected to close in the first half of 2027") | SOURCED |
| 12 Jun 2027 Musk lock-up (82); NASA and prospectus quotes (83) | c43, c10, c39 | SOURCED |

None of the items is UNSOURCED, THIN or an OVERCLAIM.

## Tool runs
- **fact_diff** (against the script the draft 3g review saw): 0 gone, 0 new, and no Sources lines changed. The two "SOURCES QUOTES NOT IN THE SCRIPT" warnings quote old change-log entries (draft 3 and draft 3d), not Sources lines, so they are cosmetic. The list of on-screen leftovers is empty.
- **contract_check --stage script**: 0 FAIL, 9 WARN.
  - 28 own rows were worked out again and PASS. I repeated c64, c65, c66, c68, c73, c82, c112, c122 and c125 by hand.
  - 6 quotes and 87 of 87 spoken numbers are in the ledger.
  - x01-x03 are secondary lead-only rows that the script never uses.
  - The amounts written in words are counts and periods, not figures.
  - The NAMES warnings belong to the voice stage.
  - This review answers REVIEWED-VERSION. LEDGER-CHANGED is PASS.
- **facts_check**: "no saved pulls", because this video has no research/data pulls. Every row rests on a saved copy in research/sources/, and all 105 quoted rows were found in their copies.
- **ai_tells**: the KNOWN-WRONG list is empty and SAME FACT TWICE (F29) is empty. There is one self-answered question (allowed), and F12 holds.

Handoff (fact-checker, 18 Dec 2026): Facts: PASS, 0 REAL.
Draft 3h, script sha 75434a332fba; only card wordings changed since 3g, all checked against their sources.
Next: the showrunner runs `review.py save fact`, then `engine.py next` (the opening stage 4b).
Six safe-but-noted items above are optional; re-check line 81's results date before upload.
Report: content/2026-12-17-spacex-filings-story/audits/2026-12-18_fact_review_draft3h.md
Suggestion: when fact_diff shows 0 gone / 0 new and only the Screen sha changed, have the launcher print the changed card lines with each row's quote beside them, so a confirmation round can be checked directly.
