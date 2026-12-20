# Card source sweep (PILOT_LESSONS 105), art-director, 20 Dec 2026
Method: for every panel used in spec.py that carries a figure, the figure was matched to its claims.yaml row and the row's source document; the card's `sub`/`kick` (the source line printed on the card) was compared. Own sums must say "our arithmetic" (or "our sums"/"our reading"). Charts and hook carry no source line of their own: their source is the paragraph's `src()` line in spec.py / hook_page.py, checked in the second table. FIXED = sub changed in visuals/panels.py (backgrounds regenerated).

## Panels (card, figure, claims row, row source, card source now, result)
| Card | Figure | Row | Row source | Card source (now) | Result |
|---|---|---|---|---|---|
| flight | 26 V3 satellites; V3 plan 100 t | c87, c88 | Q3 release; 424B4 | SpaceX Q3 2026 release; 424B4 (Starship V3 plan) | FIXED (r32) |
| grew | $28.4B to $63B | c84, c83 | 424B4 Note; 10-Q Q3 | SpaceX 424B4 (31 Dec 2025); 10-Q Q3 2026 (30 Sep 2026) | FIXED (r31) |
| cashin | $9.6B | c76 (own) | 10-Q Q2 + Q3 | SpaceX 10-Qs for Q2 and Q3 2026; our arithmetic | FIXED (r31) |
| bridge | $25B, $20B bridge loan | c45 | 8-Ks 23/26 Jun; 10-Q | SpaceX 8-Ks of 23 and 26 June 2026; 10-Q Q2 2026 | FIXED (r31) |
| bonds | $25B total, 11 days | c45, c37, c63 (own) | 8-K 26 Jun; 8-K 15 Jun | SpaceX 8-Ks of 15 and 26 June 2026; our arithmetic | FIXED (15 Jun 8-K added; own total) |
| buyers | $25B | c45, c63 (own) | 8-K 26 Jun | SpaceX 424B4; 8-K 26 Jun 2026; our arithmetic | FIXED (own total) |
| pays4 | profit about double | c169 (own) | Q3 release | SpaceX Q3 2026 release; 10-Q; our arithmetic | FIXED |
| times46 | $85.7B, 4.6x, $18.7B | c38, c167 (own), c24 | Q3 release (8-K 20 Oct); 424B4 | SpaceX 424B4; Q3 2026 release; our arithmetic | FIXED |
| appol | up to $51.3B | c50 | 8-K filed 4 Dec 2026 | SpaceX 8-K filed 4 Dec 2026 (lease signed 1 Dec) | FIXED (filed date, not 1 Dec) |
| balance | +$5.2B, -$1.2B, -$3.3B | c59, c66 (own) | Q3 release, nine months | SpaceX Q3 2026 release, nine months; our arithmetic | FIXED (no source before) |
| onlystar | +$705M | c58, c66 (own) | Q3 release | SpaceX Q3 2026 release, nine months; our arithmetic | FIXED (no source before) |
| bondsheld | cash $51.3B; bonds $38.5B | c80; c155 | Q3 release; 10-Q Q3 Note | 30 Sep 2026; Q3 2026 release (cash); 10-Q Q3 2026, Note 7 | FIXED (cash is the release, not Note 7) |
| bothcash | about $100B | c156 | Q2 release CFO commentary | SpaceX 10-Q Q2 2026; Q2 2026 release | FIXED (release added) |
| pile | $100B; $93.5B; $6.5B | c156, c78, c79 | Q2 release; 10-Q Q2 | SpaceX Q2 2026 release; 10-Q Q2 2026 | OK |
| shrink | down about $10B | c82 (own) | 10-Q Q2; Q3 release | SpaceX 10-Q Q2 2026; Q3 2026 release; our arithmetic | FIXED |
| ahead10 | about $10B ahead | c122 (own) | release capex; 10-Q cash flow | SpaceX 10-Qs; Q3 2026 release; our arithmetic | FIXED |
| cantcover | about $10B short | c122 (own) | same | SpaceX 10-Qs; Q3 2026 release; our arithmetic | FIXED |
| gap10 | about $10B | c122 (own) | same | Our arithmetic, from SpaceX's 10-Qs and Q3 2026 release | FIXED |
| cents | 29 / 91 cents | c158, c159 (own) | Q3 release | Our arithmetic; SpaceX Q3 2026 release | OK |
| twice | more than twice | c73 (own) | Q3 release | SpaceX Q3 2026 release; our arithmetic | FIXED |
| pulling | $13.7B to $27.1B; $13.8B to $48.1B | c98, c99, c119, c153 | 10-Q Q3; Q3 release | SpaceX 10-Q Q3 2026; Q3 2026 release; our arithmetic | FIXED |
| sales2 | $13.7B to $27.1B | c98, c99, c115 (own) | 10-Q Q3 | SpaceX 10-Q Q3 2026; our arithmetic | FIXED (was Q3 release) |
| quarters | $63.0B, 4 quarters, 67% | c83, c51, c162 (own) | 10-Q Q3; Q3 release | SpaceX 10-Q Q3 2026; Q3 2026 release; our arithmetic | FIXED |
| notsame | about 34% a year | c112 (own) | 424B4 | SpaceX 424B4, the group, 2025; our arithmetic | FIXED (no source before) |
| onethird | 34.5%, about a third | c152, c165 (own) | 10-Q Q3 | SpaceX 10-Q Q3 2026, Concentration of risk; our reading | FIXED |
| growth | $3.9B, $11.4B, 2.9x | c30, c29, c68 (own) | 424B4 | ...SpaceX 424B4 and our arithmetic | FIXED ("our sum" to standard words) |
| gw | 0.6 GW, 1.7 GW | c94, c173 (own) | Q3 release | Computing capacity in gigawatts; SpaceX Q3 2026 release | FIXED (no source before) |
| cash_more | about $85.7B | c38 | Q3 release (8-K 20 Oct) | SpaceX Q3 2026 release; 15 June 2026 | FIXED (no source before) |
| starship | $3 billion | c34 | 424B4 | SpaceX 424B4, rocket business, 2025 | FIXED (no source before) |
| opdef | $11.4B, $4.4B | c29 | 424B4 | SpaceX 424B4; profit from running it = operating profit | FIXED |
| cargo | $1.6B, 12 flights | c13 | NASA SP-2014-617 ch. 6/8 | NASA SP-2014-617, chapter 6; cargo to the space station | FIXED |
| nasa06 | $278M | c10 | NASA SP-2014-617 ch. 5 | NASA SP-2014-617; months after the first failed launch | FIXED |
| tl06 | $278M | c10, c03 | NASA; FAA 2Q 2006 | NASA SP-2014-617; FAA, 2Q 2006 | FIXED |
| sub_vs_launch | about 10.3M subscribers | c21 | 424B4 | SpaceX 424B4; a launch against a dish | FIXED |
| sales3 | 12%, 36%, 52%, $M | c64, c65 (own) | Q3 release | SpaceX Q3 2026 release; our sums; sales = money customers paid | FIXED |
| tbl | table of three businesses | c57, c59, c64.. | Q3 release | SpaceX Q3 2026 release; 10-Q; our sums | FIXED |
| ai_sources / aisank | $6.4B loss | c31 | 424B4 | SpaceX 424B4 (2025) | OK |
| alone | 82.3% | c40 | 424B4 | SpaceX 424B4, after the share sale | OK |
| aifirst | +$431M | c57 | Q3 release | SpaceX Q3 2026 release | OK |
| air2 | $8.5B, $11.1B, 30 Nov 2027 | c142, c143 | 10-Q Q3 | ...Q3 2026 release; 10-Q | OK |
| anthropic / yearly | $1.25B a month, 3 months, ~$15B | c141, c174 (own) | 424B4 | 424B4 prospectus; yearly adds our arithmetic | OK |
| cagr | $10.4B, $18.7B, 34%, 1.8x | c24, c112, c68 (own) | 424B4 | Our arithmetic from the 424B4 | OK |
| carried | $396M, $278M, $454M, 53% | c11, c10, c124 | NASA | NASA SP-2014-617; our sums | OK |
| payhow | $396M, 18 milestones | c11, c128 | NASA ch. 5/6 | NASA SP-2014-617, chapters 5 and 6 | OK |
| custb | 34.5% | c152 | 10-Q Q3 | SpaceX 10-Q Q3 2026, Concentration of risk | OK |
| l35 | 35, 44 launches | c97 | Q3 release | SpaceX Q3 2026 release | OK |
| launch_share | 170, over 80% | c20 | 424B4 | SpaceX's own count, 424B4 | OK |
| lease | $51.3B, 5 yrs, 8.28% | c50, c163 | 8-K filed 4 Dec | SpaceX 8-K, 1 December 2026 (filed 4 December) | OK |
| lockup | 12 June 2027 | c43 | 424B4 | SpaceX 424B4, Shares Eligible for Future Sale | OK |
| louisiana / v3 | 2029; up to 60 per launch | c91; c89 | Q3 release; 424B4 | Plans, SpaceX Q3 2026 release (424B4 on v3) | OK |
| merge | 2 Feb 2026 | c35 | 424B4 Note 1 | SpaceX 424B4, Note 1 | OK |
| orbitq | as early as 2028 | c90 | 424B4 | SPACEX 424B4 PROSPECTUS | OK |
| terafab / tx | over $16.8B | c92 | Texas Governor 6 Aug 2026 | 424B4 (June 2026); Texas, August 2026 / Office of the Texas Governor | OK |
| committee / dissolved / dissq | 20 Oct, 7 Dec 2026 | c48, c49 | 10-Q Q3; 8-K 7 Dec | named | OK |
| try2 / try3 / f1a / priv / tally | 300 km, dates | c04, c05, c03, c07 | FAA | FAA names on card | OK |
| founded / start / regd / sec | 14 Mar 2002; Aug 2002 | c01, c129 | 424B4; SEC EDGAR | named | OK |
| use_of / watch3 / three_q | no own figure beyond dates | c39 etc. | 424B4 / 10-Q / 8-K | named | OK |
Panels with no figure (three, ask, backlog_def, build_def, customers, etc.) need no row.

