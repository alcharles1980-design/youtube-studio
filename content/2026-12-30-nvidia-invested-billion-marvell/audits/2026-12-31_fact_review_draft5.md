Script sha: 7b8df0051901
Claims sha: 6d0707d6d874
Revision: 3949ee03
Claims blob: 19a16e5a0ac7c35c498929c507727cc4c12925fd
Spoken sha: 7ae87a54a1b6
Screen sha: 10752746bd91
Scope: full

Fact integrity: FAIL

Two short fixes, one on screen and one spoken. Every spoken quotation matched its row.

## Findings

1. finding-1. REAL (on screen, false "first"). Line 37, MEANS line: "ONE SALE MADE MUCH OF THE FIRST PROFIT". The year to January 2026 was not Marvell's first profit, nor its first under Murphy. The saved filings data (`research/data/edgar_MRVL.csv`) has net income of $1,584.4M for the year to 1 February 2020, and the saved Form 10-K of 28 March 2019 has $520.8M for the year to 3 February 2018 and $21.2M for the year to 28 January 2017. Rewrite: "MEANS: ONE SALE MADE MUCH OF THE FIRST PROFIT AFTER FIVE YEARS OF LOSSES".

2. finding-2. REAL (announced date said as a signing date). Line 41, spoken: "In December 2024, Marvell signed a 5-year agreement with Amazon Web Services that includes custom AI products." The picture note repeats it: "A signed contract ... 2 DECEMBER 2024". Row c83 quotes a release that "announced today" the expansion "through a five-year, multi-generational agreement". The saved Form 8-K gives 2 December 2024 as the announcement date and does not say when the five-year agreement was signed. Rewrite: "In December 2024, Marvell announced a 5-year agreement with Amazon Web Services that includes custom AI products." On screen: "ANNOUNCED 2 DECEMBER 2024".

3. finding-3. Safe-but-noted (thin source). Line 49: "Marvell calls it an 'expanded partnership', so Google was already a customer." The cited row c61 supports the phrase, not the conclusion. The saved excerpt of the 27 August 2026 call (row c279) does support it, for an unnamed "key hyperscaler" in the 8-K filed the week before: "custom programs already in execution that were awarded to Marvell over the past several years". Cite that row in Sources, with its unconfirmed status, or say "so the two were already working together".

4. finding-4. Safe-but-noted (thin source). Line 69: shareholders "on both sides" vote on 9 February 2027. Row c52 and the saved prospectus excerpt quote only the Marvell meeting's date. Lumentum's date is only in the row's note. Add the prospectus's own sentence for Lumentum.

5. finding-5. Safe-but-noted (scope words). Line 49: "Broadcom says it has a long-term agreement to develop and supply that." Broadcom's filing says "for Google's future generations of TPUs". Suggested: "to develop and supply future versions of that".

6. finding-6. Safe-but-noted (who acted). Line 54: "Murphy, meanwhile, had started talks". Row c210 shows that the two men met over dinner, not who opened the talks. Suggested: "Murphy, meanwhile, was already in talks".

7. finding-7. Safe-but-noted (context). Lines 36 and 37: five years of losses, then a bet "only starting to pay". The window is stated, the sum is right and the reading is marked "To us". But the $1.58 billion profit in the year just before the window is not shown, and a sharp viewer may raise it.

Findings: 7
REAL: 2

## Items

| Item | Mark |
|---|---|
| Nvidia's $2 billion in cash, 31 March 2026; about a quarter of sales (24.4%) | SOURCED |
| Nvidia's competitor list, 25 February 2026: Marvell and Lumentum both named; "about five weeks" (34 days) | SOURCED |
| "The announcement gave no reason for the cash" (full joint release read) | SOURCED |
| CNBC, 31 March 2026: Huang and Murphy quotes, against the machine transcript of the recording | SOURCED |
| Taipei, 2 June 2026: Switzerland, connectivity, Barbie, whole future, trillion-dollar, "buy something" | SOURCED |
| Podcast lines (unconfirmed rows): all reported speech, no quotation marks | SOURCED as reported |
| Quarter to 31 October 2026: $3.155 billion, 84% data centre, record, 22% and 46% | SOURCED |
| Founding, first chips, Seagate | SOURCED (IEEE Spectrum, Marvell) |
| Carnegie Mellon settlement; board committee; SEC order, "neither admitted nor denied" | SOURCED |
| Founders' employment ended 1 April 2016; no cause in the filing | SOURCED |
| Murphy: announced 20 June 2016, age 43, 22 years at Maxim; about 900 jobs | SOURCED |
| Cavium: announced 20 November 2017, agreement dated 19 November, closed July 2018 | SOURCED |
| Five net losses, $2.68 billion; write-downs above the loss in the last two | SOURCED, sums redone |
| "First profit" on screen | OVERCLAIM (finding-1) |
| Amazon agreement "signed" in December 2024 | OVERCLAIM (finding-2) |
| Tom's Hardware quote, attributed as its view | SOURCED |
| Preferred shares: 21,778,000 maximum, no redemption, no vote for directors | SOURCED |
| Google: agreement 29 July, warrant 18 August 2026, 240 steps, $120 billion, 14.6 times | SOURCED, sums redone |
| Google already a customer | THIN (finding-3) |
| Warrant value taken off sales; none vested by 31 October 2026 | SOURCED |
| Lumentum: dinner 11 August, agreed 1 November 2026, 4.5 shares, about a third | SOURCED |
| Share price fall of 51%, 28 October to 20 November 2026; no cause stated as ours | SOURCED |
| UBS stage, 2 December 2026: analyst and Murphy quotes, against the filed transcript | SOURCED |
| Nvidia in Lumentum: 2 March 2026, stated purpose, purchase promise | SOURCED |
| 12.9 million, 34.7 million, 2.6%, with both conditions spoken | SOURCED, sums redone |
| Forecast over $22 billion; "you never know" | SOURCED |
| Vote on 9 February 2027, Lumentum's side | THIN (finding-4) |
| Three readings in the Payoff | Marked as ours; "isn't proof" is said |

Deals: the deal rows name the other party's filing read on 30 December 2026. I read the excerpts saved here, not those filings afresh. No later terms appear in them.

## Tool runs

I read the four attached outputs and ran none of those tools myself.

- ai_tells: KNOWN-WRONG and SAME FACT TWICE are both empty.
- fact_diff: 47 mentions gone, 28 new. I read each changed spoken sentence. "Announced" against "signed" (finding-2) is not something it can see.
- contract_script: 0 FAIL, 21 WARN. All 25 quotations are in the ledger. The 11 amounts in words are intervals or counts, and those I worked out hold.
- facts_check: PASS, 90 rows of filings data.
- My own read-only test: every ledger quote that has a saved text file was found in that file.

1. **Done:** full fact review of draft 5; this file only.
2. **Checks run:** the four attached outputs read; quotes tested against saved files; the main sums redone.
3. **Open doubts:** Lumentum's meeting date is not quoted in the saved excerpt (finding-4). Recordings were checked by machine, not by ear.
4. **For the next stage:** fix finding-1 on screen and finding-2 in the voice and on screen; the other five are advice.
5. **Definition of done met:** yes for the review; the script needs the two fixes first.
6. **Suggestion:** see last line.

Suggestion: have contract_check flag "signed" or "agreed" in a spoken line when the row's quote says only "announced", and flag "first" in MEANS lines for a check against every year in the saved filings data.
