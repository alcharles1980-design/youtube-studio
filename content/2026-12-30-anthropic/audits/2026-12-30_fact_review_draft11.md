Script sha: 544645ae1875
Claims sha: 6ac139fb99b2
Revision: efff2bbe
Claims blob: ec45ae5eecad0c5b903fd2a4e43a7cd72d591fd1
Spoken sha: e220eef4f669
Screen sha: 5a68bbf37d34
Scope: full

Fact integrity: PASS

Facts: PASS. No item is UNSOURCED and none is an OVERCLAIM. Line numbers are the frozen `script.md`; card ids are `visuals/SCENES.yaml`. Web not used. Disclosure: I opened the round 10 review while checking, after reading the script, ledger, cards and most sources. The marks below rest on the saved sources, not on it.

## Findings

No REAL finding.

1. **safe-but-noted (THIN, N15).** Line 99, the Sources line for "In its prospectus, the company says it disputes any wrongdoing." The sentence is right: the prospectus says "Though we dispute any allegation of wrongdoing", directly about this case (saved copy, line 10527). But the printed extract of c155 is cut at "approved by the district c...", so the words that prove the sentence are not in the line. The row also gives page F-61 as its source, while this half of the quote is on page 250. Print those words and that page.
2. **safe-but-noted (flatters Anthropic).** Line 60 plans folders for the authors who refused the settlement and sue on their own (c156), and for the consumer regulator's request for information (c162). No card on paragraph 42 draws either. The prospectus also lists four Canadian copyright actions (saved copy, line 17361), which have no row. The spoken list does not claim to be complete. Draw the planned small line, or drop it from the note.
3. **safe-but-noted (goes stale).** Line 60, "they remain unproven". The filing supports it to 18 November 2026. The music publishers' first case was argued on 21 October 2026 and awaits a ruling; row c157 records a news search on 30 December that found none. Look again before upload; the rows for the publishers, Reddit and the states expire on 5 January 2027.
4. **cosmetic.** Card an_p42_01, "Subscription sales, music publishers, Reddit: alleged". It can read as "sales are alleged". The note's own wording, "How it sells subscriptions", is clearer.

Findings: 4
REAL: 0

## Items

**The changes since draft 9**

| Item | Where checked | Mark |
|---|---|---|
| "In its prospectus, the company says it disputes any wrongdoing." and its card, an_p07 | prospectus, legal section and note 13 | SOURCED; extract THIN (1). Now correctly said as the company's own statement, beside the judge's words |
| "being sued over how it sells its subscriptions" | prospectus: "subject to several putative class action complaints alleging that it markets and sells subscription plans for Claude through false, misleading, and deceptive advertising practices" | SOURCED. It no longer says who sues, which the filing does not say |
| "by music publishers, Reddit" | same note, F-61 and F-62 | SOURCED; Reddit's case narrowed, still open |
| "four US states"; card "4 states sue 9 AI companies" | OPB/NPR, 16 Dec 2026 | SOURCED, second-hand; the card shows Anthropic is one of nine |
| "Anthropic disputes the claims" | c221 (states), c322 (publishers, subscriptions), c323 (Reddit) | SOURCED for all four |
| `sensitive: true` on 52 rows | ledger compared with the round 10 ledger | flags, some expiry dates, notes and wording only; no value or quote changed. No accusation row that is spoken lacks the flag |

**The rest**

| Item | Where checked | Mark |
|---|---|---|
| $17bn quarter; $41m, $386m, $4.6bn; $33.2bn | prospectus tables | SOURCED |
| $900.9bn; about half after 2030; $186.2bn; $70.7bn due, $4.2bn of it conditional | Contractual Obligations, read whole | SOURCED |
| Google, Amazon, SpaceX, Broadcom promises; 90 days' notice | same passage | SOURCED |
| Leases $50.2bn to $451.2bn | same passage | SOURCED |
| 58, 14, 10, 21, 103 cents; at most 26%; at least about 65; 33 to 35 cents; 27%; 6 and 13 times; 91%; $68bn | worked out again from their rows | SOURCED, marked our sum |
| Q2 profit, Q3 loss and its two reasons | prospectus | SOURCED |
| $104bn loss; $6.6bn cash with its limits on the card | prospectus | SOURCED |
| $132bn on hand, $137bn paid in | prospectus | SOURCED |
| Top five; rule-breakers 5% to 7% | prospectus | SOURCED |
| Three founder sales; over $1m above fair value to each; almost $2bn | prospectus, tender offers and seller table | SOURCED |
| $119.5bn; $26bn private sale; 50.1% vote | 8-K, 25 Nov 2026 | SOURCED |
| Senate 2023: oath, $300m, cloud commitment | hearing record, whole exchange | SOURCED |
| Amodei quotes, 2022 to 2026 | saved copies, each quote's own passage read | SOURCED; WIRED, Dealroom and captions second-hand |
| Bankman-Fried convicted, 25 years; FTX stake | Justice Department; The Block | SOURCED |
| $1.5bn settlement; seven million pirated copies; fair use | prospectus; court order | SOURCED |
| Pentagon: dates, 180 days, contractors "in their work for it", both rulings | D.C. Circuit opinion; prospectus | SOURCED, both sides |
| "misbehaved in the past" and its quote | prospectus risk summary | SOURCED |
| Two unnamed clouds; "too little from it to matter" | letter to the SEC, 10 Aug 2026 | SOURCED |
| Scherer, Brookhart, Luria | saved articles | SOURCED, named as their views |
| "Whoever puts the money in, most of it is on its way..." | c168, c81 | labelled our reading |

**Other parties' filings.** I read Amazon's 10-Q passages on Anthropic: $8bn in notes, $10bn in shares, and a ten-year expansion of over $100bn all agree with the script. For the other deals I read the check dates (29 and 30 Dec 2026) and the exceptions, and did not reread those filings in full.

**N20.** No spoken "first", "record" or "never before" claim about the company.

## Tool runs

- **fact_diff:** 0 gone, 0 new against draft 9; four Sources edits, all matching the two changed sentences. Compared directly, only the title and lines 15, 60, 99 and 259 differ.
- **ai_tells:** KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS all empty.
- **contract_script:** 0 FAIL, 41 WARN. LEDGER-CHANGED names c155, c157 and c159: all three reopened at the source. The eight number words, the CLAIM-WORDS lines and the 67 counterparty exceptions show no fault.
- **facts_check:** no saved data pulls, so nothing to compare.
- **My own read-only checks:** every quote part of every row with a saved copy was found in that copy, ignoring punctuation and spacing; every `own` sum agrees with its row; every saved source matches its recorded checksum.

Handoff note
1. Done: full fact review of draft 11; Facts: PASS.
2. Checks: four outputs read; quotes, sums and checksums rechecked.
3. Open doubts: the states' complaint is known only from the press; no court docket was opened.
4. Next stage: findings 1, 2 and 4 are optional; finding 3 is a look at the cases before upload.
5. Definition of done met: yes.
Suggestion: have drafts/build_sources.py print the part of a row's quote that proves the spoken sentence, not its first 110 characters.
