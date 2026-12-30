Script sha: 8dc5bf70b71a
Claims sha: 3fb17291c312
Revision: d637877b
Claims blob: 06b81da43a828d9bdb51ad301e8413c9659a3053
Spoken sha: 51e235c541eb
Screen sha: 7cd75fa53645
Scope: full

# Fact review: draft 6, round 4

Fact integrity: FAIL

One sentence blocks it; the fix is a few words. Every figure and every quotation checked holds.

## Findings

1. **REAL (overclaim, new in this draft).** Line 39: "By February 2026 he was blunter. 'If you're off by a couple years, that can be ruinous.'" No source makes the comparison: c29 holds only the February words, and the December passage in the ledger (c327) points the other way. There he already says of buying too much that "in the extreme case, there's kind of the risk of going bankrupt". The script gives that danger as "the bills arrive without them", leaves out "bankrupt", then says he grew blunter. Rewrite: "In February 2026 he put it this way."

2. **Safe-but-noted (THIN).** Line 62: "The letter doesn't deal with investors' money coming back as spending on computers." This is a negative about a whole letter, but c333 quotes a sentence on market rates and the saved copy holds only the cover notice and comment 26. One sentence in that answer is wholly withheld ("[****]."). Safer: "The part we can read doesn't deal with..."; save the whole letter.

3. **Safe-but-noted.** Line 49: "it was left with 6.6 billion dollars of real cash". Correct, but it flatters the company: page 170 of the prospectus expects "significant net cash used in operating and investing activities for the foreseeable future". Put that on the card.

4. **Safe-but-noted.** Line 57: "A California court ruled largely in its favour". Correct, but the government's reason is spoken in a court's words, while this court's finding of "retaliatory acts meant to punish us for speech" (prospectus, page 77) appears nowhere. The Washington court rejected that claim. Put both findings on the card.

5. **Safe-but-noted (THIN).** Line 69, card "WHAT HAS EACH COMPANY BEEN PAID SO FAR? NOT PUBLISHED". My search of the prospectus found no such amount. But c205 holds a press report, resting on one unnamed person, that Anthropic is SpaceX's "Customer B", 34.5% of a quarter's revenue. Say "NOT PUBLISHED BY ANTHROPIC".

6. **Safe-but-noted (THIN Sources lines; the facts hold).**
   - Line 24, "far more than Anthropic would sell in that whole year", is filed as narration. It rests on c15 and c43.
   - Line 40, "In 2026, those decisions turned into contracts", cites only the sales table (c289). Cite c87 to c89 and c206.
   - Line 25, "he explained in March 2022": the saved excerpt names no speaker, and both Amodeis were on that podcast.
   - Line 48, card "JPMORGAN: ONE OF THE BANKS SELLING THE SHARES", has no row. The prospectus underwriter table confirms it.

Findings: 6
REAL: 1

**Picture plan (draft 2; not counted in the verdict).** SCENES.yaml c2b.3 and c4c.0 hold words the script no longer says; c6e and c6f drop the "some" their own voice lines say.

## Items

Every ledger quote for a row the script cites was searched for in its saved source: 210 pieces, 0 missing. "Read" = passage around it read too.

| Item | Rows | Mark |
|---|---|---|
| $17B quarter; more than 2023 to 2025 | c43-c48 | SOURCED |
| $900B promised; half after 2030; a fifth endable or conditional | c81-c85, c176, c209 | SOURCED, read |
| Bankruptcy case; "buying a lot" | c28, c30, c335 | SOURCED, read |
| 2025 loss; authors' $1.5B; seven million copies | c69, c155, c302 | SOURCED, read |
| Q2 profit, Q3 loss, two reasons | c62-c66, c309 | SOURCED, read |
| 58, 14, 10, 21 cents; 103 in all | c168-c172 | SOURCED |
| At most a quarter on paying customers | c230, c255, c256, c275 | SOURCED, read |
| Two unnamed clouds | c216, c290 | SOURCED, read |
| Senate, 25 July 2023 | c13-c15, c312 | SOURCED, read |
| OpenAI; founding; Bankman-Fried; FTX | c02, c04, c10, c11, c198, c199, c204 | SOURCED |
| March 2022 bet | c08, c09 | THIN (6) |
| August 2023 interview | c16, c17, c243, c244 | SOURCED, read |
| Staff note, Qatar, MGX | c22, c23, c250-c252, c267 | SOURCED, second-hand and said so |
| Amazon: $18B in, $110B promised, $239B on its books | c89, c132-c135, c190-c193 | SOURCED, read |
| Store fees: a third, double 2025 | c55, c56, c76-c78, c173-c175 | SOURCED; limits spoken |
| DealBook quotes | c24, c25, c326-c329 | SOURCED, read |
| "By February 2026 he was blunter" | c29 | OVERCLAIM (1) |
| Leases $50B to $451B | c206, c210, c319, c324 | SOURCED |
| Founders' letter; Google, Broadcom, SpaceX | c38, c39, c88-c96, c331 | SOURCED, read |
| $71B due, $68B pace, 12 months | c84, c241, c257 | SOURCED, read |
| Dimon; listing; $119.5B; $26B | c36, c108-c115, c313, c314 | SOURCED, read |
| $104B loss, nine tenths on paper | c67, c68, c181 | SOURCED, read |
| Three founder sales | c112, c182, c227, c228, c265 | SOURCED, read |
| 80% pledge; $132B against $137B | c26, c131, c238, c240 | SOURCED |
| Special share; dividend | c127, c129, c300 | SOURCED |
| Pentagon, two courts | c32, c160, c161, c245-c248, c262-c264, c328 | SOURCED, read |
| CBS; top five; rule-breakers; lawsuits | c33, c52-c54, c157-c165, c218, c321-c323 | SOURCED, read |
| Scherer, Brookhart, Luria | c149-c154, c220 | SOURCED as opinion, read |
| What the August letter leaves out | c333 | THIN (2) |
| Unknown payments; results date | c223, c320 | SOURCED; card THIN (5) |

**Deals:** Amazon's 10-Q agrees with its rows. Alphabet's and SpaceX's saved 10-Qs do not name Anthropic. For the rest I relied on each row's recorded counterparty check.

## Tool runs

Read, not run by me.
- contract_script: 0 FAIL, 41 WARN; all 46 own sums pass; warnings read.
- fact_diff: 11 gone, 5 new, all look intended. It cannot see finding 1.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE both empty.
- facts_check: no saved pulls to compare.

## Handoff

1. Done: full fact review of draft 6; only this file written.
2. Checks run: 210 quote pieces found; four tool outputs read; no web checks, as the prompt orders.
3. Open doubts: the whole August letter is not saved; a results date may have been announced since.
4. For the next stage: fix finding 1; findings 2 to 6 fit the same pass.
5. Definition of done met: yes. Facts: Fix first.

Suggestion: have fact_diff list each new sentence comparing a person with his earlier self (blunter, changed, no longer) and require rows for both dates.
