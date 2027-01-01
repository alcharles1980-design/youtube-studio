# Local opening checks after the opening review 5 fixes (art-director, 31 Dec 2026). Film WORK/art61/opening-test.mp4 (local; the render-engineer re-films).

| Check | Result |
|---|---|
| pace_check --opening (inside opening_check) | 44 changes in 69.8 s, 37.8 a minute; longest still 3.8 s: PASS |
| Loudness | -16.2 LUFS: PASS |
| Number holds | 10 declared, all 2.5 s+: PASS |
| Opening check | PASS |
| Text fit, hook page (text_fit.py's browser code on hook.html, 50 steps, 312 boxes; /tmp script) | 0 FAIL |
| scene_check, scene_facts, near_copy, shot_kind, layout_variety, archive_sources | 0 FAIL |
| contract_check --stage render | FAILs left are body and review stages (pack, body page, fact recheck, reviews); number_meaning on the script words was not changed here |

Looked at: a frame every 0.5 s of the whole film; stills of the changed screens.

## Reading time (0.3 s a word, at least 2 s: pipeline/qa/picture_targets.json)
Changed: 39.0 to 42.2 s timeline (now three dates only, month over year); 32.3 to 36.0 s ring (about 24 words to 12); 17.3 to 20.4 s sum (small print cut to 2 words); 26.6 to 29.3 s tag now up from the picture's start.
Close to the limit, left: 9.9 to 12.5 s three years and figures (all three whole for about 1.3 s; the same figures stand again on the next screen for 2.5 s); 47.5 to 50.4 s "Supposed case" tag (10 words, read aloud while it is up).
