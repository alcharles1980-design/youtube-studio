Script sha: 3e2247d3aa64
Claims sha: 7b17ea8c800d
Revision: f888ab54
Claims blob: c52a5e6ce837893e932b440527baaac87548b877
Spoken sha: 02a05eafca39
Screen sha: 7cd75fa53645
Scope: full

# Fact review, draft 8, round 6

Fact integrity: FAIL

Facts: Fix first. One spoken phrase and its card go further than the source. Everything else spoken is supported.

## Findings

1. **REAL (OVERCLAIM). Chapter 5, script line 49, spoken:** "about 26 billion of it from seven of Anthropic's own suppliers and partners." **Same line, card:** "OF IT ABOUT $26B FROM SEVEN SUPPLIERS AND PARTNERS".
   - The source (c115, 8-K of 25 Nov 2026) only lists the seven buyers. It does not call them suppliers or partners.
   - Five hold up in the prospectus: Google, Microsoft and Broadcom by contract; NVIDIA and AMD by the chips it uses.
   - Micron and TSMC do not. Every mention of them in the saved prospectus is either as a buyer of these shares or as a maker in the world supply of memory and chips. Neither is said to supply or partner with Anthropic. The row's own note says both are "NOT SHOWN as paid directly".
   - It carries the circle argument, against the company. The two are about 1.5 of the 26 billion.
   - Rewrite, spoken: "The sale raised about 119.5 billion dollars, about 26 billion of it in a private sale to seven companies, Google, Microsoft and Broadcom among them." The next sentence ("some of the new money came from companies that Anthropic pays") then stands as it is.
   - Rewrite, card: "OF IT ABOUT $26B FROM SEVEN COMPANIES, GOOGLE, MICROSOFT AND BROADCOM AMONG THEM". Correct the `fact`, `says` and "READY FOR SPEECH" note of c115 too. Or add a source that calls Micron and TSMC its suppliers.

2. **Safe-but-noted (flatters). Chapter 5:** "After its day-to-day bills, it was left with 6.6 billion dollars of real cash." This matches c70, and "day-to-day" keeps the scope. Two facts from the same prospectus are not on the card: interest income was $2.359B in those nine months, and equipment ($925M) and prepayments for leased equipment ($1,955M) are not deducted. Suggested small print: "BEFORE ABOUT $2.9B FOR EQUIPMENT AND LEASE PREPAYMENTS".

3. **Safe-but-noted (hurts). Chapter 6:** "The five biggest customers brought in about a quarter of all sales in the first nine months of 2026." Correct (c52). The share fell from about 36% in January to March to about 21% in July to September (c346, c347). The card leaves this out. Add "JULY TO SEPTEMBER: ABOUT 21%".

4. **Safe-but-noted. Chapter 5:** "Investors such as Amazon held notes that could be turned into shares." At 30 September 2026 the prospectus shows notes outstanding to Amazon only ($6.2B principal); Google's earlier notes were already converted. "Amazon held notes" is tighter.

5. **Safe-but-noted (negative claim). Chapter 6:** "The part of the letter we can read doesn't deal with investors' money coming back as spending on computers." The saved copy is an excerpt: the whole answer on clouds as customers, not the whole letter. Nothing in it contradicts the line. Save the full letter.

