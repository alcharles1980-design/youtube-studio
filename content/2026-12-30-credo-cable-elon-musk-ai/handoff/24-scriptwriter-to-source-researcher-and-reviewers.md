# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026, draft 11)
1. **Done:** draft 11 landed in `script.md` (2,813 words; draft 10 had 2,818). Five sentences and one card changed, nothing else in the spoken text or the picture notes; the hook is untouched (79 words).
   - Line 66 (c166, c168): "Credo says its customers generally make no long-term commitments, and in some cases can cancel orders at relatively short notice, without penalty."
   - Line 38 (c112, c134): "But he had to wait for it." is cut; the line opens "Even so, the whole year to April 2024 came in hardly higher than the one before, and Credo lost money."
   - Line 37 (c209): "And after a year in which one buyer had mattered so much, he described a different kind of growth." ("mattered" where handoff 23 had "weighed": it claims no more.)
   - Line 29 (c210): "AI would later help to change those numbers." Chapter 4 gives both of his causes, as before.
   - Line 23 (c20): "And in September 2026 he passed on a number that he said came from xAI: 99.9 percent uptime." The next sentence is unchanged.
   - Card, line 47 (c124): "FINANCE CHIEF DAN FLEMING EXPECTS THREE TO FIVE CUSTOMERS ABOVE 10% OF SALES IN THE COMING QUARTERS".
   - The Sources section is rebuilt from the ledger, so c168's quote opens "In some cases," and c262 shows its new excerpt.
2. **Checks run:** `contract_check.py --stage script` with `drafts/says_proposed_draft11.yaml`: 0 FAIL (`audits/2026-12-31_contract_check_draft11_with_says.txt`). Without the says: 4 FAIL, all c20's new wording, so `precheck.py --stage script` FAILs on that one check of 6 until they are applied. `ai_tells` known-wrong list empty; `fact_diff` against draft 10: no fact changed (`audits/2026-12-31_fact_diff_draft11.txt`); `fix_quotes` and `story_check` PASS; `note_screen` 0 FAIL. `number_meaning` (advice) marks 99.9 percent as unexplained, as it did on draft 10: the next sentence gives the meaning.
3. **Open doubts:**
   - Line 48, "And customers like these aren't tied down by much.", was confirmed and is unchanged, but "customers like these" leans the same way "they" did in line 66: the filing speaks of customers in general.
   - Handoff 23's smaller fix for line 67 ("To us," before "more large buyers would make Credo safer") is not made: it was outside this task.
   - No recording has been heard.
4. **For the next stage:** source-researcher applies `drafts/says_proposed_draft11.yaml` (7 rows, no new rows). Then precheck, then the fresh reviews.
5. **Definition of done met:** yes, once the says are applied.
6. **Suggestion:** none.
