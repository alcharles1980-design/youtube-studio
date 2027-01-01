# Opening test v7: checks on the film (render-engineer, 31 Dec 2026)

Film: WORK/anthropic/opening-test-v7.mp4 (sha256 4ac4266235cd8df2, 69.77 s, 2093 frames, 1920x1080, 30 fps), phone copy opening-test-phone-v7.mp4, contact sheet opening-test-contact-v7.jpg. Same bytes as opening-test.mp4. v1 to v6 kept. Nothing uploaded or sent; not in media.json.
Plan: commit aa27c636. Voice: voice/hook_mix.wav sha256 f56fcdc454ded5e3, unchanged.
Filmed on Hugging Face only: run anthropic-film-20270101T003207-1f7213 (date in UTC), 6 jobs, cpu-upgrade, timeout 1800 s each; worst case $0.18, actual $0.0059. No frame filmed locally (hook_v.mp4 joined from the cloud chunks; key matched).

| Check | Number | Result |
|---|---|---|
| pace_check --opening (inside opening_check) | 36 changes, 31.0 a minute (25+) | PASS |
| Longest still | 3.8 s (limit 4) | PASS |
| Loudness | -16.2 LUFS (-16 +/- 1) | PASS |
| Number holds | 9 declared, all 2.5 s+ (typed by hand: whether they are the right stretches NOT JUDGED) | PASS |
| Text fit, hook page | 50 steps, 300 text boxes | 0 FAIL |
| Quote card h04c (23 words, reading 5.75 s) | fully lit 56.37 to 63.20 = 6.83 s | measured on frames |
| Quote card h05b (11 words, reading 2.75 s) | fully lit 66.40 to 69.77 = 3.37 s | measured on frames |
| plan_holds | no body narration yet | SKIP |
| seam_stills | no body yet | not run |
| pre_albert --opening | VIEWER-TEST, MEDIA, STATE (state files rewritten after this run) | FAIL |
| contract_check --stage render | 13 FAIL: pictures pack, built body page, embeddings (7 of 286), scrap report, picture notes, pictures review (body stage) | FAIL |
| scene_similarity --embed | not run (body stage) | SKIP |

## Review 4's 3 REAL, looked at (a frame every 0.5 s; every 0.25 s from 59.8 s)
1. Closing quote cut off: GONE as a reading-time fault (fully lit 66.40 to the end, 3.37 s). Its own suggested fix is NOT done: "lot." ends at 69.455 s and the film ends 0.31 s later, not 1.5 s.
2. Wipe over the closing quote: GONE. No picture change from 66.43 s to the end. Still inside the OTHER quotation: one soft dissolve of the picture (microphone to chair), 59.27 to 59.63 s, behind the unchanged card (the art-director disclosed it).
3. "A TRILLION" label: GONE. "A trillion dollars" beside "$800BN" (about 53.0 to 55.9 s): reads as money; the two labels are still written in two forms (words, figures).
Tree at 5 to 8 s: GONE (three drawn month pages, 5.3 to 7.9 s, blurred).

## Other things seen
- The film ends on the closing card with no beat after the voice (69.45 to 69.77 s).
- Blank-faced coins: 10.0 to 12.4 s and 22.5 to 24.5 s.
- Timeline end labels set smaller than the others: "SEPTEMBER" (6.0 to 7.5 s), "NOVEMBER 2026" (39.5 to 42.0 s).
- "$800BN" is on screen at 53.0 s, before it is said (about 54.5 s, review 4's time).
- Source lines too small on a phone.
- Sound measured, not listened to.
