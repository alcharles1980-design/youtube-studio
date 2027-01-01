# Opening test v2: checks on the film (render-engineer, 1 Jan 2027)

Film: WORK/credo/opening-test.mp4 (sha256 9e2faec09e50, 33.4 s, hook only), phone copy WORK/credo/opening-test-phone.mp4 (sha256 b57b689c187d); each with its .inputs.json (13 inputs). In media.json as previews/opening-v2-hook.mp4 and previews/opening-v2-phone.mp4. Nothing sent. No screen word changed (screens of commit 532d3e80).
Filmed on Hugging Face: run credocableel-film-20270101T081338-1f77c7 (4 jobs, --timeout 900, worst $0.06), joined from the cloud chunks, hook key matched, no frame filmed locally.

| Check | Number | Result |
|---|---|---|
| pace_check --opening | 37.8 changes a minute (25+) | FAIL on the longest stretch |
| Longest still | 4.6 s from 5.0 s (limit 4) | FAIL |
| Loudness | -16.2 LUFS, peak -1.4 dBFS | PASS |
| Number holds | 6 declared, all 2.5 s+ (typed by hand: which stretches NOT JUDGED) | PASS |
| legibility on the hook page | 12 screens | PASS, 0 WARN |
| OCR, cloud (credocableel-check-20270101T082017-c45c0a) | 12 pictures, 0 with lettering | PASS |
| Same scene, same job | 2 WARN (no step times) | PASS |
| Picture against note, same job | under 20 notes | WARN |
| join_check | joined-like | WARN |
| pre_albert --opening | SCORECARD (draft 14, 83) and PACE | FAIL |
| Sound by ear | not listened to | NOT DONE |

The cloud pictures run as a whole says NO VERDICT: no pictures pack at the opening stage.

## The 4.6 s stretch
5.0 s the two-bar chart comes in. Bar two (6.6 s) and the card "More than all year-earlier sales" (6.8 s) each move under 25% of the pixels, so neither counts. The next counted change is the ring at about 9.7 s. By eye nothing changes from about 7.0 to 9.7 s. In v1 the same stretch was 3.8 s.
For the art-director: one change covering a quarter of the frame or more between about 6.5 and 8.9 s, with no new word (for example the picture behind the chart changes). It moves the Screen sha, so a short fact round and a re-film (about $0.003) follow.

## Looked at: a still every second, every sixth frame at 4.8 to 9.8 s and 19.6 to 23.4 s
| Second | Seen |
|---|---|
| 20.2 | crossfade: "Credo reports customer's cut" lies over the name card for a moment |
| 20.4 to 22.7 | "14 FEB / Credo reports customer's cut" reads clearly for about 2.3 s; the year is only in the headline |
| 20.4 to 20.8 | the dot stands before the line reaches it (the line draws 20.4 to 21.0) |
Headline on frame 0, no plug-shaped faults seen, source lines present on every settled screen except the two light and copper cable screens (26.5 to 30.9 s). No blank frame, no clipped text.
