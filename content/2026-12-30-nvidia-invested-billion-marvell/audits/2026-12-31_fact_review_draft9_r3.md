Script sha: f894065269b9
Claims sha: 2d6424793317
Revision: ac30cf04
Claims blob: 2f5b8bcc3105ef3801c36859f50d61171da01d3a
Spoken sha: 8eccbdf35dae
Screen sha: 9405ffb96956
Scope: full

# Fact review, draft 9, round 8: the script and all 258 screens

Fact integrity: FAIL

One screen label fails. I found no fact error in the spoken script.

## Findings

1. **REAL. Screen mv_p21_02 (scene c3i.2, chapter 3): "Partly bought: Cavium, $487.1m by Feb 2019".** Shortening the label changed its meaning. "Bought: Cavium, $487.1m" reads as the price of Cavium. The price was about $6bn (c144; screen mv_p18_02 says so). $487.1m is the SALES Cavium brought in from 6 July 2018 to 2 February 2019. Source (c291, Form 10-K, 28 Mar 2019, re-opened): "Cavium contributed $487.1 million of the consolidated net revenue for the year ended February 2, 2019". The word "sales" is missing. The voice ("helped by companies he bought") does not repair it. Rewrite: "Partly bought: Cavium added $487.1m of sales by Feb 2019".

2. Safe-but-noted. Screen mv_p24_03 (c4e.3): "of Marvell's votes if converted, mid-Dec 2026 (our sum) / About 2.4%". The figure is right, but Nvidia has these votes already, before any conversion (c42, c44: "entitled to an aggregate of approximately 21,778,000 votes on an as-converted basis"). The voice says "shares" at this moment, and screen mv_p34_02 shows the same 2.4% as votes with no condition. Better: "of Marvell's shares if converted".

3. Safe-but-noted. Screen mv_p24_05 (c4f.2) "Votes on some matters, not control", and the spoken "These shares count in some votes". True, but soft: the filing gives Nvidia a vote with ordinary holders on everything "other than with respect to the election of directors" (c06). "Votes on other matters, not control" keeps its scope (N19).

4. Cosmetic. Screen mv_p32_01 (c6c.1): "28 October 2026: last day before the talk". The prospectus says "the last trading day before market speculation ... began". The companies themselves had been talking since 11 August (c210). The voice has "the last trading day before talk of the deal began", so a listener is not misled.

5. Safe-but-noted. Spoken and screen mv_p09_03: the jury "had found against it". In August 2015 the appeal court reversed the added damages and sent part of the sum back (saved opinion; note of c315). No award is given and the settlement follows at once, so nothing said is wrong.

Findings: 5
REAL: 1

## Items

**Screens read, by chapter.** I compared the art-director's list with `visuals/SCENES.yaml` in the frozen copy by script: 258 pictures in both, 110 scenes, every headline, source line, set of words and ledger row the same.

| Chapter (paragraphs) | Screens | REAL | Noted or cosmetic |
|---|---|---|---|
| Hook (0-3) | 16 | 0 | 0 |
| Promise (4-6) | 11 | 0 | 0 |
| 1 Kitchen table (7-11) | 27 | 0 | 1 |
| 2 The job (12-16) | 19 | 0 | 0 |
| 3 Eighty-five percent (17-21) | 29 | 1 | 0 |
| 4 Customers (22-27) | 39 | 0 | 2 |
| 5 Google's paper (28-30) | 30 | 0 | 0 |
| 6 Second bet (31-35) | 41 | 0 | 1 |
| 7 You never know (36-38) | 13 | 0 | 0 |
| Payoff (39-42) | 27 | 0 | 0 |
| Close (43) | 6 | 0 | 0 |
| **Total** | **258** | **1** | **4** |

**Claims, by mark**

