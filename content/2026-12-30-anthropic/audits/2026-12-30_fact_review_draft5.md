Script sha: 68e79f2f34c2
Claims sha: c87f236253c2
Revision: a3bd1734
Claims blob: c7a543577a5b297a438150d59d1e2c9fbd70d650
Spoken sha: 4b64f48b9b4d
Screen sha: 7cd75fa53645
Scope: full

Fact integrity: FAIL

I found no wrong spoken sentence. Two of the script's own card texts fail.

## Findings

1. **REAL (OVERCLAIM, N6). Line 50, card 2: "APRIL 2026: OUTSIDE BUYERS, BOTH SELL AGAIN (c118, c265)".** The prospectus says "a syndicate of stockholders commenced a tender offer": the buyers already held shares. The voice says "a group of shareholders". Row c118's `fact` repeats it. Rewrite: "APRIL 2026: A GROUP OF SHAREHOLDERS BUYS, BOTH SELL AGAIN".
2. **REAL (UNSOURCED, N20). Line 33, MEANS line: "THE BIGGEST GAIN SO FAR IS ON PAPER".** No ledger row compares Amazon's gain with anyone else's; c191 and c192 cover Amazon only. Rewrite: "MEANS: AMAZON'S GAIN SO FAR IS ON PAPER".
3. **Safe-but-noted (flatters Anthropic). Line 62: "Anthropic's letter to the regulator points the other way."** The letter covers one route: clouds as customers. It says nothing against money coming in as investment and going out for computers. Not REAL, because the next sentence gives the exact scope. Safer: "Anthropic's letter to the regulator answers part of that."
4. **Safe-but-noted. Line 42: "$150B TO $175B MORE ... AMD: OVER $20B EXPECTED, ALSO OUTSIDE".** True of the $900.9B, but it invites adding the two. The estimate covers deals that "do not specify a fixed dollar commitment", and the filing says the AMD deal "does not specify a fixed dollar commitment". By that wording AMD is inside the estimate. Safer: "AMD, WITH NO FIXED SUM: OVER $20B EXPECTED". Same line: the $42B credit is only for the "2026 Lease Arrangement", not all of the $161B rent.
5. **Safe-but-noted (THIN). Line 40: "Anthropic couldn't meet the demand."** True, but c268's quote speaks of "demand for compute", which includes research. The filing has a better line: "we have consistently operated in a compute-constrained environment where customer demand exceeds available compute". Put that in c268.
6. **Safe-but-noted (THIN). Line 73: "the string on Google's money led to the back door, and it still does."** c14 proves 2023 only. The prospectus supports a present tie: requests under the Google 2026 agreement are "driven by the achievement of certain conditions under certain third-party compute agreements" and by revenue targets. It does not say those agreements are Google's. Add a row.
7. **Safe-but-noted (THIN). Line 11: "That was why he wouldn't buy that much."** The saved Dwarkesh excerpt stops at the bankruptcy sentence; the refusal itself is not in it. Save the sentences that follow.
8. **Safe-but-noted (THIN). Lines 62 and 63, small print: "SEMIANALYSIS" and "HE WAS POSITIVE ON ANTHROPIC'S CASH".** Neither is in the saved TechCrunch excerpt. Save the lines or drop the cards.
9. **Safe-but-noted. Line 40: GOOGLE and AMAZON pages fall onto a pile labelled as leases.** The filing lists both under "Infrastructure Service Arrangements", and the $105.7B is outside the $451B. Keep them off the lease pile.
10. **Cosmetic. Line 26: "One big cheque, 580 million dollars".** It was a funding round with several investors. "One big round" is exact.

Findings: 10
REAL: 2

## Items

I matched every spoken row's quote to its saved source, read the key passages in context, and worked the sums out again.

