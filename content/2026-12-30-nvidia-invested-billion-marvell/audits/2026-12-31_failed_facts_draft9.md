# Failed facts, rounds 1 to 5: each re-read at its source (31 Dec 2026, fact-checker)

For the open box in `status.md` section 4: "PL21 -> a fact a reviewer fails is re-checked at its source first; say which side was wrong".

This re-read was done after the fixes, not before them. Nothing here shows that each source was re-read first at the time.

Script read: draft 9 (`script.md` is byte for byte `drafts/script_draft9.md`, sha aedd354b33e3). Ledger read: `claims.yaml`, sha e480d78e46f2.

## Result

- **9 failed facts**, confirmed from the five reports: 3 + 2 + 1 + 2 + 1.
- **Wrong side:** the script alone in 5 (facts 3, 4, 5, 6, 8); the script and the ledger in 4 (facts 1, 2, 7, 9). The reviewer was wrong in none.
- **Draft 9 is right on all nine.**
- **The ledger is right on eight. Row c111 is still wrong:** the jury awarded 1,169,140,271 dollars, not about 1.54 billion. The court's own papers say so (fact 9).

How the side was judged: a row's `says` only copies the script, so it does not count against the ledger. The ledger is called wrong when its own `fact`, `value`, `calc` or `note` was wrong, had no support, or used the wrong basis. "Ledger then" is the ledger at the revision each reviewer was given.

| # | Round, draft | Failed fact | Side wrong | Put right in | Draft 9 | Ledger now |
|---|---|---|---|---|---|---|
| 1 | 1, draft 3 | Date Marvell agreed to buy Cavium | Script and ledger | draft 4 | right | right |
| 2 | 1, draft 3 | Why sales grew | Script and ledger | drafts 4 and 5 | right | right |
| 3 | 1, draft 3 | "States no cause" | Script (no source shown) | draft 4 (cut) | right | right |
| 4 | 2, draft 5 | "The first profit" | Script (card) | draft 6 | right | right |
| 5 | 2, draft 5 | Amazon agreement "signed" | Script | draft 6 | right | right |
| 6 | 3, draft 6 | 3.5 times, against no year | Script | draft 7 | right | right |
| 7 | 4, draft 7 | Google's right, "7 percent" | Script and ledger | draft 8 | right | right |
| 8 | 4, draft 7 | Lumentum's owners on a list dated too early | Script (card) | draft 8 | right | right |
| 9 | 5, draft 8 | The jury's sum | Ledger and its source; the card copied it | draft 9 (sum removed) | right | **c111 WRONG** |

## The nine, one by one

Saved sources are in `research/sources/` unless a link is given.

### 1. Cavium: the date (round 1, finding-1)
- **Script then:** draft 3, line 34: "On 20 November 2017, Marvell agreed to buy Cavium".
- **Rows:** c144; c287 was added afterwards.
- **Reviewer:** 20 November is the day of the release; the agreement is dated the 19th.
- **Source re-read:** `marvell-2019-03-28-10k-excerpt.txt`, line 6: "Agreement and Plan of Merger, dated as of November 19, 2017". `marvell-2017-11-20-8k-cavium.txt`, line 113: on 20 November the companies "today announced a definitive agreement".
- **Wrong side:** both. The ledger then said "20 November 2017: he buys Cavium". Its quote, on the price, was right.
- **Fix:** draft 4 says "announced", and its card gives both dates. c144's `fact` was corrected and c287 added.
- **Now:** both right. Draft 9 says "In November 2017, Marvell announced".

### 2. Sales grew "partly because" of bought companies (round 1, finding-2)
- **Script then:** draft 3, line 37: "partly because the companies he bought brought their own"; card "MUCH OF IT BOUGHT".
- **Rows:** c141; c291 to c294 were added afterwards.
- **Reviewer:** c141 is only a ratio and gives no reason; nothing measures "much".
- **Source re-read:** `marvell-2019-03-28-10k-cavium-revenue-excerpt.txt`, line 10: Cavium "contributed $487.1 million" in the year to 2 February 2019. Line 8: Marvell's whole rise that year was 456.6 million. `marvell-2022-03-10-10k-inphi-excerpt.txt`, line 6, puts the next big rise down to "organic growth of our business and the acquisition of Inphi"; line 10 says Inphi's own part is "impracticable to determine".
- **Wrong side:** both. "Part" was true but had no source in the script. "Much" was not shown, and c141's note then said the same without a source ("Much of it was bought").
- **Fix:** draft 4 took out the cause and the word "much". Draft 5 brought back "helped by companies he bought", with c291 and c293 behind it.
- **Now:** both right. c141's note now forbids "much" and "most".

