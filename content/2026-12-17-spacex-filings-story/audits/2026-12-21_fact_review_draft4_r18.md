Script sha: f5277baf9362
Claims sha: 7037fa30d580
Revision: 02aac9b5
Claims blob: 84113694cb7e152617daca2dc9685b151807bc58
Spoken sha: ffa225f5754f
Screen sha: 994e245f526d
Scope: changed-lines of 2026-12-20_fact_review_draft4_r5.md

# Fact review, 2026-12-17-spacex-filings-story, draft 4, round 47 (r18)

Fact integrity: PASS

I read the lesson card `learning/agents/fact-checker.md` first, then `pipeline/qa/fact_review_prompt.md`. I read the video's files from the frozen copy at /tmp/review/2026-12-17-spacex-filings-story_2026-12-21_fact_4/. Its script.md, claims.yaml and visuals/r18_body.py are byte-identical to the live files. script.md hashes to f5277baf9362 and claims.yaml to 7037fa30d580, both matching the stamp.

Scope: this round checks the r17 fix to the p54 committee wording (r18_body.py lines 309 and 373) against c48 and the r17 report. It also re-checks every card, stamp, timeline, chart and quote text in r18_body.py against the ledger. The script, the ledger and the spoken text are unchanged since r17 (same Script, Claims, Spoken sha and claims blob). Only the Screen sha changed. I opened these saved sources and read them: the Q3 10-Q (c48 at line 1429, the bridge loan at line 798), the Q2 10-Q (lines 783-795 and 1701), the 8-K of 7 Dec 2026 (line 50) and NASA SP-2014-617 (lines 5376-5383, 5420-5434 and footnotes 239/243 at lines 12216 and 12240). I also grepped the 424B4 for each quote card.

## Findings

1. **safe-but-noted (r17 finding 1 is fixed; verified):** the p54 timeline at r18_body.py line 309 now reads `['20 OCT 2026', 'SPACEX ANNOUNCES A SPECIAL COMMITTEE']`. The card at line 373 now reads `'SPECIAL COMMITTEE, ANNOUNCED 20 OCT 2026' / 'A LOOK AT COMBINING WITH TESLA'`. c48's source, the saved 10-Q at line 1429, says: "As announced on our earnings call on October 20, 2026, our board of directors has formed a special committee to evaluate a potential combination between SpaceX and Tesla". Both screen lines now give 20 Oct as the date of the announcement, not of the forming. They say "SpaceX", which made the announcement on its call. "A look at combining" keeps the scope word "evaluate a potential" (N19). The spoken line (script.md line 76: "SpaceX said its board had set up ...") agrees with the screen. The fix is exactly the rewrite r17 proposed. The line 309 SWAP's "A POSSIBLE COMBINATION" stamp is still removed at line 372, so it is never drawn.
2. **safe-but-noted (fallback screen text):** the old v3 p54 entry still exists. visuals/spec.py line 380 has a tag "20 OCTOBER 2026 / SPECIAL COMMITTEE" beside the panel PN('committee'). visuals/panels.py lines 515-516 have the title "20 OCTOBER 2026" and the row "THE BOARD / SET UP A SPECIAL COMMITTEE". This is the date-as-formation reading r17 fixed. It is not on screen today, because spec.py lines 527-530 overwrite every paragraph with r18_body's entry, but it comes back if the video is ever built with NOBODY=1. Suggested change: in panels.py, use the row `('20 OCT 2026', 'SPACEX ANNOUNCES A SPECIAL COMMITTEE', '', W)`, or delete the unused entry. (The doc page in charts.py line 307 quotes the 10-Q word for word: "our board of directors has formed a special committee to evaluate a potential combination between SpaceX and Tesla, Inc.". That is correct.)
3. **cosmetic (carried from r17 finding 3, still open):** script.md line 76's screen note still lists "stamp A POSSIBLE COMBINATION" and "kin 20 OCTOBER 2026; tag SPECIAL COMMITTEE: SPACEX + TESLA?". The screen now shows the timeline and the card above. Update the note so the script describes what is shown.
4. **safe-but-noted (carried from r17 finding 4, N19):** p39 stamp, line 275: "EITHER SIDE MAY END IT AFTER 3 MONTHS". c141's source adds "upon 90 days' notice". The stamp is not wrong, but the scope words are missing. Suggested text: "EITHER SIDE MAY END IT AFTER THE FIRST 3 MONTHS, ON 90 DAYS' NOTICE".
5. **safe-but-noted (carried from r17 finding 5, N17):** the FAA cards in the quote layout are close paraphrases, not exact words. Line 145 has "THOUGHT TO BE A FUEL LEAK", but the FAA wrote "thought to have been caused by a fuel leak". Line 172 has "PRIVATELY DEVELOPED ... LIQUID-FUELLED", against c07's quote "privately-developed and operated liquid-fueled". Neither card carries quotation marks.
6. **safe-but-noted (THIN, N15):** two screen figures are right in the saved source but are not written in their ledger row's says/quote:
   - p37 timeline "BRIDGE LOAN / $20B" (line 230): the amount appears only in c45's note. The Q2 10-Q at line 792 and the Q3 10-Q at line 798 both say "an aggregate principal amount of $20,000 million".
   - p12 quote credit "NASA INTERVIEW, 15 JAN 2013" (line 164): c08 cites the NASA book only. The date is in the book's footnote 239 / note 1 ("Gwynne E. Shotwell, interview by Rebecca Wright, January 15, 2013"; lines 11242-11243 and 12216). Footnote 243 for the quote itself reads "Shotwell, interview."

   Both are correct. Put each figure in its row's quote.

