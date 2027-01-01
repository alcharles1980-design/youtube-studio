# Opening test v4: checks on the film (art-director, 1 Jan 2027)

Film: WORK/credo/opening-test.mp4 (sha256 14b56c599d59, 37.8 s), phone copy WORK/credo/opening-test-phone.mp4 (sha256 9fea385620a2), each with .inputs.json (voice hash inside); previews/opening-v4-*.mp4. Filmed on Hugging Face (credocableel-film-20270101T121742-ff099f). Nothing sent.

| Check | Number | Result |
|---|---|---|
| pace_check --opening | 42.9 changes a minute; longest still 2.8 s | PASS |
| Loudness | -16.1 LUFS | PASS |
| Number holds | 7 declared, all 2.5 s+ | PASS |
| legibility | 13 screens, 0 WARN | PASS |
| pre_albert --opening, film and phone copy | | PASS |
| Tail | 0.31 s after "light." | WARN |
| Cloud OCR; same scene (13 pictures, 13 types) | no lettering | PASS |
| Sound by ear | not listened to | NOT DONE |
