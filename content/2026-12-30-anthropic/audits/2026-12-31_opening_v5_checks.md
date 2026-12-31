# Opening test v5: checks on the film (render-engineer, 31 Dec 2026)

Film: WORK/anthropic/opening-test-v5.mp4 (sha256 55b94862d0065222, 69.77 s, 2093 frames, 1920x1080, 30 fps), phone copy opening-test-phone-v5.mp4, contact sheet opening-test-contact-v5.jpg. Same bytes as opening-test.mp4. v1 to v4 kept. Nothing uploaded or sent; not in media.json.
Plan: commit 851cc2e2 (branch head bc105788). Voice: voice/hook_mix.wav sha256 f56fcdc454ded5e3, unchanged.
Filmed on Hugging Face only: run anthropic-film-20261231T212435-fa021c, 6 jobs, cpu-upgrade; worst case $0.18, actual $0.0047. No frame filmed locally (hook_v.mp4 joined from the cloud chunks; key matched).

| Check | Number | Result |
|---|---|---|
| opening_check / pace_check --opening | 45 changes, 38.7 a minute (25+) | PASS |
| Longest still | 3.8 s (limit 4) | PASS |
| Loudness | -16.2 LUFS (-16 +/- 1) | PASS |
| Number holds | 7 of 7 hold 2.5 s+ (stretches typed by hand: whether they are the right ones NOT JUDGED) | PASS |
| Text fit, hook page | 50 steps, 246 text boxes, 0 FAIL | PASS |
| Text fully visible, measured on frames | none under 1.0 s; shortest "A promise to spend" 1.07 s | measured |
| Quote cards fully visible | "no force on earth" 2.9 s; "bankrupt" 3.4 s; closing quote 2.67 s (66.87 to 69.53) | measured |
| plan_holds | no body narration yet | SKIP |
| contract_check --stage render | 12 FAIL: no pictures pack or built body page, no embeddings for 5 pictures, no scrap report, no pictures review; no SCREEN-CHANGED line | FAIL |
| pre_albert --opening | VIEWER-TEST, MEDIA (2026-12-31_pre_albert_opening.md) | FAIL |

## Looked at (a frame every half second, 140 frames)
- No headline appears on two scenes. Both quote marks are on every quote card for its whole visible time.
- h04 headline "The computers could sink him", tag "Dario Amodei's warning" (42.5 s); h04b (47.5 to 55.5 s) gives the supposed case in paraphrase; his quoted words start at 56.0 s.
- Possible viewer faults: "?" placeholders before numbers land (2.5 faint, 17.0 faint, 32.5 clear, 39.0, 53.0 s); headline "More than three years together" over tag "More than it sold" (10.5 to 12.0 s); headline "But still buying" with tag "why he would not buy that much" (64.0 to 66.0 s); similar server aisles (30 to 32 s and 47.5 to 50 s, two different pictures); NASA photo very dark (50.5 to 53.0 s).
- No unreadable text and no picture used twice seen. Sound measured, not listened to.
