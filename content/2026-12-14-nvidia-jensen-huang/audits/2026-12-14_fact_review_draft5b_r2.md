Script sha: 96dd970b459b
Claims sha: 3af1f3d8f501
Revision: 0d0f3ec
Claims blob: ec6da39d222479d02bd65b2ef9b74f4920e52be0

# Fact review, script draft 5b (round 2), 14 Dec 2026: Fix first (1 REAL)

Fact integrity: FAIL

Fresh fact-checker, read-only (saved verbatim by the showrunner). Before starting I checked that script.md and claims.yaml still match the stamp (sha256 96dd970b…, 3af1f3d8…; HEAD 0d0f3ec). The only uncommitted file is voice/lines.json.

## REAL findings

**1. Line 59 (spoken) and spec.py line 250 (screen card): "for the first time" is true only for full years. This is an OVERCLAIM.**
Script: "Yet in the same year, for the first time in NVIDIA's market figures, which go back to the year to January 2014, data centres outsold gaming." Screen card: FISCAL 2023 / "FOR THE FIRST TIME / DATA CENTRES OUTSOLD GAMING".
- **What the ledger checked:** c253 compares the **annual** market tables only (FY2014-FY2023). On that basis it is right: in FY2022 gaming was $12,462m and data centre $10,613m, and in FY2023 data centre was $15,005m against gaming $9,067m.
- **What contradicts it:** NVIDIA's own **quarterly** market figures. Its results release of 19 Aug 2020 (8-K, accession 0001045810-20-000145, EX-99.1 q2fy21pr.htm, read from SEC EDGAR with curl) gives for the quarter to 26 Jul 2020 (fiscal 2021): "Record Data Center revenue of $1.75 billion"; Gaming: "Second-quarter revenue was $1.65 billion".
- **Why it matters:** data centres outsold gaming in a quarter more than two years earlier. A viewer will hear "first time ever". "In the same year" sets the date, not the unit being compared.
- **Rewrite (spoken), within Sources:** "Yet that year, for the first full year in NVIDIA's market figures, which go back to the year to January 2014, data centres outsold gaming."
- **Rewrite (screen):** card kick "FOR THE FIRST FULL YEAR".
- **Ledger and Sources:** update c253's `says`; add to c253's note that the comparison is by year and that the quarter to 26 Jul 2020 had data centres ahead; keep a copy of the 19 Aug 2020 release in research/sources/; change the Chapter 3 Sources line ("nothing is claimed for earlier years") to name the full-year scope.

No other item is UNSOURCED or an OVERCLAIM.

## Safe-but-noted
1. **Line 8 (THIN).** "nearly went under after its very first chip": the Hook Sources line cites only c11 and c12. The near-bankruptcy is in c19 (NTU blog: "in a near-death brush with bankruptcy"). Timing holds (NV1 May 1995; trouble 1996). Add c19 to the Hook line.
2. **Line 53.** "AI and data science" as the cause; Huang's sentence adds "as well as billions of simultaneous computer users". True but partial.
3. **Line 91, "a customer".** 10-Q: "Megaspeed, or other former or current NVIDIA customers"; the investigation "also includes" other matters; leaving them out is a deliberate POLICY choice. Holds.
4. **Line 95, "no filing gives a date for its end".** Negative claim checked against the kept 10-Q and the 23 Nov release; re-read before upload (rows go stale 28 Dec 2026).
5. **Lines 69 and 98.** Storyteller's reading, no causal word; N13/N18 respected. The kept 23 Aug 2023 release shows a record $10.32bn data-centre revenue that quarter.
6. **Line 26, "Its next chip, the RIVA 128".** NV2 dropped in development (c12): the next chip that shipped. Holds.
7. **Line 36, "brought out its GeForce 8 chip together with CUDA".** 10-K "began seeding the industry with our GeForce 8 GPU, enabled with CUDA"; SDK fiscal 2008 (c31); FY2026 10-K dates CUDA to 2006 (c173). Holds.

## Items and marks

