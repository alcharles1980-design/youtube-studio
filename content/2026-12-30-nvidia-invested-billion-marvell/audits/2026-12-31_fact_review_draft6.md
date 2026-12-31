Script sha: bfd0fe02789b
Claims sha: dfc13cd356bc
Revision: f099014f
Claims blob: 036b0150524a7be0024d93646f6ec5a0d07d8c03
Spoken sha: 2c173f3a3603
Screen sha: 10752746bd91
Scope: full

Fact integrity: FAIL

One spoken figure is heard against the wrong years. Every other figure, quote and card checked holds.

## Findings

1. finding-1, REAL (OVERCLAIM; figure without its period, N12/N14). Chapter 3, last paragraph, script line 37: "Meanwhile yearly sales had grown to about three and a half times what they were in his first year, helped by companies he bought."
   - The sentence gives no end year. "Meanwhile" ties it to the paragraph before, which covers the five loss years "through the year to February 2025". The next sentence then opens a new period, "In the year to January 2026".
   - The ledger's sum (c141) is the year to January 2026 over the year to January 2017: 8,194.6 / 2,317.7 = 3.54. For the year to February 2025, the period a listener has in mind, it is 5,767.3 / 2,317.7 = 2.49 (Form 10-K, 11 Mar 2026, "Total $ 8,194.6 $ 5,767.3 $ 5,507.7").
   - Rewrite: "By the year to January 2026, Marvell's yearly sales had grown to about three and a half times what they were in his first year, helped by companies he bought. That same year it made a net profit of about 2.67 billion dollars, almost as much as it had lost in those five years."

2. finding-2, safe-but-noted (card, N17). Chapter 4, Taipei stage: the card shows "THE NEXT TRILLION-DOLLAR COMPANY" (c21), "then Murphy's answer", "WE GOT A LITTLE WORK TO DO" (c22). In the recording the first is at 19:08 and the second at 20:39. Per the caption excerpt, his direct reply was "Whoa. That would be exciting." The c22 words answer Huang's second use of the same phrase. The meaning is unchanged. Drop "answer".

3. finding-3, safe-but-noted (scope). Chapter 5: "They aren't Google's own AI chip, the TPU" is our inference from "attach to the TPU ecosystem" (c61) and Broadcom's filing (c62); it is a fair one. But the voice names only "storage and memory controllers", while the filing's list starts with "AI inference accelerators". That is on the card only. Better: "such as AI inference accelerators and storage controllers".

4. finding-4, safe-but-noted (THIN Sources line). Chapter 4, Avera: Sources names c301 only, whose `recording_check` is NOT CONFIRMED. The filing row c305 (Form 10-K, 23 Mar 2020: acquired 5 Nov 2019 "to expand our ASIC design capabilities") carries the line and is not named. Add c305. The purchase year, 2019, is neither spoken nor shown after "2017 or 2018".

5. finding-5, safe-but-noted (balance). Chapter 6: the voice gives the analyst's "about twice as much" but not Michael Hurlston's reply, "we're down in line with the market" (c259). The reply is on the card.

6. finding-6, safe-but-noted (scope). Chapter 7: "orders can be cancelled at relatively short notice". The filing limits this to "a significant portion of our sales", those made on purchase orders (c235). "Many orders" would keep the scope.

7. finding-7, cosmetic. Chapter 3 chart: two thirds of the $2.67B profit bar is hatched for a gain that is before tax, while the bar is after tax. The label says BEFORE TAX; do not draw the hatch to scale.

Findings: 7
REAL: 1
REAL findings: 1

## Items

