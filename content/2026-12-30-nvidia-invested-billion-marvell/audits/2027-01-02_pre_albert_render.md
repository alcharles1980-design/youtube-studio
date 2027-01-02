# pre_albert render: FAIL (2027-01-02 05:42 ET)

- video: /home/claude/wt/marvell/WORK/mv/upload-1080p.mp4
- sha256: 06bc4927e5acd7fdef9d09e6ba7fe94a85111f463e4b63b58d039102b83d8d80
- stored: Hugging Face Greattests/youtube-studio-media videos/2026-12-30-nvidia-invested-billion-marvell/previews/full-v1-upload-1080p.mp4
- contact sheet: /home/claude/wt/marvell/WORK/mv/opening-test-contact.jpg

```
510 visible changes in 953.0 s = 32.1 a minute (target 30+; a change counts when 25%+ of the pixels move)
longest stretch without a change: 5.0 s (target <= 5 s)
  allowed inside building graphics (up to 12 s): 17 stretch(es), longest 9.4 s, from 70.0, 196.2, 219.2, 257.6, 332.8, 344.2, 405.4, 599.2, 608.6, 684.4, 695.4, 753.6, 782.6, 819.0, 837.2, 879.0, 908.6 s
  allowed on one normal picture (up to 6 s): 5 stretch(es), longest 5.6 s, from 238.0, 423.8, 554.4, 634.6, 717.8 s
  2 picture change(s) of the scene plan counted that the scene score missed, at 444.9, 815.4 s
  minute 1: 37
  minute 2: 40
  minute 3: 26  <- under target
  minute 4: 32
  minute 5: 27  <- under target
  minute 6: 33
  minute 7: 29  <- under target
  minute 8: 38
  minute 9: 26  <- under target
  minute 10: 32
  minute 11: 33
  minute 12: 33
  minute 13: 32
  minute 14: 31
  minute 15: 29  <- under target
PACE: PASS
loudness -16.2 LUFS (-0.2 from -16)

NOTE narration used for the body: body.wav (sha256 ad64c999cea9), from the video folder (voice/)
NOTE narration used for the hook: hook_mix.wav (sha256 5b5b7646a86c), from the video folder (voice/)
NOTE upload-1080p.mp4 was made from exactly the current 16 input files (by sha256, upload-1080p.mp4.inputs.json)
NOTE SCORECARD: 2026-12-31_scorecard_draft9.md read an earlier draft, but Albert accepted the script on 2026-12-31 (his recorded yes on the rounds box: "2. Yes"); the draft may have changed since
NOTE VALUE_REVIEW: 2026-12-31_value_review_draft9_r2.md read an earlier draft, but Albert accepted the script on 2026-12-31 (his recorded yes on the rounds box: "2. Yes"); the draft may have changed since
NOTE opening approved by Albert 1 Jan 2027, film c181c4af6974: MOTION: h01.0 pushes in 1.45 times (at most 1.25: a gentle move)
NOTE opening approved by Albert 1 Jan 2027, film c181c4af6974: MOTION: h02.1 pushes in 1.4 times (at most 1.25: a gentle move)
NOTE opening approved by Albert 1 Jan 2027, film c181c4af6974: UNIQUE: h00.0 is replaced after 2.37 s (at least 2.5 s a picture)
NOTE opening approved by Albert 1 Jan 2027, film c181c4af6974: UNIQUE: h03.2 is replaced after 2.44 s (at least 2.5 s a picture)
NOTE opening approved by Albert 1 Jan 2027, film c181c4af6974: UNIQUE: h04.0 is replaced after 2.42 s (at least 2.5 s a picture)
NOTE opening approved by Albert 1 Jan 2027, film c181c4af6974: UNIQUE: h04b.1 is replaced after 2.00 s (at least 2.5 s a picture)
NOTE opening approved by Albert 1 Jan 2027, film c181c4af6974: UNIQUE: h04b.2 is replaced after 2.11 s (at least 2.5 s a picture)
NOTE opening approved by Albert 1 Jan 2027, film c181c4af6974: UNIQUE: h05.0 is replaced after 2.30 s (at least 2.5 s a picture)
NOTE opening approved by Albert 1 Jan 2027, film c181c4af6974: UNIQUE: h05c.0 is replaced after 2.00 s (at least 2.5 s a picture)
NOTE opening approved by Albert 1 Jan 2027, film c181c4af6974: UNIQUE: h05c.1 is replaced after 2.46 s (at least 2.5 s a picture)
NOTE PASS hook voice matches the current script (9 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS hook: narration 58.77 s, timings end 58.77 s, difference +0.00 s (limit 0.5 s)
NOTE PASS hook pictures (sum of hook_durs.json): narration 58.77 s, timings end 58.77 s, difference +0.00 s (limit 0.5 s)
NOTE PASS body voice matches the current script (174 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS body: narration 952.73 s, timings end 952.73 s, difference +0.00 s (limit 0.5 s)
NOTE NUMBER HOLDS: 3 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
NOTE NOTE scene film: the hold times are typed by hand in visuals/hook_page.py, which this film is not built from. Each was tested for a cut on the film; whether they are the stretches that show a number is NOT JUDGED (compare them with the hook graphics of visuals/SCENES.yaml).
NOTE upload-1080p.mp4 is on Hugging Face as videos/2026-12-30-nvidia-invested-billion-marvell/previews/full-v1-upload-1080p.mp4 with the same sha256
FAIL CONTRACT: SCENE-PAGE: h00.2: words of the plan that the built page does not show: 8, facts, form, k, mar, marvell
FAIL CONTRACT: SCENE-PAGE: h02.2: words of the plan that the built page does not show: 10, 2026, 25, facts, feb, form
FAIL CONTRACT: SCENE-PAGE: h03.2: words of the plan that the built page does not show: 10, 2026, 25, 31, facts, feb
FAIL CONTRACT: SCENE-PAGE: h04.1: words of the plan that the built page does not show: facts, mar
FAIL CONTRACT: SCENE-PAGE: h04b.2: words of the plan that the built page does not show: 2026, 31, 8, facts, form, k
FAIL CONTRACT: SCENE-PAGE: h05.1: words of the plan that the built page does not show: facts, jun, keynote, marvell, s, video
FAIL CONTRACT: SCENE-PAGE: and 2 more pictures differ between the built page and visuals/SCENES.yaml
FAIL CONTRACT: SCENE-UNMEASURED: event pictures in the right place (SCENE-EVENTS): no field says which words an archive picture belongs at, so nothing was measured (only Albert may drop it)
Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,
nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).
PRE-ALBERT: FAIL - do not send

```
