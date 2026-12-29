Area: SpaceX v6 late changes (page label rule, upload sheet, ending)
REAL findings: 0
Reviewed: 6428e39ece9b40db42936b8fb4108319a39a2f12 (change = 496f1abd..6428e39e, the files above)

| id | label | finding | proof |
|---|---|---|---|
| 1 | safe-but-noted | These guards work, but the two v5 test files pass with them switched off: "last picture" (not any), hook page excluded, `block()` passing tail and line, end-screen start time, quote hold. Portraits excused like illustrations is also untested. | 13 mutations at 9fae8af6: 6 caught, 7 passed. |
| 2 | safe-but-noted | `ai_facts` treats any `end: line` as the AI notice. A labelled film ending "Thanks for watching." would get a wrong sentence. The answer stays "Yes". | Reproduced by direct call. No current film does this. |
| 3 | safe-but-noted | P32 reads the line's words, not its times. | Line set to t0=t1=0: still passes. The builder gives it real times. |
| 4 | cosmetic | QUOTE_AFTER comment promises 1.2 s after the word ends; the code knows only the word's start. | Read only. All 10 quotes hold at least 2.0 s after the last word lights. |
| 5 (new) | safe-but-noted | No test covers `block()` adding the small pictures. | Removed the addition: test_v5_scene_tools and test_pipeline_round2 still pass. Counting repeats is caught. |
| 6 (new) | safe-but-noted | `small_pictures` counts every `payer_pictures` row, even one no chart draws. | Read only. Not an issue here: both added rows are drawn. |

**New change: the counts are right.** SCENES.yaml has 271 different pictures: 194 illustrations, 8 portraits, 69 photos. Of six `payer_pictures`, four are already among them and are not counted again. Two are new:
- Founder: v5_p6e_musk_painting.jpg, PAINTED PORTRAIT
- Private investors: v5p_p07_01.jpg, ILLUSTRATION

That gives 195, 9 and 69. The UPLOAD.md block matches a fresh `block()`.

**Films without such charts:** Buffett and Nvidia add nothing and their sheets still build. A missing or empty graphics.yaml, or an empty `payer_pictures:`, gives an empty list.

**Carried over from 9fae8af6** (scene_plan.py and the film's visuals are unchanged since). I built hook and body with the v6 voice files:
- `page_faults`: 0 faults, 271 of 271 pictures.
- End line removed or moved to a middle picture: fails. Portrait labels removed: fails on all 8 pictures.
- Last word 17:09, end line 17:11, film end 17:17: all agree with the sheet.

Tests rerun at 6428e39e: test_v5_scene_tools, test_v5_builder, test_pipeline_round2 and test_scene_limits (65 passed) all pass. Not run: tests/check_repo.py. Not checked: rendered video frames.

The merge branch is now at 32b0aba7, one or more commits past this one; I did not review those. My copy is removed.

Verdict: PASS
