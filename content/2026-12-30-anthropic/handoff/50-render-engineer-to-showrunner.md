# 50: render-engineer -> showrunner (31 Dec 2026, opening v3 filmed)

1. **Done:** opening test v3 filmed on Hugging Face from commit 815dad84: `WORK/anthropic/opening-test-v3.mp4` and `opening-test-phone-v3.mp4` (69.8 s); v1, v2 kept. Actual $0.0057, worst case $0.18. Nothing uploaded or sent; not in media.json.
2. **Checks run:** `audits/2026-12-31_opening_v3_checks.md`: pace PASS (37.0 a minute, longest still 3.8 s); loudness -16.2 LUFS PASS; number holds 8 of 8 PASS; text fit 0 FAIL; NASA line 2.23 s, name card 2.13 s. pre_albert FAIL: VIEWER-TEST, MEDIA (`audits/2026-12-31_pre_albert_opening.md`).
3. **Open doubts:** the last words of the two quote cards are fully lit only 0.6 to 0.67 s; the closing one ends with the film.
4. **For the next stage:** fresh viewer test on the current script; fresh opening review; upload and list this file in media.json; rerun `pre_albert.py --opening WORK/anthropic/opening-test.mp4`. The merge is the main chat's (`bash scripts/ship.sh`).
5. **Definition of done met:** no: pre_albert FAILs and the fresh opening review is not run.
6. **Suggestion:** NEW: opening_check should measure each text's fully-visible time on the film (done by hand this run).
