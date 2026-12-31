# Handoff: source-researcher to scriptwriter, then cold-reviewer and fact-checker (31 Dec 2026, script draft 5)
1. **Done:** draft 5's 188 proposed says (101 rows) read against each row's saved source: 180 applied whole, 4 cut, 4 refused. A sentence that rests on several rows stands whole in each only where those rows together hold all of it. Two rows added for the passages the fact review called thin: c256 (who Steve Manley is, Credo's page), c257 (the analyst's question, 1 Dec 2026 call); both carry no says, so Sources needs no change for the check. Rows corrected: c244 (letters: this buyer is E, C, then D in the last three filings), the ledger's header line on letters, and notes on c04, c05, c72, c120, c121, c231. c05 and c09 are now marked as spoken; c56 and c57 as card only. The ledger is 256 rows: 155 primary, 55 secondary, 46 our own sums; 155 of the 210 sourced rows (74 percent) are primary. `script.md` untouched.
2. **Checks run:** `contract_check.py --stage script` 0 FAIL, 62 WARN; `quote_ground` 0 FAIL (1 WARN, c136: the middle of a range); `xbrl_match` 0 FAIL; `evidence_check --stamp` stamped the 2 new files; `safety_check.py` 0 FAIL; `claims_sweep.py` 11 sentences, answered below. `precheck.py --stage script`: result in the hand-back.
3. **Open doubts:** **a PASS does not clear line 67, below: the check cannot see it.** No recording has been heard.
4. **For the next stage:** change line 67 before the reviews. Lines 27 and 46, the two fact REALs, are now supported. The sentence "so we read Customer A as xAI" (line 7) has no row on purpose: it is our reading and is spoken as one.
5. **Definition of done met:** ledger yes; script, after line 67.
6. **Suggestion:** NEW: a summary sentence that joins a period ("in two years") with a share should name the row for that same period. Evidence: line 67 took its "one very large buyer" from a quarter outside the two years.

## Not supported as spoken
| `script.md` line | Row | The draft says | Why not | Wording the source supports |
|---|---|---|---|---|
| 67 (payoff) | c215, c231, c26 | "Then sales grew nearly sevenfold in two years, again with one very large buyer." | The two years end in May 2026. One buyer had 63 percent in the first; in the second, two buyers had about a third each (33 and 32 percent). The 51 percent quarter comes after them, and it is a different buyer from the 63 percent one | "Then sales grew nearly sevenfold in two years, again leaning on a few very large buyers." |

## Supported, but could be tighter (your choice)
| Line | What | Wording |
|---|---|---|
| 52 | "his figure for that next speed was about six": he said "7 m or 6-m reach for 1.6T", which can be read two ways. The card says AS WE READ IT; the voice does not | "By December 2026 he spoke of about six, as we read him." |
| 67, card | "today's 51%" will age | "51%, THREE MONTHS TO OCTOBER 2026" |
| 27 | "no words from Musk about them at all" is our own search and has no row (c09 holds only the missing figure) | stands as "we found" |
| Sources | c28 is named beside the letters sentence but does not show it; c29, c32 and c185 do. c26 and c231 are named beside line 67's old wording | drop them at the next draft; c256 and c257 may be added |

## "Unit economics": no row added
Brennan did say it at Barclays on 9 December 2026: customers replaced light with copper "based on the unit economics". The only source is a third party's transcript. Credo's SEC filings do not hold the phrase (EDGAR full-text search, 31 Dec 2026: 0 hits), and we found no Credo release with it. The task asked for a primary source, so it is not available to the script; c120's note records that it was weighed. The nearest primary fact is c66: Credo's annual report says its cables cost less than light ones and use up to 50 percent less power. That is a claim about the product, not the reason xAI switched.

## Figures read again, and standing
Customer A: 51% of $540.2M is about $275M (273 to 278 with rounding); it was about $43M a year earlier, so +$233M of a $272M rise, 85%. The script says at once that $43M was the smallest of that buyer's latest six quarters. D -$48M and everyone else +$87M close the sum. The 18 and 78 percent are only on the card of line 46, together. The 2023 lines (down 41%, then $184.2M to $193.0M) now match in chapter 3 and the payoff.

## claims_sweep, each line answered
275 million: c239, whole filing searched. "At worst": the top of "20 to 30%". "First" (twice): c90 "initially". "Might never have existed": c91 "maybe". First cables: c237 "we created AECs, a new category". "First year on the stock market": listed 27 Jan 2022 (c96), said 30 Nov 2022. "Didn't say who": c101 note. "Weaker economy": c227 "macroeconomic headwinds". "Rivals": c130 "principal competitors". SpaceX's filing: c131 note.
