# Handoff 63: scriptwriter to cold reviewer and fact-checker (SpaceX v5, script draft 5b, 28 Dec 2026)

1. **Done:** script.md is draft 5b (copy: drafts/script_draft5b.md); claims.yaml has the new wordings and five new rows (c194 to c198, sources already saved); voice/v5_direction.json and takeaways.md updated; changes from 5a in drafts/changes_draft5b_paragraphs.md, source lines in drafts/changes_log.md.
2. **Checks run:** contract_check --stage script, note_screen, quote_ground, fix_quotes and ai_tells on this draft: audits/2026-12-28_scriptwriter_checks_draft5b.txt. Length estimate 15:48 (v4's measured speaking rate, 14.2 letters a second, plus the marked paces and pauses).
3. **Open doubts:** Not done: no fresh review of 5b. voice/lines.json still holds the old text; the voice step rebuilds it with prep_lines.py.
4. **For the next stage:** For the art-director (V5_LOOK.md was written for the older words): p35 is now 4.6 years of sales; p38 speaks 2.6 times and 75 percent, no list of businesses; p45 speaks 27.1 billion only; p48 no longer speaks the 60 satellites; p49 adds a Musk quote and no longer speaks 0.6 gigawatts; p56 has two questions, not three doors.
5. **Definition of done met:** draft 5b: written and checked, not reviewed when this was written. Boxes to tick (evidence in line 2): status.md section 3, script written, ai_tells lists empty, contract_check 0 FAIL, fact_diff read. Leave the review boxes open.
6. **Suggestion:** NEW: ai_tells.py should flag a spoken paragraph of more than 120 words (p49 was 169 and stopped the reviewer).