| Item | Rows | Mark |
|---|---|---|
| Hook: $2 billion cash, 31 March 2026; about a quarter of $8.2 billion (24.4%) | c01, c02, c140, c290 | SOURCED |
| Nvidia's competitor list, 25 February 2026, 34 days before; Lumentum on the same list | c23 | SOURCED |
| "The announcement gave no reason": full release read; one line on the money | c11 | SOURCED |
| Huang and Murphy on CNBC, 31 March 2026 | c273 to c277 | SOURCED, words match the recording transcript |
| Taipei quotes, 2 June 2026 | c16, c18, c21, c22, c131, c134, c136, c156, c180, c286 | SOURCED, words match the recording transcript; finding-2 on order |
| UBS and earnings call quotes | c51, c80, c187, c203, c204, c239, c258, c259, c288, c302 | SOURCED, match the transcripts filed with the SEC |
| Podcast lines | c129, c130, c138, c145, c146, c247, c248 | SOURCED as reported speech, none in quotation marks |
| Founding, Seagate "first customer"; Murphy's hiring; 900 jobs | c90 to c100, c125 to c127, c143 | SOURCED |
| Patent verdict and settlement; committee; SEC charge, neither admitted nor denied; founders' exit, no cause given | c111 to c119 | SOURCED, the records' own terms, regulator named |
| Sales fall 36.3%; five losses, $2.68 billion; write-downs above the last two losses | c139, c158 to c163, c246, c269, c270 | SOURCED |
| Sales up about three and a half times | c141 | OVERCLAIM as spoken, finding-1 |
| $2.67 billion profit, $1.8 billion gain; Cavium, Inphi, Wi-Fi sale | c144 to c151, c164, c165, c261, c262, c271 | SOURCED |
| Avera | c301 | THIN, finding-4 |
| Amazon agreement and warrant; 1.4 million shares vested | c81, c83, c303 | SOURCED |
| Tom's Hardware view | c27, c28 | SOURCED, attributed |
| Preferred shares: 21,778,000; 2.4%; no redemption; no vote for directors | c03, c06, c08, c45 | SOURCED |
| Google: 29 July agreement, 18 August warrant, 240 steps, $120 billion, 14.6 times, none vested | c60 to c76 | SOURCED; finding-3 |
| Lumentum: dinner, 4.5 shares, 33%, both votes on 9 February 2027 | c48, c52, c194, c200, c210 | SOURCED |
| Share price down 51%; "last trading day before" talk | c35, c197, c198 | SOURCED; no cause stated |
| Nvidia in Lumentum; votes 2.4% and 3.1%; 34.7 million; 2.6% | c37 to c50, c260, c283, c296 | SOURCED, sums reworked |
| "Record quarter", over $22 billion, 22% and 46% | c171, c185, c230, c231, c299 | SOURCED, unit said (quarter) |
| Cards: $5.8 billion fee, $12.1 billion, China 43%, $80 billion and $30 billion targets | Form 10-Q; call transcript | SOURCED |
| Payoff readings | c10, c12, c13, c16, c274 to c276 | Called ours; "still isn't proof" is said |

## Tool runs

- ai_tells: KNOWN-WRONG empty; SAME FACT TWICE empty.
- fact_diff: 36 mentions gone, 8 new; read. The changes agree with their sources except the sentence in finding-1.
- contract_check: 0 FAIL, 21 WARN. The 31 own sums reproduce. COUNTERPARTY: 33 deal rows checked, 40 exceptions read. LEDGER-CHANGED rows read against their saved copies.
- facts_check: PASS.
- Own check, read only: the quoted words of every script row that has a saved file were matched to it by script; none missing. The yearly results (c158 to c162, c300) were read in the saved SEC data file; all match.
- Limits: recordings were not heard by me; I used the kept machine transcript. The prospectus was read in its saved excerpts, so "no filing we read adds the two" rests on the ledger's note. `visuals/spec.py` is still the starter template, so cards were judged from the picture notes.

## Handoff

From: fact-checker. To: scriptwriter.
State: Fix first, one REAL.
Do: date the growth sentence (finding-1).
Optional: findings 2 to 7.
Keep: every other figure and quote as written.
Suggestion: have contract_check warn when a spoken sentence uses an own-sum row of kind "times" or "percent" and names neither the row's as_of year nor a period, above all when it opens with "Meanwhile".
