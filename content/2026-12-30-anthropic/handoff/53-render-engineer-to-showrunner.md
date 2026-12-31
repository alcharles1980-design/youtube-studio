# 53: render-engineer -> showrunner (31 Dec 2026, opening v4 filmed)

1. **Done:** opening test v4 filmed on Hugging Face from 73bad11b: `WORK/anthropic/opening-test-v4.mp4` and `opening-test-phone-v4.mp4` (69.8 s); v1 to v3 kept. Actual $0.0046, worst case $0.18. Nothing uploaded or sent; not in media.json.
2. **Checks run:** `audits/2026-12-31_opening_v4_checks.md`: pace PASS (37.8 a minute, longest still 3.8 s); -16.2 LUFS PASS; number holds 7 of 7; text fit 0 FAIL; no text under 1.0 s. pre_albert FAIL (`audits/2026-12-31_pre_albert_opening.md`).
3. **Open doubts:** fact review r16's screen sha is not the current screens (SCREEN-CHANGED); headline and tag repeat at 25 s; closing card has no closing quote mark.
4. **For the next stage:** fact stamp for the two changed screens; fresh viewer test on the current script; fresh opening review; upload and list the file in media.json; rerun pre_albert. The merge is the main chat's (`bash scripts/ship.sh`).
5. **Definition of done met:** no: pre_albert FAILs and the fresh opening review is not run.
6. **Suggestion:** NEW: move the by-hand text visibility measure into opening_check.
