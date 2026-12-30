Script sha: 234881e3d5a4
Claims sha: f739e2bc2cd1
Revision: 45540b0e
Claims blob: 0d7dc7a21d6581138706a1047ce4293dc8f6a6c1
Spoken sha: 125f93be82ad
Screen sha: 7cd75fa53645
Scope: full

Fact integrity: FAIL

Judged: the spoken words, the script's own card texts, the Sources section and the ledger. "Filing" = the saved 424B4. The reviewer is Claude, made by the film's subject; the ledger's own request for a checker that is not an Anthropic model is still open.

## Findings

REAL, worst first:

1. **Chapter 6, script line 57 (flatters Anthropic).** "A California court ruled largely in its favour. In Washington, an appeals court ruled 2 to 1 against it, and Anthropic has asked it to hear the case again." The viewer never hears that the government contests Anthropic's win. The card is wrong too: "GOVERNMENT HAS APPEALED AN EARLIER CALIFORNIA ORDER". The filing (pages 250-251, saved copy lines 10554-10555) says the defendants "filed notices of appeal of the preliminary injunction order and of the court's final judgment". Row c160 quotes page 77, which mentions the first appeal only. Mark: OVERCLAIM (R5). Rewrite: "A California court ruled largely in its favour, and the government has appealed. In Washington, an appeals court ruled 2 to 1 against it, and Anthropic has asked it to hear the case again." Card: "GOVERNMENT HAS APPEALED THE FINAL JUDGMENT". Add the passage to c160.
2. **Close, line 72.** "Anthropic's first full-year results are coming too", and card "FIRST FULL-YEAR RESULTS". The filing already prints full years 2023 to 2025, and this film quotes them. Row c223's quote says "our annual financial results for the fiscal year ending December 31, 2026", with no "first". Mark: OVERCLAIM (N1, N20). Rewrite: "Anthropic's results for the whole of 2026 are coming too, on a day not yet announced, and they'll show whether sales kept up with the promises." Card: "FULL-YEAR 2026 RESULTS: DATE NOT YET ANNOUNCED".
3. **Chapter 4, line 42, card.** "ABOUT $582 BILLION HE COUNTS AS NOT CANCELLABLE; SPACEX IS NOT IN IT". The figure is in no quote, no value, no Sources line and not in the saved Scherer excerpt; only the note of c150 states it. Mark: UNSOURCED. Fix: save his passage and give the figure its own row, or cut the card to "HIS ARGUMENT". The spoken "the promises Anthropic can't cancel" leans on the same missing passage.

Safe-but-noted:

4. **Line 24, Senate.** "Amodei agreed it sounded broadly right. Then he told them something else." His reply is only in c15's note. The saved excerpt lacks it and prints its lines out of order, so neither the reply nor "then" can be re-checked. THIN: save the unbroken exchange.
5. **Line 15, authors.** "The company disputes any wrongdoing" is true: "Though we dispute any allegation of wrongdoing" (filing, saved copy line 10527). But c155 and Sources quote only the settlement, from page F-61. THIN: add the words.
6. **Sources lines that point at the wrong rows.** "About half of the 900 billion isn't expected to be spent until after 2030" cites c224 (leases), not c225 and c85. "About half of its computer bill came on short deals" cites c225 (spending after 2030) and lacks c63. "of it." carries unrelated rows. The spoken facts are right.
7. **Payoff, line 68.** "Much of an investor's dollar is still in the till" is said as of now, without "our reading". The evidence is 30 September 2026 and an as-if estimate (c238, c239). Safer: "On our reading, much of an investor's dollar was still in the till at the end of September 2026."
8. **Hook, line 9.** "most of its computer bill did not go on serving the customers who pay" is our sum (c256), but only the card says so. Add "by our sum".
9. **Line 44.** "The first bills are close": the 12 months began on 30 September 2026, so some are already due. Safer: "The near bills are large".
10. **Ledger c115 note.** It says the split of the 26 billion is not given except for Google and AMD. The filing also gives NVIDIA about 10.0 billion and Broadcom about 1.0 billion. Not spoken; correct the note.
11. **Line 63.** "the shop could close" is our picture; Luria said "worth nothing". Acceptable.
12. **Disclosure.** Nothing spoken or on the cards claims independence from Anthropic, as the script header requires. Viewers are not told of the link; that is Albert's recorded decision, not a fact fault.

