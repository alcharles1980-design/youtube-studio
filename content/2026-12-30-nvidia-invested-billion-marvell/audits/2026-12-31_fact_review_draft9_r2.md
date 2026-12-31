Script sha: f894065269b9
Claims sha: 3a62296da134
Revision: 07585a62
Claims blob: 60eca3e7d982bbed33e094cf16d09bc078370259
Spoken sha: 8eccbdf35dae
Screen sha: 10752746bd91
Scope: full

Fact integrity: PASS

Facts: PASS. No UNSOURCED item and no OVERCLAIM found in the spoken text, the cards or the Sources section.

## Findings

No REAL finding. Three small notes, none of which changes a word the viewer hears:

1. **Safe-but-noted. Script line 21, the jury card's own source line.** It reads "Source: Marvell Form 8-K, 17 Feb 2016; Form 10-K, 28 Mar 2017; our sum." The card's first fact (December 2012: jury finds against Marvell) now rests on c111, the court's Judgment on Jury Verdict (Document 769, 14 Jan 2013), which that line does not name. The 8-K named there does support the date and the finding, but the same release gives the jury about $1.54 billion, which the court record contradicts, so it is the weaker document to point to. Suggested: "Source: US District Court, W.D. Pa., Judgment on Jury Verdict, 14 Jan 2013; Marvell Form 8-K, 17 Feb 2016; Form 10-K, 28 Mar 2017; our sum."
2. **Cosmetic. `outline.md` line 99** still says "never show the jury's sum: we hold no court record". Two court records are now saved (c111, c315). Row c315 is also marked `used_in: outline`, but the outline does not name it. Not in the script.
3. **Safe-but-noted. Script line 21, the appeal is not mentioned.** On 4 Aug 2015 the appeal court affirmed infringement and validity, reversed the enhanced damages and sent part of the royalty back. The script says only that the jury found against Marvell, which that ruling left standing, and gives no sum. So nothing said is out of date. If a jury or judgment sum is ever added, the appeal must be said with it.

Findings: 3
REAL: 0

## Items

**The Carnegie Mellon case (rows changed since the last round), read in the saved documents**

| Item | Where | Source read | Mark |
|---|---|---|---|
| Jury verdict, 26 Dec 2012, against Marvell | line 21 spoken and card; Sources line 104 | Document 769; also Marvell 8-K 27 Dec 2012 and 10-K 26 Mar 2015 | SOURCED |
| "about three years earlier" (than early 2016) | line 21 | three years and two months to 17 Feb 2016 | SOURCED |
| c111: award $1,169,140,271 (not spoken or shown) | ledger, Sources line 104 | Document 769; both Marvell filings say $1.17 billion | SOURCED, quote exact |
| c315: final judgment, 7 May 2014, $1,535,889,387.60 (not in script) | ledger | Document 948; the three parts add up: 1,169,140,271 + 79,550,288 + 287,198,828.60 | SOURCED, quote exact |
| c315 note: enhancement reversed, $278,406,045.50 upheld, rest sent back | ledger | appeal opinion, 4 Aug 2015 | SOURCED |
| Settlement, $750 million, February 2016 | line 21; Sources line 105 | Marvell 8-K, 17 Feb 2016 | SOURCED |
| More than a quarter of a year's sales | line 21 | 750 / 2,649.2 = 28.3% | SOURCED |

No other spoken line, card or source note mentions the case. The figure 1.54 appears nowhere in the script. The words "found against" and "settle" match the records.

**The rest of the script**

| Group | Main items | Mark |
|---|---|---|
| Hook and promise | $2 billion cash, 31 Mar 2026; 24.4% of $8.19B; both competitor lists; $3.155B; 84 of 100; the Switzerland and connectivity quotes | SOURCED |
| Chapter 1 | founders, 10 Feb 1995, Seagate; 1 Mar 2016 committee quotes; SEC 2019 wording ("without admitting or denying"); 1 Apr 2016 terminations, no cause given | SOURCED |
| Chapter 2 | age 43, 22 years, sales falling from $3.6B to $2.3B, Barbie quotes, under 10% by his count, about 900 jobs (16.6%) | SOURCED |
| Chapter 3 | Cavium $6B; 85% as his figure; Inphi $10B as his figure; five losses = $2,680.2M; write-downs of 1,097.9 and 1,052.6 against losses of 933.4 and 885.0; 3.5 times; car chip gain | SOURCED |
| Chapter 4 | custom bet, Avera, AWS, Tom's Hardware quote attributed; share terms and votes; CNBC and Taipei quotes with speaker and context kept | SOURCED |
| Chapter 5 | Google agreement of 29 Jul and warrant of 18 Aug 2026; 240 x $500M = $120B; 18.5B a year; 6.3%; $8.1B; none earned by 31 Oct; Broadcom and the TPU | SOURCED |
| Chapter 6 | dinner 11 Aug; 4.5 shares; about 33%; down 51.4%, then 40.7%; $52.0B; UBS quotes; Lumentum's $2B on 2 Mar; votes 2.4% and 3.1%; 12.9M, 34.7M and 2.6% | SOURCED |
| Chapter 7, payoff and close | over $22B (2.68 times); 22% and 46%; cancellation and own-chip warnings; "you never know"; vote on 9 Feb 2027; results date not announced | SOURCED |

- **THIN:** the podcast rows (c129, c130, c138, c145, c146, c247, c248) rest on automatic captions. The script says them as reported speech, never as quotes, and names the podcast. Safe.
- **Claims in words:** "record quarter" is Marvell's own claim for quarterly sales, and the script says "quarter" (N20). "No filing we read adds the two" is limited to what was read. "The announcement gave no reason" is said of the release only. "Helped by companies he bought" rests on c291 and c293. The three readings are called ours and "isn't proof" is said.
- **Quotes:** each spoken quote was read in its source passage; none is moved away from its meaning (N17). The analyst's "fairly negatively" line keeps his "market's been down", and the card carries Hurlston's reply.
- **Deals:** Nvidia's stakes are checked in both Marvell's and Lumentum's filings; the Google right in Marvell's 8-K and 10-Q. No later term conflicts with the script.
- **Dates and fiscal years:** the year-end labels match the filings.

## Tool runs

- **ai_tells:** KNOWN-WRONG empty; SAME FACT TWICE empty; MONTH WITHOUT A YEAR empty. Remaining lists are style only.
- **fact_diff:** 0 gone, 0 new; one Sources line changed (c111). That change is right: it replaces the 2016 release with the court's own judgment.
- **contract_script:** 0 FAIL, 21 WARN. 91 of 91 spoken numbers and 22 of 22 quotes are in the ledger. LEDGER-CHANGED named c111 and c315: both reopened above. The amounts-in-words list was read: intervals and counts, all correct. COUNTERPARTY exceptions read: closed deals or not deals.
- **facts_check:** PASS (edgar_MRVL.csv, 90 rows).
- **My own read-only checks:** all 296 rows: every quote is in its saved file. All 186 Sources entries match the spoken words, with no spoken sentence left out. All 35 own sums worked out again from their input rows: all match.
- `visuals/spec.py` and `hook_page.py` still hold template examples, so the cards were judged from the script's picture notes. The saved copies were read, not the live web pages.

Suggestion: have contract_check compare each card's "Source:" line with the documents behind the c-rows named in the same picture note, and warn when a row's source document is missing there (it would have caught finding 1).
