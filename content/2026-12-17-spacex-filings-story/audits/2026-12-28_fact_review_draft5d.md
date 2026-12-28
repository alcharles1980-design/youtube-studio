Script sha: 07742634aeae
Claims sha: d6863c332519
Revision: 02f8cd9f
Claims blob: f9536c40d0251dce2019f878230bb925a2f4a37b
Spoken sha: 506539708c38
Screen sha: 994e245f526d
Scope: changed-lines of 2026-12-28_fact_review_draft5b.md

Fact integrity: PASS

No changed line is wrong or unsupported against the saved sources. The five findings are safe-but-noted or cosmetic.

## Findings

1. **Safe-but-noted, p43 (script line 61):** "All the while, the pile was shrinking." The filings give the pile at two dates only: $100.0B on 30 June and $89.9B on 30 September 2026. "All the while" can be heard as a steady fall, which no source shows; the next sentence gives the real claim. Its Sources line also says "narration", though it rests on c82 (N15). Point the line to c82; optional rewrite: "Over those same three months, the pile shrank."
2. **Safe-but-noted, p35 (line 51):** "Days after publishing that prospectus, SpaceX sold a slice of itself". True of the sale completed on 15 June. The underwriting agreement was signed on 11 June, the prospectus's own date (8-K 15 Jun 2026, lines 79 and 82). Optional rewrite: "completed the sale of a slice of itself".
3. **Safe-but-noted, p57 (line 81):** "that new money is paying the difference" is an inference, correctly said as "our reading". No filing traces the cash. The Sources line names no rows. Suggest adding c38, c45, c82 and c122, so the reading can be re-checked.
4. **Cosmetic, old hook page for p0:** `visuals/hook_page.py` lines 98, 102 and 132 still say "TAKEN IN FROM CUSTOMERS", "THAN IT TOOK IN" and "THAN CUSTOMERS PAY". Draft 5d removed that idea because sales are not the same as cash customers paid. If reused in v5, use the note's words. fact_diff did not list it.
5. **Cosmetic, old body cards for p43, p44 and p57:** `visuals/panels.py` line 488 says "THE SHARE-SALE MONEY IS PAYING THE GAP" as a fact. `visuals/r18_body.py` line 306 says the pile is going to AI, and line 327 credits the share sale's cash alone. Six panels lines (300, 371, 375, 412, 440, 443) define sales as "money customers paid". Fix any that v5 reuses.

Findings: 5
REAL: 0

## Items

**The three sentences judged hard**

- **p0, "That was more than its 14.6 billion dollars of sales, so some of the money had to come from somewhere else." SOURCED.**
  - Building was $19,593M and sales were $14,575M (Q3 release). The building figure is cash actually paid: $48,069M for nine months less $28,476M for six months.
  - The "so" holds. Even if every dollar of sales had gone to building, about $5.0B was missing.
  - It also holds on a stricter test. Adding up-front payments and allowing for unpaid bills, customers' cash in the quarter was about $16.4B to $16.6B on my estimate, still below $19.6B.
  - "Some of the money" gives no amount; p42 gives the gap, about $10B.
- **p44, "AI took most of the building money." SOURCED.** 16,444 / 19,593 = 83.9% (c72). It also holds over nine months: 39,995 / 48,069 = 83.2%.
- **p57, "On our reading of the figures, that new money is paying the difference." SOURCED as our reading.**
  - "That new money" points to the share and bond buyers named two sentences earlier.
  - The gap was $9.96B and the pile fell $10.15B.
  - Net financing in the quarter was -$0.47B, so the gap was met from money already held, not from new funding.
  - Without the $85.7B of share money and the $5B of bonds left after the $20B bridge loan, the June pile would have been about $9.3B, less than the gap.

**Other changed lines**

| Paragraph | Checked against | Mark |
|---|---|---|
| p35 "sold a slice of itself" | 8-K 15 Jun 2026, Item 8.01: IPO completed 15 June | SOURCED; finding 2 |
| p43 "Together ... fell by about as much" | $93,522M + $6,487M = $100,009M; $51,294M + $38,561M = $89,855M; down $10,154M | SOURCED |
| p46 "But there is work lined up" | Join word only. Backlog $62,959M, 67% within one year (Q3 10-Q line 584); lunar payload contract (Q3 release line 360) | SOURCED |
| p48 "Huge plans are riding on it." | "It" is Starship (p47). Q3 release lines 362-363: Louisiana, "thousands of Starship flights a year", first launch targeted for 2029 | SOURCED |
| p49 lease, "rather than pay for it all at once" | 8-K 4 Dec 2026: up to about $51.3B; 15% before each tranche, then quarterly rent; about five years | SOURCED |
| p49 "Two other plans are less certain" | Terafab "may not be successful" (424B4 line 2537); orbital computing "may ultimately be unsuccessful" (line 2829 on) | SOURCED |
| p49 Terafab, Texas, more than $16.8B | Texas Governor's release, 6 Aug 2026; Tesla and Intel from the 424B4 (c148) | SOURCED |
| p49 Musk's quote, "had warned" | Word for word; his sentence is about this plant (N17). The June prospectus is older than the August quote, so the order is right | SOURCED |
| p49 "The other is to put AI computers in orbit"; the 2028 quote | 424B4 lines 690-691, word for word, introduced as SpaceX's words | SOURCED |
| p29 | Word for word the same as draft 5b, note included | Unchanged |

**Changed picture notes:** p0, p33, p35, p43, p44 and p57 are all correct.

**Changed Sources lines and new rows**

| Row | Check | Mark |
|---|---|---|
| c199 (p5) | 1,767 / 14,575 = 12.1%, about one in eight | SOURCED, own sum |
| c200 (p37) | Q2 10-Q line 1701, word for word | SOURCED |
| c201 (p59) | 424B4 lines 12739-12742: 12 June 2027, all shares held by Mr. Musk | SOURCED |

The other re-opened rows (c37, c43, c45, c50, c51, c65, c72, c82, c92, c148, c155, c163) match their saved files.

- **Dates:** "three months to September 2026" and the nine-month wording fit a 31 December year end.

## Tool runs

I read the four attached outputs and did not re-run them. I also ran my own read-only script: all ledger quotes were found in their saved files, all own sums matched, and every Sources sentence is in the script. The text in `voice/v5_direction.json` matches the 5d narration.

- **fact_diff:** 2 gone, 3 new, compared with the script the 5c review saw. All are intended. My own 5b to 5d comparison: spoken words changed only in p0, p35, p43, p44, p46, p48, p49 and p57, and p33 changed in its note only.
- **contract_check:** 0 FAIL, 6 WARN. LEDGER-CHANGED lists 15 rows, all re-opened: quotes by script, the passages cited here by eye.
- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are empty.
- **facts_check:** no saved data pulls.

Handoff:
1. Done: fact review of the lines changed from draft 5b to 5d; this file only.
2. Checks run: Tool runs.
3. Open doubts: none on the spoken facts.
4. For the next stage: the v4 picture files still hold old wording (findings 4 and 5), so v5 screen text needs its own fact check.
5. Definition of done met: yes.

Suggestion: have fact_diff search every picture file, not only spec.py and hook_page.py, for wording a rewrite removed (here "customers pay", "taken in", "share-sale money").
