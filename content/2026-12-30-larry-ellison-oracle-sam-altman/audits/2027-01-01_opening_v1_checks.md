# Opening v1: checks as they stand (art-director, 1 Jan 2027). Not a review.
Film WORK/oracle/opening-test.mp4, sha256 6a90d4f08978ba4f60a2f58ee44ce0c9fd445df927b4c1c6d8ba53fcb2916200.

| check | result |
|---|---|
| opening_check | PASS: 33.5 s; 28 visible changes, 50.2 a minute; longest still 3.4 s; -16.2 LUFS; number holds 2/2 (whether they are the number stretches: not judged); tail 1.49 s |
| scene_check plan --words | PASS, 0 FAIL, 1 WARN ('Oracle builds first' at_about_s 27.6, word at 28.2; on the film the tag shows from about 28.0) |
| legibility --plan | PASS, 0 of 12 over reading speed (estimated times) |
| card_sweep | 0 FAIL, 0 WARN (29 texts) |
| near_copy | PASS, 1 WARN (no body timings) |
| ocr_check | PASS, no unasked lettering read in 12 pictures |
| note_match | 0 FAIL, 1 WARN (under 20 notes: the score means nothing; each picture was looked at full size) |
| portraits check | PASS (no face used) |
| card_sources | FAIL 2: h00 $300bn and h02 150. The lines are right by the ledger (c121 OpenAI's page; c253 Network World). The checker knows neither as a document and matches the digits to 10-Q rows. Needs `used_in` on the rows (source-researcher) or a checker change; not changed by me |
| shot_kind | FAIL 2: two neighbouring number steps in one style (the quote carried over two pictures, M and M); 4 number styles, 6 needed (a whole-video count on a 33 s hook) |
| scene_similarity | FAIL 2: 10 scene types, 12 needed; one type 25%, 15% allowed (the three wall pictures, a deliberate callback) |
| contract_check (stage render) | 22 FAIL, 65 WARN. Body not built yet or no pictures pack: PICTURES, SCENE-PAGE, VARIETY, CHART-COMPLETE, GRAPHIC-EMPTY, CARD-OVERLAP, SCENE-UNMEASURED, UNIQUE, TEXTFIT, PACE, SCRAPS, PICTURES-REVIEW. Hook items: the card_sources, shot_kind and scene_similarity FAILs above; DISCLOSURE (metadata.json has no ai_disclosure; his recorded words: "the AI disclosure keep no"); SCREEN-CHANGED (no fact review has read the screen words). The OCR-PICTURES and PICTURE-NOTE FAILs in that run were cleared afterwards by running those two checks |
| chart_complete | not measured (needs a pictures pack); bar heights 60 and 67.4 compared by eye only |
| pre_albert --opening | PASS (13:31) after `state.py write`; it did not require the missing opening review |
| fresh opening review | not done |
| listened to | by nobody |
