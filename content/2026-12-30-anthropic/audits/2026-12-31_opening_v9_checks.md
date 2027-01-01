# Opening test v9: checks on the film (render-engineer, render-anth-v9, 31 Dec 2026)

Film: WORK/anthropic/opening-test-v9.mp4 (sha256 b5d374aeff876ec9, 70.30 s, 2109 frames, 1920x1080, 30 fps), phone copy opening-test-phone-v9.mp4 (sha256 7c8c2718af7f6b13), contact sheet opening-test-contact-v9.jpg. Same bytes as opening-test.mp4. v8 kept beside it; v1 and v8 are on the private dataset; v2 to v7 were never stored there and are not on this machine.
Stored on the private dataset and listed in media.json: previews/opening-v9-hook.mp4, previews/opening-v9-phone.mp4. Nothing sent or published.
Plan: commit 07f7b179. Voice: voice/hook_mix.wav sha256 f56fcdc454ded5e3, unchanged (69.78 s), padded with silence to the picture's 70.30 s; the picture was not cut.
Filmed on Hugging Face only: run anthropic-film-20270101T035625-711f95 (date in UTC), 6 jobs, cpu-upgrade, timeout 1800 s each; worst case $0.18, actual $0.0066. No frame filmed locally.

| Check | Number | Result |
|---|---|---|
| pace_check --opening (inside opening_check) | 45 changes, 38.4 a minute (25+) | PASS |
| Longest still | 3.90 s, 66.4 s to the end (limit 4; the tool samples every 0.2 s); next 3.8 s from 32.4 and 59.4 s | PASS, 0.1 s margin |
| Loudness | -16.2 LUFS (-16 +/- 1), peak -1.3 dBFS | PASS |
| Number holds | 10 declared, all 2.5 s+ (typed by hand: whether they are the right stretches NOT JUDGED) | PASS |
| Text fit, hook page | 50 steps, 312 text boxes | 0 FAIL |
| plan_holds | no body narration yet | SKIP |
| seam_stills; scene_similarity --embed | body stage | not run |
| pre_albert --opening | VIEWER-TEST (read an older script); STATE (state files stale after the review save; state.py write is the main chat's) | FAIL |
| contract_check --stage render | 14 FAIL: 13 body stage, 1 OCR-PICTURES (no English dictionary here); SCREEN-CHANGED is gone (fact review round 22 PASS, a91c3e74) | FAIL |

Fully lit, measured on every frame (92%+ of the text's bright pixels match the fully shown frame):
| Text | From, to | Seconds |
|---|---|---|
| Three years of sales | 10.03 to 12.50 | 2.47 (v8: 1.47) |
| "PROMISED SPENDING" tag | 15.60 to 17.20 | 1.60 |
| "ABOUT $900BN / promised spending" | 17.67 to 20.37 | 2.70 |
| "MONEY GOES IN" | 22.63 to 24.57 | 1.93 (v8: 1.57) |
| 26% and its line | 32.73 to 36.07 | 3.33 |
| Three share-sale dates | 39.57 to 42.23 | 2.67 |
| "A TRILLION DOLLARS A YEAR OF COMPUTERS" | 47.77 to 50.37 | 2.60 |
| Warning quotation | 56.30 to 63.20 | 6.90 |
| Closing quotation | 66.33 to the end | 3.97 |

## Looked at (every 0.5 s of the whole film; every 0.25 s at 9.5-20.25, 22-25.25, 47-50.25 and 66 s to the end; four full stills)
v8's faults:
- Drawn slot picture: GONE. A realistic stack of notes in a brass slot; no lettering, no hands.
- Empty ground at 12.6 s: GONE. List and chart cross-fade at 12.5 s.
- Three-year list: readable, source line on the screen.
- $900bn said four ways: now one figure and one wording.
- Abrupt ending: better. The film ends 0.85 s after "lot." (69.455 s) on the unchanged card, in silence, no fade.

REAL: none seen. This is the render-engineer's reading, not the fresh opening review.

## Doubts, strictest first (nothing changed)
1. 15.6 to 20.4 s, "promised spending" twice in a row. It reads as a repeat: headline "NOW, THE SPENDING", tag "PROMISED SPENDING", then the same two words under the figure. The first screen adds only the word "promised" and the viewer waits 2 s for the number. Correct and not confusing, so I call it cosmetic; a strict reviewer may not.
2. 15.6 to 17.2 s, same screen: the picture is a blank white sheet in a brass slot, the nearest thing left to a placeholder. Reviews 1 to 5 did not flag it.
3. 22.6 to 24.6 s, new notes picture: the stack is wider and much thicker than the slot, covers its lower edge and overlaps the right frame, so it seems to hang in front rather than go in; the tag covers the frame's top left corner. Cosmetic.
4. 47.8 to 50.4 s: "trillion-dollar" in the headline and "a trillion dollars" in the tag on one screen, and again on the chart at 53 s. Cosmetic.
5. 20.4 to 20.8 s: about 0.4 s with only the headline over the blurred counter as it dissolves to the servers. Cosmetic.
6. 27.0 to 29.3 s: both envelopes touch or run past the frame's edges. Cosmetic.
Standing, from review 5 or v8: "$41m" then "$41M"; "$800BN" up about 1 s before it is said; three unlabelled doors; trailers with no computers at 66 s; headphones in two pictures; background dissolve behind the warning quotation at 59.4 s; small source lines.
Sound measured, not listened to.
