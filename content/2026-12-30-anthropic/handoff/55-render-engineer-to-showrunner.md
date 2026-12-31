# 55: render-engineer -> showrunner (31 Dec 2026, opening v5 filmed)

1. **Done:** opening test v5 filmed on Hugging Face from bc105788: `WORK/anthropic/opening-test-v5.mp4` and `opening-test-phone-v5.mp4` (69.8 s); v1 to v4 kept. Actual $0.0047, worst case $0.18. Nothing uploaded or sent; not in media.json.
2. **Checks run:** `audits/2026-12-31_opening_v5_checks.md`: pace PASS (38.7 a minute, longest still 3.8 s); -16.2 LUFS PASS; number holds 7 of 7; text fit 0 FAIL; no text under 1.0 s. pre_albert FAIL (VIEWER-TEST, MEDIA). contract_check --stage render 12 FAIL (body not built).
3. **Open doubts:** "?" placeholders (32.5 s clear); "More than ..." twice at 10.5 to 12 s; "But still buying" beside "would not buy that much" at 64 to 66 s; his quoted words start at 56 s, not in h04b.
4. **For the next stage:** fresh viewer test on the current script; fresh opening review; upload and list the file in media.json; rerun pre_albert. The merge is the main chat's (`bash scripts/ship.sh`).
5. **Definition of done met:** no: pre_albert FAILs and the fresh opening review is not run.
6. **Suggestion:** NEW: a cloud path for `render_video.py --opening` (hook film), so the copy-and-join steps are not done by hand.
