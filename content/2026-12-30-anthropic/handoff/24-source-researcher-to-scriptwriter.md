# Handoff: source-researcher to scriptwriter (30 Dec 2026, for script draft 8; missing periods and newer figures)

1. **Done:** every row with a spoken figure was read for a dropped period and for a newer figure in the same source. Script line numbers are draft 7's.

**Change the voice (4)**

| Line | What is wrong | What may be said | Rows |
|---|---|---|---|
| 59, top five customers | No period, present tense. Newer: about 21% in July to September, down from about 36% in January to March | "In the first nine months of 2026, the five biggest customers brought in about a quarter of all sales." Add "and that share has been falling", or the card: JULY TO SEPTEMBER ABOUT 21%, JANUARY TO MARCH ABOUT 36%, OUR SUM | c52, new c346 and c347 |
| 59, "5 to 7 percent" | No period. The estimate is for the same nine months only | "over the same months, 5 to 7 percent of sales came from customers who were breaking its rules" | c54 |
| 49, "a loss of 104 billion in nine months" | Which nine months is not said, and the 6.6 billion leans on it ("the same months") | "a loss of 104 billion in the first nine months of 2026" | c284, c67, c70 |
| Chapter 3, the stores' fee, "about a third" | The period is said, but it is an average. All selling costs fell from 22 to 14 percent of sales between the first and third quarters, partly from changed terms with partners. A listener will think a third is today's cut | Add: "The latest cut may be lower, because selling costs have been falling as a share of sales." It is only on the card now | c173, c242 |

**Optional (the voice is not wrong)**
- "About 900 billion": the date is mid November 2026, and it already holds the 105.7 billion signed after 30 September. Never add the two. Card: AS OF THE PROSPECTUS, 18 NOVEMBER 2026 (c81, c211).
- "Google at least about 121 billion": this leaves out more Google-type chips, 125 to 150 billion by its own estimate, which may come from Google or from others. "At least" covers it. Never add it to Google's sum (c82, c88).
- "The computers have to be bought a year or more ahead": the filing says "typically". "Usually have to be bought" is exact (c298).
- Payoff, "the biggest cost is computers": July to September 2026. It was also the biggest in each quarter before, so it holds (c168).
- The two court rulings have no date in the voice: California 27 August, Washington 25 September 2026. Put the dates on the card (c160, c161).

**Read and sound as spoken:** the 17 billion, the 103 cents, both profit and loss quarters, the computer split (no quarterly split is published), Amazon's 18 and 239 billion, the 50 to 451 billion of leases, the 71 against 68 billion, the 132 against 137 billion, the 4.7 to 11.6 billion, SpaceX.

**c115: which of the seven does Anthropic pay?**

| Buyer (billion dollars) | Does the prospectus show Anthropic paying it? | Rows |
|---|---|---|
| Google (10.0) | Yes, at least about 121.3 billion promised | c88 |
| Microsoft (1.0) | Yes, at least 47.2 billion promised | c87 |
| Broadcom (1.0) | Yes, equipment rent; part now goes to financing firms | c94 |
| AMD (2.5) | Not shown as a direct payment. Anthropic must obtain AMD-based machines, over 20 billion expected, from approved manufacturers or service companies | c98 |
| NVIDIA (10.0) | Not shown. Its chips are reached through Microsoft, SpaceX, Nscale, Lambda and other clouds; the filing calls it a "strategic partnership" | c99, c101, c316 |
| Micron (1.0), TSMC (0.5) | Not shown. Named only as makers of memory and as a buyer; chips come from TSMC's parent | c316 |

May be said: "Three of the seven, Google, Microsoft and Broadcom, are companies it has promised to pay." Those three bought about 12 of the 26 billion. Never "it pays all seven", and never "the 26 billion comes back to them". "Suppliers and partners" stays right.

2. **Checks run:** the passages were read in the saved prospectus (quarterly tables, commitments, suppliers).
3. **Open doubts:** "not shown" means not in the prospectus; Anthropic may still pay NVIDIA or AMD directly.
4. **For the next stage:** put changed phrases in `drafts/says_proposed_draft8.yaml`. I add c344 to c347 (79%, 64%, and our sums 21% and 36%) and stronger quotes on c116 and c199. Do not use those ids for new rows.
5. **Definition of done met:** for the sweep, yes.
6. **Suggestion:** NEW. `contract_check` should warn when a row's quote names a period and the spoken sentence has none.

**Draft 8 (added after its commit 83de891c):** all nine `says` applied, none refused; each read against its row. "Some of the new money came from companies that Anthropic pays" holds for Google, Microsoft and Broadcom (note on c115). Two points of this note are not in draft 8:
- The top-five card (c52) does not show the newer figures. Add JULY TO SEPTEMBER ABOUT 21%, DOWN FROM ABOUT 36% IN JANUARY TO MARCH, OUR SUM (c346, c347).
- The voice still does not say that the stores' latest cut may be lower. The card does (c242).

The fact-checker re-opens c52, c54, c88, c115, c116, c199, c241, c256, c284, c289, c298 and c344 to c347.
