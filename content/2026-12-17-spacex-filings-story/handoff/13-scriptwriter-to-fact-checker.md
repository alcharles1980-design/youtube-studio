# Handoff: scriptwriter to fact-checker (18 Dec 2026, script draft 3f)

1. **Done:** draft 3f (sha256 d8d6ae71e31a; copy at drafts/script_draft3f.md) fixes the 1 REAL finding of audits/2026-12-18_fact_review_draft3e.md, smallest edit, no fact changed: ch. 7 card (line 76) "LOCK-UP: LAST RELEASE UNDER IT 8 DEC 2026" -> "180-DAY LOCK-UP: LAST RELEASE 8 DEC 2026" (c42 says 180-day; agrees with line 82, Musk's shares locked to 12 Jun 2027, c43). The Sources line for c42 is scoped the same way. Title and draft lines say 3f; Changes entry dated.
2. **Checks run** (audits/2026-12-18_scriptwriter_*_draft3f.txt, fact_diff_draft3e_to_draft3f.txt): contract_check --stage script 0 FAIL, 9 WARN (same as 3e); ai_tells KNOWN-WRONG, SAME FACT TWICE, MONTH WITHOUT A YEAR, TIME RUNS BACKWARDS all empty; say.py --check exit 0; fact_diff HEAD -> 3f: 0 gone, 0 new, only the Changes and c42 Sources lines changed, no cards left behind.
3. **Open doubts:** cosmetic findings 2-4 and safe-but-noted 5-10 not taken (scope: REAL only). Row c42's wording already says "180-day": no claims proposal needed (drafts/claims_proposed_draft3f.yaml not written).
4. **For the next stage:** a fresh confirmation fact round on this sha.
5. **Definition of done met:** yes.
6. **Suggestion:** none (the fact-checker's card scope-word suggestion in the round-3 report covers it).

Boxes for the showrunner (evidence): script fixes for fact round 3 -> this note and audits/2026-12-18_scriptwriter_*_draft3f.txt.
