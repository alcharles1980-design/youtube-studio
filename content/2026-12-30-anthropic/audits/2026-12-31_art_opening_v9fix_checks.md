# Opening fixes after v8, before opening review 6 (art-director, art-anth-v9, 31 Dec 2026)

## The five points
| # | Point | Result |
|---|---|---|
| 1 | 22.5-24.6 s flat cartoon (dr_p02_inflow) | DONE: new realistic picture an_p02_04, a thick stack of notes in a brass slot in a green door. 18 candidates on Z-Image-Turbo, all looked at; the one used had a portrait, "100" and garbled print on its top note, painted out as a plain note with ornament only (visuals/retouch.py). No lettering, no hands. "MONEY GOES IN" now stands from the picture's start (full about 2.1 s). |
| 2 | 12.6 s empty ground | DONE: the chart comes in already drawn as the list leaves (a soft cross-fade, no bare ground). |
| 3 | Three-year list | DONE: rows stand with their picture (about 10.2-12.5 s, about 2.3 s; was 1.47) and carry "Facts: Anthropic final prospectus (424B4), 18 Nov 2026." (c43-c45 are from it). Figures unchanged. |
| 4 | $900bn said four ways | DONE: one figure "About $900bn" with "promised spending" (c81: total promised spending). |
| 5 | Film ends 0.3 s after "lot." | DONE in the page, hook-only builds: hook_test_tail_s 0.55 (v5/graphics.yaml), so the test cut ends about 0.9 s after the word. Not 1 s more: 1.0 s made the closing picture stand 4.4 s (PACE FAIL). The full film is not changed (the tail applies only while there is no voice/body.wav). Voice file untouched. |

## Also fixed
- 47.5-50.4 s: the tag said "Supposed case: a trillion dollars a year of computers" (10 words in 2.9 s) under the headline "A supposed trillion-dollar order". Tag now "A trillion dollars a year of computers".

## Checks
| Check | Result | On what |
|---|---|---|
| Local film (render_video --opening) | 70.8 s; 44 changes; -16.2 LUFS PASS; number holds 10 of 10; PACE FAIL (4.4 s still at the end) | WORK/art9/film/opening-test.mp4, made with tail 1.0 and before three later changes |
| pace_check --opening at the new length | 37.5 a minute, longest 4.0 s (limit 4): PASS, no margin | that film cut to 70.32 s (same frames) |
| Text fit, hook page (50 steps, 312 boxes) | 0 FAIL | final page |
| Stills of the built page | looked at | changed screens; the last three changes (rows with the picture, money tag, trillion tag) on stills only |
| scene_check, archive_sources, layout_variety, near_copy, shot_kind | PASS | |
| note_screen | 0 FAIL, 54 WARN (body paragraphs) | |
| contract_check --stage render | 15 FAIL: the 14 of v8 (body and pack not built, no dictionary) plus SCREEN-CHANGED (fact stamp stale) | |
| opening_check on the final state | NOT RUN: the render-engineer films v9 in the cloud | |

## Cosmetic, left
- "$41m" on the list, "$41M + $386M + $4.6BN" on the chart (capitals in the chart's type).
- h00: "$17bn" in the headline and again as the big figure.
- List to chart at 12.5 s: about 0.2 s where both show in the cross-fade.
- "Money goes in" appears about 0.2 s before its picture has fully replaced the server racks.
- Three unlabelled doors (fact review r16); trailers with no computers at 66 s; headphones in two different pictures (44.5, 59.5 s).
- "$800bn" is up about 1 s before it is said; small source lines; dense quote card; background dissolve behind it at 59.4 s.
