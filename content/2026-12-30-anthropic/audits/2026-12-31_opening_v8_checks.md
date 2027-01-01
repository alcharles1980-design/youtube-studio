# Opening test v8: checks on the film (render-engineer, 31 Dec 2026)

Film: WORK/anthropic/opening-test-v8.mp4 (sha256 e01302970d8c62c9, 69.77 s, 2093 frames, 1920x1080, 30 fps), phone copy opening-test-phone-v8.mp4 (sha256 af02758d19434624), contact sheet opening-test-contact-v8.jpg. Same bytes as opening-test.mp4. New cloud workspace: v1 to v7 are not on this disk.
Stored on the private dataset and listed in media.json: previews/opening-v8-hook.mp4, previews/opening-v8-phone.mp4 (scripts/deliver.py; it refused to give a path to send, because pre_albert FAILs). Nothing sent or published.
Plan: commit e0fa0ab0 (pictures 38498623). Voice: voice/hook_mix.wav sha256 f56fcdc454ded5e3, unchanged, fetched from the dataset. 582 of 582 picture files fetched.
Filmed on Hugging Face only: run anthropic-film-20270101T021432-6cb513 (date in UTC), 6 jobs, cpu-upgrade, timeout 1800 s each; worst case $0.18, actual $0.0049. No frame filmed locally (hook_v.mp4 joined from the cloud chunks; key matched).

| Check | Number | Result |
|---|---|---|
| pace_check --opening (inside opening_check) | 44 changes, 37.8 a minute (25+) | PASS |
| Longest still | 3.8 s (limit 4) | PASS |
| Loudness | -16.2 LUFS (-16 +/- 1), peak -1.3 dBFS | PASS |
| Number holds | 10 declared, all 2.5 s+ (typed by hand: whether they are the right stretches NOT JUDGED) | PASS |
| Text fit, hook page | 50 steps, 312 text boxes | 0 FAIL |
| plan_holds | no body narration yet | SKIP |
| seam_stills | no body yet | not run |
| pre_albert --opening | VIEWER-TEST only (MEDIA and STATE no longer fail) | FAIL |
| contract_check --stage render | 14 FAIL: body stage (pack, built page, embeddings, scraps, picture notes, pictures review) and OCR-PICTURES (no English dictionary on this machine) | FAIL |
| scene_similarity --embed | not run (body stage) | SKIP |

Fully lit, measured on every frame (92%+ of the text's bright pixels match the fully shown frame):
| Text | From, to | Seconds |
|---|---|---|
| Three share-sale dates | 39.57 to 42.23 | 2.67 |
| Three years of sales, all rows | 11.03 to 12.50 | 1.47 |
| "MONEY GOES IN" | 23.00 to 24.57 | 1.57 |
| 26% and its line | 32.73 to 36.07 | 3.33 |
| Warning quotation (h04c) | 56.30 to 63.20 | 6.90 |
| Closing quotation (h05b) | 66.33 to the end | 3.43 |

## Review 5's 2 REAL, looked at (a frame every 0.5 s of the whole film; every 0.25 s at 9.25-13, 22-25.75, 32-35.75, 38.25-42 and from 65.8 s)
1. Share-sales timeline not readable in its time: GONE. Three dates only (June 2025, April 2026, November 2026), no title or captions; all complete 39.57 to 42.23 s.
2. Blank coins: GONE at both places. 9.9 to 12.5 s: list 2023 $41m, 2024 $386m, 2025 $4.6bn. 22.5 to 24.6 s: banknotes and "$" coins at a slot marked ANTHROPIC.

## Doubts (nothing changed by this agent)
New in v8:
- 22.5 to 24.6 s, drawing fault in dr_p02_inflow: the ends of two banknotes show BELOW the slot they go into, the two back notes' green seals are cut off in a straight line short of the front note, and a stray piece of border stands by the left note. The picture is still: nothing goes in. "MONEY GOES IN" overlaps the left note's edge.
- 9.9 to 12.5 s: the three years stand complete 1.47 s only, and no source line is on that screen (the next one has it). The voice says "2023" at 11.8 s, after all three are up.
- 12.53 to 12.73 s: about 0.2 s with only the headline over an empty blurred ground, between the list and the chart.
- "$41m" on the list, "$41M" on the chart straight after.
Standing:
- The film ends 0.31 s after "lot." (69.455 s); review 5 suggested about 1 s of tail.
- 15.4 to 20.3 s: "A $900BN PROMISE", "A PROMISE TO SPEND", "PROMISED TO SPEND", "committed spend" say one thing four ways.
- Background changes behind the warning quotation at about 59.4 s (review 5: not a fault).
- Headphones in two pictures (44.5 and 59.5 s); three unlabelled doors (24.8 to 26.5 s); trailers with no computers at 66 s (review 5, cosmetic).
- "$800BN" is up by 53.5 s, said at 54.5 s.
Seen none of: one picture used twice, "?" placeholders, a quotation cut off or wiped, a headline on two scenes, bars without a unit.
Sound measured, not listened to.
