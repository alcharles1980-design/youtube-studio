# 42: art-director -> showrunner (1 Jan 2027): Marvell opening film v1
1. **Done:** opening filmed on Hugging Face (58.8 s), `WORK/mv/opening-test.mp4` and `opening-test-phone.mp4`, listed as `previews/opening-v1-hook.mp4` and `opening-v1-phone.mp4`. No card wording changed: the photograph behind the two bars and behind the report lines comes sharp mid-picture, h03.0's card cue moved to "would Nvidia", and a card now waits for the one before to fade. Nothing sent.
2. **Checks run:** `audits/2027-01-01_opening_v1_checks.md`; `pre_albert --opening` PASS, film and phone copy (`audits/2027-01-01_pre_albert_opening.md`).
3. **Open doubts:** nobody has heard it; 0.31 s tail after the last word; the chart screen reads fast (22 words in 5.2 s).
4. **For the next stage:** the fact round on the screens if due, then `python3 scripts/review.py launch opening content/2026-12-30-nvidia-invested-billion-marvell --cut WORK/mv/opening-test.mp4`.
5. **Definition of done met:** film and its checks yes; the opening review and the listen are still to run.
Later the same day, v2: eight opening pictures replaced for relevance (audit, section v2); listed as `previews/opening-v2-*.mp4`.
6. **Suggestion:** NEW: `render_video.py --opening` needs a cloud path (copy, cloud run and join are done by hand on two videos now).
