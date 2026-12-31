# Handoff: scriptwriter to source-researcher, then fact-checker (31 Dec 2026, draft 8)
1. **Done:** draft 8 of `script.md` (= `drafts/script_draft8.md`), 2,849 spoken words, 17 sentences changed. `drafts/says_proposed_draft8.yaml`: 14 rows changed, no new row; **c77's value and calc must change too** (6.29 percent, once the new shares exist).
   - **Fact, REAL:** Google's right "would be about 6 percent of the company", the basis already used for Nvidia (c45, c296); its card says so. The Close card sets Lumentum's owners apart, "AGREED 1 NOVEMBER 2026".
   - **Cold, REAL, all seven:** the chips and the companies are named in the Google paragraph; "his target" gone; 85 percent stands alone, then what enterprise value means; the car chip business was sold, not its chips; the bet "hadn't yet shown a steady profit"; Hurlston's unclear "we" is cut from the voice (on its card, with the small print).
   - **Viewer:** Lumentum's price at 20 November prices, 52 billion dollars (c196); the right was valued at 8.1 billion dollars the day it was given (c70); valuation is put in plain words.
   - Cut for room: "almost as much as it had lost", "three weeks after that agreement", "no point in using the right yet".
   **The two patterns, checked through every line and card:** every percentage names or shares one basis (c45, c47, c77, c296: after conversion; c200 with c262: the joined company as filed). Dated lists: only the Close card was wrong; "promised to suppliers" had no date and now has 31 October 2026 (c218).
2. **Checks run:** with the says and c77 corrected: `contract_check.py --stage script` 0 FAIL, 21 WARN; `fix_quotes` PASS; `ai_tells` must-be-empty lists empty; `story_check` PASS (10 moments, longest stretch 597); `safety_check`, `quote_ground` 0 FAIL; `fact_diff` saved in audits/. `claims_sweep`: the same 5 lines as handoff 15, all hold.
3. **Open doubts:** none new. Left as they were, since nothing else was to move: fact findings 3 ("one investor"), 4, 5 (the 1.54 billion on the card needs the court record), 6 and 8, and the cosmetic cold findings 8, 9, 10 and 12.
4. **For the next stage:** source-researcher: apply the says and c77, then precheck, then the fact confirmation round.
5. **Definition of done met:** all but one: precheck waits for the rows.
6. **Suggestion:** none.