## Charts, hook page (source = the paragraph's src line)
| Where | Figures | Rows | Source line | Result |
|---|---|---|---|---|
| hook page | $19.6B, $14.6B, 30 s, March 2006 | c71, c51, c03 | SpaceX Q3 2026 results release, 20 Oct 2026; FAA 2Q 2006 | OK |
| P38 (q3, q3seg) | $14.6B, 12/36/52% | c51, c64, c65 (own) | Q3 release; 10-Q Q3 Note 3; our sums | FIXED (added "our sums") |
| P40 (ops9) | nine-month results | c59, c66 (own) | Q3 release; our sum | OK |
| P42-P44 (gap, cash, perdollar) | $9.6B, $19.6B, cents, $100B to $89.9B | c76, c71, c158, c159, c156, c82 | 10-Qs; Q3 release; our sums | OK |
| P45 (nine) | $13.7B to $27.1B; $13.8B to $48.1B | c98, c99, c119 | Q3 10-Q and release; our sums | OK |
| P46 (backlog) | $28.4B, $63B, 2.2x, 67% | c84, c83, c85, c162 | release; 10-Q; 424B4; our sums | OK |
| P53 (launches, revsub) | 35/44; $83/$66/$69 | c97, c86, c131 | Q3 release | OK |
| P21, P25-P29, P33-P35 | 424B4 figures; our ratios | c27-c34, c24, c112, c37, c38, c62 | 424B4; 8-K 15 Jun; Q3 release; our sums | OK |
| P11 (cots), P7-P19 | NASA figures | c10, c11, c124, c13 | NASA SP-2014-617 | OK |

Checks after the changes: overlay_overlap 0 FAIL; border_check PASS; info_check 0 FAIL; plan_holds 0 FAIL; note_screen 0 FAIL; contract_check NUMBERS pass (both). Backgrounds regenerated for the 31 changed cards only. Not re-packed.
Limit of this sweep: it matches each card's figure to the ledger row's source field; whether the saved source text contains the figure is the fact reviewer's check.
