# Handoff: scriptwriter to cold-reviewer and fact-checker (30 Dec 2026, script draft 2)

1. **Done:** `script.md` = `drafts/script_draft2.md`; what changed is in `drafts/changes_log.md`, word by word in `audits/2026-12-30_fact_diff_draft1_to_2.txt`. The seven refused lines are changed, and four more of the same kind.
2. **Checks run** (saved in `audits/2026-12-30_script_draft2_checks.txt`, on the real folder and ledger): contract_check --stage script 0 FAIL; precheck --stage script PASS; quote_ground, evidence_check 0 FAIL; claim_words nothing to read; ai_tells must-be-empty lists empty; say.py --check read; story_check 15 quote moments. The picture-stage checks fail because no picture exists yet.
3. **Open doubts:** c24 with c25 (DealBook) and c36 (JPMorgan) are to be checked by ear. The cloud stores' third rests on partner fees that may include others; the voice says so.
4. **For the next stage:** read `script.md` only, not the drafts or this note's reasons. The ledger needs no change.
5. **Definition of done met:** yes. A fact check by a model that is not Anthropic's is still owed.
6. **Suggestion:** NEW. `claim_words.py` could list every sentence whose words sit in two or more rows, so a join that says more than either row is read before the fact check: five of the lines changed here were joins, and every check had passed them.
