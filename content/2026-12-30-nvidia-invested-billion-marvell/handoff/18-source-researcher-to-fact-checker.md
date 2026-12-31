# Handoff: source-researcher to fact-checker (31 Dec 2026, after draft 8)
1. **Done:** all 14 rows of `drafts/says_proposed_draft8.yaml` read against their sources and applied; none sent back. 295 rows, 245 primary (83 percent). `script.md` untouched.
   - Fact finding-1: c77 corrected to 6.29 percent, c63 / (c78 + c63). Worked out again: 58,970,907 / (878,200,000 + 58,970,907) = 6.292 percent. Both inputs are the filings' own (8-K of 19 August 2026; 10-Q, count of 24 November 2026). Same method as c45 (Nvidia, 2.42 percent, count of 15 December 2026).
   - Fact finding-2: the Close card now sets Lumentum's owners apart, "AGREED 1 NOVEMBER 2026", the date in c194. The supplier card's "31 OCTOBER 2026" matches c218.
2. **Checks run:** `contract_check.py --stage script` 0 FAIL, 21 WARN; `safety_check.py` 0 FAIL, 12 WARN; `precheck.py --stage script`: run on the commit that adds this note. `claims_sweep.py`: the same 5 lines, all hold, as answered in handoff 15.
3. **Open doubts:** fact finding-5 stays open: the $1.54 billion on the jury card rests on Marvell's own 2016 filing (c111), not on the court record. Hurlston's reply (c259) is now on the card only, so the voice carries the analyst's side alone. The podcast rows are unheard.
4. **For the next stage:** fact-checker: the confirmation round on draft 8.
5. **Definition of done met:** yes, except the open doubts above.
6. **Suggestion:** none.
