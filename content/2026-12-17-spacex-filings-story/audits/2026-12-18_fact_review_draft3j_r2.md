Script sha: e9e49ee94bcc
Claims sha: ee117d1738cf
Revision: fd33726
Claims blob: d80d9775c0c297107b86b87ac7318b0124a92bd5
Spoken sha: 5d21b6626e68
Screen sha: 4ab36934f413
Scope: full

# Fact review: 2026-12-17-spacex-filings-story, draft 3j, round 9 (fresh reviewer, 18 Dec 2026)

Fact integrity: FAIL

Read from the frozen copy: script.md, claims.yaml (132 rows c01-c132; no x rows), research/sources/*.txt, research/leads_not_used.md, visuals/spec.py, visuals/hook_page.py. Every one of the 106 primary rows' quotes was found in its saved copy (normalised for line breaks and table bars). I worked out every `own` row the script uses again (c64, c65, c66, c72, c73, c76, c82, c112, c115, c119, c121, c122): all match. I also opened the source passage behind each spoken claim made in words.

## Findings

1. **REAL (OVERCLAIM / N19). Line 66:** "According to SpaceX, that was also Starship's first paying mission." **Line 42:** "All of that research money went into a rocket that had not yet flown a single paying mission." The source (Q3 2026 release, line 16) says "our first **revenue-generating** Starship mission, delivering 26 Starlink V3 satellites". Those satellites are SpaceX's own (c87: "to our broadband constellation"). No customer paid for the flight. "Paying mission" tells the viewer that someone paid SpaceX to fly it. The filing does not say that, and a sharp viewer can attack it (N7). The paraphrase drops the filing's scope word. Line 42 rests on the same wording.
   Rewrites that keep to the source: line 66, "According to SpaceX, it was also the first Starship mission to bring in revenue." Line 42, "All of that research money went into a rocket that had not yet flown a mission that brought in revenue." The c87 says list and the Sources lines for chapters 3 and 6 follow the new words.
2. **cosmetic. Sources, chapters 4 and 7:** "Never 'the largest IPO ever' (x01)" and "never the press's $102bn, x02" point to rows that are no longer in claims.yaml. In this round they moved to research/leads_not_used.md. Fix: "(x01, research/leads_not_used.md)", and the same for x02.
3. **cosmetic. Sources, Close:** "97 of 131 rows are primary" is out of date. The ledger now has 106 primary rows of 132, and 88 of them rest on SpaceX's own filings. The spoken claim "most of them come from SpaceX's own filings" still holds. Only the note's count is wrong.
4. **safe-but-noted. Line 33:** "As of March 2026, one had been reflown 34 times." The 424B4 says "demonstrated the ability to refly a first-stage 34 times". This is close enough, and c16's note already keeps the filing's verb. Do not change it to "flown 34 times".
5. **safe-but-noted. Line 80:** "it is the share sale's cash that is being spent" is our reading. Cash is fungible, and the 30 Jun pile also held what was left from the bonds. The sizes behind it are right: c122 gives a gap of $9.96bn and c82 a fall of $10.15bn, from a pile built mainly by the $85.7bn net IPO proceeds (c38). Acceptable as said. "the share sale's cash" would be safer as "the cash from the share sale is being drawn down".
6. **safe-but-noted. Line 81:** "has not yet announced their date" is true of every filing saved, up to the 8-K of 7 Dec 2026. Check again on EDGAR before upload, as the c51 note says.
7. **safe-but-noted. visuals/spec.py and hook_page.py are still the starter template.** They hold no SpaceX cards. I checked the on-screen text in the script's bracketed visual notes instead: every figure there is in a row or in a saved source (9,600 satellites, 164 countries, 80% of mass, 540 of 650, 78 crew, $51.3bn at 8.28%, $16.8bn Texas, lock-up 8 Dec 2026 and 12 Jun 2027, Customer A 20.9% for 2025). When the cards are built, they must be checked against these notes. Line 66's card does not say "paying", but if a "FIRST PAYING MISSION" label is drawn it inherits finding 1.

Findings: 7

## Items

| Line | Item | Row(s) | Mark |
|---|---|---|---|
| 6 | $19.6bn building spend, $14.6bn revenue, Q3 2026 | c71, c51 | SOURCED |
| 7, 18 | March 2006, about 30 s, Pacific atoll; "the FAA thought" fuel leak | c03 (FAA 2Q06, lines 118-122) | SOURCED |
| 12-13 | three businesses; 12% / 36% / 52% said as one in eight, more than a third, about half | c52-c54, c64, c65 | SOURCED |
| 16 | 14 March 2002, Musk founder | c01 | SOURCED |
| 17 | first Reg D notice August 2002 (earliest in the EDGAR list) | c129 | SOURCED |
| 19-21 | 18 Aug 2006, $278m, milestone steps, +$118m, SpaceX over half, Silicon Valley | c09-c11, c123-c127 | SOURCED |
| 22 | financial struggles; Shotwell's challenge; quote word for word, in its own passage (N17 OK); interview 15 Jan 2013 (note 239) | c08 | SOURCED |
| 23-25 | Mar 2007, 300 km, roll; Aug 2008 collision; 28 Sep 2008 fourth try; FAA "first" said as the FAA's | c04-c07 | SOURCED |
| 28-31 | "few months later"; 23 Dec 2008, $1.6bn, 12 flights; through 2012; F9 4 Jun 2010; berthed 25 May 2012; Dragon "first" said as SpaceX's | c12-c15, c126, c128 | SOURCED |
| 32-33 | Dec 2015 landing, quote; by 2017 reuse; 34 refly | c16 | SOURCED (see 4) |
| 36-38 | Starlink 2019 / 2020; "largest" said as SpaceX's; millions of subscribers | c18, c21 | SOURCED |
| 39-42 | $3.9bn to $11.4bn; profit $0.47bn to $4.4bn > rocket sales $4.1bn; most mass to orbit; rocket sales $3.6/3.8/4.1bn; $3bn Starship R&D | c27-c30, c20, c34 | SOURCED |
| 42 | "not yet flown a single paying mission" | c87 | OVERCLAIM (1) |
| 46-50 | prospectus June 2026; xAI 2 Feb 2026; common control; 34%/yr; 2025 loss; AI revenue sources; -$6.4bn > $4.4bn | c02, c35, c44, c112, c26, c132, c121 | SOURCED |
| 51-52 | sale closed 15 Jun 2026; option in full; $85.7bn net; use-of-proceeds order | c37, c38, c39 | SOURCED |
| 55 | bonds later in June; bridge loan repaid in full (10-Q Q3, line 801: "In June 2026 ... repaid") | c45 | SOURCED |
| 56-61 | Q3 sales up, AI fastest; nine months 705 = reported total; gap about $10bn; cash and securities -$10.15bn; $2.18 a dollar | c51, c54, c66, c122, c82, c73 | SOURCED |
| 64-65 | $13.7bn to $27.1bn; building grew faster; backlog $28.4bn to $63bn, part deferred revenue | c98, c99, c119, c83, c84 | SOURCED |
| 66 | first orbital Starship flight, Q3 2026, Starlink V3 | c87 | SOURCED |
| 66 | "first paying mission" | c87 | OVERCLAIM (1) |
| 67-68 | Louisiana, 2029; 1.7 GW nameplate; 2028 quote word for word | c91, c94, c90 | SOURCED |
| 71 | Starlink Q3 $2.37bn against $1.19bn; AI's first operating profit, checked at every published level (2023/2024/2025 years -3,973 / -1,561 / -6,355; Q1, Q2 and Q3 2025 and the derived Q4 2025; Q1, Q2 2026; six and nine months: all losses; Q3 2026 +431) (N20 OK, unit "quarter" said) | c56, c57 | SOURCED |
| 72-73 | 20.9% for 2025 (the column checked); CEO/CTO/chairman; 82.3%; dependence on Musk listed as a risk | c23, c02, c40, c41 | SOURCED |
| 74 | 35 against 44 launches; ARPU $69 against $83, consumer subscribers up | c97, c131, c86 | SOURCED |
| 75-77 | 20 Oct 2026 committee; 7 Dec quote word for word; dissolved; stand-alone; open questions | c48, c49 | SOURCED |
| 80-83 | payers in order; Starlink Mobile H1 2027; 12 Jun 2027 lock-up on all of Musk's shares; both closing quotes word for word | c10, c13, c21, c37, c45, c95, c43, c39 | SOURCED (see 5, 6) |
| 86 | "most of them come from SpaceX's own filings" | ledger count | SOURCED (note stale, 3) |

## Tool runs

- **ai_tells (round 9):** the KNOWN-WRONG list is empty and the SAME FACT TWICE list is empty. The rhythm is within limits. There is one self-answered question, the Payoff's (allowed once). Repeated 4-word phrases look deliberate. One opener repeats ("That year" / "That business"); that is a matter of style, not fact.
- **fact_diff (against draft 3i as reviewed):** 0 gone, 0 new. The only change is in the chapter 4 Sources note, which now matches the new spoken words "That year, its sales came from ..." (c132). I read the changed sentence: it is in the past tense for 2025, and c132's segment description supports it. Two WARN "Sources quotes not in the script" lines quote old Changes-log entries (draft 3), not current Sources. They are harmless.
- **contract_check (stage script):** 0 FAIL, 3 WARN. All 87 spoken numbers and all 6 quotes are in the ledger, and every own sum was worked out again with a PASS. The WARN lines are the number words (all turns of phrase or counts said in the same sentence), names not yet voiced, and REVIEWED-VERSION (claims sha changed when x01-x03 moved out). LEDGER-CHANGED is a PASS: no says or quote changed. The saved output starts at c62 (71 lines), so I worked out c64-c66 and the earlier rows myself.
- **facts_check:** "no saved pulls in research/data". The video uses saved pages only (research/sources/), and I checked all 106 quotes against those copies myself: all found. No row is left that cannot be checked again.

Done: full fact review of draft 3j against claims.yaml and the saved sources; report at content/2026-12-17-spacex-filings-story/audits/2026-12-18_fact_review_draft3j_r2.md.
Checks run: read the four launcher outputs (ai_tells, fact_diff, contract_check 0 FAIL / 3 WARN, facts_check no pulls); all 106 quotes found in their saved copies; 12 own rows worked out again; AI "first" checked at every level.
Open doubts: "paying mission" against the filing's "revenue-generating" (lines 42, 66); Payoff line 80 is our reading; next results date to re-check on EDGAR before upload.
For the next stage: scriptwriter fixes finding 1 (two lines and c87's says), then a short confirmation fact round with the new sha; findings 2-3 are notes only.
Definition of done met: yes (review complete; verdict Fix first).
Suggestion: NEW - have contract_check compare each says phrase's key words with the row's quote and flag a synonym swap on a scope word (here "paying" for "revenue-generating", c87); evidence: this finding passed eight rounds because the ledger's own "fact" line had already made the swap.
