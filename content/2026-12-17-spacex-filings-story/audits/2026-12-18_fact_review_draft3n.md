Script sha: a600d8b4dbc2
Claims sha: b00a709ca6ab
Revision: a570140
Claims blob: 5ca77c6dafe008983f1106c768878af1c65eedda
Spoken sha: b92cb10d6d49
Screen sha: 4ab36934f413
Scope: full

# Fact review, draft 3n, round 13 (fresh fact-checker, 18 Dec 2026)

Read from the frozen copy (/tmp/review/..._fact_3n). Every primary row's quote was found in its saved source: 101 matched as text and 49 table rows matched by their figures in order. I opened the source again for each row the script uses, recomputed the `own` sums, and checked each quote word for word. The two new lines, ch. 4 line 48 and ch. 5 line 57 (c140), were read against the Q3 release, the Q3 10-Q, the 8-K of 14 Aug 2026 and the 424B4.

Fact integrity: FAIL

## Findings

1. **REAL (OVERCLAIM, N19), line 57:** "New contracts renting computing power to AI firms such as Anthropic had started". The filings never say the cloud customers are AI firms. The Q3 release says the agreements were signed "for third-party customers" (line 663). The 424B4 also says "third-party customers. For example, in May 2026, we entered into Cloud Services Agreements with Anthropic" (lines 1185-1186). The Q3 10-Q says "cloud services to customers" (line 535). Only Anthropic is named, so "AI firms" describes every customer from a single example. That changes the filing's scope word. The ledger note for c140 suggests "other AI companies", but no source text supports it. Rewrite: "New contracts renting computing power to other companies, such as the AI firm Anthropic, had started, more people were using Grok, and it now owned Cursor, ..." Then update c140's says and its Sources line to match.
2. **safe-but-noted (N15/i110), line 98 Sources, c47:** the Sources line says the "a maker of AI coding software" wording "is not yet in a row: c47's note to be widened". The frozen ledger's c47 note already holds it (424B4 lines 8110-8113), so that Sources text is out of date. I checked the source and it matches: "Cursor develops and operates an AI-native integrated development environment that enables professional software developers ... to write, edit, review, and refactor code". The words sit in c47's note, not in its quote, so the quote does not travel with the claim. Suggest moving them into a quote, or into a row of their own.
3. **safe-but-noted (N19), line 57:** "more people were using Grok". The release says "increased Grok adoption across enterprise customers and consumers", and the 10-Q says "an increase in Grok and X subscription revenue". "More people" is a fair plain reading but leaves out the enterprise customers. "More customers were using Grok" would keep the scope exactly.
4. **safe-but-noted, line 30:** "the milestone payments, which carried on through 2012". NASA SP-2014-617 gives no payment dates. The wording rests on 18 milestones being added and the final demonstration in May 2012 (c128), and it pays per milestone completed (c10). That reading holds, and the Sources line says no payment dates are claimed.
5. **safe-but-noted (tools):** fact_diff gives two warnings, "SOURCES QUOTES NOT IN THE SCRIPT". Both come from the old `## Changes` history ("SpaceX counted 1.7", "In late June it also sold bonds"), not from live Sources lines (i105). facts_check found no saved pulls in research/data. Every row rests on a kept file in research/sources/, and each one was reopened, so no row is left that cannot be checked again.

Findings: 5

## Items

