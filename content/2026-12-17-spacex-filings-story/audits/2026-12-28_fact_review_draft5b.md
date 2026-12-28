Script sha: 559b1b4f4786
Claims sha: 7017f57cb31b
Revision: 251fa135
Claims blob: 8225346397d3b5daf6caf283292b272b332b0858
Spoken sha: 6f4ff72b8aca
Screen sha: 994e245f526d
Scope: full

Fact integrity: PASS

No spoken figure, date, name or quote is wrong against the saved sources. Six points are safe-but-noted or cosmetic. Finding 1 is the one worth changing before the voice step.

## Findings

1. **Safe-but-noted, p43 (line 61):** "SpaceX's cash, and the money it had lent to governments, fell by about as much in just three months." True of the two added together ($100.0B to $89.9B, down $10.15B). False if heard as each one falling: cash fell from $93.5B to $51.3B, while government securities rose from $6.5B to $38.5B (Q2 10-Q lines 175-176 and 701; Q3 10-Q line 704 and Liquidity). The picture note shows that split. Rewrite: "Together, SpaceX's cash and the money it had lent to governments fell by about as much in just three months."
2. **Safe-but-noted, p44 (line 62) and p43's MEANS line:** "AI is where the pile is going" and "THE SHARE-SALE MONEY IS PAYING THE GAP" are our readings, said as fact. No filing traces the money, and bond cash is in the pile too. AI's $16.4B of the $19.6B supports the reading, and p57 already hedges it. Rewrite: "On our reading, AI is where most of the pile is going."
3. **Safe-but-noted, p35 (line 51):** "Days after publishing that prospectus, SpaceX turned to the public, and sold a slice of itself". The sale closed on 15 June, days after. The prospectus already carried the $135 price, and the underwriting agreement is dated 11 June, the same day (8-K 15 Jun 2026, lines 79 and 82). Rewrite: "Days after publishing that prospectus, SpaceX completed the sale of a slice of itself to outside investors."
4. **Cosmetic, p33 picture note (line 49):** "MEANS: SALES UP, BUT STILL A LOSS" can be read as another loss in a row. The same table shows 2024 in profit: operating income $466M, net income $791M (424B4, lines 5930-5972). Rewrite: "MEANS: SALES UP, BUT A LOSS IN 2025".
5. **Cosmetic, on screen for p8:** `visuals/r18_body.py` line 145 puts "THOUGHT TO BE A FUEL LEAK" on a quote card. The FAA's words are "thought to have been caused by a fuel leak" (2Q 2006 report, line 122). The script's own note has them right. Fix it in the v5 picture build, with the five outdated `spec.py` cards fact_diff lists.
6. **Safe-but-noted, Sources section (THIN, N15):** three lines name the right document but print a piece that does not show the claim. The facts are right in the saved files.
   - p5, rockets "one dollar in every eight": points to c65, the AI share. The sum is 1,767 / 14,575 = 12.1%.
   - p37, bridge loan: prints the $7.0B note tranche. The support is Q2 10-Q line 1701, "partially used to repay the SpaceX Bridge Loan in full".
   - p59, 12 June 2027: prints the 7.8 billion share total. The support is 424B4 line 12739, "June 12, 2027 (366th day after the date of this prospectus)".

Findings: 6
REAL: 0

## Items

New rows c188 to c198, each opened in its saved file:

| Row | Source found | Mark |
|---|---|---|
| c188, c189 | 424B4 lines 5930-5972: (2,589) - 1,945 + 492 - 177 = (4,219); tax 718; net (4,937) | SOURCED |
| c190 | 424B4 line 2537, "Terafab may not be successful" | SOURCED |
| c191 | 424B4 lines 791-792, "step-function drop in space access costs"; said as SpaceX's claim | SOURCED |
| c192 | 8-K 14 Aug 2026; the Q3 release also dates the closing 14 August | SOURCED |
| c193 | 424B4, same table as c188 | SOURCED |
| c194 | 14,575 / 5,576 = 2.614 | SOURCED, own sum |
| c195 | (7,560 - 813) / (14,575 - 5,576) = 6,747 / 8,999 = 74.98% | SOURCED, own sum |
| c196 | Q3 10-Q cash flow, depreciation and amortization 8,934 (nine months) | SOURCED |
| c197 | Texas Governor's release, line 324, word for word; Musk is speaking of Terafab | SOURCED |
| c198 | 424B4 lines 14948-14950, "through his majority voting interest in each such entity" | SOURCED |

