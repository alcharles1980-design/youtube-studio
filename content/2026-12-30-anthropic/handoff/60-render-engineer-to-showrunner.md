# 60: render-engineer -> showrunner (31 Dec 2026, opening v7 filmed)

1. **Done:** opening test v7 filmed on Hugging Face from aa27c636: `WORK/anthropic/opening-test-v7.mp4` and `opening-test-phone-v7.mp4` (69.8 s); v1 to v6 kept. Actual $0.0059, worst case $0.18. Nothing uploaded or sent; not in media.json.
2. **Checks run:** `audits/2026-12-31_opening_v7_checks.md`: pace PASS (31.0 a minute, longest still 3.8 s); -16.2 LUFS PASS; number holds 9 of 9; text fit 0 FAIL; quote cards fully lit 6.83 s and 3.37 s; review 4's 3 REAL gone on the frames. pre_albert FAIL (VIEWER-TEST, MEDIA, STATE). contract_check --stage render 13 FAIL (body not built). Boxes to tick: none (the opening review is not run).
3. **Open doubts:** film ends 0.31 s after "lot." (review 4 suggested 1.5 s); one picture dissolve still inside the warning quote (59.27 to 59.63 s).
4. **For the next stage:** fresh viewer test on the current script; fresh opening review; upload and list the file in media.json; rerun pre_albert. The merge is the main chat's (`bash scripts/ship.sh`).
5. **Definition of done met:** no: pre_albert FAILs and the fresh opening review is not run.
6. **Suggestion:** NEW: a cloud path for `render_video.py --opening` (hook film), so the copy, cloud run and join are not done by hand.
