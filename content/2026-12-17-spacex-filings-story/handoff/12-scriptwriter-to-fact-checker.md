# Handoff: scriptwriter to fact-checker (18 Dec 2026, script draft 3e)

1. **Done:** draft 3e (sha256 edbf5fb02b20; copy at drafts/script_draft3e.md) fixes the 3 REAL findings of audits/2026-12-18_fact_review_draft3d.md, smallest edits, no fact changed: ch. 2 "a different kind of first" -> "a different kind of success" (finding 1; no "first" claimed, so no new row; c16 unchanged); ch. 6 card "STARSHIP V3 (PLAN): DESIGNED FOR 100 TONNES TO ORBIT, FULLY REUSABLE" (finding 3, c88); ch. 7 card "AI: FIRST QUARTERLY OPERATING PROFIT IN ITS PUBLISHED FIGURES, +$431M" (finding 2, c57). Title and draft lines say 3e; Changes entry dated.
2. **Checks run** (audits/2026-12-18_scriptwriter_*_draft3e.txt): contract_check --stage script 0 FAIL, 9 WARN (real ledger; no says change needed); ai_tells KNOWN-WRONG, SAME FACT TWICE, MONTH WITHOUT A YEAR, TIME RUNS BACKWARDS all empty; say.py --check exit 0; fact_diff HEAD -> 3e: 1 "first" gone (the ch. 2 word; the tool prints the hook sentence as context, which is unchanged), 0 new, no cards left behind.
3. **Open doubts:** cosmetic findings 4-7 and safe-but-noted 8-11 not taken (scope: REAL only). No proposed claims row (drafts/claims_proposed_draft3e.yaml not needed).
4. **For the next stage:** a fresh confirmation fact round on this sha.
5. **Definition of done met:** yes.
6. **Suggestion:** none (the fact-checker's NEW/N20 card-text check covers it).

Boxes for the showrunner (evidence): script fixes for fact round 2 -> this note and audits/2026-12-18_scriptwriter_*_draft3e.txt.