Findings: 6
REAL: 0

## Items

| On screen (r18_body.py line) | Row / source opened | Mark |
|---|---|---|
| p54 TL "20 OCT 2026: SPACEX ANNOUNCES A SPECIAL COMMITTEE / TO LOOK AT COMBINING WITH TESLA" (309) | c48; Q3 10-Q line 1429 "As announced ... October 20, 2026 ... has formed a special committee to evaluate a potential combination" | SOURCED (fixed) |
| p54 card "SPECIAL COMMITTEE, ANNOUNCED 20 OCT 2026 / A LOOK AT COMBINING WITH TESLA" (373) | c48 as above | SOURCED (fixed) |
| p54 kin "TESLA: THE ELECTRIC-CAR MAKER MUSK ALSO RUNS" (310) | c175 / c171 | SOURCED |
| p55 quote "UNABLE TO REACH AGREEMENT ON PRICE AND OTHER TERMS", 8-K 7 Dec 2026 (312) | c49; saved 8-K line 50, word for word | SOURCED |
| p10 DOCZ "TO BE PAID IN INCREMENTS UPON SUCCESSFUL MILESTONE COMPLETION" (154) | c09/c10; NASA SP-2014-617 lines 5379-5382, word for word | SOURCED |
| p12 Shotwell quote (164) | c08; NASA lines 5430-5434, word for word | SOURCED; date THIN (finding 6) |
| p20, p23, p32 quotes ("WHAT MANY DEEMED IMPOSSIBLE", "THE LARGEST LEO CONSTELLATION IN EXISTENCE", "RETROSPECTIVELY RECAST FOR ALL PERIODS PRESENTED") | 424B4, found in saved file; quotes in ledger | SOURCED |
| p8, p15 FAA cards (145, 172) | c03, c07 | SOURCED, paraphrase (finding 5) |
| p5 chart 12/36/52%, $1,767M / $5,248M / $7,560M | Q3 release rows; c65 worked out again | SOURCED |
| p11 $396M vs $454M, about 53% | c-row "454 / (454 + 396)" | SOURCED |
| p17 $1.6B, 12 flights, 23 Dec 2008; p19 4 Jun 2010, 25 May 2012; p14 28 Sept 2008; p13 about 300 km | c13, c14, c15, c06, c04 | SOURCED |
| p21 about 650 / over 540, to 31 Mar 2026; reflown 34 times | c19, c16 | SOURCED |
| p24 about 10.3 million subscribers, 31 Mar 2026 | c21, quote "approximately 10.3 million" | SOURCED |
| p25 $3.9B / $7.6B / $11.4B; p26 $0.47B / $2.0B / $4.4B; p29 -$657M | c29, c30, c27 and the Connectivity rows (469m, 2,006m) | SOURCED |
| p28 $3B, about 74% of $4.1B | c34, c27, own row (3,004 / 4,086) | SOURCED |
| p33 $10.4B / $14.0B / $18.7B; -$2.6B; p34 -$6.4B | quote "Revenue $18,674 $14,015 $10,387"; "(2,589)"; AI 2025 -6.355bn | SOURCED |
| p35 $135, $75.0B / $86.25B / $85.7B, closed 15 June 2026, about 4.6x | c36-c38, c62, c167 | SOURCED |
| p37 $25B bonds 11 days later; bridge loan $20B repaid in full; $93.5B + $6.5B = about $100B; "both main sources of cash" | c45, c78/c79/c170; Q2 10-Q lines 783-795, 1701 | SOURCED; $20B THIN (finding 6) |
| p38 $5.6B -> $14.6B, +161% | c51 | SOURCED |
| p39 $1.25B a month, May 2026; about $15B a year; Cursor bought Aug 2026 | c141, c174, c47 | SOURCED; stamp scope noted (finding 4) |
| p40 -$1.2B / +$5.2B / -$3.3B = +$705M | Space -1,211, Connectivity 5,211, SI -3,295; Total $705 | SOURCED |
| p41-p44 84%, $19.6B, $9.6B, about $10B, $2.18 / $0.91 / $0.29; $100.0B -> $89.9B, down $10.15B | c70-c73, c142, c76, c158, c159, c180-c182, c82 (all worked out again) | SOURCED |
| p59 12 JUN 2027 lock-up ends | c43 | SOURCED |
| p60 airwaves, two purchases to close in 2027, one paid mostly in shares | c95, c143 | SOURCED |

