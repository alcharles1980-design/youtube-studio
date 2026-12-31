# 58: render-engineer -> showrunner (31 Dec 2026, opening v6 filmed)

1. **Done:** opening test v6 filmed on Hugging Face from 988ff3d4: `WORK/anthropic/opening-test-v6.mp4` and `opening-test-phone-v6.mp4` (69.8 s); v1 to v5 kept. Actual $0.0050, worst case $0.18. Nothing uploaded or sent; not in media.json.
2. **Checks run:** `audits/2026-12-31_opening_v6_checks.md`: pace PASS (33.5 a minute, longest still 3.8 s); -16.2 LUFS PASS; number holds 9 of 9; text fit 0 FAIL; review 3's 8 REAL gone on the frames. pre_albert FAIL (VIEWER-TEST, MEDIA, STATE). contract_check --stage render 13 FAIL (body not built).
3. **Open doubts:** closing quote fully lit 0.8 s only; "A TRILLION" lacks "$"; blurred tree still recognisable 5.5 to 7.5 s; empty ring for an instant at 32.4 s.
4. **For the next stage:** fresh viewer test on the current script; fresh opening review; upload and list the file in media.json; rerun pre_albert. The merge is the main chat's (`bash scripts/ship.sh`).
5. **Definition of done met:** no: pre_albert FAILs and the fresh opening review is not run.
6. **Suggestion:** NEW: a cloud path for `render_video.py --opening` (hook film), so the copy-and-join steps are not done by hand.
