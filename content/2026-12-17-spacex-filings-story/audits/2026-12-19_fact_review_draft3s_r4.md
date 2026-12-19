Script sha: 8d9a6c38a6a3
Claims sha: 1a8080dfbc01
Revision: db5054e
Claims blob: 3cd37a4a1e877596f0f8a10e3ae4c554f19d6a34
Spoken sha: 74efc36c064e
Screen sha: d9e56d76648e
Scope: changed-lines of 2026-12-19_fact_review_draft3o_r6.md

Fact integrity: PASS

Facts: PASS, 0 REAL. Both round-24 REAL findings are fixed and match the saved sources; every other screen change since round 24 is sourced. Read: the frozen copy (db5054e); `git diff 758ef32 db5054e` (only spec.py and charts.py changed; script.md, claims.yaml, hook_page.py and research/ did not); the redrawn images; the saved sources. Disclosure: I am an Anthropic model; no line or screen naming Anthropic changed.

## Findings
1. safe-but-noted (N12 risk). Line 40, entry 22 (P26): the moved stamp "SALES 2.9x IN TWO YEARS, OUR ARITHMETIC" is right for Starlink (424B4 line 6590, $3,869m in 2023; line 710, $11,387m in 2025; c68 = 2.943), but it names no business, and the engine keeps a paragraph's last two stamps, so it stays on through sentence 2 beside the new ROCKETS 2025 $4.1B bar and the stamp MORE THAN ALL ROCKET SALES. Rocket sales grew 1.15x over those years (c28, c27). Rewrite: "STARLINK SALES 2.9x IN TWO YEARS, OUR ARITHMETIC" (no new figure).
2. safe-but-noted (N20; THIN, N15). Line 56, entry 34 (P38): the new stamp "AI GREW FASTEST" holds at every level: year on year Space +6%, Connectivity +69%, SI +830% (Q3 release lines 355, 494, 657); sequentially +84%, +22%, +195% (same lines); nine months +2%, +57%, +380% (10-Q lines 567, 572, 576; our sums). It sits above "+161%", whose caption "ALL SALES, OUR SUM" keeps that figure with total sales (the release: 161% "fueled by our Super Intelligence (SI) segment", line 12); in sentence 2 it stays beside the AI bar's 52%, also right. But the Sources line for "the AI business grew fastest" gives only c51 and c54: add c52 and c53's Q3 2025 figures ($1,666m, $3,097m) so "fastest" can be re-checked from Sources.
3. safe-but-noted (a ledger row's label). c13's quote ("$1.6 billion for 12 CRS delivery flights") is NASA line 9212, in chapter 8 (from line 9117), but the row and the P16 and P17 source lines say chapter 6. Chapter 6 says the same in its own words (8162-8163, "SpaceX was contracted for 12 missions"; 8363-8364, "over 12 missions for a total price of $1.6 billion"), so the screens are right; align the row at the next ledger edit.
4. cosmetic (R12). Notes and source lines lag the moved screens: line 39's note still has "stamp 2.9x, OUR ARITHMETIC" and P25's source line still says "our sum" (nothing of ours is drawn there now); line 40's note and P26's source line (SRC_424) leave out the 2.9x; line 28's note has the contract sliding in after the payslip (both arrive together; "CARGO FLIGHTS, DEC 2008" is not in the note); line 56's note leaves out AI GREW FASTEST; lines 46 and 76 still describe a desk and a board room (round 24, finding 6).

Findings: 4
REAL: 0

## Items
| Entry (line) | Changed on screen | Source (saved copy, lines; row) | Mark |
|---|---|---|---|
| 12 (28) | NASA CONTRACT / CARGO FLIGHTS, DEC 2008 (was COTS, 2006); pages on paper at 0.2 | NASA ch. 6, 8162-8163, 8222-8232, 8363-8364 (c12, c13) | SOURCED |
| 21 (39) | stamp 2.9x removed | none | no claim; 4 |
| 22 (40) | SALES 2.9x IN TWO YEARS, OUR ARITHMETIC | 424B4 6590, 710 (c30, c29); c68 | SOURCED; 1 |
| 26 (46) | 424B4 PROSPECTUS SUMMARY page, now at 0.12 (words unchanged) | as round 24 (c02, c36) | SOURCED |
| 34 (56) | AI GREW FASTEST over the year-apart chart | release 12, 355, 494, 657; 10-Q 567-576 (c51-c54) | SOURCED; 2 |
| 34 (56) | GREW FASTEST beside the share bar removed | none | no claim |
| 34 (56) | GOVERNMENT SPACE PROGRAMMES $0.64B | 10-Q 565, 1495 "government agency space programs" (c134) | SOURCED |
| 34 (56) | BUSINESS, GOVERNMENT, PHONE SERVICE $2.1B | 10-Q 570, 580 "Starlink Mobile service offerings" (c136) | SOURCED |
| 41 (65) | ALMOST DOUBLED: +97% at 0.47, on the sales bars | c98, c99; c115 | SOURCED |
| 50 (76) | 10-Q, Q3 2026 / MANAGEMENT'S DISCUSSION AND ANALYSIS | 10-Q 1418-1419, 1428-1429 (c48) | SOURCED |
| 53 (81) | PRIVATE MONEY / FROM 2002, now at 0.35 | EDGAR Reg D list, 19 Aug 2002 (c129) | SOURCED |

Spoken lines are unchanged since round 22. I re-opened the rows the changed screens repeat: c152 (10-Q 593, 596), c147 and c50 (8-K of 4 Dec 2026, line 50), c150 (release 359-361), c133-c139 (10-Q 564-580): all SOURCED. Dates match the calendar fiscal year (Q3 = July to September 2026). Earlier rounds' safe-but-noted items on unchanged lines were not re-judged.

## Tool runs
- ai_tells (same as round 24): KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS empty; MONTH WITHOUT A YEAR holds two anchored lines ("in August", Q3 2026 chapter; "that year", 2027), though AGENT_STANDARDS 5 says empty; unchanged since round 22.
- fact_diff (same as round 24): base draft 3q, 6 gone and 10 new, spoken changes re-read in rounds 22-24; its two quote WARNs are old "## Changes" lines (script 155/214, 186/197); no left-behind screen words. It shows no screen diff, so I read the git diff and the images.
- contract_check --stage script: 0 FAIL, 3 WARN (counts in words; 22 names for the voice; SCREEN-CHANGED, answered here); LEDGER-CHANGED PASS; 85 of 85 spoken numbers; 4 quotes word for word.
- facts_check: no saved pulls; the rows rest on research/sources/, re-read there.
- My sums: 11,387 / 3,869 = 2.94x; 14,575 / 5,576 = +161.4%; 1,130 + 637 = 1,767; 3,121 + 2,127 = 5,248; 538 + 7,022 = 7,560; shares 12.1 / 36.0 / 51.9%; 27,083 / 13,714 = +97.5%.

## Handoff
1. Done: fact review round 25 of draft 3s (every screen change since round 24); this file only.
2. Checks run: the four launcher outputs read, not re-run (the brief); git diff 758ef32..db5054e; changed images viewed; saved sources re-read; sums worked out again.
3. Open doubts: finding 1 is a reading risk, not a wrong figure.
4. For the next stage: showrunner (engine.py next). Optional: art-director, findings 1 and 4; source-researcher, findings 2 and 3 at the next ledger edit.
5. Definition of done met: yes. Facts: PASS (0 REAL).
Suggestion: NEW - have contract_check list, for every step, the stamps the engine still shows (a paragraph's last two) beside that step's new chart words, and WARN when a stamp with a figure names no business while the step draws another business's name (P26's "SALES 2.9x" beside ROCKETS 2025).
