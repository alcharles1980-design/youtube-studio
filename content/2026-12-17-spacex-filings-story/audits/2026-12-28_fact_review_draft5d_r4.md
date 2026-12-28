Script sha: 2f8a3a0bb954
Claims sha: 5049c0cf0ffa
Revision: adaaf07f
Claims blob: 69965f0e1cdbecbd717812407db5dea8823c4113
Spoken sha: 506539708c38
Screen sha: 9e3e3a5aba28
Scope: changed-lines of 2026-12-28_fact_review_draft5b.md

Fact integrity: FAIL

Three labels on screen are false or too wide when read alone. The spoken words need no change. All three are text changes in `visuals/SCENES.yaml`. Everything else on screen agrees with its source.

## Findings

1. **REAL (N19, OVERCLAIM). `visuals/SCENES.yaml` line 1803, scene p28.3, headline "Starship by 2025: no revenue".**
   - Wrong because: the filing does not say Starship brought in no revenue. The voice says only that it "had not yet flown a single mission that brought in revenue". The prospectus says the Space segment's Launch and Development revenue comes from work for "government agency space programs utilizing Falcon 9, Falcon Heavy, Starship, and Dragon" (424B4 saved text, lines 5238-5239), and that this revenue is recognized over time as the work is done (lines 5247-5250). It can therefore come before any flight.
   - Where it shows: on the second picture (p28.3.1) the only other label is "Starship (model)", so nothing narrows the headline.
   - Rewrite: headline "Starship by 2025: no revenue flight". The first picture's label, "No revenue flight by end of 2025", is right.

2. **REAL (N14, N20, OVERCLAIM). `visuals/SCENES.yaml` line 410, scene p05.3, label "AI: already the biggest seller".**
   - Wrong because: it is true of one quarter only, and neither the label nor the headline ("Which one pays?") names the quarter. Q3 2026: AI $7,560m, Starlink $5,248m. First nine months of 2026: Starlink $12,796m, AI $10,939m. Full year 2025: Starlink $11,387m, AI $3,201m. (Q3 2026 release, revenue table; 424B4, Prospectus Summary.)
   - The voice is safe: it follows "Of the sales in those three months".
   - Rewrite: "AI: the biggest seller, Q3 2026".

3. **REAL (M1). `visuals/SCENES.yaml` line 4625, scene p59.1, headline "12 June 2027: lock-up".**
   - Wrong because: on the second picture (p59.1.1) the headline stands with the label "Shares kept from being sold". With the sound off, that says the shares are locked on 12 June 2027. The truth is the opposite: that is the day the restriction ends (424B4, Shares Eligible for Future Sale: June 12, 2027, "Up to 6.4 billion shares ... representing all shares held by Mr. Musk").
   - Rewrite: headline "12 June 2027: lock-up ends", and the second label "Until then: kept from being sold".

4. **Cosmetic. `visuals/v5/graphics.yaml` line 16, p27.1.1, "80%+ of the world's weight, 2025".** The figure is right (424B4 line 4533, "over 80% of mass to orbit"), but the small line reads oddly alone. Better: "of all weight sent to orbit, 2025".

5. **Cosmetic. p53.1.0, takeaway "Third quarter of 2026" under a chart of both years.** The bars are right (44 and 35) and carry their years. Better: "Third quarter, 2025 and 2026".

6. **Safe-but-noted (THIN). The payer card "Private investors, from August 2002" (p07.1 and every later payer board).** The source is one line in the SEC's index (19 Aug 2002, REGDEX). The paper is not online, so its buyers and amount are unknown to us (c129 says so). The date is that of the notice. Do not add a name or an amount.

7. **Safe-but-noted. p07.1.1, the Rohrabacher quote (c202).** It is word for word in the saved excerpt, with speaker and date shown. It says "a space venture" and does not name SpaceX. c203 (NASA) names the company, and NASA is in the source line. Keep both.

8. **Safe-but-noted. p43.1.1, "Cash and money lent to governments", 30 Sept 2026, about $90bn.** The total includes $74m of company debt (Q3 10-Q, Note 7), under 0.1%. "About" covers it.

Findings: 8
REAL: 3

## Items

Marks: SOURCED, THIN, OVERCLAIM. Every headline, label, chart, sum, map, list and source line in SCENES.yaml and graphics.yaml was read with the voice and alone.

