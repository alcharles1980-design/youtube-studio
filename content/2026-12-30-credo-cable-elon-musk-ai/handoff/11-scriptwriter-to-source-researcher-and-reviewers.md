# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026, draft 4)
1. **Done:** draft 4 of `script.md` (= `drafts/script_draft4.md`): draft 3 with one sentence of line 46 changed, as handoff 10 asks: "That jump begins at a low point, though." ("begins at", because the next sentence says "starts from"). Logged in `drafts/changes_log.md`; `drafts/says_proposed_draft4.yaml` holds row c55 only.
2. **Checks run:** `contract_check.py --stage script` with the proposed says 0 FAIL (`audits/2026-12-31_contract_check_draft4_with_says.txt`); `ai_tells` must-be-empty lists empty (`audits/2026-12-31_ai_tells_draft4.txt`); `story_check` PASS. `scripts/precheck.py` waits on c55's says only, if at all.
3. **Open doubts:** none.
4. **For the next stage:** source-researcher: apply c55's says, then precheck, then both reviews.
5. **Definition of done met:** yes, once c55's says is applied.
6. **Suggestion:** none.
