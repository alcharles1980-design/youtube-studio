# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026, draft 7)
1. **Done:** draft 7 landed in `script.md` (2,691 words, about 16:37 at 162 a minute), written in one pass to handoff 15 with the rows of handoff 16. 113 of 175 spoken sentences are new or reworded, each with its source line in `drafts/changes_log.md`. At 162 a minute: the number at 0:00, the marker "We think it's xAI" at 0:11 to 0:14, the question at 0:24 to 0:30, the story from 0:30, inside the 18-rack row at 1:12, the inference argued at about 8:38 to 9:10 (chapter 4, just before the sum), the 85 percent at about 9:32.
2. **Checks run:** `contract_check.py --stage script` with the proposed says 0 FAIL (`audits/2026-12-31_contract_check_draft7_with_says.txt`); without them it FAILs until the says are applied (179), so `precheck.py --stage script` FAILs too. `ai_tells` must-be-empty lists empty; `story_check` PASS (8 quote moments, first at word 264, longest stretch 863 of 900); `fix_quotes` PASS; `quote_ground` and `note_screen` 0 FAIL; `say.py --check` read; `fact_diff` read, only intended changes; `number_meaning` and `claims_sweep` read.
3. **Open doubts:**
   - Chapter 1 is 557 words against 470 planned; the whole film is 56 words over the plan. Cut in chapter 4 first if it must shrink.
   - The cable passage uses c259 for "customers", not xAI. "Too far for his copper" leans on c74 (seven metres is the most), which he said in September 2025.
   - "Brennan was still at Marvell then" (2008) rests on c84 (May 2000 to August 2011). It replaces "came later" and says nothing about who is a founder. `brief.md` line 13 still says "not a founder" and "each time": both are out of date.
   - The sentence-length variation is 0.36, close to the 0.35 warning.
4. **For the next stage:** source-researcher: apply `drafts/says_proposed_draft7.yaml` (each list replaces that row's says; an empty list means the row is no longer spoken). Then `precheck.py --stage script`, then a fresh cold review and a fresh fact review. Wanted, with no row, so not written: Brennan's claim that copper is far more reliable than links of light (BofA excerpt, 4 June 2026), which would answer the viewer test's "why copper drops less".
5. **Definition of done met:** yes, once the says are applied.
6. **Suggestion:** none.

## The 15 REAL cold findings
| # | Answer in draft 7 |
|---|---|
| 1 | Chapter 6 ends on his whole answer: "That, he said, was why he was so upbeat about the range of products..." |
| 2 | Chapter 1: how far the links ran, what seven metres would reach, what Credo had (three), then the request. "Shorter wire" is gone from voice and card |
| 3 | "Sales to that buyer had nearly halved..."; card SALES TO THIS BUYER SWING |
| 4 | Chapter 3 in date order; the flat year is its last line |
| 5 | New hook: number, buyer, 2023 fall, question; no disclaimer in it |
| 6 | Chapter 1 opens in the row; the website and the stage are one sentence |
| 7 | His account is said once at the top; after that he is named at quotes, the customers' layouts, the request and the results |
| 8 | No letters for the other buyer in the voice; the 63 percent buyer is placed once |
| 9 | Cut after "might never have existed" |
| 10 | The "vertically integrated" quote is replaced by his words on what the platform is for (c258) |
| 11 | "...they're nothing new, and that they come when a customer is racing..." |
| 12 | The 540 million and the profit are cards in chapter 4 |
| 13 | Payoff: two risks, then the light company he already has; no sevenfold growth |
| 14 | "With an optional extra, Marvell claims up to 12 metres ... and up to nine..." |
| 15 | "Copper tends to lose reach as the signal speeds up, so this cable had to be fast and long at once." |

Fact review: 1, "seven metres or six for that next speed. Neither is further than today." (c241); 2, no count of founders anywhere.

## claims_sweep, the 15 lines
All held by their rows. "Largest" c101; "first link" c69; "worst" is the top of c21's range; "first time", "first approach" c90; "never have existed" c91; "first of these cables" c220 and c237; "first year on the stock market" c96; "weaker economy" c227 (macroeconomic headwinds); "rivals" c130 (principal competitors). The absences: the page names no customer (c21, c22), Credo did not name the 2023 customer (c101), no split for the seven-metre cable (c239), only letters in the table (c28), nothing on replacing cables (c131).

## Boxes for the showrunner (status.md section 3)
Hook by 0:30, fairness, own view and no advice, ai_tells, Sources lines, flaws read: done, evidence above. The contract box waits for the says.
