# Handoff: scriptwriter to fact-checker and cold-reviewer (18 Dec 2026, draft 3i)

1. **Done:** draft 3i = draft 3h plus one spoken sentence in chapter 4, right after "What made the difference was the AI business.": "Its sales come from advertising on X, and from subscriptions, data deals and access to its Grok AI models." (c132, 424B4 MD&A "Revenue - AI"; added to the chapter 4 Sources line with the quoted words). Title line and draft line say 3i; header ledger range c01-c132. Nothing else changed. Copy: drafts/script_draft3i.md.
2. **Checks run:** contract_check --stage script: 0 FAIL, 10 WARN; new ones are LEDGER-CHANGED (fact-checker re-opens c132) and NAMES "Grok" (audits/2026-12-18_scriptwriter_contract_check_draft3i.txt). ai_tells: exit 0, SAME FACT TWICE and KNOWN-WRONG empty (audits/2026-12-18_scriptwriter_ai_tells_draft3i.txt). say.py --check: exit 0; differs from 3h only in the label, ledger range and the new sentence (audits/2026-12-18_scriptwriter_say_check_draft3i.txt). fact_diff 3h -> 3i: 0 gone, 1 new (name "Grok AI", intended), chapter 4 Sources line edited to add c132 (intended); the 2 Sources WARNs are the old change-log lines (audits/2026-12-18_scriptwriter_fact_diff_draft3h_to_draft3i.txt).
3. **Open doubts:** c132 describes 2025 (prospectus); chapter 4 sits in 2025, so the tense fits. "Grok" has not been voiced before: voice a test line or add a respelling before the voice stage. c132 has an empty `says` list (claims.yaml is the source-researcher's).
4. **For the next stage:** fact-checker checks c132 against the new sentence; cold-reviewer scores draft 3i.
5. **Definition of done met:** yes (at length, linters clean, changes listed here).
6. **Suggestion:** none.

Boxes for the showrunner (evidence): script draft 3i written (script.md, drafts/script_draft3i.md); linters clean (the four audits above).
