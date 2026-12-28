# Handoff 62: scriptwriter to showrunner (SpaceX v5, script draft 5a, 27 Dec 2026)

1. Done: script.md is draft 5a (copy: drafts/script_draft5a.md); claims.yaml has the new wordings and six new rows (c188 to c193, all from sources already saved); takeaways.md; voice/v5_direction.json (tone, pace and pauses for each paragraph and sentence); every change in drafts/changes_draft5a_paragraphs.md, its source line in drafts/changes_log.md.
2. Checks: contract_check --stage script, note_screen, quote_ground, fix_quotes and ai_tells run on this draft; saved in audits/2026-12-27_scriptwriter_checks_draft5a.txt.
3. Not done: no fresh cold, viewer or fact review of this draft (the fact review r18 read draft 3za). voice/lines.json and the joined-line files still hold 3za: the voice step rebuilds them. v5_direction.json is keyed by p and s, which match the new lines.json once prep_lines.py has run.
4. Watch: p0 to p9 are word for word as before, so the voice sample stays valid. The fallback screens in visuals/spec.py still hold the old quote cards of p8, p15, p47 and p49; v5's new pictures replace them (code, not touched here).
5. Boxes to tick (evidence in line 2): status.md section 3, script written, ai_tells lists empty, contract_check 0 FAIL, fact_diff read; section 6, PILOT_LESSONS 83 (picture notes match the screens). Leave the review boxes open.
6. Suggestion: NEW: contract_check should warn when "within N years" stands after a different start date than the one in the row's quote (p23 said three years from 2020; the source counts from 2019).
