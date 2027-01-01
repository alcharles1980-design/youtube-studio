Script sha: f894065269b9
Claims sha: 2d6424793317
Revision: cc762556
Claims blob: 2f5b8bcc3105ef3801c36859f50d61171da01d3a
Spoken sha: 8eccbdf35dae
Screen sha: 123d57fac2c2
Scope: changed-lines of 2026-12-31_fact_review_draft9_r2.md

# Fact review, draft 9, round 9: the four changed screens and a sample of 98 others

Fact integrity: PASS

The four changed screens are right, including the label that failed round 8. I found no fact error in the other 98 screens I re-checked.

## Findings

No REAL finding.

1. Safe-but-noted. Screen mv_p21_04 (c3ib.2): "$1.8bn pre-tax gain: car chips sold". Read alone, this could mean profit from selling chips. It was the sale of a business (c165: "pre-tax gain on sale of $1.8 billion", the automotive ethernet business). The voice says so as the label appears ("selling its business in chips for car networks"), and the headline says "one-off". Better: "$1.8bn pre-tax gain: car chip business sold".

2. Cosmetic. Screen mv_p24_05 (c4f.2): "Votes on other matters, not control". It matches the filing: a vote with ordinary holders on all matters except electing directors. But "other" appears about four seconds before the next screen, mv_p24_06, says which vote is missing. The voice's "some votes" is true but softer than the filing. That answers the contract check's "some" warning: the screen is the closer wording.

3. Safe-but-noted. Screen mv_p20_06 (c3h.1): "Write-down". The filing's words are "Amortization of acquired intangible assets" (c246), a yearly charge, not a one-time cut in value. The voice ("writing down the value of what it had bought", "a charge on paper") and the next screen explain it in plain words. The figures are right.

Findings: 3
REAL: 0

## Items

**What changed since round 8.** `git diff 19d9b294 cf803edf` on the video folder shows new words on four screens only (c3i.2 also appears earlier). `script.md` and `claims.yaml` are the same blobs in both commits.

**The four changed screens, in full**

| Screen | Source opened | Mark |
|---|---|---|
| mv_p21_02 (c3i.2) "Partly bought: Cavium added $487.1m of sales by Feb 2019" | c291, Form 10-K, 28 Mar 2019: "Since the date of the acquisition, Cavium contributed $487.1 million of the consolidated net revenue for the year ended February 2, 2019". It now says sales, who added them and when. It does not clash with the $6bn price on mv_p18_02. "Partly" fits the voice, "helped by companies he bought" | SOURCED |
| mv_p24_03 (c4e.3) "of Marvell's shares if converted, mid-Dec 2026 (our sum) / About 2.4%" | c43, c44, joint prospectus: 877,510,780 shares and 21,778,000 on conversion, 15 Dec 2026. 21.778 / 899.289 = 2.42%. It matches the voice ("shares") and the "if converted" on the screen before | SOURCED, sum holds |
| mv_p24_05 (c4f.2) "Votes on other matters, not control" | c06, c42, Form 8-K, 31 Mar 2026, and its certificate: "on all matters to be voted on by holders of Common Stock", except directors | SOURCED (finding 2) |
| mv_p32_01 (c6c.1) "28 October 2026: last trading day before market talk of the deal" | c35, joint prospectus: "the last trading day before market speculation regarding a potential transaction between Marvell and Lumentum began". "Market talk" no longer suggests the companies' own talks, which began in August | SOURCED |

**The sample: 98 other screens, 0 REAL.** I worked from the ledger rows and the saved sources. The groups overlap.

| Group | Screens, with the four above | Result |
|---|---|---|
| Words changed in the thinning (list r2 against r3) | 43, plus 4 under a changed headline | No figure, period or speaker lost |
| Quotation cards | 21 | Each matches its saved source word for word; only opening capitals and end stops differ. Speaker, date and place right |
| Resting on a sum of ours | 33 | All reworked |
| Every chart, ring or number graphic | 49 | Drawn values match their rows; losses on c3h.1 are drawn as positive sizes |
| **Different screens in all** | **102** | |

These are every screen in the screen list r3 that:
- differs in words or headline from r2;
- carries [QUOTE] or GRAPHIC;
- says "our sum" or cites a row of kind `own`.

**The other 156 screens rest on round 8.** I read their words in order but did not re-check them against sources. No REAL fault appeared, so I did not widen the sample to a whole chapter.

**Our sums, worked again**

| Sum | Result |
|---|---|
| $2bn / $8.1946bn | 24.4% |
| $750m / $2,649.2m | 28.3% |
| Sales, January 2015 to January 2017 | down 36.3% |
| 900 / 5,437 jobs | 16.55% |
| Five net losses | $2,680.2m |
| $8,194.6m / $2,317.7m | 3.54 times |
| Nvidia's votes: Marvell; Lumentum | 2.42%; 3.07% |
| Google's right, if fully used | 6.29% |
| 240 x $500m; over 6.5 years; against a year's sales | $120bn; $18.46bn; 2.25 times |
| $8.1bn / $120bn | 6.75% |
| $149.16 against $206.58 | 27.8% below |
| Share price, 28 Oct to 20 Nov; to 15 Dec | down 51.4%; down 40.7% |
| 2,876,415 x 4.5; plus 21,778,000 | 12.94m; 34.72m |
| Nvidia's share of the joined company | 2.63% |
| $22bn / $8.19bn | 2.68 times |
| 22% + 46% | 68% |
| Customers' rights to shares | 64.15m |
| $2bn + $2bn | $4bn |

**Ledger rows added since the last PASS (round 7).** c316, c317 and c318 are the only new or changed facts; the rest of that change is bookkeeping. Each quote is in its saved file, and each plain-word screen (mv_p28_07, mv_p18_04, mv_p32_08) says no more than its row. The script is the same as in round 7.

**Limits.** I read saved copies only, as the review prompt requires. All 61 evidence files match their recorded sha256. I did not listen to the CNBC, keynote or podcast recordings, and I did not repeat the search of the other parties' filings.

## Tool runs

- ai_tells (round 9): read. KNOWN-WRONG and SAME FACT TWICE are both empty.
- fact_diff (round 9): read. 0 gone, 0 new. One Sources line changed, c111, which now cites the court's judgment on the verdict: its words are in the saved judgment.
- contract_check (round 9): read. The quotations, the spoken numbers and our sums pass. Its warning on c4f.2 is answered in finding 2. COUNTERPARTY names c217 and c218: neither is on a screen or cited in the script.
- facts_check (round 9): read. PASS. I also matched the five yearly losses and the 2026 profit to the saved SEC data.

Handoff: facts pass; no change is needed before the voice. Findings 1 and 2 are optional wording; changing either would change the Screen sha and need another review.

Facts: PASS

Fact integrity: PASS

Suggestion: have card_sources.py list each screen of the form "money figure: thing sold or bought" beside its ledger quote, and warn when the label drops the quote's own noun (sales, gain on sale, business), because this round's softest label has the same shape as round 8's failure.