| Line | Item | Row(s) | Mark |
|---|---|---|---|
| 6 | $19.6bn building spend, $14.6bn sales, Q3 2026 | c71, c51 | SOURCED |
| 7, 18 | March 2006, Pacific atoll, ~30 s; fuel leak "thought" | c03 | SOURCED |
| 12-13 | three businesses; 12% / 36% / 52% (one in eight, a third, half) | c52-c54, c64, c65 | SOURCED (own, recomputed) |
| 16 | 14 Mar 2002, incorporated, Musk founder | c01 | SOURCED |
| 17 | first Reg D notice Aug 2002 | c129 (EDGAR list, 2002-08-19 earliest) | SOURCED |
| 19-21 | 18 Aug 2006, $278m, milestones, +$118m, SpaceX over half ($454m) | c09-c11, c124-c127 | SOURCED |
| 21 | Musk's own resources, Silicon Valley rounds | c123 | SOURCED |
| 22 | financial struggles; Shotwell's quote and her biggest challenge | c08 | SOURCED, word for word, quote beside its own sentence (N17) |
| 23-25 | Mar 2007 ~300 km and roll; Aug 2008 stage hit; 28 Sep 2008 4th try; FAA "first" | c04-c07 | SOURCED (attributed to the FAA) |
| 28-31 | 23 Dec 2008, $1.6bn, 12 flights; through 2012; 4 Jun 2010; berthed 25 May 2012; Dragon first commercial cargo to and from | c12-c15, c126, c128 | SOURCED (line 30 noted, F4) |
| 32-33 | Dec 2015 landing, "what many deemed impossible"; by 2017 routine; reflown 34 times | c16 | SOURCED |
| 36-41 | Starlink 2019/2020; largest LEO; millions of subscribers; customers; $3.9bn to $11.4bn; profit $4.4bn > Space $4.1bn sales; most mass to orbit | c18, c20, c21, c27-c30, c131, c144-c146 | SOURCED |
| 42-43 | Space sales grew slowly; $3bn Starship R&D; rockets losing | c27, c28, c34, c87 | SOURCED |
| 46-48 | prospectus June 2026; xAI 2 Feb 2026 with X; common control recast; "every figure for SpaceX as a whole includes them" | c02, c35, c36, c44 | SOURCED (Q3 2025 and 9M 2025 comparatives, 2025 backlog and Customer A all come from the recast statements) |
| 49-50 | ~34% a year; 2025 group loss; AI -$6.4bn > $4.4bn; AI sales sources | c24-c26, c31, c112, c121, c132 | SOURCED |
| 51-52 | sold days later; option exercised in full; $85.7bn net, 15 Jun 2026; use of proceeds order | c37-c39 | SOURCED |
| 55 | 11 days later, bonds; bridge loan (Mar 2026) repaid in full; rest general | c45, 10-Q lines 790-798 | SOURCED |
| 56 | Q3 far higher; AI grew fastest (830%) | c51, c54 | SOURCED |
| 57 | three reasons: cloud contracts, Grok, Cursor (Aug, own shares) | c140, c47, c141 | **OVERCLAIM ("AI firms", F1)**; the rest SOURCED |
| 58-59 | nine-month +$705M = SpaceX total | c58-c61, c66 | SOURCED (own) |
| 60-62 | ~$10bn gap; cash and securities -$10.15bn; 84% AI; $2.18 | c71, c74-c82, c72, c73, c122 | SOURCED (own, recomputed) |
| 65-66 | 9M $13.7bn to $27.1bn; capex ~3.5x; backlog $28.4bn to $63bn, definition | c83, c84, c98, c99, c106, c107, c115, c119 | SOURCED |
| 67-69 | Starship first orbital and first revenue mission, Q3; Louisiana 2029; 1.7 GW; orbital compute quote | c87, c90, c91, c94 | SOURCED |
| 72 | Starlink Q3 $2.37bn vs $1.19bn; AI first quarterly operating profit | c56, c57 | SOURCED. N20 checked at every published level: AI lost money in 2023 (-3,973), 2024 (-1,561), 2025 (-6,355), Q1 2025 (-936), Q2 2025 (-1,524), Q3 2025 (-1,722), Q1 2026 (-2,469), Q2 2026 (-1,257) and 9M 2026 (-3,295); Q3 2026 is +431. Unit (operating profit, quarter) said aloud |
| 73-75 | 20.9% customer; Musk's titles; 82.3% votes; dependence risk; 35 vs 44 launches; ARPU $69 vs $83 | c02, c23, c40, c41, c86, c97, c131 | SOURCED |
| 76-78 | 20 Oct committee; 7 Dec quote; dissolved; stand-alone; three open questions | c48, c49, c23, c39 | SOURCED, quote word for word |
| 81-85 | payers; H1 2027 airwaves; 12 Jun 2027 lock-up; EchoStar by 30 Nov 2027, mostly shares (11.1 of 19.6); two quotes | c10, c39, c43, c95, c142, c143 | SOURCED |
| cards | $1.25bn a month, 90 days; Cursor $60bn, $608m; Apollo up to $51.3bn at 8.28%; Texas $16.8bn; Starshield over $6bn; Q3 revenue lines | c141, c47, c50, c92, c133-c139, c149 | SOURCED |

## Tool runs

- **contract_check (script stage):** 0 FAIL, 4 WARN. All 26 own sums worked out again and matched; all 6 quotes are in the ledger word for word; 87 of 87 spoken numbers are in the ledger. The 12 number words without a row are turns of phrase ("three businesses", "nine months", "four things"), not figures. The NAMES warning is for the voice stage. REVIEWED-VERSION and LEDGER-CHANGED (c140) were handled by this review: I reopened c140 against the release.
- **fact_diff (against draft 3m):** 0 gone, 1 new (a "SpaceX" mention, unchanged in sense). The Sources changes are the two intended draft 3n edits. The two SOURCES QUOTES warnings come from the Changes history (F5). There is no on-screen text left behind.
- **facts_check:** no saved pulls in research/data. Every row was reopened in research/sources instead (F5).
- **ai_tells:** KNOWN-WRONG is empty and SAME FACT TWICE is empty. The "month without a year" list flags "in August" (line 57) and "end of November that year" (line 84). Both are anchored: the chapter is Q3 2026 and the card shows 14 AUG 2026; "that year" is 2027 from lines 82-83. Dates in the viewer's terms match the calendar fiscal year.

Suggestion: have contract_check flag any category noun in a row's says ("AI firms", "banks", "governments") that is not in the row's quote or its saved source passage, so scope widening (N19) is caught before review.
