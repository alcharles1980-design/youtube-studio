# pre_albert render: FAIL (2026-12-22 00:54 ET)

- video: /home/claude/ys-spacex-pub/WORK/spacex-v4/upload-1080p.mp4
- sha256: 5a3c12adbc32b4704b6a66a3c72d676e4a21c2bf2d120dd43f787b12a512305e
- stored: Hugging Face Greattests/youtube-studio-media videos/2026-12-17-spacex-filings-story/previews/full-v4-repair-upload-1080p.mp4
- contact sheet: none found next to the video

```
756 visible changes in 1009.5 s = 44.9 a minute (target 30+; a change counts when 25%+ of the pixels move)
longest stretch without a change: 6.1 s (target <= 5 s)
  SLOW: 6.1 s from 1003.4 s
  minute 1: 45
  minute 2: 49
  minute 3: 50
  minute 4: 46
  minute 5: 43
  minute 6: 38
  minute 7: 37
  minute 8: 50
  minute 9: 45
  minute 10: 47
  minute 11: 47
  minute 12: 45
  minute 13: 44
  minute 14: 47
  minute 15: 39
  minute 16: 52
PACE: FAIL
loudness -16.4 LUFS (-0.4 from -16)

NOTE narration used for the body: body.wav (sha256 2e194bc1b871), from the video folder (voice/)
NOTE narration used for the hook: hook_mix.wav (sha256 ca33f6e2a568), from the video folder (voice/)
NOTE upload-1080p.mp4 was made from exactly the current 9 input files (by sha256, upload-1080p.mp4.inputs.json)
NOTE WARN: body pace under the R1 numbers (15 a minute, no 8 s gap): this video 756 visible changes in 1009.5 s = 44.9 a minute; the approved pilot body measures 4.9 a minute, longest gap 32.5 s. Albert sets the band; not a failure.
NOTE PASS hook voice matches the current script (5 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS hook: narration 36.27 s, timings end 36.25 s, difference +0.02 s (limit 0.5 s)
NOTE PASS hook pictures (sum of hook_durs.json): narration 36.27 s, timings end 36.25 s, difference +0.02 s (limit 0.5 s)
NOTE PASS body voice matches the current script (158 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS body: narration 969.17 s, timings end 969.15 s, difference +0.02 s (limit 0.5 s)
NOTE NUMBER HOLDS: 7 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
NOTE upload-1080p.mp4 is on Hugging Face as videos/2026-12-17-spacex-filings-story/previews/full-v4-repair-upload-1080p.mp4 with the same sha256
FAIL SCORECARD: 2026-12-19_scorecard_draft3x.md read script ceece67433fc, not the current f5277baf9362: the final draft has no cold review (85+ and fact integrity PASS)
FAIL VIEWER-TEST: 2026-12-19_value_review_draft3x.md read script ceece67433fc, not the current f5277baf9362: the final draft has no viewer test (Viewer test: PASS)
FAIL CONTRACT: PICTURES-REVIEW: 2026-12-20_pictures_review_draft4_r3.md is stalescreen: Screen sha 4e110450d561 is not the screens now (994e245f526d): a screen file (visuals/*.py) changed after this review read them: a pictures review of the screens as they are now is needed
FAIL STATE: state files are stale: run python3 scripts/state.py write
Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,
nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).
PRE-ALBERT: FAIL - do not send

```