| Item | Mark |
|---|---|
| $2bn cash, 31 Mar 2026; 21.778m shares; no redemption right; no vote for directors (c01-c08) | SOURCED |
| Nvidia's list of competitors, 25 Feb 2026, both names (c23) | SOURCED |
| "No reason" said of the announcement only; Huang's CNBC answer (c11, c273-c276) | SOURCED |
| Founding, first chips, Seagate (c90-c99) | SOURCED |
| Jury, $750m settlement, board committee, SEC $5.5m "neither admitted nor denied", jobs ended, no cause given (c111-c119) | SOURCED, in the record's own words; both halves of the committee's finding shown |
| Murphy 43, 22 years, 900 jobs, one in six (c125-c127, c143, c307, c308) | SOURCED |
| Podcast lines (c129, c130, c138, c145, c146, c247, c248) | SOURCED to captions; always reported speech, never in quotation marks |
| Cavium $6bn, about 25%; Inphi; five losses $2.68bn; write-downs; 2.67bn profit with 1.8bn pre-tax gain | SOURCED |
| Cavium's $487.1m on screen | OVERCLAIM (finding 1) |
| Amazon's agreement, Google's agreement and warrant, 240 steps, "discretionary", $8.1bn, none earned | SOURCED |
| Broadcom and the TPU (c62) | SOURCED |
| Lumentum: dinner, 4.5 shares, 33%, $52bn, prices, votes on 9 Feb 2027 | SOURCED |
| UBS exchange, with Hurlston's reply on mv_p32_06 | SOURCED |
| "Record quarter" (N20) | SOURCED: company total, quarter, unit said |
| 22%, 46%, warnings, forecast over $22bn | SOURCED |
| "No filing we read adds the two" | Held: I searched the whole joint prospectus for NVIDIA; no such sum |
| Three readings, "discount" | Called ours |

**Quotations.** All 22 in the script match the ledger. Every quotation row has its words in the saved source (0 missing in the whole ledger). Each screen quotation names the right speaker, date and place.

**Our sums, worked out again.** 24.4%, 2.42%, 3.07%, 12.94m, 34.72m, 2.63%, $120bn, $18.46bn a year, 2.25x, 6.29%, 27.8% below, 51.4%, 40.7%, 3.54x, 2.685x, 68%, 28.3%, 16.55%, 36.3%, $2.6802bn. All hold. Bar values equal their rows.

**Re-opened today, word for word.** The SEC site refuses this machine (403), so I used other copies.
- All Marvell filings behind the spoken lines and screens: Marvell's own investor site.
- Nvidia's annual report: Nvidia's PDF (c23, c282).
- The joint release, Tom's Hardware, IEEE Spectrum, Marvell's page on Sutardja, the CNBC captions, the glosses including c316 to c318, and Marvell's calendar: their own pages.
- Both court judgments: Carnegie Mellon's copies.

**Could not be opened again at the source; the saved copy was read.**
- c62 (Broadcom 8-K) and c280 (Nvidia 2019 release).
- c37 to c39 and c260 (Lumentum 8-K). Nvidia's own release page confirms the $2bn and its purpose (c260).
- c118 and c119 (SEC release). A news report quotes the same $5.5m and "misled investors".
- Captions of the keynote video and the podcast (YouTube refused), and the keynote recording (c286). I did not hear any recording: this rests on our saved machine transcript.

**Other party's filings.** The ledger records Nvidia's, Alphabet's and Amazon's latest reports as searched, with no mention of Marvell. I did not repeat that search.

## Tool runs

- ai_tells (round 8): read. KNOWN-WRONG and SAME FACT TWICE are both empty.
- fact_diff (round 8): read. 0 gone, 0 new. One Sources line changed (c111 now cites the court's judgment): re-read, correct.
- contract_check (round 8): read. 0 FAIL, 25 WARN. LEDGER-CHANGED rows c316, c317, c318 re-opened: correct. Its "partly" warning on c7hb is answered: mv_p41_07 says "partly paid in shares".
- facts_check (round 8): read. PASS; the yearly profit and loss figures equal the saved SEC data.

Fix first: one label (finding 1).

Fact integrity: FAIL

Suggestion: have card_sources.py warn when a money figure on screen stands beside a company name and a buying word ("bought", "buys", "price") while its ledger row is about sales, so a shortened label cannot turn sales into a price.
