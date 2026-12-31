Script sha: 544645ae1875
Claims sha: 6ac139fb99b2
Revision: 3ba4d021
Claims blob: ec45ae5eecad0c5b903fd2a4e43a7cd72d591fd1
Spoken sha: e220eef4f669
Screen sha: de2f6aa7c971
Scope: full

Fact integrity: PASS
Verdict: PASS (Facts: PASS)
REAL findings: 0

Read: the frozen script and Sources, claims.yaml, the saved sources, SCENES.yaml, graphics.yaml and hook_page.py.

## Findings

1. finding-1, safe-but-noted. Hook, scene h03, card "Sold shares of his own three times" (one of the two changed cards). The scene's source line names only the prospectus of 18 Nov 2026. That document lists the third sale as shares being offered; the 8-K of 25 Nov 2026 is what shows the sale closed (23,648,646 shares sold by selling stockholders, 3,378,378 x 7). The card is true, and scene c5c already cites the 8-K. Better source line: "Anthropic final prospectus (424B4), 18 Nov 2026; 8-K, 25 Nov 2026; our sum."
2. finding-2, safe-but-noted. Chapter 3 picture note on partner fees: "NO REASON GIVEN FOR THE RISE". The prospectus does give one for the $4.8 billion rise: "reflecting the growth of our business" (c76). What it does not explain is the higher share of each store dollar. The words are not in SCENES.yaml, so no viewer sees them. If the note is ever drawn: "NO REASON GIVEN FOR THE LARGER SHARE".
3. finding-3, cosmetic. Eight chart parts wait on a cue that is not in their own picture's words: h04 ("trillion"), c1d ("Selling", "staff"), c1e ("computer dollar"), c1g ("whole year"), c2b ("that year"), c2d ("FTX had paid"), c5c ("1.96 billion"). The figures are right; only their timing may be off. Look at these in the film.

Findings: 3
REAL: 0

## Items

| Item | Where | Mark |
|---|---|---|
| Hook sales: $17bn in Jul to Sep 2026; $41m, $386m, $4.6bn; more than the three years together (16.956 against 5.012) | h00 | SOURCED c43-c45, c48 |
| About $900bn promised, nearly all for computers | h01 | SOURCED c81 |
| Most of the computer bill did not serve paying customers; ring "26% at most" (4.812 / 18.808 = 25.6%) | h03 | SOURCED c71, c230; sum redone |
| **Changed card h03.4**, "Sold shares of his own three times": June 2025, April 2026, November 2026. It now arrives with "has sold shares of his own three times", after his name | h03 | SOURCED c227, c265, c112, c111; finding-1 |
| **Changed card h04.1**, "Supposed case: a trillion dollars a year of computers". It now arrives with "Suppose he ordered", so the supposition is never missing | h04 | SOURCED c28 |
| "Supposed: sales of only $800 billion"; the bankruptcy quote, labelled "on a supposed case"; "We're buying a hell of a lot" | h04, h05 | SOURCED c28, c30, word for word |
| Holds in hook_page.py: seven labels, each the same as its card | hook | agree |
| 2025 loss $8.1bn, with the $1.5bn settlement booked that year; seven million copies; wrongdoing disputed | ch 1 | SOURCED c69, c155, c302 |
| Two main reasons for the third-quarter loss | ch 1 | SOURCED: the prospectus names both as primary drivers |
| 58, 14, 10, 21 and 103 cents; half on short deals | ch 1 | SOURCED; sums redone |
| Two unnamed clouds, to June 2026 | ch 1, 6 | SOURCED c216, c290 |
| Senate exchange, oath, $300m, "commitment to spend on the cloud" | ch 2, payoff | SOURCED c13-c15, c312 |
| OpenAI, founding, Series B, Bankman-Fried's conviction and sentence, FTX's shares | ch 2 | SOURCED c02, c04, c10, c11, c198, c199, c204 |
| WIRED note, Qatar, MGX | ch 3 | SOURCED c22, c23, c250-c252, c267 |
| Amazon: $18bn in, $110bn promised, about $239bn on its books; 6 and 13 times | ch 3 | SOURCED; Amazon's 10-Q of 30 Oct 2026 read |
| Store fees 33 to 35 cents, about 16 in 2025 | ch 3 | SOURCED; sums redone; finding-2 |
| DealBook, Dwarkesh and founders' letter quotes | ch 4 | SOURCED, word for word |
| Leases $50bn to $451bn; half after 2030; a fifth can end; $71bn against $68bn | ch 4 | SOURCED; sums redone |
| Google, Broadcom, SpaceX terms | ch 4, close | SOURCED c88, c94, c96, c91, c92. SpaceX's June prospectus has older terms; the script uses the later ones |
| Listing: $119.5bn, $26bn from seven companies, $104bn loss, nine tenths on paper, $6.6bn cash | ch 5 | SOURCED c109, c115, c67, c68, c70 |
| Founders' sales, $1,153,087, almost $2bn, pledge, 50.1% of votes, dividend | ch 5 | SOURCED c112, c127, c129, c131, c182, c228 |
| Pentagon dates and terms, both rulings, rehearing request | ch 6 | SOURCED c160, c161, c222, c247, c248, c264, c328 |
| Customers, rule-breakers, lawsuits (alleged, disputed) | ch 6 | SOURCED c52-c54, c157-c159, c163, c221, c322, c323 |
| Scherer, Brookhart, Luria: named, each marked as opinion | ch 4, 6 | SOURCED c149, c150, c152-c154, c220 |

No item is UNSOURCED, THIN or an OVERCLAIM. No spoken "first", "record" or "never" claim needs a level check.
Accusation words: "convicted of fraud" is backed by the Justice Department release; "pirated" is the judge's word; the open lawsuits are called unproven.
The spoken text in the scenes and in voice/lines.json is the same as the script in all 52 paragraphs.

## Tool runs

Attached outputs, read and not run again:
- ai_tells: KNOWN-WRONG list empty; SAME FACT TWICE list empty.
- fact_diff: 0 fact mentions gone, 0 new. Two Sources lines were re-cut to match earlier rewording (disputed wrongdoing; the lawsuits); both match c155 and c157-c159.
- contract_check: 0 FAIL, 41 WARN. Both CLAIM-WORDS SCREEN lines (Broadcom, scene c4e) are fine: the card says "only for its 2026 lease rent". The eight amounts in words are turns of phrase or are backed by rows. The 67 counterparty exceptions were read as listed; none changes a line.
- facts_check: this video has no saved data pulls, so there is nothing to compare.

My own checks: a throwaway script outside the repo looked for the quote of every quoted ledger row in the saved sources: 0 missing. I reread the key passages in the prospectus, 8-K, Amazon 10-Q, court opinion and SEC letters. No web page was opened: the prompt limits evidence to the Sources.

## Handoff note

1. Done: fact review round 12 of draft 11, spoken text and all on-screen text; this file only.
2. Checks run: the four attached outputs read; ledger quotes matched to the saved sources; the main sums redone.
3. Open doubts: none on facts; the cue timing in finding-3 needs a look in the film.
4. For the next stage: the two changed hook cards are right in wording and in when they appear.
5. Definition of done met: yes, with the contract and facts checks read from the launcher's runs, as the brief orders.
6. Suggestion: the last line below.

Suggestion: NEW: have card_sources warn when a scene's source line leaves out a document its card's fact rests on (scene h03 shows a completed share sale but names only the prospectus).
