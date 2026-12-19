# pre_albert render: FAIL (2026-12-19 16:37 ET)

- video: /home/claude/youtube-studio-video-spacex-filings/WORK/full_v1/upload-1080p.mp4
- sha256: 657f7e3d6bf1f0b8bdb8cc45bb1f0308b0cdb2aca2f35ac3218a41cd33a631f6
- stored: Hugging Face Greattests/youtube-studio-media videos/2026-12-17-spacex-filings-story/previews/full-v1-1080p.mp4
- contact sheet: none found next to the video

```
92 visible changes in 890.6 s = 6.2 a minute (target 15+)
longest stretch without a change: 41.6 s (target <= 8 s)
  SLOW: 8.5 s from 29.3 s
  SLOW: 27.0 s from 37.8 s
  SLOW: 9.5 s from 64.8 s
  SLOW: 23.1 s from 74.3 s
  SLOW: 13.9 s from 97.4 s
  SLOW: 21.5 s from 111.4 s
  SLOW: 18.5 s from 132.8 s
  SLOW: 13.5 s from 158.2 s
  SLOW: 11.5 s from 171.7 s
  SLOW: 13.1 s from 183.2 s
  SLOW: 11.2 s from 196.4 s
  SLOW: 11.4 s from 207.6 s
  SLOW: 8.8 s from 219.0 s
  SLOW: 11.9 s from 227.8 s
  SLOW: 12.4 s from 252.8 s
  SLOW: 10.8 s from 265.2 s
  SLOW: 17.0 s from 276.0 s
  SLOW: 9.5 s from 297.0 s
  SLOW: 17.5 s from 306.5 s
  SLOW: 10.4 s from 324.1 s
  SLOW: 14.9 s from 334.5 s
  SLOW: 9.0 s from 349.3 s
  SLOW: 16.5 s from 358.4 s
  SLOW: 20.7 s from 374.8 s
  SLOW: 9.9 s from 400.7 s
  SLOW: 16.3 s from 410.6 s
  SLOW: 31.6 s from 426.9 s
  SLOW: 15.5 s from 464.6 s
  SLOW: 24.1 s from 480.1 s
  SLOW: 15.4 s from 504.3 s
  SLOW: 16.9 s from 519.7 s
  SLOW: 11.1 s from 536.6 s
  SLOW: 13.2 s from 547.7 s
  SLOW: 15.8 s from 565.7 s
  SLOW: 10.1 s from 581.6 s
  SLOW: 19.4 s from 591.7 s
  SLOW: 8.6 s from 611.1 s
  SLOW: 27.4 s from 619.7 s
  SLOW: 17.2 s from 647.1 s
  SLOW: 10.1 s from 664.3 s
  SLOW: 11.3 s from 674.4 s
  SLOW: 9.3 s from 685.7 s
  SLOW: 8.7 s from 702.8 s
  SLOW: 13.8 s from 714.5 s
  SLOW: 9.0 s from 728.4 s
  SLOW: 16.8 s from 737.4 s
  SLOW: 15.6 s from 754.2 s
  SLOW: 8.7 s from 769.8 s
  SLOW: 13.1 s from 778.5 s
  SLOW: 41.6 s from 791.7 s
  SLOW: 15.3 s from 833.3 s
  SLOW: 8.9 s from 848.6 s
  SLOW: 10.1 s from 857.5 s
  SLOW: 15.5 s from 875.1 s
  minute 1: 21
  minute 2: 4  <- under target
  minute 3: 6  <- under target
  minute 4: 7  <- under target
  minute 5: 7  <- under target
  minute 6: 6  <- under target
  minute 7: 4  <- under target
  minute 8: 3  <- under target
  minute 9: 5  <- under target
  minute 10: 6  <- under target
  minute 11: 4  <- under target
  minute 12: 7  <- under target
  minute 13: 5  <- under target
  minute 14: 2  <- under target
PACE: FAIL
loudness -16.4 LUFS (-0.4 from -16)

NOTE Scorecard review file 2026-12-18_scorecard_draft3m.md accepted on the SPOKEN sha 90ce51431449 (scorecard read script 5510e0816d86, not the script now (91d8a2a13495); Albert accepted the script (2026-12-19: "Yes lets proceed") after the round limit, and the fact review of the script now (2026-12-19_fact_review_draft3u.md) is current and PASS)
NOTE WARN: body pace under the R1 numbers (15 a minute, no 8 s gap): this video 92 visible changes in 890.6 s = 6.2 a minute; the approved pilot body measures 4.9 a minute, longest gap 32.5 s. Albert sets the band; not a failure.
NOTE PASS hook voice matches the current script (4 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS hook: narration 29.38 s, timings end 29.36 s, difference +0.02 s (limit 0.5 s)
NOTE PASS hook pictures (sum of hook_durs.json): narration 29.38 s, timings end 29.36 s, difference +0.02 s (limit 0.5 s)
NOTE PASS body voice matches the current script (136 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS body: narration 857.18 s, timings end 857.16 s, difference +0.02 s (limit 0.5 s)
NOTE NUMBER HOLDS: 5 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
NOTE upload-1080p.mp4 is on Hugging Face as videos/2026-12-17-spacex-filings-story/previews/full-v1-1080p.mp4 with the same sha256
FAIL MADE-FROM: no upload-1080p.mp4.inputs.json (render_video.py writes one per film with the sha256 of every input): film or render again with render_video.py so the video is tied to its inputs
FAIL VIEWER-TEST: 2026-12-19_value_review_draft3t.md read script 600673c96685, not the current 91d8a2a13495: the final draft has no viewer test (Viewer test: PASS)
FAIL CONTRACT: SCREEN-CHANGED: 2026-12-19_fact_review_draft3u.md: Screen sha 28a7a7e1edca is not the screens now (a8e176d52660): spec.py / hook_page.py changed after this review read them. A fresh fact review of the screen text is needed: python3 scripts/review.py launch fac
FAIL CONTRACT: VALUE_REVIEW: 2026-12-19_value_review_draft3t.md is stale (it read script 600673c96685; the script now is 91d8a2a13495): a viewer test of the current version is needed (python3 scripts/review.py launch viewer content/<folder> --draft N)
FAIL CONTRACT: PICTURES-REVIEW: 2026-12-19_pictures_review_draft3t.md is stale: a pictures review of the screens as they are now is needed (python3 scripts/review.py launch pictures content/<folder> --attach <hook stills> --attach <chapter-break stills>)
FAIL STATE: state files are stale: run python3 scripts/state.py write
Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,
nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).
PRE-ALBERT: FAIL - do not send

```