### 3. "The filing that gives those prices states no cause" (round 1, finding-3)
- **Script then:** draft 3, line 55, marked "ours or narration" in Sources.
- **Rows:** c198 (note), c35, c197.
- **Reviewer:** a claim about a named document, with no source; the saved copy is only an excerpt.
- **Source re-read:** I fetched the full [joint prospectus of 22 Dec 2026](https://www.sec.gov/Archives/edgar/data/1835632/000110465926140110/tm2630233-11_424b3.htm) today (about 1.56 million characters of text). I searched it for both prices and for every sentence that puts Marvell with a price and a word for falling. It gives 251.65 dollars (28 October) and 122.28 dollars (20 November), and says 28 October was the last trading day before "market speculation". No sentence the search returned gives a cause for the fall; they are warnings that the price may decline. This was a word search, not a reading of the whole document.
- **Wrong side:** the script, for its missing source. The claim itself holds on this search. The ledger's note said the same and was not wrong, but recorded no search. The reviewer was right to fail it as unsourced and did not call it false.
- **Fix:** cut in draft 4 and not brought back.
- **Now:** both right.

### 4. "One sale made much of the first profit" (round 2, finding-1)
- **Script then:** draft 5, line 37, on screen: "MEANS: ONE SALE MADE MUCH OF THE FIRST PROFIT".
- **Rows:** c164, c165; c300 was added afterwards.
- **Reviewer:** the year to January 2026 was not Marvell's first profit, nor its first under Murphy.
- **Source re-read:** `research/data/edgar_MRVL.csv`: net income of 1,584,391,000 dollars for the year to 1 February 2020. `marvell-2019-03-28-10k-excerpt.txt`, line 17: 520,831 (year to 3 February 2018) and 21,151 (year to 28 January 2017), in thousands.
- **Wrong side:** the script. c164 said only "Then a profit", which was right, though no row held the earlier profits.
- **Fix:** draft 6 adds "AFTER FIVE YEARS OF LOSSES", and the chart shows the 1.58 billion profit before them.
- **Now:** both right.

### 5. Amazon: "signed" in December 2024 (round 2, finding-2)
- **Script then:** draft 5, line 41: "In December 2024, Marvell signed a 5-year agreement with Amazon Web Services"; the picture note also said "A signed contract".
- **Row:** c83.
- **Reviewer:** the source gives an announcement date, not a signing date.
- **Source re-read:** `marvell-2024-12-02-8k-aws-warrant.txt`, line 110: "announced today the expansion of their strategic relationship". Line 92 says the companies "entered into" a warrant and a transaction agreement; that is the share right, not the five-year agreement. No line I read dates the signing of the five-year agreement.
- **Wrong side:** the script. The ledger's fact was not false, but its quote had left out "announced today", the words that would have stopped this.
- **Fix:** draft 6 says "announced", in the voice and on the card. c83's quote now holds those words, and its note says the date is the announcement.
- **Now:** both right.

### 6. Sales "about three and a half times", no end year (round 3, finding-1)
- **Script then:** draft 6, line 37: "Meanwhile yearly sales had grown to about three and a half times what they were in his first year".
- **Row:** c141 (c140 / c139).
- **Reviewer:** "Meanwhile" ties the figure to the five loss years, which end in February 2025; it belongs to the year to January 2026.
- **Source re-read:** `marvell-2026-03-11-10k.txt`, line 963: net revenue 8,194.6 and 5,767.3 million. `marvell-2017-03-28-10k-excerpt.txt`, line 21: 2,317,674 thousand. Worked again: 8,194.6 / 2,317.7 = 3.54; for the year to February 2025 it is 2.49.
- **Wrong side:** the script. The row had the right sum, date and years.
- **Fix:** draft 7 opens "By the year to January 2026".
- **Now:** both right.

### 7. Google's right: "about 7 percent of the company" (round 4, finding-1)
- **Script then:** draft 7, line 49; card "ABOUT 6.7% OF ITS ORDINARY SHARES".
- **Rows:** c77, from c63 and c78.
- **Reviewer:** 6.71 percent divides by today's shares only. Google's shares would be new, and the film counts them that way for Nvidia.
- **Source re-read:** `marvell-2026-08-19-8k-google-warrant.txt`, line 85: up to 58,970,907 shares. `marvell-2026-12-01-10q.txt`, line 37: 878.2 million shares at 24 November 2026. Worked again: 6.71 percent of today's shares; 6.29 percent once the new ones exist.
- **Wrong side:** both. The filings are right. c77's sum was correct arithmetic on a different basis from c45 and c296, and the script turned it into a share "of the company".
- **Fix:** draft 8 says "would be about 6 percent of the company"; its card says about 6.3% "once they are issued". c77 is now 6.29.
- **Now:** both right.

### 8. Lumentum's owners on a list dated 31 October 2026 (round 4, finding-2)
- **Script then:** draft 7, line 71, on screen: "WHO HOLDS A STAKE OR A RIGHT, 31 OCTOBER 2026", with Lumentum's owners on it.
- **Rows:** c194, c200.
- **Reviewer:** the merger agreement is dated 1 November 2026, a day after the card's date.
- **Source re-read:** `marvell-2026-12-01-10q.txt`, the sentence quoted in c194: "on November 1, 2026, the Company entered into an Agreement and Plan of Merger". `marvell-2026-12-22-424b3-lumentum-excerpt.txt`, the sentence quoted in c200: Lumentum's holders "will own approximately 33%".
- **Wrong side:** the script. c194 had the right date all along.
- **Fix:** draft 8 sets that entry apart as "AGREED 1 NOVEMBER 2026". Draft 9 heads the list "FOUR THAT HOLD A STAKE OR A RIGHT".
- **Now:** both right.

### 9. The jury's sum (round 5, finding-1)
- **Script then:** draft 8, line 21, on screen only: "DECEMBER 2012: JURY FINDS AGAINST MARVELL", small print "ABOUT $1.54 BILLION". The voice gave no sum.
- **Row:** c111.
- **Reviewer:** the sum was shown as the jury's award on the word of one later release; from memory, about 1.17 billion was the jury's and about 1.54 billion the judge's.
- **Source re-read, the cited one:** `marvell-2016-02-17-8k-cmu-settlement.txt`, line 110, does say a December 2012 jury verdict "in the amount of approximately $1.54 billion". The row's quote is word for word.
- **Source re-read, the court's papers** (not saved in the repo; fetched today from the university's case page):
  - [Judgment of 14 January 2013](https://www.cmu.edu/patent-lawsuit/images/timeline/jury-awards-damages.pdf): 1,169,140,271 dollars, "as reflected" in the verdict of 26 December 2012.
  - [Final judgment of 7 May 2014](https://www.cmu.edu/patent-lawsuit/images/timeline/cmu-final-judgment.pdf), page 2: 1,535,889,387.60 dollars. That is the jury's sum, plus 79,550,288 for later sales, plus 287,198,828.60 the court added for wilful infringement.
  - [Appeal court opinion, 4 August 2015](https://www.cmu.edu/patent-lawsuit/images/timeline/2015-08-04-CMU-doc-261703.pdf), pages 3, 4 and 10: the same split. It reversed the added damages and kept the past award only to the extent of 278,406,045.50 dollars plus an amount still to be worked out; the rest went back to the lower court.
- **Wrong side:** the ledger, because its source is wrong: the 2016 release puts the later judgment's sum on the jury. The card copied it. The reviewer's memory was right.
- **Fix:** draft 9 took the sum off the card. c111 was not changed.
- **Now:** draft 9 right (finding, month and patents only). **c111 wrong.**

## Still inconsistent

1. **REAL, ledger only: c111 is wrong; a caution note alone is not enough.** The quote is right, but `fact` and `value` give the jury 1.54 billion dollars. The source-researcher should save the court papers and then either set the jury's sum to 1,169,140,271 dollars with the January 2013 judgment as its source, or remove the value. The note should say that about 1.54 billion was the court's judgment of May 2014, partly reversed in 2015, and that the 2016 release misstates it. `as_of` should be 26 December 2012, not the 31st. No spoken word or card in draft 9 depends on the value.
2. **A caution was asked for and not applied.** `drafts/says_proposed_draft9.yaml` (line 3) and `handoff/19` and `21` all ask for a note on c111. The row still has none.
3. **"We hold no court record"** (script line 21, `outline.md` line 99) is still true of the repo. Both rightly keep the sum off the card. The outline line should be updated once the papers are saved. The script is frozen and needs no change.
4. **Safe-but-noted, fact 4:** `outline.md` lines 79 and 119 say the profit came "mostly" from the sale, and line 79 draws the profit bar with "most of it hatched". The script says "much", with the gain on a small card "not drawn to scale". "Mostly" holds before tax only (1.8 of 3.05 billion dollars, 59 percent; `marvell-2026-03-11-10k.txt`, line 975). The pictures should follow the script. c164's note, "made most of it", needs "before tax".
5. **Safe-but-noted, fact 2:** `outline.md` line 118 still marks "part of the climb was bought" as a REQUEST with no row. The rows exist (c291, c293).
6. **`brief.md`:** nothing inconsistent on these nine facts.

Checks run today: `contract_check.py --stage script` 0 FAIL, 19 WARN; `facts.py check` PASS; every saved source matches its hash in `research/evidence.sha256`. None of these can catch c111, because its quote does match its source.

## The pattern

**The number or document was usually right and the words around it said more than the source:** a date, year, base or cause the source does not give (facts 1, 2, 4, 5, 6, 7, 8). Three of the nine were on cards only (4, 8, 9). Fact 9 is a different kind: one party's later account was trusted for what a court decided.

Handoff: fact-checker to showrunner, then source-researcher.
Done: 9 failed facts listed, each source re-read, the wrong side named.
Open: c111 is wrong in the ledger (item 1 above). A ledger change will make the review stamps on draft 9 stale, so plan that check with it.
Limits: the prospectus was searched, not read in full; the court papers are linked, not saved.
Not changed: script, ledger, status page, outline, brief.
Suggestion: NEW: have contract_check warn when a row about a verdict, fine or ruling has no court or regulator document as its source.

## Added 31 Dec 2026 (showrunner helper): rounds 6 and 7
- Rounds 6 (`2026-12-31_fact_review_draft9.md`) and 7 (`2026-12-31_fact_review_draft9_r2.md`) are both PASS with 0 REAL: no further failed fact.
- Row c111, called wrong above, has since been corrected (1,169,140,271 dollars, from the court judgment of 14 Jan 2013, saved in `research/sources/`); round 7 read it and passed it.