The 75 percent figure (p38) has a second support: Q3 10-Q line 1591 gives the $8,999M rise and the $6,747M from the SI segment directly. SI is the filing's new name for the AI segment (release, Note 2).

Paragraphs named in the brief, and others that matter most (p21, p28, p32, p36, p40, p45, p46, p54 and p55 were also checked and are SOURCED):

| Paragraph | Checked against | Mark |
|---|---|---|
| p23 service in 2020; largest low-orbit constellation within three years | 424B4 lines 651 and 7917-7919; attributed | SOURCED |
| p33 34% a year; net loss about $4.9B | 10,387 to 18,674; c188 | SOURCED; finding 4 on screen |
| p37 $25B bonds, 11 days, about $100B | 26 June closing; Q2 10-Q lines 175-176 and 701 | SOURCED |
| p39 three reasons; Anthropic $1.25B a month | Q3 release, SI highlights; 424B4 lines 1188-1190; 90 days' notice is on screen | SOURCED |
| p42 $9.6B cash, "far more than its profit", $10B short | 13,097 - 3,466 = 9,631; quarter's operating income 2,791, net income 4,404 | SOURCED |
| p42 customers paid up front | Q3 10-Q line 1861, Space and Connectivity customers | SOURCED |
| p49 1.7 GW, $51.3B, five years, 16.8B, 2028 | Q3 release; 8-K 4 Dec 2026; Texas release; c90 | SOURCED |
| p51 34.5%, unnamed, AI business | Q3 10-Q lines 593-596 | SOURCED |
| p57 who paid; building above cash | c123, c10, c21, c38, c45, c72, c122; hedged | SOURCED |
| p58 results date not announced | No date in the saved filings; re-check before upload | SOURCED |
| p59 12 June 2027 | 424B4 lines 12739-12742 and 12754 | SOURCED; finding 6 |
| p60 two airwaves purchases, one mostly in shares | Release: first half of 2027; Q3 10-Q lines 1846-1847: $11.1B of $19.6B in shares, close assumed 30 Nov 2027 | SOURCED |

- **"First" and "largest" claims (N20):** p15 keeps the FAA's qualifiers. p19 and p23 are said as SpaceX's claims. p47 matches the release. p50 holds for every AI period the saved files publish; all the earlier ones are losses.
- **Quotes:** all four spoken quotations match their sources and keep their context (N17).
- **Dates:** the quarter and nine-month wording fits a 31 December year end. No accusation words.
- **Disclosure:** p39 names Anthropic, whose model wrote this review. The wording follows the filing.

## Tool runs

I read the four attached outputs and did not re-run them. I also ran a read-only script of my own: every ledger quote was found in its saved file, and every own sum came out the same apart from rounding.

- **contract_check:** 0 FAIL, 6 WARN; 96 of 96 spoken numbers in the ledger. QUOTE-GROUND led to finding 5. EVIDENCE says saved files lack a recorded sha256, a process gap. LEDGER-CHANGED lists 86 rows: I opened c188 to c198 and the passages cited above by eye, and the rest had the quote match only.
- **fact_diff:** 31 gone, 8 new. The new figures (2.6, 25 billion, 4.9 billion, 75 percent) and the Musk quote are all sourced.
- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are empty.
- **facts_check:** no saved data pulls, so nothing to compare.

Handoff:
1. Done: full fact review of draft 5b; this file only.
2. Checks run: see Tool runs.
3. Open doubts: finding 1's wording; the next-results date may be announced before upload.
4. For the next stage: `spec.py` and `r18_body.py` still hold v4 cards, so the v5 screen text needs its own fact check.
5. Definition of done met: yes.

Suggestion: have contract_check flag a spoken line that rests on a summed row (such as c82) and names two or more parts without "together" or "combined", and print each part's own change beside it.
