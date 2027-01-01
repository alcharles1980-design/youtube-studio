# 74: art-director -> showrunner (1 Jan 2027, opening v11 and portrait round 3)

1. **Done:** opening v11 filmed with the no-face scene (an_p03_14) and the five review fixes; previews/opening-v11-phone.mp4 and -hook.mp4. Portrait round 3: WORK/portraits/dario_round3_sheet.jpg (dario_d1..d4, also Hugging Face previews/portraits_round3); sheet words now "a man of forty-three". New: graphics.yaml `cut_in` (a hard cut on the quote's second picture, so it counts as a change).
2. **Checks run:** opening check PASS (46.9 changes a minute, longest still 3.2 s, -16.1 LUFS, 11 holds, tail 1.05 s), pre_albert --opening PASS (both files), legibility 0 FAIL 2 WARN, numbers, card sources, shot_kind, near_copy PASS. portraits.py check FAIL: five body portraits (an_p15_01, p18_02, p24_01, p46_02, p51_03) still carry old words.
3. **Open doubts:** round 3 not compared with the photos (no browser here), so no `look` recorded; by eye all four still read under 43, ruddy and alike. Film not heard by me.
4. **For the next stage:** compare the round 3 sheet. If one passes: swap into an_p03_04 for the full film (as handoff 73, --round 3) and undo noface.py's two edits; if none: NO FACE, and the five body portraits need no-face pictures too. A fresh picture review of v11.
5. **Definition of done met:** opening yes; portrait no (the choice is the coordinator's). Spend about $0.08 of $0.15.
6. **Suggestion:** NEW: cloud_render's "still running" exit let a join take a partial film (ffmpeg concat returns 0 on a missing chunk); the join should check every chunk exists.
