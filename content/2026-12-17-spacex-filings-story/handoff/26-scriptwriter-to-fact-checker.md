# Handoff: scriptwriter to fact-checker (18 Dec 2026, draft 3o, fact review of draft 3n)

1. **Done:** draft 3o = draft 3n + the 1 REAL finding of audits/2026-12-18_fact_review_draft3n.md, one phrase; no new fact. Ch. 5: "renting computing power to AI firms such as Anthropic" -> "renting computing power to other companies, such as the AI firm Anthropic" (filings: "third-party customers", only Anthropic named; c140, c141). Sources line and Changes updated; title and draft lines say 3o; copy drafts/script_draft3o.md.
2. **Checks run:** contract_check --stage script, ledger as is: 2 FAIL, c140 and c141's old says (audits/2026-12-18_scriptwriter_contract_check_draft3o_ledger_as_is.txt); with drafts/says_proposed_draft3o.yaml applied to a temp copy: 0 FAIL, 42 WARN (..._draft3o_with_proposed_says.txt). ai_tells exit 0, SAME FACT TWICE and KNOWN-WRONG empty (..._ai_tells_draft3o.txt). say.py --check exit 0 (..._say_check_draft3o.txt). fact_diff 3n -> 3o: 0 gone, 0 new; only Sources / Changes lines changed (..._fact_diff_draft3n_to_draft3o.txt).
3. **Open doubts:** c141's says also held "AI firms such as Anthropic", so the proposal covers c140 and c141 (c141 -> "the AI firm Anthropic").
4. **For the next stage:** source-researcher applies drafts/says_proposed_draft3o.yaml and pushes; fact-checker re-checks the one ch. 5 line against c140, c141.
5. **Definition of done met:** yes once (3) is applied; linters clean; changes listed here and in script.md Changes.
6. **Suggestion:** i083 (contract_check --says FILE).

Boxes for the showrunner (evidence): script draft 3o written (script.md, drafts/script_draft3o.md); linters run (the five audits above).