Findings: 12
REAL: 3

## Items

| Item | Mark |
|---|---|
| Sales figures, 2023 to Q3 2026 (c43-c48, c286-c288) | SOURCED |
| 8.1bn loss, Q2 profit, Q3 loss and reasons (c62-c66, c285) | SOURCED |
| Authors: 1.5bn, seven million (c155, c302) | SOURCED; dispute THIN (5) |
| Cents of a dollar, a quarter, a third (c168-c175, c255, c275) | SOURCED, our sums |
| SEC letters (c212, c216, c217, c290) | SOURCED |
| Senate (c13-c15) | SOURCED; reply THIN (4) |
| OpenAI, founding, Bankman-Fried, FTX (c02-c11, c198-c204) | SOURCED |
| Dwarkesh quotes (c16, c17, c28-c31, c292) | SOURCED |
| WIRED note, Qatar, MGX (c22, c23, c250-c252, c267) | SOURCED, second-hand and said so |
| Amazon (c89, c132-c135, c190-c193) | SOURCED |
| DealBook, Dealroom quotes (c24, c25, c36) | SOURCED in print; recordings not heard |
| Promises: 900, 451, 50, 71, 68bn, a fifth (c81-c85, c206, c210, c257) | SOURCED |
| Who decides; founders' letter (c310, c38, c39) | SOURCED |
| Google, Broadcom, SpaceX (c88, c91, c92, c96) | SOURCED |
| Scherer's 582bn (c150 note) | UNSOURCED (3) |
| Listing, paper loss, cash (c67-c70, c109, c115, c238-c240, c259) | SOURCED |
| Founder sales, pledge, votes, dividend (c26, c112, c127-c131, c227, c228, c265) | SOURCED |
| Pentagon and CBS (c33, c218, c247, c248, c262, c264) | SOURCED |
| Court results (c160, c161, c222) | OVERCLAIM (1) |
| Customers, lawsuits, model behaviour (c52-c54, c157-c165, c221) | SOURCED |
| Brookhart, Luria (c152-c154) | SOURCED |
| "First full-year results" (c223) | OVERCLAIM (2) |

How it was checked: a script matched the quote of every ledger row the script speaks or names in a note against its saved copy, with no miss. I read the passages around the main claims and reworked the spoken sums; all agree. No web check, as the prompt page orders.

**Screen plan (separate, not in the verdict).** `visuals/` is still on draft 2's words. When it moves: `08_close.yaml` an_p50_03 repeats finding 2; `06_ch6.yaml` an_p39_07 needs the appeal from finding 1; `01_ch1.yaml` an_p10_06 and `02_ch2.yaml` an_p16_06 hang on words draft 3 no longer speaks.

## Tool runs

- ai_tells: KNOWN-WRONG empty; SAME FACT TWICE empty.
- fact_diff (against the draft the value review saw): 50 gone, 12 new. I read the changed sentences; the figures kept their meaning.
- contract_script: 0 FAIL, 38 WARN; own sums agree. Counterparty exceptions read as listed; the other parties' filings were not re-read in full.
- facts_check: no saved pulls, so nothing to compare.

Facts: Fix first

Handoff, fact-checker to scriptwriter (30 Dec 2026):
1. **Done:** full fact review of draft 3; only this file written.
2. **Checks run:** quotes against saved copies, 0 missing; own sums, all agree; launcher outputs read.
3. **Open doubts:** two interviews still need a listen (c24, c25, c36); the Senate reply is not in the saved copy.
4. **For the next stage:** fix findings 1 to 3, extend c160 and c155, rebuild Sources. The first SpaceX fixed period ends in January 2027: re-check c92 before upload.
5. **Definition of done met:** yes.
6. **Suggestion:** last line below (NEW; evidence: findings 1 and 3).

Suggestion: have contract_check fail when a card's number appears only in a row's note, and list every passage of a filing that mentions the same court case, so a row cannot rest on the less complete one.
