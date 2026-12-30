# Handoff: scriptwriter to source-researcher, then the reviewers (30 Dec 2026, script draft 3)

1. **Done:** `script.md` = `drafts/script_draft3.md`, 2,756 spoken words; `drafts/says_proposed_draft3.yaml`; answers to every finding in `drafts/changes_log.md`; `handoff/11` for the pictures.
2. **Checks run** (saved in `audits/2026-12-30_script_draft3_checks.txt`, on a copy with the says applied): contract_check --stage script 0 FAIL; precheck --stage script 6 of 6; quote_ground, evidence_check 0 FAIL; story_check 16 quote moments; fact_diff in `audits/2026-12-30_fact_diff_draft2_to_3.txt`. claim_words lists two lines on the SCREEN (p42, p43): the picture plan still follows draft 2.
3. **Open doubts:** c24, c25, c36 by ear. Whether another hearing was granted (p39) must be looked up again before upload.
4. **For the next stage:** source-researcher FIRST: `python3 drafts/apply_says.py drafts/says_proposed_draft3.yaml claims.yaml OUT.yaml`. Until then contract_check and precheck fail on this folder. No new row is asked for.
5. **Definition of done met:** yes, except the says and the length (asked 2,600 to 2,700). A fact check by a model that is not Anthropic's is still owed.
6. **Suggestion:** NEW. Let `contract_check` warn when a chapter speaks more than six figures: the reviewer counted eleven in one chapter and no tool had said so.
