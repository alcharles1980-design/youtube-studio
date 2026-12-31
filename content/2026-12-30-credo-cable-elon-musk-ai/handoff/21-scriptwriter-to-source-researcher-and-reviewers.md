# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026, draft 9)
1. **Done:** draft 9 landed in `script.md` (2,825 words; draft 8 had 2,696): the 2 cards, the 11 REAL cold findings and the viewer's glosses, tables below. 48 spoken sentences are new or reworded, each with its source line in `drafts/changes_log.md`. The xAI argument, the growth sums and the three promises keep their words, except the "what it means" line of finding 7.
2. **Checks run:** `contract_check.py --stage script --says drafts/says_proposed_draft9.yaml` 0 FAIL (`audits/2026-12-31_contract_check_draft9_with_says.txt`); without the says it FAILs until they are applied (77 FAIL), so `precheck.py --stage script` FAILs too. `ai_tells` must-be-empty lists empty, sentence variation 0.37; `fact_diff` read, only intended changes; `fix_quotes` PASS; `quote_ground`, `note_screen` 0 FAIL; `story_check` PASS (8 quote moments, first at word 269, longest stretch 881 of 900); `say.py --check` read. `number_meaning` read: the new 99.9 percent is explained in the next sentence. `claims_sweep` read: 14 lines, nearly all unchanged since draft 8; the changed ones restate their rows ("weaker economy" is c227's "macroeconomic headwinds", "might never exist" is c91's "maybe the product category doesn't exist").
3. **Open doubts:**
   - The hook is 86 words against 81. At 162 words a minute "We think it's xAI" comes at about 0:12 to 0:13, not 0:11, and the question ends at about 0:32. Finding 4 needed the words.
   - "Social network" for X is our plain word; the saved prospectus passage (proposed row c262) gives only Twitter, Musk and October 2022.
   - Why copper drops less often: no row gives a cause for copper, so none is written. The light side has one (c240, heat-sensitive lasers) and is now said.
   - `outline.md` line 202 still says the 99.9 percent is "not spoken".
4. **For the next stage:** source-researcher: apply `drafts/says_proposed_draft9.yaml`, with new row c262; put "In some cases," back at the start of c168's quote and fact. Then precheck, then the fresh reviews.
5. **Definition of done met:** yes, once the says are applied.
6. **Suggestion:** N19: have `contract_check` warn when a card cites a row whose saved sentence holds "generally", "in some cases", "probably" or "expect" and the card does not.

## Cards that quote or report a filing or a person: each read against its row's quote; the changed ones against the saved source too
| Script line | Card | Result |
|---|---|---|
| 48 | c168 | fixed: IN SOME CASES, ORDERS CAN BE CANCELLED AT RELATIVELY SHORT NOTICE, WITHOUT PENALTY |
| 66 | c166 | fixed: GENERALLY NO LONG-TERM COMMITMENTS, CREDO FORM 10-K |
| 17 | c65 | fixed: a paraphrase was stamped IN CREDO'S WORDS; now AS CREDO DESCRIBES THEM |
| 22 | c75 | fixed: FASTER TENDS TO MEAN SHORTER: BRENNAN'S POINT |
| 23 | c09 | fixed: THE ONLY ONE HE CAN CALL FULLY DEPLOYED |
| 32 | c208 | fixed: the period added, FOR THE FULL FISCAL YEAR TO APRIL 2023 |
| 33 | c101 | fixed: the cut was for CERTAIN CREDO PRODUCTS; the voice says "some Credo products" |
| 47 | c124 | fixed: Dan Fleming EXPECTS three to five customers |
| 51 | c75 | fixed: PROBABLY 5 M |
| 61 | c146, c147 | fixed: UP TO 50 METRES; first sales TARGETED |
| 8, 13, 17 (quote), 18, 19, 20, 21, 23 (c06, c20), 24, 28, 36, 37, 41, 42, 43, 46, 48 (quote), 51 (c241, c76), 52, 53, 54, 55, 58, 60, 61 (quote, forecasts), 68 | c227, c62, c22, c71, c21, c72, c73, c240, c259, c15, c06, c20, c02, c92, c113, c209, c210, c137, c05, c04, c169, c166, c241, c76, c148 to c153, c114 to c118, c127, c129, c154 to c156, c258, c206, c131, c205, c140, c141, c128, c136 | no limiting word dropped |

## The 11 REAL cold findings
| # | Before | After |
|---|---|---|
| 1 | Chapter 3: "In the three months to 28 January 2023..." / "On 1 March 2023, Brennan had to face analysts about it on a call. He told them he was disappointed." / "On the day those results came out, 31 May 2023..." / "On 24 August 2023 he wrote..." | "But a lot was resting on one buyer, because in the three months to January 2023..." / "Then that buyer pulled back. On 14 February 2023..." / "About two weeks later, Brennan had to face analysts on a call, and he told them he was disappointed." / "The year Brennan had expected to bring in at least 200 million dollars ended at 184 million." / "On the day he had to report that, in May 2023..." / "And after a year that had turned on one buyer, he described a different kind of growth. Later that summer he wrote..." / "But he had to wait for it." Full dates spoken in the film: 14 before, 8 now; the others are on screen |
| 2 | "...and by Brennan's account they worked." and two status lines | "xAI changed over wholesale, Brennan says, from light to copper. And in September 2026 he gave the result: xAI was telling him it had reached 99.9 percent uptime. On that figure, the customer that had come to him very frustrated was now losing almost no time." "Fully deployed" is on screen |
| 3 | "As for how safe Credo is, two risks stand out, and Brennan can't stop either of them." | "...it's growing fast and it makes a profit, but our reading is that it's about as safe as the next orders from a few very large buyers." Then half, 90 percent, the filing's words with their limits, 2023 with the weaker economy, and what would change it |
| 4 | "...one customer bought about 275 million dollars' worth from Credo." | "...the cable company Credo made about 275 million dollars of sales to one customer." |
| 5 | About 18 attributions in chapters 1 and 2 | Dropped or joined at the flap cost, Manley, the whole-product bet, the laughter and its outcome; kept on quotes, claims about results and the xAI request |
| 6 | "Still, those customers aren't tied down by much. [filing] But Brennan was talking about customers who speed up..." | "But Brennan was talking about customers who speed up, and in February 2023 one had slowed down. And customers like these aren't tied down by much. [filing]" |
| 7 | "That puts one buyer's extra purchases close to the growth of the whole company." | "So most of that growth hung on what one customer decided to buy." |
| 8 | "By December 2024 Brennan could write that..." | "The turning point had arrived, Brennan wrote in December 2024, and "we are experiencing even greater demand than initially projected". He put that down to AI, and to deeper ties with customers." The reviewer's shorter quote would have cut the second reason |
| 9 | "Customers had been using layouts with links longer than seven metres..." | "Some of Credo's customers had links longer than seven metres... But in xAI's new row of just six racks, seven metres would reach every link. The trouble was that the cable Credo was offering reached only three." |
| 10 | "What would change those numbers barely came up." | "The thing that would later change those numbers was AI. Yet when Credo listed its shares, Brennan said in December 2024, they were hardly talking about it." |
| 11 | "So the seller of the cable and the owner of xAI had both bought into light." | cut |

Also fixed: cosmetics 12, 13, 15 and 16. Viewer: X is "Musk's social network"; the hook says "official report", and the first "filing" is "a short filing, an official notice to investors".
Left: 14 (0.37, was 0.36), 17 (founders), 18 and 19 (safe as they stand).
