# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026), script draft 8

1. **Done:** `script.md` is draft 8 (copy: `drafts/script_draft8.md`), 2,728 words. Only handoff 14's three points changed, with their Sources entries. Says: `drafts/says_proposed_draft8.yaml` (c295 only). `drafts/changes_log.md` has the source line. `claims.yaml` untouched; line numbers as in draft 7.

| Line | Before | After |
|---|---|---|
| 67, card (c188) | ORACLE SAYS IT IS FULLY FUNDED UNTIL MAY 2030, NOT COUNTING THE REFINANCING OF OLD DEBT | ORACLE SAYS ITS "INVESTMENT CYCLE", THE YEARS TO MAY 2027 THROUGH MAY 2030, IS FULLY FUNDED, NOT COUNTING THE REFINANCING OF OLD DEBT; tag ORACLE'S CLAIM, 14 DECEMBER 2026 |
| 68, card (c287) | ... FOR CUSTOMERS BASED IN "DESIGNATED LOCATIONS"; tag THE WORDS OF ORACLE'S REPORT | A US RULE OF NOVEMBER 2026 RESTRICTS SOME ADVANCED COMPUTING SERVICES FOR CUSTOMERS WITH THEIR HEAD OFFICE, OR THEIR TOP PARENT COMPANY'S, IN "DESIGNATED LOCATIONS"; tag ORACLE'S REPORT, 15 DECEMBER 2026 |
| 68, spoken (c295, was c143) | "Some orders left it as they turned into sales." | "Every quarter, Oracle says, part of that pile turns into sales." |

Line 75 (c221, c222) needed no change: its card is headed WHAT ORACLE SAYS COMES NEXT and tagged ORACLE'S PLANS AND FORECASTS, 28 OCTOBER AND 14 DECEMBER 2026.

2. **Checks run:** `precheck.py --stage script`: PASS, 6 of 6; contract script 0 FAIL now, and 0 FAIL on a check copy with the says of c295 applied (copy deleted). `fix_quotes`: PASS, 25 changed sentences since the reviewed draft 6. `fact_diff.py` against draft 7: only these changes. `ai_tells.py`: KNOWN-WRONG and SAME FACT TWICE empty. `claims_sweep.py`: 12 sentences, as in handoffs 13 and 14. `say.py --check` read. `note_screen.py`: no pictures yet.
3. **Open doubts:** (a) "part of" where Oracle's finance chief said "a lot of our RPO": the weaker word, so that it does not jar with "only about 15 percent" within twelve months at line 58. (b) The spoken "customers based in certain places" stands, as handoff 14 allows; the card now carries the full reach of the rule.
4. **For the next stage:** apply the says of c295 and set its used_in to script. The outline still says "promise" and `metadata.json` still holds the unsupported title (handoff 12).
5. **Definition of done met:** yes for the draft; c295's says is still to be applied.
6. **Suggestion:** none.

Boxes for the showrunner: PILOT_LESSONS 95, the Sources entries of the changed lines are updated (draft 8).
