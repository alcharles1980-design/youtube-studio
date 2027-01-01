# pre_albert opening: FAIL (2026-12-31 23:10 ET)

- video: /home/claude/wt/anthropic/WORK/anthropic/opening-test.mp4
- sha256: b5d374aeff876ec9a398fe4e900a142d1e0246e8c7b01fef3f41e675c7b69cc0
- stored: Hugging Face Greattests/youtube-studio-media videos/2026-12-30-anthropic/previews/opening-v9-hook.mp4
- contact sheet: /home/claude/wt/anthropic/WORK/anthropic/opening-test-contact.jpg

```
45 visible changes in 70.3 s = 38.4 a minute (target 25+; a change counts when 25%+ of the pixels move)
longest stretch without a change: 3.9 s (target <= 4 s)
PACE: PASS
loudness -16.2 LUFS (-0.2 from -16)

NOTE hook voice compared with the 13 hook lines by content and spoken form: same
NOTE narration used for the hook: hook_mix.wav (sha256 f56fcdc454de), from the video folder (voice/)
NOTE opening-test.mp4 was made from exactly the current 14 input files (by sha256, opening-test.mp4.inputs.json)
NOTE Scorecard review file 2026-12-30_scorecard_draft6.md accepted on the SPOKEN sha 51e235c541eb (scorecard read script 8dc5bf70b71a, not the script now (544645ae1875); Albert accepted the script (2026-12-30: "1. Yes") after the round limit, and the fact review of the script now (2026-12-31_fact_review_draft11_r12.md) is current and PASS)
NOTE PASS hook voice matches the current script (13 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS hook: narration 69.78 s, timings end 69.77 s, difference +0.00 s (limit 0.5 s)
NOTE PASS hook pictures (sum of hook_durs.json): narration 69.78 s, timings end 69.78 s, difference +0.00 s (limit 0.5 s)
NOTE NUMBER HOLDS: 10 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
NOTE NOTE scene film: the hold times are typed by hand in visuals/hook_page.py, which this film is not built from. Each was tested for a cut on the film; whether they are the stretches that show a number is NOT JUDGED (compare them with the hook graphics of visuals/SCENES.yaml).
NOTE join_check: no voice/hook.wav with voice/hook_sentences.json in /home/claude/wt/anthropic/content/2026-12-30-anthropic: joins not measured (V13)
NOTE opening-test.mp4 is on Hugging Face as videos/2026-12-30-anthropic/previews/opening-v9-hook.mp4 with the same sha256
FAIL VIEWER-TEST: 2026-12-30_value_review_draft9.md read script 4dc1a64ff56d, not the current 544645ae1875: the final draft has no viewer test (Viewer test: PASS)
FAIL STATE: state files are stale: run python3 scripts/state.py write
Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,
nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).
PRE-ALBERT: FAIL - do not send

```
