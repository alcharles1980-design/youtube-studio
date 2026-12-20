# pre_albert render: FAIL (2026-12-20 03:21 ET)

- video: /home/claude/youtube-studio-video-spacex-filings/WORK/full_v2/phone-720p.mp4
- sha256: 8b14f604b3090a2aa7beac079d6fc7cac4cbb9ec17dc98d50a6f5ec5263fc352
- stored: Hugging Face Greattests/youtube-studio-media videos/2026-12-17-spacex-filings-story/previews/full-v2-phone-720p.mp4
- contact sheet: none found next to the video

```
649 visible changes in 1009.5 s = 38.6 a minute (target 15+)
longest stretch without a change: 8.2 s (target <= 8 s)
  SLOW: 8.2 s from 434.8 s
  minute 1: 38
  minute 2: 46
  minute 3: 43
  minute 4: 52
  minute 5: 49
  minute 6: 39
  minute 7: 40
  minute 8: 47
  minute 9: 32
  minute 10: 40
  minute 11: 35
  minute 12: 42
  minute 13: 31
  minute 14: 24
  minute 15: 33
  minute 16: 38
PACE: FAIL
loudness -16.4 LUFS (-0.4 from -16)

NOTE narration used for the body: body.wav (sha256 2e194bc1b871), from the video folder (voice/)
NOTE narration used for the hook: hook_mix.wav (sha256 ca33f6e2a568), from the video folder (voice/)
NOTE phone-720p.mp4 was made from exactly the current 9 input files (by sha256, phone-720p.mp4.inputs.json)
NOTE WARN: body pace under the R1 numbers (15 a minute, no 8 s gap): this video 649 visible changes in 1009.5 s = 38.6 a minute; the approved pilot body measures 4.9 a minute, longest gap 32.5 s. Albert sets the band; not a failure.
NOTE PASS hook voice matches the current script (5 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS hook: narration 36.27 s, timings end 36.25 s, difference +0.02 s (limit 0.5 s)
NOTE PASS hook pictures (sum of hook_durs.json): narration 36.27 s, timings end 36.25 s, difference +0.02 s (limit 0.5 s)
NOTE PASS body voice matches the current script (158 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS body: narration 969.17 s, timings end 969.15 s, difference +0.02 s (limit 0.5 s)
NOTE NUMBER HOLDS: 5 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
NOTE phone-720p.mp4 is on Hugging Face as videos/2026-12-17-spacex-filings-story/previews/full-v2-phone-720p.mp4 with the same sha256
FAIL SCORECARD: 2026-12-19_scorecard_draft3x.md read script ceece67433fc, not the current f5277baf9362: the final draft has no cold review (85+ and fact integrity PASS)
FAIL VIEWER-TEST: 2026-12-19_value_review_draft3x.md read script ceece67433fc, not the current f5277baf9362: the final draft has no viewer test (Viewer test: PASS)
FAIL CONTRACT: PICTURES-REVIEW: 2026-12-20_pictures_review_draft4.md is not a pass (Pictures review: FIX FIRST): fix, then a new fresh review
FAIL STATE: state files are stale: run python3 scripts/state.py write
Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,
nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).
PRE-ALBERT: FAIL - do not send

```
