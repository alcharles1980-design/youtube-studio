Script sha: 544645ae1875
Claims sha: 6ac139fb99b2
Revision: 4171e49f
Claims blob: ec45ae5eecad0c5b903fd2a4e43a7cd72d591fd1
Spoken sha: e220eef4f669
Screen sha: add03758b4c5
Scope: full

Fact integrity: PASS

What was looked at: the frozen script, ledger and picture plan; 28 stills from the art-director's silent local film of the opening (WORK/art49/hook_v.mp4); one still of c4b from a one-card test page. The body has not been built, so its cards were read in the plan only, not seen on screen. The final refilm was not available.

## Findings

No REAL finding. Four notes, none of which blocks:

1. **safe-but-noted, scene c2c, last picture** (NASA photograph nasa_gsfc_e002034, "But bigger AI needs more computers"). The line "Shown: NASA's Discover supercomputer, 2010" is correct, but it is on a card timed to the words "more computers", so by the plan the photograph appears before its label. h04b.1 was fixed for this; `with_picture` in v5/graphics.yaml lists only h04b.1 and h03c.0. The plan gives the picture the credit "Photo: NASA, May 2010", so it is not claimed as Anthropic's. Suggested: add `c2c.6` to `with_picture` before the body is built.
2. **safe-but-noted, scene h00b, chart.** The left bar is drawn at 5,012,000,000, which is c43 + c44 + c45 (41 + 386 + 4,585 million). That is right, but the bar's `claim` names only c45 and no `own` row holds the sum. Suggested: an `own` row, calc `c43 + c44 + c45`.
3. **cosmetic, scene h00b, headline** "More than three years together". Over the coin box alone (about 2 seconds) it can be read as "longer than three years". The voice and the chart settle it.
4. **cosmetic, scene h04b, picture change.** In the cross-fade (still at 50.3 s) the NASA label is briefly over the outgoing illustration too.

Findings: 4
REAL: 0

## Items

### Changed screens

| Item | Evidence | Mark |
|---|---|---|
| h04b.1 "Shown: NASA's Discover supercomputer, 2010" | sources.yaml: NASA Goddard, Discover Supercomputer 5, taken May 2010. The card comes with the picture; the checks file gives it 2.24 s fully visible. Corner credit "Photo: NASA, May 2010". Nothing calls it Anthropic's | SOURCED |
| c4b "Anthropic's prospectus: it typically buys 12 to 18 months ahead" | c298, prospectus p. 167: "we typically procure compute 12 to 18 months in advance of availability". "Typically" is kept | SOURCED |
| c4b "Page shown: a Congressional Research Service paper" | IF12899, page 1. The PDF read has the sha256 start pinned in docs.py (7ce0b45c2021), names CRS as its author and holds the highlighted sentence | SOURCED |
| h00b.0 coin box, "More than it sold" | Three blank coins, credited as an illustration, under "it's more than it sold". No figure, name or date; nothing unsourced implied | SOURCED (c43 to c45, c48) |
| h00b.1 chart: $41m + $386m + $4.6bn against $17bn; "2023 + 2024 + 2025", "Jul to Sep 2026"; title SALES | Prospectus revenue tables: 41, 386, 4,585 and 16,956 million. Bars are to scale: 5.012 / 16.956 = 30%, and about 29% measured on the still. Source line names the 424B4 | SOURCED |
| h03c.0 "Dario Amodei, chief executive" | c219; marked PAINTED PORTRAIT | SOURCED |

### Rest of the opening

| Item | Evidence | Mark |
|---|---|---|
| "$17bn of sales in three months"; "Sales, not profit"; "July to September 2026" | c48 | SOURCED |
| "About $900bn", "committed spend, the prospectus calls it"; "Nearly all for computers" | c81; the prospectus says "aggregate committed spend of approximately $900.9 billion, substantially all" | SOURCED |
| "26% at most, on serving paying customers", Jan to Sep 2026, our sum | c255: 4.812 / 18.808 = 25.6% | SOURCED |
| Share sales: June 2025 to the company, April 2026 to shareholders, November 2026 in the listing | c227, c265, c112; both tender offers re-read in the prospectus | SOURCED |
| "A trillion" against "$800bn", marked supposed; bars 10 to 8 | c28 | SOURCED |
| "There's no force on earth..." and "We're buying a hell of a lot" | c28, c30, word for word; the supposed case stays on both halves of the first quotation | SOURCED |
| "February 2026: why he would not buy that much" | c335: "I can't buy $1 trillion a year of compute in 2027" | SOURCED |

### Rest of the film

| Item | Evidence | Mark |
|---|---|---|
| Ledger quotes | Every quote whose row has a saved file was matched to that file by script, ignoring case and punctuation: 0 missing, 55 files | SOURCED |
| Own sums | All 49 worked out again from their rows: 0 off | SOURCED |
| Relative dates | Six weeks (21 Jul to 2 Sep 2025), two weeks (25 Jul to 8 Aug 2023), six days (13 to 19 Nov 2026), three days and two days (24 to 27 and 26 Feb 2026) | SOURCED |
| Accusation words | "Convicted of fraud", 25 years: US Department of Justice (c198, c199). Lawsuits are said as disputed and unproven (c221, c322, c323) | SOURCED |
| "Largest", "most", "never" type claims | "Biggest cost was computers" (c71 against the other lines), "most of its computing" (c216), "sales were climbing every quarter" (c289) | SOURCED |
| Deals | The ledger's checks of the other party's filings and its listed exceptions were read; no later term found that contradicts a line. The filings were not searched again on the web, as the prompt says | SOURCED |
| Body cards, chapters 1 to close | Read in the plan against their rows; no wrong figure, date, name or period found | SOURCED |
| "Whoever puts the money in, most of it is on its way..." | Said and shown as "our reading" (c168, c81) | SOURCED as our reading |

## Tool runs

- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are both empty.
- **fact_diff:** 0 gone, 0 new. Two Sources lines changed with their sentences ("In its prospectus, the company says it disputes any wrongdoing" and the lawsuits line); both agree with c155 and with c157, c158, c159, c163.
- **contract_check (script stage):** 0 FAIL, 41 WARN. SCREEN-CHANGED is the reason for this review. The two CLAIM-WORDS warnings on c4e are fine: the $161bn is the rent the prospectus gives, and the $42bn card says "only for its 2026 lease rent". QUOTE-GROUND on c199: the seven counts are the sum of the counts the quote lists.
- **facts_check:** no saved data pulls in this folder; the evidence is in research/sources.

Handoff:
1. Done: full fact review of draft 11 with the changed screens; 0 REAL.
2. Checks run: see Tool runs.
3. Open doubts: the body and the refilmed opening have not been seen on screen.
4. For the next stage: showrunner saves this review, then the opening is refilmed and gets its fresh opening review.
5. Definition of done met: yes. Facts: PASS
6. Suggestion: see the last line.

Suggestion: make the build put every card whose small print starts "Shown:" or "Page shown:" up with its picture automatically, instead of from a hand-kept `with_picture` list; that would have caught c2c.