6. **THIN (N15), several Sources lines.** The builder cuts quotes at about 110 characters, so the deciding words are missing for c28 ("no force on earth"), c216 ("immaterial revenue"), c115 (the buyers' names) and c338. The full quotes are in claims.yaml and match.

Findings: 6
REAL: 1

## Items

All 347 rows: every quote with a saved file was matched to it by script, 0 missing. Contexts were then read in the saved sources.

| Part | Items checked | Mark |
|---|---|---|
| Hook | $17B quarter; more than 2023 to 2025 together; about $900B; most computing not for payers (74.4%, our sum); three share sales; supposed-case quote; "hell of a lot" | SOURCED |
| Ch 1 | 2025 loss $8.1B with the $1.5B settlement; seven million copies (judge's order); 2026 condition quote; Q2 profit, Q3 loss and the filing's two reasons; 103, 58, 14, 10 and 21 cents; about a quarter; two unnamed clouds; $41M | SOURCED |
| Ch 2 | Oath, 25 July 2023; both Senate quotes; $300M as reported; OpenAI exit; March 2022 quote; $580M; conviction and 25 years (Justice Department); FTX sale (The Block); August 2023 quotes | SOURCED |
| Ch 3 | Amazon start; WIRED note and "dictators"; Qatar; MGX; $18B; $110B; about 6 and 13 times; $239B; store fees about a third, against 16% in 2025; four-role quote | SOURCED |
| Ch 4 | DealBook and February quotes; 12 to 18 months; leases $50B to $451B; founders' letter; Google $121B; Broadcom; Scherer; half after 2030; a fifth; $71B against $68B; 12-month statement | SOURCED |
| Ch 5 | Dimon exchange; 19 November; $119.5B; $104B and nine tenths; three sales; $1,153,087 each; $1.96B; pledge; $132B against $137B; 50.1%; no dividend | SOURCED |
| Ch 5 | "seven of Anthropic's own suppliers and partners", spoken and on the card | OVERCLAIM (1) |
| Ch 6 | Hegseth meeting and three days; both limits; 180 days and contractor scope; California and Washington rulings, appeal and rehearing; CBS quote; $4.7B to $11.6B; revenue warning; 5 to 7%; model behaviour; lawsuits; Scherer, Brookhart, Luria | SOURCED |
| Payoff, close | $121B; "our reading"; a bit over a quarter (27.2%); founders' sales; what is unknown; SpaceX $120B, March 2027, 90 days | SOURCED |

**People.** "Convicted of fraud" is the Justice Department's record, and the failed appeal is on the card. Both Pentagon rulings are given, each with its next step.

**Quotes.** All spoken quotes match word for word and keep their meaning.

**Deals.** The Amazon 10-Q agrees with the prospectus on the sums. The saved NVIDIA, Broadcom and SpaceX filings do not name Anthropic, and I found no later terms in them.

**Never, first, record.** No such claim is spoken. "What it has promised the biggest of them, not what it has paid them": my search of the prospectus found no sum paid to a named supplier.

**Re-check on upload day.** SpaceX (first fixed period ends in January 2027), the Washington rehearing, and the states', Reddit and publishers' cases. Their rows go stale between 5 and 20 January 2027.

**Picture plan (not part of this verdict).** The plan in visuals/ is on draft 2. I only skimmed its card texts; it needs its own fact review.

## Tool runs

- **ai_tells:** KNOWN-WRONG empty; SAME FACT TWICE empty; no fact fault.
- **fact_diff** (against the script the draft 7 viewer review saw): 0 gone, 13 new. I read each changed sentence. The added dates and scope words are right.
- **contract_check:** 0 FAIL, 41 WARN. Own sums re-worked with no mismatch; I also checked the main ones by hand. The 15 changed rows were re-opened: c115 is finding 1, the rest hold. The c199 warning is cosmetic: 2 + 2 + 1 + 1 + 1 = 7.
- **facts_check:** no saved data pulls in this folder, so nothing to compare.

Handoff note
1. Done: full fact review of draft 8; this file only.
2. Checks run: four attached outputs read; ledger quotes matched to saved files; contexts read in the sources.
3. Open doubts: whether any source calls Micron and TSMC Anthropic's suppliers. No web search, as the prompt says.
4. For the next stage: fix finding 1 in voice, card, c115 and Sources together.
5. Definition of done met: yes; back to the scriptwriter.
6. The suggestion is the last line.

Suggestion: NEW: have contract_check warn when a row's `says` puts a group label (suppliers, partners, customers) on named companies and the label is not in its quote, or when its own note says "NOT SHOWN"; c115 has both.
