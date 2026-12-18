# Handoff: scriptwriter to showrunner (18 Dec 2026, script draft 3b)

1. **Done:** draft 3b (sha256 cf84ac5d30ad; copy at drafts/script_draft3b.md). It fixes all 9 REAL findings of audits/2026-12-18_scorecard_draft3a.md, which scored 84 with facts PASS, and cosmetic findings 10, 11, 13-17 and 20-22. 2,132 spoken words, about 13:45. Every change is listed under the dated "Draft 3b" entry in ## Changes. The new says are in drafts/says_proposed_draft3b.yaml (18 rows).
2. **Checks run:**
   - ai_tells: every must-be-empty list is empty; CV 0.38, openers 0.60, flat run 4.
   - say.py --check: exit 0.
   - fact_diff (3a to 3b): only intended changes. One spoken "2026" is gone, with the Payoff's nine-month line.
   - contract_check on the ledger as it is: 30 FAIL (the says have not been applied yet).
   - contract_check on a scratch copy with the proposed says: 0 FAIL, 10 WARN.
   - safety_check on that copy: 0 FAIL.
   - All outputs are in audits/*_draft3b.txt.
3. **Open doubts:** finding 19 is not taken; "nameplate" is kept, as the source-researcher asked. "In late June" has no year: ai_tells lists it under MONTH WITHOUT A YEAR, which is not a must-be-empty list.
4. **For the next stage:** a 4th scored round needs Albert's word (review.py refuses it otherwise).
5. **Definition of done met:** yes, once the ledger owner applies the says.
6. **Suggestion:** NEW (from the round-3 reviewer, agreed): keep the Changes log out of script.md, because the cold reviewer reads earlier findings in it (i027).
