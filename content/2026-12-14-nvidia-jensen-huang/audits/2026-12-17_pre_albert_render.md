# pre_albert render: FAIL (2026-12-17 04:25 ET)

- video: /tmp/nvrender/phone-720p.mp4
- sha256: f8cf16463674b9d1a3252ce053943a11c8e0957390b79feebde667318d85d5e5
- stored: Hugging Face Greattests/youtube-studio-media videos/2026-12-14-nvidia-jensen-huang/previews/full-v2-phone-720p.mp4
- contact sheet: none found next to the video

```
135 visible changes in 813.5 s = 10.0 a minute (target 15+)
longest stretch without a change: 33.0 s (target <= 8 s)
  SLOW: 10.2 s from 25.2 s
  SLOW: 12.2 s from 41.1 s
  SLOW: 13.4 s from 56.2 s
  SLOW: 11.2 s from 75.9 s
  SLOW: 9.1 s from 92.3 s
  SLOW: 11.4 s from 101.4 s
  SLOW: 13.8 s from 112.8 s
  SLOW: 9.1 s from 126.6 s
  SLOW: 11.7 s from 135.7 s
  SLOW: 11.0 s from 154.1 s
  SLOW: 33.0 s from 165.1 s
  SLOW: 8.3 s from 198.1 s
  SLOW: 10.0 s from 206.4 s
  SLOW: 8.6 s from 216.4 s
  SLOW: 12.8 s from 225.0 s
  SLOW: 22.5 s from 237.9 s
  SLOW: 11.9 s from 267.8 s
  SLOW: 9.8 s from 279.7 s
  SLOW: 8.3 s from 296.9 s
  SLOW: 9.3 s from 316.6 s
  SLOW: 12.0 s from 325.9 s
  SLOW: 12.0 s from 347.3 s
  SLOW: 9.3 s from 366.5 s
  SLOW: 12.0 s from 375.8 s
  SLOW: 13.0 s from 403.2 s
  SLOW: 10.0 s from 421.3 s
  SLOW: 17.9 s from 431.3 s
  SLOW: 19.1 s from 449.2 s
  SLOW: 8.7 s from 468.4 s
  SLOW: 11.0 s from 482.6 s
  SLOW: 9.3 s from 502.4 s
  SLOW: 13.9 s from 511.7 s
  SLOW: 8.7 s from 531.1 s
  SLOW: 10.3 s from 545.7 s
  SLOW: 29.5 s from 559.3 s
  SLOW: 14.9 s from 596.1 s
  SLOW: 8.1 s from 617.9 s
  SLOW: 8.1 s from 641.1 s
  SLOW: 9.9 s from 649.2 s
  SLOW: 11.3 s from 659.2 s
  SLOW: 18.1 s from 679.5 s
  SLOW: 8.0 s from 702.1 s
  SLOW: 16.0 s from 710.1 s
  SLOW: 13.5 s from 726.1 s
  SLOW: 19.4 s from 739.6 s
  SLOW: 20.1 s from 758.9 s
  SLOW: 12.8 s from 779.1 s
  SLOW: 21.6 s from 791.9 s
  minute 1: 49
  minute 2: 7  <- under target
  minute 3: 6  <- under target
  minute 4: 7  <- under target
  minute 5: 5  <- under target
  minute 6: 12  <- under target
  minute 7: 10  <- under target
  minute 8: 6  <- under target
  minute 9: 8  <- under target
  minute 10: 6  <- under target
  minute 11: 7  <- under target
  minute 12: 6  <- under target
  minute 13: 4  <- under target
PACE: FAIL
loudness -16.3 LUFS (-0.3 from -16)

NOTE narration used for the body: body.wav (sha256 7e67990aec09), from the video folder (voice/)
NOTE narration used for the hook: hook_mix.wav (sha256 b59f1b284231), from the video folder (voice/)
NOTE phone-720p.mp4 was made from exactly the current 9 input files (by sha256, phone-720p.mp4.inputs.json)
NOTE Scorecard review file 2026-12-14_scorecard_draft5d.md accepted on the full Script sha 09ab7d363d14
NOTE Viewer-test review file 2026-12-14_value_review_draft5d.md accepted on the full Script sha 09ab7d363d14
NOTE WARN: body pace under the R1 numbers (15 a minute, no 8 s gap): this video 135 visible changes in 813.5 s = 10.0 a minute; the approved pilot body measures 4.9 a minute, longest gap 32.5 s. Albert sets the band; not a failure.
NOTE PASS hook voice matches the current script (5 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS hook: narration 25.22 s, timings end 25.20 s, difference +0.02 s (limit 0.5 s)
NOTE PASS hook pictures (sum of hook_durs.json): narration 25.22 s, timings end 25.20 s, difference +0.02 s (limit 0.5 s)
NOTE PASS body voice matches the current script (114 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS body: narration 784.24 s, timings end 784.23 s, difference +0.02 s (limit 0.5 s)
NOTE NUMBER HOLDS: 2 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
NOTE NOTE 215.9 billion: the counter, then the same number huge (cut at 6.0 s): a cut at 6.00 s (score 0.38) inside the hold 3.8-7.02 s, declared the same figure: the cut at 6.0 s goes from the 215.9 counter to the same 215.9 full screen; this stretch was the same in v3, which Albert said was good (14 Dec 2026)
NOTE phone-720p.mp4 is on Hugging Face as videos/2026-12-14-nvidia-jensen-huang/previews/full-v2-phone-720p.mp4 with the same sha256
FAIL CONTRACT: PICTURES-REVIEW: 2026-12-14_pictures_review_round4.md is unstamped: a pictures review of the screens as they are now is needed (python3 scripts/review.py launch pictures content/<folder> --attach <hook stills> --attach <chapter-break stills>)
FAIL CONTRACT: ROUNDS-PICTURES: ALBERT'S DECISION IS MISSING. 4 scored pictures rounds are counted (gate_log rows, launched ones included, and saved audit files, the larger) and the rule is "at most 3 rounds, then Albert decides". No recorded word of his on the rounds box of
FAIL STATE: state files are stale: run python3 scripts/state.py write
Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,
nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).
PRE-ALBERT: FAIL - do not send

```
