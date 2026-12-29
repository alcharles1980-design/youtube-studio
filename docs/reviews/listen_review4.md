Area: listen-back of a finished narration as a cloud job, the shared clock and the test chooser
REAL findings: 1
Reviewed: dc1cc7e9ccf4169739474763d077d47cb2e71f16 (change = origin/main..dc1cc7e9)

| id | label | finding | proof |
|---|---|---|---|
| L9 | REAL | WHOLE_TREE still misses tests that scan all code or whole page folders (test_no_external_fonts, test_agents_untrusted, test_card_ownership, test_rules_kb, test_agents_tools, test_docs_order, test_docs_quotes), so this round's late GitHub red can recur. | Two throwaway commits: a Google Fonts link in scrap_check.py and a line removed from builder.md; both tests fail, neither is picked. |
| L10 | safe-but-noted | test_state_slug.py and test_review_structure.py are missed too. | Chooser run on a file of each kind. |
| L11 | safe-but-noted | clock.today() is right at all 3 places; the job is sent its date. | Clock faked either side of midnight. |

(Condensed by the main chat from the reviewer's report of 29 Dec 2026, 12:47 ET; the words of each finding are the reviewer's.)

Verdict: FIX FIRST
