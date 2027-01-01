# Opening test v1: checks on the film (render-engineer, 1 Jan 2027)

Film: WORK/credo/opening-test.mp4 (sha256 4a342b7622ce084c, 33.4 s, hook only, 1920x1080, 30 fps); phone copy WORK/credo/opening-test-phone.mp4 (sha256 ee87396f0afc77e5). On Hugging Face and in media.json as previews/opening-v1-hook.mp4 and previews/opening-v1-phone.mp4. Nothing sent.
Filmed on Hugging Face: run credocableel-film-20270101T065349-f64f56, 4 jobs, cpu-upgrade, actual $0.0027 (worst case $0.12). Joined from the cloud chunks; hook key matched; no frame filmed locally.

| Check | Number | Result |
|---|---|---|
| pace_check --opening | 39.6 changes a minute (25+) | PASS |
| Longest still | 3.8 s, 5.2 to 9.0 s, the two-bar card (limit 4) | PASS |
| Loudness | -16.2 LUFS, peak -1.4 dBFS | PASS |
| Number holds | 6 declared, all 2.5 s+ (typed by hand; whether they are the right stretches NOT JUDGED) | PASS |
| join_check (hook voice) | joined-like; level step nearer the pasted reference | WARN |
| OCR, on the cloud (credocableel-check-20270101T070855-c9c46f, commit ee2c1f49) | 12 pictures, 0 with lettering | PASS |
| Picture against note, same job | 12 pairs, 0 mismatches (under 20: score means nothing) | WARN |
| Same scene (DINOv2), same job | 11 scene types in 12 (12 needed); one type 17% (15% most) | FAIL |
| legibility on the hook page | source line on the last screen 20 px at 720p; 9 screens faster than reading time (worst 30.6 s on: 21 words, 2.75 s) | 0 FAIL, 2 WARN |
| Text fit | text_fit.py measured 0 steps on a scene page | NOT MEASURED |
| Chart to scale | chart_complete NOT JUDGED on a scene film; bar heights on stills match by eye | NOT JUDGED |
| pre_albert --opening | only SCORECARD (draft 14 scored 83) | FAIL |
| contract_check --stage render (local, before the cloud OCR) | 17 FAIL: SCREEN-CHANGED, ARCHIVE x2, PICTURES-REVIEW, body-stage items, OCR (no local dictionary) | FAIL |
| Sound by ear | not listened to | NOT DONE |

The cloud pictures run as a whole is NO VERDICT: pictures_pack NOT RUN (no body narration, so no page).

## Looked at: a still every second, and every third frame at the changes
| Second | Seen | Owner |
|---|---|---|
| 0.0 | first frame has no headline or card yet (they fade in) | art-director |
| 0.0 to 4.9 | both cable pictures show ethernet-style ports and plugs; Credo's cables do not end in those | art-director |
| 5.1 to 9.0, 20.3 to 23.0 | figures or dates on screen with no source line | art-director |
| 9.1 to 9.65 | an empty grey ring with no figure | art-director |
| 20.3 to 20.8 | a bare timeline line over the warehouse before the first date | art-director |
| 21.0 to 23.0 | "29 APR 2023 / That quarter ends" lies over the cardboard boxes, low contrast | art-director |
| 24.8 to 26.3 | "A weak economy also hurt" is fully up for about 1.5 s only | art-director |
| 31.0 to 33.4 | coil shows a third, loose plug end; 21 words in 2.75 s; source line small | art-director |
| 33.05 | last word ends, film ends 0.32 s later | art-director |
No blank frame, no cut-off text, no face painted, Brennan only from behind.
