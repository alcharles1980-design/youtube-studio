Script sha: 59b09d2583ef
Claims sha: 0983cffc3e02
Revision: 30bb18cb
Claims blob: b9ce4e0e45471b97a2cfc771beb8abe84b5994fb
Spoken sha: 3585d265f8c9
Screen sha: 7cd75fa53645
Scope: full

Fact integrity: FAIL

Judged: the spoken words, the script's own card texts, the Sources section and the ledger. "Filing" = the saved 424B4; line numbers are those of its saved copy. The reviewer is Claude, made by the film's subject; the ledger's request for a checker that is not an Anthropic model is still open.

## Findings

Must be fixed (class REAL):

1. **Chapter 4, script line 42 (the receipt).** Card: "BROADCOM: ABOUT $161B OF RENT (c94)", with the voice: "Broadcom gets rent on equipment". The filing (lines 8267-8290) says the leases are with "Broadcom (and certain financing entities following the assignments described below)". It says Broadcom "assigned a portion of its rights" under one lease to "another third party" in the second quarter of 2026, and part of the 2026 lease to "a newly formed special purpose financing entity" in October 2026. So not all of the 161.2 billion is Broadcom's. Broadcom's own 8-K of 27 October 2026 (saved, row c95) also describes financial partners taking on part of a customer's leases, though it does not name the customer. The film asks who gets the money, so this matters. The rows c94 and c96 do not mention the assignments; only the note of c95 mentions the October one. Mark: OVERCLAIM (N2, N9).
   - Voice: "Broadcom leases it equipment, and has even agreed to lend Anthropic money to pay the rent."
   - Card: "EQUIPMENT LEASED FROM BROADCOM: ABOUT $161B OF RENT", small print "BROADCOM HAS PASSED PART OF THESE LEASES TO FINANCING FIRMS".
   - Ledger: add the assignment passage to c94.

Safe-but-noted:

2. **Line 62, Scherer on the AI sector: THIN.** The saved Roosevelt excerpt holds the words but not who said them, and the page's title speaks of several "Policy Experts". A named person's criticism needs his name in the saved copy. Save the passage with its speaker label before voicing.
3. **Line 62, same quote (the cut flatters the companies).** His sentence goes on "to help mask the deteriorating state of their finances". The words spoken are exact and the scope is right, but the harder half is gone and no card says so. Show the full sentence on the card, or record why it was cut.
4. **Line 39, Sources.** "If he orders too few, customers go without" and "If he orders too many, the bills arrive without them" cite c29, which says only "if you're off by a couple years, that can be ruinous". The support is his DealBook answer: c327 for too many, and the saved captions (8:22 to 9:29) for turning customers away. Both are true; cite c327 and add the "too few" words to a row.
5. **Line 68, payoff.** "a till that, even after the listing, covers only a bit over a quarter" is said as of now. The 244.6 billion is the filing's estimate as if listed on 30 September 2026. The card says so; the voice does not. Safer: "covered only a bit over a quarter".
6. **Line 44.** The 71 billion includes about 4.2 billion that is conditional or can be ended (filing, "of which approximately $4.2 billion"). The comparison with 68 billion still holds. Note the 4.2 in c84.
7. **Line 41, card.** "LETTER FROM ALL SEVEN FOUNDERS, 18 NOVEMBER 2026": I found no date of its own in the saved OCR of the letter; the date is the prospectus's. Safer card: "LETTER IN THE PROSPECTUS OF 18 NOVEMBER 2026".
8. **Line 42, card on Nscale.** "NO BINDING FINANCING YET" rests on a draft prospectus of 12 November 2026. Add that date to the card and re-check before upload.

The three REAL findings of the draft 3 review are repaired: the government's appeal is spoken and is in c160; "first full-year results" is gone; the 582 billion has its own row (c311) and saved passage.

Findings: 8
REAL: 1

## Items

| Item | Mark |
|---|---|
| Sales, losses, quarter results (c43-c48, c62-c69, c285-c289, c309) | SOURCED |
| Cents of a dollar, computer split, store fees (c168-c175, c255, c256, c275) | SOURCED, our sums |
| Authors, lawsuits, disputes (c155-c163, c221, c302, c322, c323) | SOURCED |
| SEC letters (c212-c217, c290, c291) | SOURCED |
| Senate, OpenAI, founding, FTX (c02-c15, c198-c204, c312) | SOURCED |
| Dwarkesh, DealBook, Dimon quotes (c16, c17, c24-c31, c36, c313, c314, c326) | SOURCED; the last two against captions |
| Too few, too many | THIN (4) |
| WIRED note, Qatar, MGX (c22, c23, c250-c252, c267) | SOURCED, second-hand and said so |
| Amazon (c89, c132-c135, c190-c193) | SOURCED |
| Promises and leases (c81-c85, c206, c210, c224, c225, c324) | SOURCED |
| Google, SpaceX (c88, c91, c92) | SOURCED |
| Broadcom's 161bn (c94, c96) | OVERCLAIM (1) |
| Founders' letter (c38, c39) | SOURCED; card date THIN (7) |
| Scherer: debts, 582bn, the bag (c149, c150, c311) | SOURCED |
| Scherer on the sector (c220) | THIN (2) |
| Listing, paper loss, cash, till (c67-c70, c108-c115, c238-c241, c259) | SOURCED |
| Founder sales, pledge, votes, dividend (c26, c127-c131, c182, c227, c228, c265, c300) | SOURCED |
| Pentagon, courts, CBS (c33, c160, c161, c218, c222, c245-c248, c262, c264) | SOURCED |
| Customers, model behaviour (c52-c54, c165, c321) | SOURCED |
| Brookhart, Luria (c152-c154) | SOURCED, second-hand |
| "not what it has paid them" (c320) | SOURCED; my search of the filing found no such payment figure |

How it was checked: a script matched the quote of every non-own row the script names, where the row has a saved copy, against that copy: no miss. I read the surrounding passages for the main claims and reworked the main sums. No web check, as the prompt page orders; no recording was heard.

**Screen plan (separate, not in the verdict).** `visuals/` is still on draft 2's words. When it moves: `04_ch4.yaml` an_p28_03 repeats finding 1; `08_close.yaml` an_p50_03 still says "First full-year results"; fact_diff lists five more cards whose words are gone (c3e.3, c3e.6, c3f.5, c5a.6, p4.1).

## Tool runs

- ai_tells: KNOWN-WRONG empty; SAME FACT TWICE empty.
- fact_diff (against draft 3): 5 gone, 15 new. I read the changed sentences; no figure changed its meaning.
- contract_script: 0 FAIL, 41 WARN; own sums agree. Of the counterparty exceptions, c315 and c318 need "not a deal" written in.
- facts_check: no saved pulls, so nothing to compare.

Facts: Fix first

Handoff, fact-checker to scriptwriter (30 Dec 2026):
1. **Done:** full fact review of draft 4; only this file written.
2. **Checks run:** row quotes against saved copies, 0 missing; main sums agree.
3. **Open doubts:** who speaks in the Roosevelt passage (finding 2); recordings not heard.
4. **For the next stage:** fix finding 1 in voice, card and c94; save the speaker for c220; rebuild Sources. Re-check c92 before upload: the first SpaceX fixed period ends in January 2027.
5. **Definition of done met:** yes.
6. **Suggestion:** last line below (NEW; evidence: findings 1 and 2).

Suggestion: have contract_check warn when a deal row's filing uses "assigned" or "assignee" near that counterparty's name and the row does not, and when a row with a named speaker has a saved excerpt that never names him.
