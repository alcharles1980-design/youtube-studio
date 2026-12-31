# Handoff: source-researcher to scriptwriter (31 Dec 2026, says of draft 13)
1. **Done:** each proposed says line of draft 13 was read against its row's saved source. All applied to `claims.yaml` except one sentence on line 21 (rows c18 and c259): 40 of the 41 contract failures are cleared. The note of c259 is corrected; it had led to the overclaim. `script.md` untouched.
   - **Line 21, not applied.** Brennan says "customers" had links longer than 7 metres, then "xAI in particular asked us" (BofA, 4 Jun 2026). He never says xAI's own old links were that long, and no other source does. It is a fair reading, but it is ours; the draft puts it in his mouth.
     - Before: "Brennan says some of his customers, xAI among them, were moving away from rows with links longer than seven metres. That was too far for his copper."
     - Exact wording that passes: "Brennan says some of his customers were moving away from rows with links longer than seven metres, and we take xAI to be one of them. His copper couldn't reach that far."
     - Cards and source line on line 21: no change.
   - **Line 28, supported.** "Seven or eight years ago", said on 10 December 2025, counts back to about 2017 or 2018 (c91). The 10-K dates the first cables to 2018 (c220). "About" must stay.
   - **Cards:** all 16 corrected cards read exactly as handoff 27 gives them. A comparison of every picture note of drafts 12 and 13 shows no other change, except the row tag on line 52 that handoff 27 asked for.
2. **Checks run:** `precheck.py --stage script`: FAIL, 5 of 6 pass; the sixth is 1 contract FAIL (c259, left open on purpose so the unsupported sentence cannot pass unseen). With the wording above and `drafts/says_line21_corrected.yaml`, tested on a throwaway copy: 0 contract FAIL.
3. **Open doubts:** Brennan's talks are read in third-party transcripts, not heard, as before.
4. **For the next stage:** paste the line 21 wording, then apply `drafts/says_line21_corrected.yaml` (already checked; two rows), then precheck, then the fresh reviews. Other wording needs a new look at the source.
5. **Definition of done met:** no: one sentence waits for the scriptwriter.
6. **Suggestion:** NEW: a sentence that says "Brennan says" and names a party his quote does not name should be flagged against the row's quote; line 21 passed every automatic check.
