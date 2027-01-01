# Opening test v3: checks on the film (art-director, 1 Jan 2027)

Film: WORK/credo/opening-test.mp4 (sha256 a76922e0751e, 33.4 s), phone copy (sha256 bc43b618e992), each with its .inputs.json; listed as previews/opening-v3-*.mp4. Filmed on Hugging Face (credocableel-film-20270101T083837-10189f), joined from the cloud chunks. No screen word changed. Nothing sent.

| Check | Number | Result |
|---|---|---|
| pace_check --opening | 43.2 changes a minute (25+); longest still 3.2 s (limit 4) | PASS |
| Loudness | -16.2 LUFS | PASS |
| Number holds | 6 declared, all 2.5 s+, no undeclared scene change inside (which stretches: NOT JUDGED) | PASS |
| legibility on the hook page | 0 FAIL, 0 WARN | PASS |
| pre_albert --opening (both files, through deliver.py) | | PASS |
| Tail | 0.32 s after the last word | WARN |
| Cloud OCR, same scene | pictures unchanged since the last run | not run again |
| Sound by ear | not listened to | NOT DONE |
