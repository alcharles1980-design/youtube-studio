# pre_albert render: FAIL (2026-12-30 05:52 ET)

- video: /home/claude/v7_build/final/phone-720p.mp4
- sha256: fc08120dd9a05da18e7cd04f1972f8e63587563502574a2d5bb0741ee0b45977
- stored: Hugging Face Greattests/youtube-studio-media videos/2026-12-17-spacex-filings-story/previews/full-v7-phone-720p.mp4
- contact sheet: none found next to the video

```
PACE: not run. HEAVY LOCK: pace_check: not started: another heavy job is running on this machine (pace_check, pid 25442, since 2026-12-30 05:51:49). Wait for it to finish (or set YS_HEAVY_WAIT=<seconds>); never remove /tmp/ys-heavy.lock while that pid lives, and never set YS_HEAVY_HELD by hand.
loudness -16.7 LUFS (-0.7 from -16)

NOTE narration used for the body: body.wav (sha256 895c3f1906ec), from the video folder (voice/)
NOTE narration used for the hook: hook_mix.wav (sha256 7b40c058b3df), from the video folder (voice/)
NOTE phone-720p.mp4 was made from exactly the current 20 input files (by sha256, phone-720p.mp4.inputs.json)
NOTE Scorecard review file 2026-12-28_scorecard_draft5c.md accepted on the SPOKEN sha b8d567f12781 (scorecard read script d08eee9097fa, not the script now (65a067100d46); Albert accepted the script (2026-12-28: "Yes, I accept the V5 script.") after the round limit, and the fact review of the script now (2026-12-30_fact_review_draft6e_r2.md) is current and PASS)
NOTE PASS hook voice matches the current script (5 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS hook: narration 37.56 s, timings end 37.56 s, difference +0.00 s (limit 0.5 s)
NOTE PASS hook pictures (sum of hook_durs.json): narration 37.56 s, timings end 37.56 s, difference +0.00 s (limit 0.5 s)
NOTE PASS body voice matches the current script (189 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS body: narration 1000.15 s, timings end 1000.15 s, difference -0.00 s (limit 0.5 s)
NOTE NUMBER HOLDS: 3 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
NOTE phone-720p.mp4 is on Hugging Face as videos/2026-12-17-spacex-filings-story/previews/full-v7-phone-720p.mp4 with the same sha256
FAIL VIEWER-TEST: 2026-12-19_value_review_draft3x.md read script ceece67433fc, not the current 65a067100d46: the final draft has no viewer test (Viewer test: PASS)
FAIL CONTRACT: SCENE-UNMEASURED: event pictures in the right place (SCENE-EVENTS): no field says which words an archive picture belongs at, so nothing was measured (only Albert may drop it)
FAIL CONTRACT: SHOTS: v5: 3 office or boardroom passages (P12, P17, P54); at most 2
FAIL CONTRACT: SHOTS: v5: neighbouring passages must differ in framing or light at the cut: 12, e.g. P3 to P4 (v5r_p03_03, nasa_ksc_20190302_ph_awg05_0009: wide, warm); P4 to P5 (v5_p04_03, nasa_nhq202608300017: medium, cool); P15 to P16 (v5p_p1
FAIL CONTRACT: SHOTS: v5: number steps with no number_style of T|C|B|P|U|M|L|S|O|G: 73, e.g. P0 step 0 (None); P0 step 1 (None); P1 step 1 (None); P4 step 0 (None)
FAIL CONTRACT: SHOTS: v5: two neighbouring number steps in one style: 9, e.g. P5 step 1 and P5 step 2 (B); P7 step 1 and P8 step 0 (L); P26 step 3 and P27 step 1 (B); P37 step 6 and P38 step 0 (B)
FAIL CONTRACT: SHOTS: v5: 3 number style(s) used; at least 6 are needed
FAIL CONTRACT: PICTURES-REVIEW: 2026-12-28_pictures_review_draft5d_r2.md is stale: a pictures review of the screens as they are now is needed (python3 scripts/review.py launch pictures content/<folder> --attach <hook stills> --attach <chapter-break stills>)
FAIL PACE: not measured on this scene film: e (pace_check, pid 25442, since 2026-12-30 05:51:49). Wait for it to finish (or set YS_HEAVY_WAIT=<seconds>); never remove /tmp/ys-heavy.lock while that pid lives, and never set YS_HEAVY_HELD by hand.
FAIL STATE: state files are stale: run python3 scripts/state.py write
Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,
nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).
PRE-ALBERT: FAIL - do not send

```
