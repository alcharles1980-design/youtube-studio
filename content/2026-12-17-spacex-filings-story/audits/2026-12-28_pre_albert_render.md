# pre_albert render: FAIL (2026-12-28 22:10 ET)

- video: /home/claude/v5_build/final/phone-720p.mp4
- sha256: 2ccb586af332706999292869cb05f4a51dc9b805ff33a96d2e97371013bc61bc
- stored: Hugging Face Greattests/youtube-studio-media videos/2026-12-17-spacex-filings-story/previews/full-v5-phone-720p.mp4
- contact sheet: none found next to the video

```
478 visible changes in 936.5 s = 30.6 a minute (target 30+; a change counts when 25%+ of the pixels move)
longest stretch without a change: 14.0 s (target <= 5 s)
  SLOW: 6.4 s from 130.8 s
  SLOW: 5.4 s from 158.6 s
  SLOW: 5.0 s from 252.6 s
  SLOW: 6.6 s from 271.6 s
  SLOW: 9.8 s from 300.4 s
  SLOW: 5.2 s from 354.6 s
  SLOW: 5.2 s from 366.6 s
  SLOW: 8.8 s from 391.2 s
  SLOW: 7.0 s from 400.6 s
  SLOW: 7.6 s from 415.4 s
  SLOW: 7.2 s from 429.0 s
  SLOW: 8.2 s from 500.0 s
  SLOW: 7.4 s from 542.2 s
  SLOW: 10.2 s from 550.2 s
  SLOW: 6.2 s from 584.4 s
  SLOW: 6.6 s from 605.2 s
  SLOW: 14.0 s from 630.4 s
  SLOW: 10.4 s from 716.0 s
  SLOW: 6.4 s from 754.0 s
  SLOW: 7.0 s from 764.8 s
  SLOW: 6.2 s from 774.8 s
  SLOW: 6.4 s from 784.6 s
  SLOW: 5.2 s from 804.8 s
  SLOW: 8.6 s from 844.8 s
  SLOW: 8.8 s from 885.6 s
  SLOW: 5.6 s from 902.4 s
  SLOW: 7.0 s from 916.4 s
  SLOW: 9.6 s from 924.2 s
  minute 1: 36
  minute 2: 38
  minute 3: 26  <- under target
  minute 4: 32
  minute 5: 28  <- under target
  minute 6: 32
  minute 7: 30
  minute 8: 35
  minute 9: 31
  minute 10: 27  <- under target
  minute 11: 31
  minute 12: 36
  minute 13: 25  <- under target
  minute 14: 32
  minute 15: 27  <- under target
PACE: FAIL
loudness -16.7 LUFS (-0.7 from -16)

NOTE narration used for the body: body.wav (sha256 46ed241ba05f), from the video folder (voice/)
NOTE narration used for the hook: hook_mix.wav (sha256 b07fd40cd608), from the video folder (voice/)
NOTE Scorecard review file 2026-12-28_scorecard_draft5c.md accepted on the SPOKEN sha b8d567f12781 (scorecard read script d08eee9097fa, not the script now (2f8a3a0bb954); Albert accepted the script (2026-12-28: "Yes, I accept the V5 script.") after the round limit, and the fact review of the script now (2026-12-28_fact_review_draft5d_r7.md) is current and PASS)
NOTE WARN: body pace under the R1 numbers (15 a minute, no 8 s gap): this video 478 visible changes in 936.5 s = 30.6 a minute; the approved pilot body measures 4.9 a minute, longest gap 32.5 s. Albert sets the band; not a failure.
NOTE PASS hook voice matches the current script (5 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS hook: narration 38.38 s, timings end 38.39 s, difference -0.00 s (limit 0.5 s)
NOTE PASS hook pictures (sum of hook_durs.json): narration 38.38 s, timings end 38.38 s, difference +0.00 s (limit 0.5 s)
NOTE PASS body voice matches the current script (170 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS body: narration 898.15 s, timings end 898.15 s, difference -0.00 s (limit 0.5 s)
NOTE NUMBER HOLDS: 3 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
NOTE NOTE headline: SpaceX spent $19.6bn on building: a cut at 2.80 s (score 0.33) inside the hold 0.2-5 s, declared the same figure: the headline stays while the photo behind it changes once
NOTE phone-720p.mp4 is on Hugging Face as videos/2026-12-17-spacex-filings-story/previews/full-v5-phone-720p.mp4 with the same sha256
FAIL MADE-FROM: visuals/hook_page.py changed after the video was made (sha256 differs): film it again
FAIL VIEWER-TEST: 2026-12-19_value_review_draft3x.md read script ceece67433fc, not the current 2f8a3a0bb954: the final draft has no viewer test (Viewer test: PASS)
FAIL CONTRACT: SCREEN-CHANGED: 2026-12-28_fact_review_draft5d_r7.md: Screen sha 56b4473a3db5 is not the screens now (d3a0d730b447): a screen file (visuals/*.py, or for a scene video SCENES.yaml or visuals/v5/) changed after this review read them. A fresh fact review of the s
FAIL CONTRACT: SCENE-UNMEASURED: event pictures in the right place (SCENE-EVENTS): no field says which words an archive picture belongs at, so nothing was measured (only Albert may drop it)
FAIL CONTRACT: FRAME hook/11.52s: bare 25%, cards 1 ; a card at (1152,608) is 100% empty (over 40%)
FAIL CONTRACT: FRAME body/98.02s: bare 23%, cards 1 ; a card at (352,512) is 100% empty (over 40%)
FAIL CONTRACT: FRAME body/134.21s: bare 53%, cards 0 ; 53% of the frame is bare background (over 45%)
FAIL CONTRACT: FRAME body/159.21s: bare 34%, cards 1 ; 34% bare background (over 30%); a card at (1344,704) is 47% empty (over 40%)
FAIL CONTRACT: FRAME body/171.06s: bare 86%, cards 0 ; 86% of the frame is bare background (over 45%)
FAIL CONTRACT: FRAME body/191.32s: bare 67%, cards 0 ; 67% of the frame is bare background (over 45%)
FAIL CONTRACT: and 26 more FAIL lines: python3 pipeline/qa/contract_check.py <folder> --stage voice
FAIL STATE: state files are stale: run python3 scripts/state.py write
Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,
nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).
PRE-ALBERT: FAIL - do not send

```
