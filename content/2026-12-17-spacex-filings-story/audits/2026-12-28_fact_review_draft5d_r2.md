Script sha: 07742634aeae
Claims sha: 9561087a9618
Revision: 727e2fe3
Claims blob: 10e77e74f0e5e2d54858ce85708d3117cbd3e75a
Spoken sha: 506539708c38
Screen sha: 994e245f526d
Scope: changed-lines of 2026-12-28_fact_review_draft5b.md

Fact integrity: PASS

No changed line is wrong or unsupported against the saved sources. The one ledger row that is new since the last review of draft 5d (c202) supports its line. All five findings are safe-but-noted.

## Findings

1. **Safe-but-noted, script line 17 and row c202:** "Before any NASA money, there was private money, some of it Musk's own." The line is right, but its best source is not in the ledger.
   - c202's saved words are "Mr. Musk has invested considerable amounts of his money into a space venture." They do not name SpaceX.
   - The NASA history we already hold does: "Musk founded SpaceX in 2002 using his know-how and capital from a previous venture, PayPal" (`nasa-sp-2014-617-cots.txt`, lines 4979-4982, chapter 5, printed page 50). That gives both the company and the year.
   - Add that quote as a row, or put it in c123. The c123 fact ("No amounts or dates are given") and note ("or its date") then need correcting: the book gives no amount, but it does give 2002.
2. **Safe-but-noted, Sources line 105 (N15, PL95):** the Sources entry for that same sentence lists c123 and c129 only. The Sources section was not rebuilt after c202 was added, and c123's quote does not date Musk's money. Rebuild it with the row from finding 1 and c202.
3. **Safe-but-noted, row c202's fact text:** it says Musk "appeared as SpaceX's founder" at the hearing. The saved excerpt holds only the hearing's title and one sentence, so that part cannot be re-checked from our copy. The script does not say it. Save the witness lines too, or drop the clause.
4. **Safe-but-noted, p43 (line 61):** "All the while, the pile was shrinking." We hold the pile at two dates only, $100.0B on 30 June and $89.9B on 30 September 2026. The next sentence gives the measured claim. Its Sources line (204) says "narration" but should name c82. Optional rewrite: "Over those same three months, the pile shrank."
5. **Safe-but-noted, p57 (line 81):** "On our reading of the figures, that new money is paying the difference." It is correctly hedged, because no filing traces the cash. Its Sources line (266) names no rows; add c38, c45, c82 and c122.

Findings: 5
REAL: 0

## Items

**The row that changed since the last review**

| Row | Check | Mark |
|---|---|---|
| c202 | Quote is word for word in `house-senate-hearing-2003-07-24-excerpt.txt`; dated 24 July 2003, before NASA's agreement of 18 August 2006; speaker is Rep. Rohrabacher, not Musk, and the row says so | SOURCED; findings 1 to 3 |

A diff of the two ledger blobs shows c202 is the only change. The script is the same file the first 5d review read (same script sha).

**Spoken lines changed from draft 5b to 5d**

| Paragraph | Checked against | Mark |
|---|---|---|
| p0 "more than its 14.6 billion dollars of sales, so some of the money had to come from somewhere else" | Q3 release: $19,593M building, $14,575M revenue. Spending beyond all sales leaves about $5.0B to find | SOURCED |
| p35 "Days after publishing that prospectus, SpaceX sold a slice of itself" | 8-K 15 Jun 2026, Item 8.01: IPO completed 15 June. The underwriting agreement is dated 11 June, but the next sentence dates the closing | SOURCED |
| p43 "Together ... fell by about as much" | (93,522 + 6,487) - (51,294 + 38,561) = $10,154M; gap 19,593 - (13,097 - 3,466) = $9,962M | SOURCED; finding 4 |
| p44 "AI took most of the building money" | 16,444 / 19,593 = 83.9%; nine months 39,995 / 48,069 = 83.2% | SOURCED |
| p46 "But there is work lined up" | Q3 10-Q line 584: backlog $62,959M, about 67% within one year; lunar payload contract, Q3 release line 360 | SOURCED |
| p48 "Huge plans are riding on it" | Q3 release lines 362-363: thousands of Starship flights a year, first launch targeted for 2029 | SOURCED |
| p49 lease | 8-K 4 Dec 2026, lines 50-51: Apollo-managed lessor, tranches, about five years, quarterly rent | SOURCED |
| p49 Terafab | Texas release line 321: more than $16.8 billion; 424B4 line 2537: "may not be successful" | SOURCED |
| p49 Musk's quote | Texas release line 324, word for word, and his sentence is about this plant (N17). "Had warned" fits: June prospectus, August quote | SOURCED |
| p49 orbital computers | 424B4 lines 690-691, word for word; "less certain" rests on line 2831, "may ultimately be unsuccessful" | SOURCED |
| p57 "that new money is paying the difference" | Same gap and pile fall as p43; said as our reading | SOURCED as our reading; finding 5 |

- **Changed picture notes** (p0, p33, p35, p43, p44, p57): they match the same figures. p43's MEANS line now says "(OUR READING)", and p33's says "A LOSS IN 2025".
- **First / largest / never (N20):** no changed line adds one.
- **Dates:** "three months to September 2026" fits the 31 December year end.
- **People:** no accusation words.

## Tool runs

I read the four attached outputs and did not re-run them. I also ran a read-only script of my own: all 157 ledger quotes that have a saved file were found in it, and every Sources sentence is in the narration.

- **contract_check:** 0 FAIL, 6 WARN; all own sums agree; 96 of 96 spoken numbers in the ledger. LEDGER-CHANGED names c202 only, opened above. QUOTE-GROUND and EVIDENCE are advisory.
- **fact_diff:** 2 gone, 3 new against the script the 5c review saw. All intended: Terafab and Texas were only joined into one sentence.
- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are empty.
- **facts_check:** no saved data pulls, so nothing to compare.
- **Not done:** I did not open c202's web link. The review prompt bars web checks, so I read the saved excerpt only.

Handoff:
1. Done: fact review of the lines changed from draft 5b to 5d, and of row c202; this file only.
2. Checks run: see Tool runs.
3. Open doubts: none on the spoken facts.
4. For the next stage: findings 1 to 3 change the ledger and Sources only, not the narration, but editing either file changes its sha and needs a new fact stamp. The old v4 picture files still hold outdated wording (first 5d review, findings 4 and 5), so v5 screen text needs its own fact check.
5. Definition of done met: yes.

Suggestion: have contract_check fail when a claims row's `says` phrase is in the script but the Sources line for that sentence does not name the row (here c202, line 105).