| Item | Mark | Checked against |
|---|---|---|
| Hook: $19.6bn, $14.6bn; part from the business, part from elsewhere | SOURCED | Q3 release; c71, c51, c76, c77 |
| Kwajalein, March 2006, about 30 seconds, fuel leak | SOURCED | FAA 2Q 2006 |
| Q3 sales shares: 1 in 8, 36%, 52% | SOURCED | c199, c64, c65 |
| "AI: already the biggest seller" | OVERCLAIM | finding 2 |
| Founder 2002 (c203); Rohrabacher quote (c202) | SOURCED | NASA SP-2014-617; hearing excerpt |
| Private investors from August 2002 | THIN | c129; finding 6 |
| NASA: 18 Aug 2006, $278m, $396m; SpaceX about $454m | SOURCED | NASA SP-2014-617, ch. 3 and 5 |
| Shotwell words on screen | SOURCED | word for word, ch. 5 |
| Falcon 1: three failures, then orbit 28 Sept 2008; the FAA's "first" | SOURCED | FAA and NASA |
| $1.6bn, 12 flights; Cape Canaveral, 4 June 2010 | SOURCED | NASA SP-2014-617 |
| Landing 2015, reuse by 2017, 34 reflights | SOURCED | 424B4 lines 789-794 |
| Starlink: 2019, 2020, "largest LEO constellation", 10.3 million | SOURCED | 424B4 |
| Starlink $3.9bn, $11.4bn, $4.4bn; rockets $4.1bn, -$657m | SOURCED | 424B4 |
| "Starship by 2025: no revenue" | OVERCLAIM | finding 1 |
| Group sales, 34% a year, $2.6bn, $4.9bn; AI -$6.4bn | SOURCED | 424B4; sums re-worked |
| Use of Proceeds lines | SOURCED | each phrase word for word |
| Share sale $85.7bn, 15 June; bonds $25bn | SOURCED | 8-Ks; Q3 release |
| The pile: $93.5bn + $6.5bn, then about $90bn | SOURCED | Q2 and Q3 balance sheets |
| Q3 2.6 times; 75% from AI; three reasons; Cursor 14 Aug 2026 | SOURCED | Q3 release; 8-K |
| Anthropic $1.25bn a month, 90 days' notice | SOURCED | 424B4 lines 1189-1191 |
| Nine months: +$5.2bn, -$4.5bn, $705m (c206) | SOURCED | 5,211 - 4,506 = 705 |
| $9.6bn cash, about $10bn gap; $2.18, 91c, 29c | SOURCED | sums re-worked |
| Nine-month sales and building bars | SOURCED | Q3 10-Q |
| Backlog $28.4bn, $63bn, about 2/3; Moon order | SOURCED | 10-Q; release line 360 |
| Starship first orbit, 26 satellites, first revenue mission | SOURCED | release lines 16 and 357 |
| Louisiana pin and 2029 (c205) | SOURCED | state release; Q3 release; pin approximate |
| Terafab, Grimes County, $16.8bn, Musk quote | SOURCED | Texas release lines 321-324 |
| 0.6 to 1.7 GW; Apollo-linked $51.3bn; 2028 quote | SOURCED | release; 8-K 4 Dec; 424B4 |
| Starlink Q3 profit $1.2bn to $2.4bn; AI $431m | SOURCED | Q3 release |
| 34.5%, "Customer B" | SOURCED | 10-Q, Concentration of risk |
| Musk about 82% of votes | SOURCED | 424B4 cover |
| Launches 44 to 35; $83 to $69 (c204, c131) | SOURCED | Q3 release tables |
| Tesla: 20 October, 7 December, the quote | SOURCED | 10-Q; 8-K 7 Dec |
| "12 June 2027: lock-up" with "kept from being sold" | OVERCLAIM | finding 3 |
| Airwaves: mostly new shares | SOURCED | 10-Q: $11.1bn of about $19.6bn |

Sums on the stills were read with their signs: p40.2.0 draws "$5.2bn - $4.5bn = $705m", so there is no double minus. The warning on p49.5 also holds over the orbital picture: the prospectus says orbital AI "may not perform as expected at scale" (lines 2331-2333).

## Tool runs

- **fact_diff:** 0 mentions gone, 0 new. Three Sources lines changed. I re-read all three against their rows, and they fit: c82 for the shrinking pile, c203 and c202 for Musk's own money, and the "our reading" line.
- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are both empty. The one MONTH WITHOUT A YEAR hit ("Later that year, on 18 August") follows the 2006 sentence, so it is safe.
- **contract_check (script):** 0 FAIL, 6 WARN. LEDGER-CHANGED names c204 and c205. I opened both sources again and both rows are right.
- **facts_check:** it reports no saved pulls in research/data. This video rests on saved pages instead.
- **My own check of the ledger:** all 160 saved quotes are in their saved files, and every own sum works out again.

Handoff: to the scene file's editor for findings 1 to 3 (4 and 5 if convenient); no voice change is needed.
Facts: Fix first
Suggestion: have check_words.py list every headline beside each label it stays over, and flag "biggest", "first", "no" or a bare date that has no period or event in the same picture.
