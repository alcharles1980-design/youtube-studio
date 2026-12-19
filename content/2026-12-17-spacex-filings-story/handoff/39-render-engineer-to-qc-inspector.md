# Handoff: render-engineer to qc-inspector (19 Dec 2026, pictures review round 7, finding 2: blank notes)
1. **Done**: page_tmpl.html (line 78) draws a note only when its text is not blank (`String(text).trim()`); a blank note still replaces the earlier note, so it disappears. New tests/test_page_tmpl_blank_note.py; dated line added to pipeline/render/engine/README.md. Fixes pictures review round 7 finding 2.
2. **Checks run**: `python3 tests/test_page_tmpl_blank_note.py` FAILS on the old template (blank note drawn), passes on the new ("blank note test: all good"). No render, no pre-film.
3. **Open doubts**: none in the change. Only SpaceX uses blank notes (spec.py lines 201, 378); Buffett and NVIDIA have none. Buffett and NVIDIA chunks go stale too (template hash is in the chunk key), though their pictures do not change.
4. **For the next stage**: showrunner re-runs the pre-film (prefilm.py start) after this lands; P24 and P49 need re-shooting. Merge box is the showrunner's (ship.sh).
5. **Definition of done met**: yes for this fix; the render itself is not done.
6. **Suggestion**: none
