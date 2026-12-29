# pre_albert render: FAIL (2026-12-29 04:05 ET)

- video: /home/claude/v6_build/final/phone-720p.mp4
- sha256: 2d430a788a379b7ffceeb87d33bfd592c5f31332708e576357095ffd61f31a8e
- stored: Hugging Face Greattests/youtube-studio-media videos/2026-12-17-spacex-filings-story/previews/full-v6-phone-720p.mp4
- contact sheet: none found next to the video

```
512 visible changes in 992.2 s = 31.0 a minute (target 30+; a change counts when 25%+ of the pixels move)
longest stretch without a change: 5.0 s (target <= 5 s)
  allowed inside building graphics (up to 12 s): 23 stretch(es), longest 10.0 s, from 53.2, 148.6, 367.6, 460.4, 470.0, 484.8, 498.0, 527.2, 581.0, 623.2, 631.2, 665.2, 686.0, 710.6, 809.2, 847.0, 858.6, 867.8, 877.8, 937.8, 978.4, 1009.4, 1017.0 s
  allowed on one normal picture (up to 6 s): 2 stretch(es), longest 5.4 s, from 64.0, 424.2 s
  1 picture change(s) of the scene plan counted that the scene score missed, at 298.9 s
  minute 1: 38
  minute 2: 33
  minute 3: 29  <- under target
  minute 4: 36
  minute 5: 31
  minute 6: 33
  minute 7: 33
  minute 8: 27  <- under target
  minute 9: 37
  minute 10: 24  <- under target
  minute 11: 31
  minute 12: 32
  minute 13: 32
  minute 14: 27  <- under target
  minute 15: 28  <- under target
  minute 16: 26  <- under target
PACE: PASS
loudness -16.7 LUFS (-0.7 from -16)

NOTE narration used for the body: body.wav (sha256 00e40d62608a), from the video folder (voice/)
NOTE narration used for the hook: hook_mix.wav (sha256 7b40c058b3df), from the video folder (voice/)
NOTE phone-720p.mp4 was made from exactly the current 20 input files (by sha256, phone-720p.mp4.inputs.json)
NOTE Scorecard review file 2026-12-28_scorecard_draft5c.md accepted on the SPOKEN sha b8d567f12781 (scorecard read script d08eee9097fa, not the script now (903679a63023); Albert accepted the script (2026-12-28: "Yes, I accept the V5 script.") after the round limit, and the fact review of the script now (2026-12-29_fact_review_draft6c_r3.md) is current and PASS)
NOTE PASS hook voice matches the current script (5 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS hook: narration 37.56 s, timings end 37.56 s, difference +0.00 s (limit 0.5 s)
NOTE PASS hook pictures (sum of hook_durs.json): narration 37.56 s, timings end 37.56 s, difference +0.00 s (limit 0.5 s)
NOTE PASS body voice matches the current script (188 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS body: narration 991.90 s, timings end 991.90 s, difference -0.00 s (limit 0.5 s)
NOTE NUMBER HOLDS: 3 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
NOTE phone-720p.mp4 is on Hugging Face as videos/2026-12-17-spacex-filings-story/previews/full-v6-phone-720p.mp4 with the same sha256
FAIL VIEWER-TEST: 2026-12-19_value_review_draft3x.md read script ceece67433fc, not the current 903679a63023: the final draft has no viewer test (Viewer test: PASS)
FAIL CONTRACT: SCREEN-CHANGED: 2026-12-29_fact_review_draft6c_r3.md: Screen sha 1cff4ae87c5a is not the screens now (8234e78d683b): a screen file (visuals/*.py, or for a scene video SCENES.yaml or visuals/v5/) changed after this review read them. A fresh fact review of the s
FAIL CONTRACT: NUMBERS: 0.017 is drawn on screen at p47.4.1 ("0.017") but is not in the script, its Sources or the ledger
FAIL CONTRACT: NUMBERS: 0.085 is drawn on screen at p20.2.1 ("0.085") but is not in the script, its Sources or the ledger
FAIL CONTRACT: NUMBERS: 0.113 is drawn on screen at p13.2.1 ("0.113") but is not in the script, its Sources or the ledger
FAIL CONTRACT: NUMBERS: 0.148 is drawn on screen at p08.2.1 ("0.148") but is not in the script, its Sources or the ledger
FAIL CONTRACT: NUMBERS: 0.285 is drawn on screen at p20.2.1 ("0.285") but is not in the script, its Sources or the ledger
FAIL CONTRACT: NUMBERS: 0.308 is drawn on screen at p08.2.1 ("0.308") but is not in the script, its Sources or the ledger
FAIL CONTRACT: NUMBERS: 0.377 is drawn on screen at p47.4.1 ("0.377") but is not in the script, its Sources or the ledger
FAIL CONTRACT: and 109 more FAIL lines: python3 pipeline/qa/contract_check.py <folder> --stage voice
FAIL STATE: state files are stale: run python3 scripts/state.py write
Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,
nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).
PRE-ALBERT: FAIL - do not send

```
