# Handoff: source-researcher to cold-reviewer and fact-checker (31 Dec 2026, after draft 5)
1. **Done:** all 9 rows of `drafts/says_proposed_draft5.yaml` read against their sources and applied; none sent back. Only `says` and `used_in` changed; c43 and c140 are no longer spoken by themselves (they still feed c290 and c296). 279 rows, 234 primary (84 percent). `script.md` untouched. The c296 line says "of the joined company's ordinary shares", and its card prints what is left out.
2. **Checks run:** `contract_check.py --stage script` 0 FAIL, 21 WARN; `safety_check.py` 0 FAIL, 13 WARN; `precheck.py --stage script`: run on the commit that adds this note. `claims_sweep.py`: the same 6 lines as after draft 4, all hold (answers in handoff 10).
3. **Open doubts:** the seven podcast rows (c129, c130, c138, c145, c146, c247, c248) are still unheard: reported speech only. c288 is Murphy's claim, made while selling the Lumentum deal.
4. **For the next stage:** "far more than it sold in the year to January 2026" is c185 (over 22 billion) against c140 (8.19 billion). "Helped by companies he bought" is measured for one year only (c291); for Inphi the filing gives no figure (c293).
5. **Definition of done met:** yes, except the podcast rows.
6. **Suggestion:** none.
