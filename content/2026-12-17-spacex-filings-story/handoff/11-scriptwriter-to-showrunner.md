# Handoff: scriptwriter to showrunner (18 Dec 2026, script draft 3d)

1. **Done:** draft 3d (sha256 f976f7f74b6b; copy at drafts/script_draft3d.md) fixes the 4 REAL findings of audits/2026-12-18_scorecard_draft3c.md (86, facts PASS) with one-line edits, no fact changed:
   - ch. 2 (M14): "Next came a different kind of first" -> "Before that, though, came a different kind of first" (2015 landing before the 2020 crew flights; c17's says kept);
   - ch. 5 (N10): "In late June it also sold bonds" -> "Later that month, it also sold bonds" (bonds 26 Jun, sale closed 15 Jun 2026; c45 note, c38);
   - ch. 7 (M13): open question now "which terms, beyond price, the two sides could not agree on" (c49 note), box text to match;
   - ch. 7 visual (P6b): name card "ELON MUSK, AT THE SHARE SALE (JUNE 2026)".
   Title line and draft line say 3d; the Changes entry is dated. Cosmetic findings 5-23 not taken.
2. **Checks run** (outputs in audits/*_draft3d*.txt):
   - ai_tells: MONTH WITHOUT A YEAR, TIME RUNS BACKWARDS, SAME FACT TWICE, KNOWN-WRONG all empty; CV 0.38, openers 0.60.
   - say.py --check: exit 0.
   - fact_diff 3c -> 3d: 2 mentions gone (one "June", one "Tesla"), 0 new: both intended.
   - contract_check on the ledger as is: 1 FAIL (c45's says still holds "In late June it also sold bonds"); on a scratch copy with drafts/says_proposed_draft3d.yaml applied: 0 FAIL, 10 WARN.
3. **Open doubts:** c45's says must be changed by the source-researcher (one row, drafts/says_proposed_draft3d.yaml) before contract_check is 0 FAIL on the real ledger. The Spoken sha changed: the showrunner decides whether the round-4 score stands or a confirming read is needed.
4. **For the next stage:** source-researcher applies the c45 says; then a fresh fact-checker on this sha.
5. **Definition of done met:** yes, once the c45 says is applied.
6. **Suggestion:** i083 (contract_check --says FILE, so the scriptwriter can show 0 FAIL without touching the ledger).

Boxes for the showrunner (evidence): script fixes for round 4 -> this note and audits/2026-12-18_scriptwriter_*_draft3d*.txt.
