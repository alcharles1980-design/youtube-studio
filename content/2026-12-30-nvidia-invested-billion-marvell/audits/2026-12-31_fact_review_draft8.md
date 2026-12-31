Script sha: 9d6da033e3f0
Claims sha: e480d78e46f2
Revision: 91d2bf0d
Claims blob: f57b23e97670cbfaacd00630fe2661c6ed55c62f
Spoken sha: 8eccbdf35dae
Screen sha: 10752746bd91
Scope: full

Fact integrity: FAIL

One card fails; no spoken sentence does.

## Findings

1. **REAL (finding-1), OVERCLAIM, on screen only. Chapter 1, jury card:** "DECEMBER 2012: JURY FINDS AGAINST MARVELL, small print ABOUT $1.54 BILLION, CARNEGIE MELLON'S PATENTS".
   - **Source line: honest.** It names Marvell's Form 8-K of 17 Feb 2016, and that release does say the jury verdict was "in the amount of approximately $1.54 billion (plus an ongoing royalty)".
   - **Wording: not honest enough.** The card states the sum as what the jury awarded in December 2012. The only evidence is a party to the case (a joint release with the university) looking back three years later. No court record is saved, nothing on the card says whose figure it is, and row c111 carries no warning.
   - **I also think the source itself is wrong.** From memory, not checked (this review may not use the web): the jury awarded about $1.17 billion, and about $1.54 billion was the judge's later, increased judgment. The author should check the verdict and the judgment in the court record.
   - **Rewrite that is safe now:** "DECEMBER 2012: JURY FINDS AGAINST MARVELL, CARNEGIE MELLON'S PATENTS", with no sum. The voice gives none, so nothing else changes. Adding "by Marvell's account" would fix the attribution but could still repeat a wrong figure. Restore a sum only with the court record in the ledger. Outline line 97 has the same figure.
2. **safe-but-noted (finding-2). Chapter 6:** "Marvell's valuation ... had come down about twice as much." It is the analyst's figure and is said as his. Lumentum's chief executive disputed it at once ("we're down in line with the market"), but that reply is now on the card only. A listener hears one side. Keep the reply on screen at the same moment.
3. **safe-but-noted (finding-3), THIN. Chapter 3:** "That's what a whole company is worth, counting its debts and taking off its cash." The meaning is right, but its Sources line quotes only Murphy's 85 percent. The definition sits in the row's note, with no source. Add a row for it.
4. **safe-but-noted (finding-4). Chapters 4 and 5:** "about 2.4 percent of Marvell's shares" and "about 6 percent of the company" do not say aloud which share count they use. Both cards do (15 December and 24 November 2026, after the new shares exist), and both sums are right. The small print must survive into the pictures.
5. **cosmetic (finding-5). Close card:** "WHO HOLDS A STAKE OR A RIGHT, 31 OCTOBER 2026" reads as a full list, but ordinary shareholders hold stakes too. "FOUR THAT HOLD..." is safer. The four entries were all true on that date, and Lumentum's owners are correctly set apart as agreed on 1 November.

Findings: 5
REAL: 1

## Items

| Items | Mark | Checked against |
|---|---|---|
| $2 billion cash, 31 March 2026; a quarter of $8.19 billion sales | SOURCED | Marvell 8-K, 10-K; 24.4% |
| Nvidia lists Marvell and Lumentum as networking competitors | SOURCED | Nvidia 10-K, 25 Feb 2026 |
| Announcement gives no reason; Huang's CNBC answer; Murphy's "infusion of capital" | SOURCED | joint release; recording notes, words match |
| Taipei quotes (Switzerland, connectivity, Barbie, bet, "buy something from us") | SOURCED | recording notes, words match |
| $3.155 billion quarter, 84% data centre, 22% net profit | SOURCED | results release, 10-Q |
| Founding, first chips, Seagate, "That changed everything" | SOURCED | Marvell; IEEE Spectrum |
| Jury verdict, December 2012 (voice) | SOURCED | 8-K, 17 Feb 2016 |
| $1.54 billion as the jury's sum (card) | OVERCLAIM | finding-1 |
| $750 million settlement, 28.3% of a year's sales | SOURCED | 8-K, 10-K |
| Audit committee quotes; SEC charge "without admitting or denying" | SOURCED | release, 1 Mar 2016; SEC 2019-175 |
| Founders' employment ended; no cause given | SOURCED | 8-K, 5 Apr 2016 |
| Murphy's age, 22 years, start date; 900 jobs, one in six | SOURCED | 8-Ks; 16.55% on 5,437 |
| Podcast lines (bet on himself, four names, 85%, huge risk, custom) | SOURCED | captions, unconfirmed; correctly never quoted |
| Enterprise value explained | THIN | finding-3 |
| Cavium, Wi-Fi sale, Inphi, Avera, Celestial AI, XConn | SOURCED | releases, 10-Ks, 10-Q, keynote |
| Five losses, $2.68 billion; write-down above the loss in the last two | SOURCED | saved SEC data, added again |
| $2.67 billion profit; $1.8 billion gain before tax | SOURCED | 10-K |
| Tom's Hardware view and shared reading | SOURCED | article excerpt; attributed |
| Stake terms: 21,778,000 shares, no money back, no vote for directors | SOURCED | 8-K |
| Google agreement, warrant, 240 steps, dates, $8.1 billion; Broadcom and the TPU | SOURCED | 8-Ks, 10-Q |
| $120 billion, $18 billion a year, more than twice | SOURCED | our sums, worked again; marked ours |
| Amazon's and the unnamed customer's rights | SOURCED | 8-K, 10-Q, 10-K (given 2 Dec 2025) |
| Dinner, 4.5 swap, one third, 51% fall, $52.0 billion | SOURCED | prospectus; no cause stated for the fall |
| UBS quotes | SOURCED | filed transcript, words match |
| Lumentum: $2 billion, purpose, purchase promise | SOURCED | Lumentum 8-K, 2 Mar 2026 |
| Votes 2.4% and 3.1%; 34.7 million shares; 2.6% | SOURCED | our sums, worked again |
| Record quarter; over $22 billion forecast; 22% and 46% | SOURCED | release, call, 10-Q |
| 9 February 2027 votes; no results date yet | SOURCED | prospectus; calendar, 30 Dec 2026 |

**Words without numbers.** "First customer" and "first Wi-Fi-connected Barbie Dreamhouse" are sourced, the second in Murphy's own quoted words. "Record" is the release's word, said of the quarter. "All four of the biggest US cloud companies" is said as Murphy's. "No filing we read" is properly limited. The three readings are called ours, with "that still isn't proof".

**Dated lists.** "None earned" and "none converted" are dated 31 October 2026.

## Tool runs

- **Contract check:** 0 FAIL, 21 WARN. All 22 quotations match the ledger. I separately matched the quote of every row the script cites to its saved source: no miss. The 14 changed rows were opened again; none is wrong. The deal exceptions were read; none hides a stale term.
- **Fact diff:** 4 gone, 7 new. All are supported. The change from 7 to 6 percent is a corrected share count (6.29%).
- **AI tells:** known-wrong and same-fact-twice lists are empty.
- **Facts check:** PASS, 90 rows.
- **Picture files:** `spec.py` and `hook_page.py` are still the starter templates, so cards were judged from the script's picture notes only. They need a fact read once built.

Suggestion: have the contract check warn when a court figure (jury, verdict, judgment) rests only on a party's own filing, and ask for the court record or no figure.
