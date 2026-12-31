# Opening test v4: checks on the film (render-engineer, 31 Dec 2026)

Film: WORK/anthropic/opening-test-v4.mp4 (sha256 4377d6b119a05002, 69.77 s, 2093 frames, 1920x1080, 30 fps), phone copy opening-test-phone-v4.mp4 (1280x720), contact sheet opening-test-contact-v4.jpg. Same bytes as opening-test.mp4. v1 to v3 kept. Nothing uploaded or sent; not in media.json.
Plan: commit 73bad11b. Voice: voice/hook_mix.wav sha256 f56fcdc454ded5e3, raw, unchanged.
Filmed on Hugging Face only: run anthropic-film-20261231T203910-962e34, 6 jobs, cpu-upgrade, timeout 1800 s each; worst case $0.18, actual $0.0046. No frame filmed locally (hook_v.mp4 joined from the cloud chunks; key matched).

| Check | Number | Result |
|---|---|---|
| opening_check / pace_check --opening | 44 changes, 37.8 a minute (25+) | PASS |
| Pictures (scene page) | 25 pictures, 21.5 a minute; shortest 2.0 s, longest 4.2 s | no limit in this check |
| Longest still | 3.8 s from 32.2 s (limit 4); next 3.6 s from 39.0 and 59.4 s | PASS |
| Loudness | -16.2 LUFS (-16 +/- 1), true peak -1.3 dBFS | PASS |
| Number holds | 7 of 7 hold 2.5 s+ (stretches typed by hand: whether they are the right ones NOT JUDGED) | PASS |
| Text fit, hook page | 50 steps, 246 text boxes, 0 FAIL | PASS |
| plan_holds (chapter breaks) | no body narration yet | SKIP |
| contract_check --stage render | body-pack lines fail (no body yet); SCREEN-CHANGED fails (below) | FAIL |
| pre_albert --opening | see 2026-12-31_pre_albert_opening.md | FAIL |

SCREEN-CHANGED: fact review r16 records screen sha 2448fa792537; the screens now are 18f4d81bc2ad. The quote marks and door-label changes (73bad11b) came after its launch (handoff 52: "fact review r16 notes").

## Fully-visible seconds, measured on the film's frames
Method: each text node's box from the built page; a frame counts when 92%+ of its text-colour pixels match the fully-shown frame; a block counts only when every word in it does; longest unbroken run. Full list: 2026-12-31_opening_v4_text_visibility.txt.
- Under 1.0 s: none. Shortest: "A promise to spend" 1.07 s, "Sales, not profit" 1.17 s.
- Closing quote: 2.67 s (66.87 to 69.53); the film ends 0.23 s later and that tail is a fade.
- Hedge line 2.83 s. Quote cards: "no force on earth" 2.90 s, "bankrupt" 3.43 s.
- NASA label 2.23 s ("Photo: NASA" 1.93 s). "Dario Amodei, chief executive" 2.13 s.
- Not measured: the dim "?" placeholders.

## Looked at (contact sheet and nine full frames)
- h04b shows "A TRILLION"; both h04c cards show opening and closing quote marks.
- Headline "Who ends up with the money?" and tag "Who ends up with it?" are on screen together (24.9 to 26.4 s).
- The closing quote card has one large opening mark and no closing mark.
- Dim "?" placeholders show before some numbers land. The NASA photograph is very dark.
- Sound was measured, not listened to.
