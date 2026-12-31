# Opening test v6: checks on the film (render-engineer, 31 Dec 2026)

Film: WORK/anthropic/opening-test-v6.mp4 (sha256 d9508b9dec77c045, 69.77 s, 2093 frames, 1920x1080, 30 fps), phone copy opening-test-phone-v6.mp4, contact sheet opening-test-contact-v6.jpg. Same bytes as opening-test.mp4. v1 to v5 kept. Nothing uploaded or sent; not in media.json.
Plan: commit 988ff3d4. Voice: voice/hook_mix.wav sha256 f56fcdc454ded5e3, unchanged.
Filmed on Hugging Face only: run anthropic-film-20261231T230334-e54ec4, 6 jobs, cpu-upgrade, timeout 1800 s each; worst case $0.18, actual $0.0050. No frame filmed locally (hook_v.mp4 joined from the cloud chunks; key matched).

| Check | Number | Result |
|---|---|---|
| opening_check / pace_check --opening | 39 changes, 33.5 a minute (25+) | PASS |
| Longest still | 3.8 s (limit 4) | PASS |
| Loudness | -16.2 LUFS (-16 +/- 1) | PASS |
| Number holds | 9 declared, all 2.5 s+ (typed by hand: whether they are the right stretches NOT JUDGED) | PASS |
| Text fit, hook page | 50 steps, 300 text boxes, 0 FAIL | PASS |
| Quote cards fully lit, measured on frames | warning quote 61.30 to 62.43 (1.1 s; all words on screen dimmed from 56.0); closing quote 68.97 to 69.77 (0.8 s; dimmed from 65.0) | measured; see below |
| plan_holds | no body narration yet | SKIP |
| pre_albert --opening | VIEWER-TEST, MEDIA, STATE (state files rewritten after this run) | FAIL |
| contract_check --stage render | 13 FAIL: pictures pack, built body page, embeddings, scrap report, picture notes, pictures review (body stage) | FAIL |

## Review 3's 8 REAL, looked at (a frame every half second, 140 frames, plus 10 extra at the old "?" times)
1. Split quote: GONE. One card 56.0 to 62.4, words light in spoken order under the tag.
2. Contradicting messages: GONE. 62.5 to 64.5 "Why he wouldn't buy that much" + "The risk of going bankrupt"; "But still buying" from 65.0.
3. "?" placeholders: GONE at 12.4-12.6, 32.4-32.6, 38.8-39.3, 53.0. At 32.4 an empty ring shows for a fraction of a second during the crossfade, no "?".
4. "$800BN": GONE. On screen 53.0 to 55.9.
5. "More than" twice: GONE (10.0 to 12.4 "One quarter beat three years" / "Against 2023 to 2025").
6. Server hall picture twice: GONE (48.0-50.0 hall, then chips from 50.5). Server racks still recur as a motif (20.5, 36.0-38.5, blurred 39.0-42.0, 48.0).
7. 2010 NASA photo: GONE (50.5 to 52.4 is a chip tray).
8. Tree at 5 to 8 s: fixed as a finding (three-month timeline carries it), but the blurred autumn maple is still recognisable behind it (5.5 to 7.5).

## Other things seen
- "A TRILLION" has no "$" beside "$800BN" (52.5 to 55.9).
- Closing quote is fully lit only 0.8 s before the film ends (v5: 2.7 s), because words now light as spoken.
- Carried cosmetic: blank coins (10.0-12.4, 22.5-24.4); source lines too small on a phone.
- Sound measured, not listened to.
