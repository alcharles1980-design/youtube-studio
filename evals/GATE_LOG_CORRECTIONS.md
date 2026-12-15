# Corrections made to evals/gate_log.csv on 14 Dec 2026 (setup review; fix B)

Review 07 (finding 7 and section 5) and review 03 (finding 12) found rows that misstated the audits. The rows were corrected in place; this file keeps what they said before. The per-review rows (kind, draft, round ...) were added from the audit files; `rounds` stays empty on them so no old figure moves.

- line 3: note: was "ledger 248 rows, 82% primary, 0 FAIL; three standout rows traced to kept documents; four follow-up requests for rows the outline needed" -> now "ledger 210 rows at the gate, 82% primary (status.md section 2), later 264 and 271 rows (83%); 0 FAIL; three standout rows traced to kept documents; four follow-up requests for rows the outline needed"
- line 5: rounds: was "6" -> now "9"; note: was "drafts 1-5b; cold scores 80, 83, 83 then 86 on draft 5 (audits/scorecard-round1..3, scorecard-draft5)" -> now "drafts 1, 2, 3, 4, 4b, 5, 5b, 5c, 5d (nine; the fact_diff files draft2..5d show each step); cold scores 80, 83, 83, 86, 86, 86, 87; the first six drafts' own checks passed and the reviews still found "
- line 6: rounds: was "4" -> now "7"; note: was "three rounds 80/83/83 missed the 85 mark; draft 5 scored 86 facts PASS (viewer test PASS on 4b, due again on 5b)" -> now "seven scored cold reviews (audits/scorecard-round1..3 80/83/83, scorecard-draft5 86, draft5b 86, draft5c 86, draft5d 87): the 85 mark was first reached at draft 5; the rule 'at most 3 rounds, then Alb"
- line 8: rounds: was "6" -> now "9"; note: was "fact reviews of drafts 1-5b: REAL 6, 2, 1, 0, 1, 0; final 5b Facts OK; draft 5 REAL was a showrunner edit widening a source (PILOT_LESSONS 66)" -> now "nine fact reviews: draft1 Fix first (6 REAL), 2 Fix first (2), 3 Fix first (1), 4 OK (0), 5 Fix first (1), 5b OK (0) then 5b round 2 FAIL (1: line 59 and its screen card; the 5b review had covered cha"
- line 13: rounds: was "3" -> now "4"; note: was "opening tests v1-v3 sent to Albert; v2 failed pace_check (3 changes in 25 s) only after he saw it" -> now "opening tests v1-v4 sent to Albert (status.md: v4 is waiting on his yes); audits/ holds a file for v1 only; v2 failed pace_check only after he saw it; v3 passed pace_check (41 changes in 25 s) and he "
- line 14: section: was "8. Opening test" -> now "4b. Opening test"; note: was "opening v2: too less, too slow, not captivating; pace counted on the plan, not the render (P26; PILOT_LESSONS 62, 63)" -> now "opening v2: too less, too slow, not captivating; pace counted on the plan, not the render (P26; PILOT_LESSONS 62, 63); repeat-of: PL 23 (monotone, slow opening)"
- line 13: section: was "8. Opening test" -> now "4b. Opening test"
- line 15: section: was "6. Pictures" -> now "4b. Opening test"; note: was "opening v3: at 7-11 s the animation too fast to process (P27; PILOT_LESSONS 64); logo request recorded in status.md" -> now "opening v3: at 7-11 s the animation too fast to process (P27; PILOT_LESSONS 64); logo request recorded in status.md"
- line 12: note: was "opening v1: sentences spoken, not joined up (V13; PILOT_LESSONS 61)" -> now "opening v1: sentences spoken, not joined up (V13; PILOT_LESSONS 61); repeat-of: PL 24 (the first punchy fix sounded pasted)"

Not corrected, listed for the record: the sweep row (38 REAL, charged to cold-reviewer) reads correctly in the audit; review 03 finding 13 suggests splitting "escaped from" and "missed by" columns, which a later change can add.
Opening tests v2-v4 have no audit file of their own: the rows rest on status.md section 8 and 4b.

## 15 Dec 2026 (round 2, builder Bb; contract C5)

The header gained ONE new last column, `report_sha256`. Readers go by column name, so a file without it still reads. No old figure moved (rounds, first_pass, escaped
and found_by are unchanged on every row). Rows changed, with the reason; line numbers are lines of the file:
- lines 7 (sweep row): `report` was empty, now `audits/2026-12-14_sweep_documentary.md` (the file the note already named), and its hash was taken.
- lines 24-47 (the 24 per-round rows: seven scorecards, nine fact reviews, four viewer tests, four pictures reviews): `report_sha256` = the sha256 of that audit file as it is in this
  work copy, and the note ends "hash taken 15 Dec 2026" (the files were saved by the showrunner on 14 Dec, before the hash existed; the hash proves only that the file has
  not changed since 15 Dec). Checked against the files: the seven scored cold rounds are 80, 83, 83, 86, 86, 86, 87 (round 3's "10 REAL" is "9-10" in its file, as its note says);
  the fact, viewer and pictures verdicts and REAL counts match the first lines of their files.
- lines 2-22 (the 21 hand-written summary rows): the note gained a bracket saying what the row rests on: "no saved file ..." (status.md, the retro, git log, or reports
  that were never saved: the outline reads and the tool reviews) or "summary row: the per-round rows below carry the saved reports". `report_sha256` stays empty on them
  and they never count as evidence of a review. The tool-review rows, the builder row and every Albert-note row rest on no saved file.
No row was deleted or reordered.