Dates in the viewer's terms: SpaceX's fiscal year ends 31 December, so "Q3 2026" and "JULY TO SEPTEMBER 2026" are the three months to 30 Sep 2026, and "JAN-SEPT 2026" is the nine months to the same date. The cards match. N20: the only "first" text (p19, "FIRST COMMERCIAL SPACECRAFT ... SPACEX'S COUNT") is attributed to the company and has a row. The FAA "first successful orbital flight of a privately-developed ..." keeps the FAA's own qualifiers. N17: every quote card sits over its own sentence.

## Tool runs

- contract_check (round 47): 0 FAIL, 3 WARN.
  - Every own row was worked out again and passes. "98 of 98 spoken numbers are in the ledger". The 3 quotations match the ledger word for word.
  - LEDGER-CHANGED PASS (blob 84113694...). SCREEN-CHANGED WARN: r17's Screen sha 9206d1ec89d5 differs from the current 994e245f526d. This review covers that change: the p54 fix, checked in finding 1.
  - The "three"/"two" amounts are counts, not figures. NAMES is for the voice stage.
  - As in earlier rounds, the tool does not compare card text with rows (i088). I found findings 2 and 6 by hand.
- fact_diff (round 47): 0 gone, 2 new (93.5 billion, 6.5 billion). They are measured against the older pictures-review baseline. I checked both against Q2 10-Q line 1701 ("$93,522 million ... $6,487 million"). The changes to the c156/c170 Sources lines are wording only. No Sources quote goes unspoken, and no on-screen text is left behind.
- ai_tells (round 47): KNOWN-WRONG is empty and SAME FACT TWICE is empty. Three months appear without a year, each in a section that has already stated the year. The style points (CV 0.35, 6 participial tails, 10 long sentences) are not facts.
- facts_check (round 47): "no saved pulls in research/data". No row in scope rests on a data pull. Every row I checked rests on a saved page in research/sources/, and I opened each one.

Suggestion: have fact_diff's on-screen sweep (i006) also read the fallback entries that spec.py and panels.py keep for NOBODY=1, so a wording fix in r18_body.py is flagged when the same claim survives in the fallback copy.
