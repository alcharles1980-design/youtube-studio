# 64: render-engineer -> showrunner (31 Dec 2026, opening v9 filmed)

1. **Done:** opening test v9 filmed on Hugging Face from 07f7b179: `WORK/anthropic/opening-test-v9.mp4` and `opening-test-phone-v9.mp4` (70.30 s; voice padded with silence, picture not cut). Actual $0.0066, worst case $0.18. Stored on the private dataset and listed in media.json (`previews/opening-v9-hook.mp4`, `previews/opening-v9-phone.mp4`). Nothing sent.
2. **Checks run:** `audits/2026-12-31_opening_v9_checks.md`: pace PASS (38.4 a minute, longest still 3.90 s, limit 4); -16.2 LUFS PASS; number holds 10 of 10; text fit 0 FAIL; v8's faults gone on the frames; no REAL seen. pre_albert FAIL (VIEWER-TEST, STATE). contract_check --stage render 14 FAIL (body not built; no dictionary here). Boxes to tick: none.
3. **Open doubts:** "promised spending" stands on two screens in a row (15.6 to 20.4 s) and reads as a repeat; the first of them shows a blank sheet of paper; the notes look too thick for their slot (22.6 to 24.6 s). All judged cosmetic.
4. **For the next stage:** opening review 6 on v9; fresh viewer test on the current script; `python3 scripts/state.py write`; then pre_albert on `WORK/anthropic/opening-test.mp4` (the inputs record belongs to that name). The merge is the main chat's (`bash scripts/ship.sh`).
5. **Definition of done met:** no: pre_albert FAILs and the fresh opening review is not run.
6. **Suggestion:** NEW: a check that lists the same two words or more on two screens in a row, before filming.