| Item | Mark |
|---|---|
| Sales: 41m, 386m, 4.6bn; quarters 4.7, 11.6, 17.0bn | SOURCED |
| 58 + 14 + 10 + 21 = 103 cents (58.2, 13.9, 10.1, 21.2; 103.3) | SOURCED, own sum agrees |
| 2025 loss 8.1bn, including the 1.5bn settlement; seven million copies | SOURCED (functional cost table; court order) |
| Two reasons for the Q3 loss; short deals about half (50.7%) | SOURCED, "primarily driven by" |
| At most a quarter serving payers (25.6%); most of the rest models, research, own use (64.7%) | SOURCED, assumption shown on screen |
| Senate exchange, oath, 300 million, cloud commitment | SOURCED |
| OpenAI exit, founding, FTX round, conviction, 25 years, share sale | SOURCED |
| Staff note, "dictators", Qatar, MGX | SOURCED, second-hand and said so |
| Amazon: 18bn in (8 + 5 + 5), 239bn on its books, 110bn promised | SOURCED in both parties' filings |
| Store fees about a third (32.8 to 35.0), 2025 about 16 | SOURCED, own sum agrees |
| DealBook, Dwarkesh, JPMorgan, CBS quotes | SOURCED; stammers removed only |
| "I have to decide now, literally now" | SOURCED; spoken beside its own subject (N17 clear) |
| Leases 50 to 451bn (8.99 times; 50.1% of 900.9bn) | SOURCED |
| Google 121bn, Broadcom rent loan, SpaceX notice terms | SOURCED |
| 71bn due against a 68bn pace; 12-month cover statement | SOURCED |
| Listing: 119.5bn, 26bn from seven, 104bn loss, nine tenths on paper, 6.6bn cash | SOURCED |
| Three founder sales; 1,153,087 above fair value to each; seven equal sales | SOURCED (card 2 wrong: finding 1) |
| 80% pledge, Anthropic shares only, revocable | SOURCED |
| 132bn on hand, 137bn paid in; 27% cover | SOURCED; labelled our reading |
| Special share, dividend, "sole source of gain" | SOURCED |
| Pentagon: 24 February, three days, 180 days, contractors' scope, both rulings, appeals | SOURCED |
| Top five 25%; 5 to 7% rule-breakers; misbehaving models | SOURCED |
| Four lawsuits, disputed, unproven | SOURCED |
| Scherer (both pieces), Brookhart, Luria | SOURCED; "they" does include Anthropic |
| "On its way to the companies that own the computers" | Labelled our reading |

**Fairness.** Both sides of the Pentagon case are given. The harder half of Scherer's sentence is on screen, not spoken. No line claims independence from Anthropic.

**Picture plan (still draft 2; not part of this verdict).** Wrong against draft 5:
- "Both names are blacked out" (the letter simply does not name them)
- "Over books used to train its AI" (the settled claims were about pirated copies)
- "Amazon's gain is booked as Anthropic's loss" (the books do not match)
- "$6.6bn came in" (it is what was left over)
- "Any payoff: from the customers" (the filing says the share price)
- "First full-year results" (three are already printed)

## Tool runs

I read the four attached outputs and ran none of the tools.
- **ai_tells:** KNOWN-WRONG empty, SAME FACT TWICE empty.
- **fact_diff:** 7 gone, 9 new; every change is intended and matches its source.
- **contract_check (script):** 0 FAIL, 40 WARN. I re-read the changed rows it lists that the script speaks.
- **facts_check:** no saved pulls, so nothing to compare.

**Handoff note**
- **Done:** full fact review of draft 5; this file only.
- **Checks run:** as above.
- **Open doubts:** quotes from captions were read, not heard. The states' complaint is known from press only.
- **For the next stage:** findings 1 and 2 are bracket-only edits.
- **Definition of done met:** yes. Hand to the scriptwriter.

Facts: Fix first

Suggestion: NEW: have contract_check list every superlative in the script's bracketed cards (BIGGEST, MOST, FIRST) that has no row id beside it, and every card whose noun for a buyer or seller differs from the spoken line.