| Line(s) | Items | Rows | Mark |
|---|---|---|---|
| 6-7, 98, 75 | $215.9bn FY26; $6.9bn FY17; 31x; 47%/yr (screen) | c97, c88, c126, c127 (CSV re-read) | SOURCED |
| 8 | nearly went under | c19 (not on Hook line) | THIN |
| 9, 25, 39, 80 | NTU quotes; 2023 Taipei | c20, c19, c32 | SOURCED (word for word) |
| 13-14 | three bets; "our sums" | c173, c11, c231 | SOURCED |
| 17-20 | Denny's 1993; booth; wife and children; Portland, 15; three quotes | c03, c258, c259, c05, c257, c04 | SOURCED (quote order checked) |
| 21 | AMD; Sun graphics; CEO from start | c203, c205, c206, c02 | SOURCED |
| 22-23, 26 | NV1 May 1995; own standard; Direct3D/OpenGL by end 1996; RIVA 128 Aug 1997 | c11, c12, c256, c21 | SOURCED |
| 24 | Sega contract, bankruptcy, Sega helped | c19 | SOURCED |
| 27-28 | losses to Q3 1997; STB 63%, Diamond 31% | c13, c18 | SOURCED |
| 29-31 | 22 Jan 1999; GeForce 256; 5 Mar 2000, $200m; Xbox; 12x | c22, c25, c209, c210, c29 | SOURCED |
| 35-38 | parallel; Nov 2006 CUDA, C; $4.86bn / $1.98bn = 2.45; FY09/FY10 losses | c170, c30, c235, c54-c56, c40, c43 | SOURCED |
| 40-45 | Toronto, three names, two GTX 580s, split, cuda-convnet, quote, 15.3/26.2, "Big Bang", "paving the way" | c57, c174-c177, c255, c58, c173 | SOURCED |
| 48-50 | ~5% FY14; DGX-1 5 Apr 2016, June US; quote | c189, c231, c232 | SOURCED |
| 51-54 | Mellanox 11 Mar (signed 10 Mar); 93%; $6.9bn; FY20 -6.8%; quote; paraphrase | c263, c73, c247, c233, c246, c131, c234, c269 | SOURCED |
| 55-58 | Arm 13 Sep 2020, $40bn; terminated 8 Feb 2022 + quote; $1.25bn of $2bn; licence; $1.35bn; gaming -27%; profit -55% | c249, c250, c265, c251, c240, c241, c252 | SOURCED |
| **59** | **"for the first time" data centres outsold gaming** | c253, c272 | **OVERCLAIM** |
| 62-71 | 22 Feb 2023, $6.05bn -21%; "inflection point"; H100; 24 May; $11.00bn; $13.51bn, 1.88x, +23%; "race is on"; $7.19bn to $18.12bn; cloud > half of Q4 FY24 | c236-c238, c262, c215, c213, c266, c217, c267, c218, c221, c224, c226, c264 | SOURCED |
| 75-80 | 56¢ / 24¢; 72x; GM 58.8 to 71.1; R&D 21.2 to 8.6; DC 12 to 90%, 93%; buybacks $96.6bn; R&D $65.1bn; 1.48x | c128-c130, c199, c200, c135, c136, c83, c82, c81, c138-c140 | SOURCED |
| 83-87 | few big buyers; 22% / 14%; direct customer; competitors; export rules; "will be further harmed, over the long term" | c84, c178, c167, c164, c168 | SOURCED |
| 90-95 | 8 / 11 / 22 Nov; Kress interim; unanimous; 10-Q 9 Dec; weaknesses; no misstatement; ongoing; government bodies; suits | c142-c148, c153-c159, c163 | SOURCED |
| 99-100 | $293.7bn nine months; FY27 ends 31 Jan 2027; 90% | c76, c198, c82 | SOURCED |

**Quotes:** all 17 quoted phrases match their rows; every row's quote found word for word in its saved file (78 rows used by the script plus 41 base rows behind the own sums).

**People:** accusation words are the filings' own; regulator and filing named; no finding claimed.

## Own rows worked out again
All agree with the ledger: 31.25; 46.6%; 72.07; 55.6% / 24.1%; -6.81%; 96.591bn / 65.082bn = 1.484; 4.861bn / 1.983bn = 2.452; 12.07; 92.97%; 58.9%; 4.82%; 89.7%; 12.0%; 1.530; 1.879; 22.8%; 2.52; 92.9%; -55.2%. EDGAR CSV values checked against every c88-c123 row.

## Tool runs
- versions.py stamp: matches the brief.
- contract_check.py --stage script: 0 FAIL, 4 WARN (number words; names; old review lacks Claims sha; LEDGER-CHANGED none since b05842b). 79/79 spoken numbers; 17 quotes found.
- facts.py check: PASS (edgar_NVDA.csv, 141 rows).
- fact_diff.py draft 5 (835646b) to 5b: 5 gone, 0 new, all intended.
- ai_tells.py: KNOWN-WRONG empty; SAME FACT TWICE empty.
- SEC EDGAR fetch (curl, SEC User-Agent) of the Q2 FY2021 release.

## Verdict
One REAL finding: line 59 plus its screen card. Fix the line, the card and c253, re-stamp, then a confirmation fact review of the changed lines.

Fact integrity: FAIL

1. **Done:** gate 4 fact review of draft 5b (round 2) against claims.yaml and every saved source. No files changed.
2. **Checks run:** as listed under Tool runs; quote-in-saved-file check on 119 rows; own sums recomputed.
3. **Open doubts:** line 8's Hook Sources line lacks c19; line 95 re-read before upload; spec.py read for figures and labels only.
4. **For the next stage:** scriptwriter changes line 59 and the spec.py card kick; source-researcher updates c253 and keeps the 19 Aug 2020 release; rebuild lines.json, re-stamp, confirmation fact review. Voice-producer waits.
5. **Definition of done met:** yes; verdict Fix first.
6. **Suggestion:** NEW flaw: a "first time" claim checked at only one level of detail (annual) while another (quarters) contradicts it. Add to SCRIPT_FLAWS section C and step 2 of fact_review_prompt.md: "for any 'first'/'first time', check both quarterly and annual figures and say the unit in the script".
