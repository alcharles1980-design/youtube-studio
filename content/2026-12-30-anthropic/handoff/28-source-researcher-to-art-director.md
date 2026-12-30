# Handoff: source-researcher to art-director (30 Dec 2026)

**No row added.** `versions.py` (`review_status`) compares the fact review's "Claims sha" with the whole of `claims.yaml`. Any change to that file, even one new row, makes the review `staleclaims`. The stamp and the file match today (83a26cda6fba). Leave `claims.yaml` alone and use the wording below.

1. **Done:** card wording that present rows support.

**Finding 22, p3 an_p48_01.** Do not print 57c: no row holds it. Replace "Computers took 58c, July to September 2026" with:

- words: `Computers: $18.8bn of costs, on $33.2bn of sales, January to September 2026`
- rows: c71, c46 (take c168 off: it is July to September)
- Both are filing figures, so no "our sum". It has the same period as the voice.
- If that is too long: `The biggest cost: computers, $18.8bn, January to September 2026`, rows c71, c46, c69. It holds because $18.8bn is over half of all costs: sales of $33.242bn plus the $1.260bn operating loss, both in those rows' quotes.

**The 15 safe-but-noted points: none needs a new row.** Where a row is named, put it on the card.

| Finding | Card | Wording | Rows |
|---|---|---|---|
| 40 | an_p01_02 | About $900bn (in both places) | c81 |
| 41 | an_p16_04 | Fraud: sentenced to 25 years, 28 March 2024 (my change: the reader's wording could date the conviction to that day; c199 dates it 2 November 2023) | c198, add c199 |
| 42 | an_p16_07 | About $1.3bn | c204 (The Block, second-hand: keep its name on screen) |
| 43 | an_p20_07 | Promised for computing, at least, over ten years | c193, c190, add c89 |
| 44 | an_p25_05 | Too many: bills, and maybe not enough sales to pay them (my change: he spoke of revenue, not customers) | add c327 |
| 45 | an_p26_06 | "I have to decide now, literally now" (no full stop inside) | c326 |
| 46 | an_p26_02 | Demand it could not meet | add c268 |
| 47 | an_p28_02 | promised to Google, at least, by July 2033 | c88 |
| 48 | an_p33_02 | JPMorgan was one of the banks selling the shares | add c341 |
| 49 | an_p32_09 | About $26bn privately: seven companies, Google, Microsoft, Broadcom among them | c115 |
| 50 | an_p39_07, an_p39_08 | California, 27 August 2026: largely for Anthropic / Washington, 25 September 2026: 2 to 1 against it | c160 / c161 |
| 51 | an_p44_09 | They bought too little from it to matter | c216 |
| 52 | an_p44_05 | small: It sold Anthropic an insignificant amount of computing | c217, c291 |
| 53 | an_p47_02 | Most is on its way to the companies that own the computers | c168, c81 (our reading) |
| 54 | doc_p13_seats | start the mark at "They" | c13 |

2. **Checks run:** `versions.py check`: claims stamp equals the file, LEDGER-CHANGED none. The fact review reads STALESCREEN because the screen files changed after it; this note did not cause that. I read the rows named above, not the saved sources again. No render seen.
3. **Open doubts:** none on the wording. Whether each line fits its card is for `text_fit.py`.
4. **For the next stage:** the script is frozen; none of this touches it. Findings 1 to 21 and 23 to 39 were not in this task and I did not check their replacement wording.
5. **Definition of done met:** yes for the wording; the row was left out on purpose.
6. **Suggestion:** NEW: make `contract_check` list card figures with no row before the fact review is launched, so a missing row is found while the ledger can still change (finding 22).
