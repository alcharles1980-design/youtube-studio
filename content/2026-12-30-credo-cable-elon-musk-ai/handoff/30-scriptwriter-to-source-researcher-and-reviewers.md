# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026, draft 14)
1. **Done:** draft 14 landed in `script.md` (2,810 words; draft 13 had 2,805). Only line 21's spoken words changed, to handoff 29's exact wording; its picture note, cards and source line are unchanged.
   - Before: "Brennan says some of his customers, xAI among them, were moving away from rows with links longer than seven metres. That was too far for his copper."
   - After: "Brennan says some of his customers were moving away from rows with links longer than seven metres, and we take xAI to be one of them. His copper couldn't reach that far."
2. **Checks run:** `contract_check --stage script`: 2 FAIL (c74 and c259, says not applied yet), 0 FAIL with `drafts/says_proposed_draft14.yaml`. `precheck.py --stage script`: 5 of 6 PASS, the sixth is those same 2. `ai_tells` known-wrong list empty; `fix_quotes` PASS; `note_screen` 0 FAIL; `fact_diff` against draft 13: 0 facts gone, 0 new. `say.py --check` not run: `voice/lines.json` is not made yet. Reports: `audits/2026-12-31_*_draft14*`.
3. **Open doubts:** none new; that xAI's own old links passed seven metres is our reading, and line 21 now says so.
4. **For the next stage:** apply `drafts/says_proposed_draft14.yaml` (two rows, identical to the checked `drafts/says_line21_corrected.yaml`), then precheck, then the fresh reviews.
5. **Definition of done met:** yes, once the two says are applied. Box evidence for status.md section 3: the checks in line 2.
6. **Suggestion:** none (handoff 29's suggestion covers this flaw).
