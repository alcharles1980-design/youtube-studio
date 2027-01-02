Script sha: 78562c87e958
Claims sha: f92225b48d96
Revision: 6789417f
Claims blob: 5e10b3c0ad0c62c667ba91d18faf06d2be34ac7a
Spoken sha: 46395da02bfb
Screen sha: 5e661b6f7343
Scope: full

Fact integrity: PASS

No REAL finding. All 114 scenes were read against their ledger rows and the words spoken then. The two REAL findings of the last round (both on chart c3h) are fixed.

## Findings

1. **safe-but-noted. Scene c6j, 13:44, number card "About 12.9m", label "from Nvidia's Lumentum stake, if converted (our sum)".** The figure needs the purchase to close as well as the conversion (c49). The voice and the next-but-one scene (c6k, "Only if the deal closes and both convert") say so within about 20 seconds. Better: "from Nvidia's Lumentum stake, if the deal closes (our sum)".

2. **safe-but-noted. Scene c2eb, 4:17, card "under a tenth of sales came from data centres", title "BY HIS COUNT".** No date is on the card. The voice says "when he started" and the headline is in the past tense ("Where data centres stood"). Better: "of sales came from data centres in 2016".

3. **safe-but-noted. Scene c1fb, 2:43, both quote cards name "Marvell board committee" as the speaker.** The words are Marvell's release about its Audit Committee (1 Mar 2016). The card also says "company statement", so nobody is misled.

4. **cosmetic. Scene c3h, 5:59, source line ends "our sum".** The screen compares two filed figures and adds nothing up. Drop "our sum".

5. **cosmetic. Scene c6gb, 13:10, source line lists "Nvidia Form 10-K, 25 Feb 2026".** Both facts shown come from Lumentum's Form 8-K of 2 Mar 2026. Drop the 10-K here.

6. **THIN, safe-but-noted. Podcast rows c129, c130, c138, c145, c146, c247, c248** rest on automatic captions not checked against the recording. Voice and screen give them as his account, never in quotation marks.

Findings: 6
REAL: 0

**The screens fixed after the last round**

| Scene | Now on screen | Result |
|---|---|---|
| c3h, title | CHARGE AGAINST NET LOSS | Right: a comparison, no longer says both came off profit |
| c3h, four labels | Charge / Net loss, to Feb 2024; Charge / Net loss, to Feb 2025 | Right: years to 3 Feb 2024 and 1 Feb 2025. Charges $1,097.9m and $1,052.6m, losses $933.4m and $885.0m, each pair in the right year; same year names as chart c3gb |
| c6g | "Lumentum Holdings Inc", "Marvell Technology, Inc"; "25 February 2026: networking competitors" | Right: both names stand in the networking line of Nvidia's list |
| c6j | "if converted (our sum)"; source "Marvell 10-Q, 1 Dec 2026" | Right sum and date; see finding 1 |
| c6kb | "of the joined company's ordinary shares, if both happen (our sum)" | Right: 2.63%, both conditions carried |

## Items

| Items | Mark |
|---|---|
| Nvidia's payment: $2bn cash, 31 Mar 2026; at most 21,778,000 ordinary shares; no vote for directors; no redemption right (Marvell 8-K) | SOURCED |
| Partnership: who brings what, NVLink Fusion, light; no reason for the cash in the release | SOURCED |
| Quarter to 31 Oct 2026: $3.155bn, "a new record" for total sales; 84% data centre; 22% direct customer, 46% distributor (release, 10-Q) | SOURCED |
| Early history, 1995 to Seagate (Marvell, Sep 2024; IEEE Spectrum, 2010) | SOURCED |
| Carnegie Mellon: jury verdict Dec 2012, $750m settlement Feb 2016 | SOURCED |
| SEC: $5.5m, misled investors, neither admitted nor denied; founders' jobs ended by the board, no cause given | SOURCED, source's own terms |
| Murphy: 43, 22 years at Maxim; 900 jobs; Cavium about $6bn, 25% expected; Inphi $10bn, his figure | SOURCED |
| Sales and loss charts: each bar, period and unit | SOURCED; periods comparable |
| Net profit $2.67bn with $1.8bn pre-tax gain | SOURCED |
| Google: agreement 29 Jul, warrant 18 Aug 2026, $206.58, 240 steps of $500m, to 29 Jan 2033, "discretionary", none vested, $8.1bn | SOURCED |
| Amazon: agreement and right, Dec 2024; third customer not named | SOURCED |
| Broadcom and the TPU (8-K, 6 Apr 2026) | SOURCED |
| Lumentum: dinner 11 Aug, agreed 1 Nov, 4.5 shares, about 33%, $52.0bn, votes 9 Feb 2027; prices $251.65, $122.28, $149.16 | SOURCED |
| Nvidia's Lumentum stake: $2bn, 2 Mar 2026, its purpose, multi-billion purchase promise | SOURCED |
| Nvidia's chief executive: resigned 11 Nov, reinstated 22 Nov 2026 | SOURCED |
| Forecast: over $22bn, year to January 2028, raised | SOURCED |

**Quotes.** A script matched the quote of every on-screen row that has one (136 rows) to its saved source: no mismatch. The five yearly losses were matched to the saved SEC data. Speakers were read in the saved transcripts for the keynote, CNBC and Hurlston's "down in line with the market". The recordings themselves were not played again in this round.

**Our sums, worked again.** 28.3%; 36.3%; 16.6%; 3.54 times; five losses $2,680.2m; 2.42%; 3.07%; 6.29%; $18.46bn a year; 51.4%; 34.72m shares; 2.63%; 2.68 times. All agree with the screen. The card or the source line marks each as ours.

**Deals, the other party.** Open deals carry a check of the other side's filing dated 30 Dec 2026 (Nvidia, Alphabet, Amazon, Lumentum). I read those records; I did not open the other side's latest filings again.

**Claim-words on c7hb** ("partly" missing beside Amazon and Google): a false alarm. "Partly" belongs to Cavium and Inphi, and their label says "partly paid in shares".

## Tool runs

- ai_tells: KNOWN-WRONG, SAME FACT TWICE and FRAGMENTS are empty.
- fact_diff: 0 gone, 0 new; no Sources line changed.
- contract_check (script stage): 0 FAIL, 24 WARN. SCREEN-CHANGED is what this review answers. Counterparty exceptions read: closed deals or not deals.
- facts_check: PASS, the saved SEC figures are unedited.
- The last report (r3) was opened only after my own list was made.

Suggestion: have card_sources.py fail when a scene's source line says "our sum" but no row of that scene is an own sum, and when it names a document that no row of the scene comes from.
