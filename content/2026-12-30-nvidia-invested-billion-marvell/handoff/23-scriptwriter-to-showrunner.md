# 23 scriptwriter -> showrunner (then fact-checker) (31 Dec 2026)
1. **Done:** two non-spoken places in `script.md` follow ledger row c111 as corrected: line 21 (picture note, "we hold no court record" replaced) and line 104 (Sources, now the court's judgment on the jury verdict and its quote). Still draft 9: noted in `drafts/changes_log.md`; `drafts/script_draft9.md` stays the text round 6 read.
2. **Checks run:** `precheck.py --stage script` PASS, 0 FAIL of 6. Spoken sha 8eccbdf35dae before and after; `fact_diff.py`: 0 facts gone, 0 new, one Sources line changed. `note_screen.py` 0 FAIL.
3. **Open doubts:** line 21's on-screen source line names only the 2016 Form 8-K, the 10-K and our sum; c111 now rests on the court's judgment. It is card text, so not touched. `outline.md` line 99 still says "we hold no court record" (story-editor's file).
4. **For the next stage:** `review.py status` after the change: fact review stale (script and ledger changed: c111, c315), viewer test stale (script changed), cold review current-spoken but 84, not a pass.
5. **Definition of done met:** yes for the two places.
6. **Suggestion:** none.
