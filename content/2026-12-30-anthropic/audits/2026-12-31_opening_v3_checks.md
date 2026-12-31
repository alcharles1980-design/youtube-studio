# Opening test v3: checks on the film (render-engineer, 31 Dec 2026)

Film: WORK/anthropic/opening-test-v3.mp4 (sha256 ee2efeb7d099f028, 69.77 s, 1920x1080, 30 fps), phone copy opening-test-phone-v3.mp4 (1280x720), contact sheet opening-test-contact-v3.jpg. Same bytes as opening-test.mp4. v1 and v2 kept. Nothing uploaded or sent; not in media.json.
Plan: commit 815dad84. Voice: voice/hook_mix.wav sha256 f56fcdc454ded5e3, raw.
Filmed on Hugging Face only: run anthropic-film-20261231T193347-d054db, 6 jobs, cpu-upgrade, timeout 1800 s each; worst case $0.18, actual $0.0057. No frame filmed locally. Joined by /tmp/anth_join_hook.py (frame count 2093 = plan), then render_video.py --opening reused the film.

| Check | Number | Result |
|---|---|---|
| Pace (opening_check) | 43 changes, 37.0 a minute (25+) | PASS |
| Longest still | 3.8 s from 32.2 s (limit 4); next 3.6 s from 59.4 s and 39.0 s | PASS |
| Loudness | -16.2 LUFS (-16 +/- 1), peak -1.3 dBFS true peak | PASS |
| Number holds | 8 of 8 hold 2.5 s+ (stretches typed by hand: whether they are the right ones NOT JUDGED) | PASS |
| Text fit, hook page | 50 steps, 248 text boxes, 0 FAIL | PASS |
| plan_holds (chapter breaks) | no body narration yet | SKIP |
| pre_albert --opening | FAIL: VIEWER-TEST (draft 9 review, script now 544645ae1875); MEDIA (not uploaded, as instructed) | FAIL |

## Fully-visible seconds, measured on the film's frames
Method: each text's box from the built page; a frame counts when 92%+ of the text-colour pixels in that box match the fully-shown frame; longest unbroken run.
- NASA "Shown: NASA's Discover supercomputer, 2010": 2.23 s (from 50.37). "Photo: NASA, May 2010": 1.93 s.
- Name card "Dario Amodei, chief executive": 2.13 s (from 36.43). It is up before the voice says the name (about 2 s).
- Shortest whole cards: "A promise to spend" 1.07 s; "Money goes in" 1.17 s; "Sales, not profit" 1.17 s. Then 1.30 s: "July to September 2026", "More than it sold", one source line.
- Under 1.0 s: only the last words of two quote cards, which show dim first and light as spoken. Fully lit: "earth" (first quote) 0.67 s, "on" 0.87 s; "lot." (closing quote) 0.60 s, "a" 0.73 s, "of" 0.87 s. v7 held a quote 1.3 s+ after its last word begins (STYLE_V7.md v7.43, a measurement, not a rule).
- Dim "?" marks on the three-doors card: not measured (too faint for the pixel test).

## Seen on a still every second (for the fresh review)
- The closing quote's last word lights under 1 s before the film ends.
- The first quote card carries a three-line small note ("Dwarkesh Podcast. Supposed: ... Hedge: ...") on screen 2.8 s.
- The chief executive's portrait stands in a server room (v7.40 measured a plain painted ground).
- The NASA photograph is very dark.
