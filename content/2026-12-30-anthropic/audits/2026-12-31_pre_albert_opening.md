# pre_albert opening: FAIL (2026-12-31 18:20 ET)

- video: /home/claude/youtube-studio-anth-pics/WORK/anthropic/opening-test.mp4
- sha256: d9508b9dec77c0458c15f4f8fe2bca1d23999efc633a2786149e09c33253e319
- stored: not listed in media.json
- contact sheet: /home/claude/youtube-studio-anth-pics/WORK/anthropic/opening-test-contact.jpg

```
39 visible changes in 69.8 s = 33.5 a minute (target 25+; a change counts when 25%+ of the pixels move)
longest stretch without a change: 3.8 s (target <= 4 s)
PACE: PASS
loudness -16.2 LUFS (-0.2 from -16)

NOTE hook voice compared with the 13 hook lines by content and spoken form: same
NOTE narration used for the hook: hook_mix.wav (sha256 f56fcdc454de), from the video folder (voice/)
NOTE opening-test.mp4 was made from exactly the current 14 input files (by sha256, opening-test.mp4.inputs.json)
NOTE Scorecard review file 2026-12-30_scorecard_draft6.md accepted on the SPOKEN sha 51e235c541eb (scorecard read script 8dc5bf70b71a, not the script now (544645ae1875); Albert accepted the script (2026-12-30: "1. Yes") after the round limit, and the fact review of the script now (2026-12-31_fact_review_draft11_r8.md) is current and PASS)
NOTE PASS hook voice matches the current script (13 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS hook: narration 69.78 s, timings end 69.77 s, difference +0.00 s (limit 0.5 s)
NOTE PASS hook pictures (sum of hook_durs.json): narration 69.78 s, timings end 69.78 s, difference +0.00 s (limit 0.5 s)
NOTE NUMBER HOLDS: 9 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
NOTE NOTE scene film: the hold times are typed by hand in visuals/hook_page.py, which this film is not built from. Each was tested for a cut on the film; whether they are the stretches that show a number is NOT JUDGED (compare them with the hook graphics of visuals/SCENES.yaml).
NOTE WARN join_check: pasted-like (flaw V13: a sentence-by-sentence read; voice whole passages in one generation, pipeline/voice/assemble_joined.py). A warning only: Albert has not set a standard for V13; the references are two files of one video (NVIDIA hook, 14 Dec 2026), one voice, measured by this tool on 15 Dec 2026: a thin basis, to be widened with every new hook
FAIL VIEWER-TEST: 2026-12-30_value_review_draft9.md read script 4dc1a64ff56d, not the current 544645ae1875: the final draft has no viewer test (Viewer test: PASS)
FAIL MEDIA: opening-test.mp4 (sha256 d9508b9dec77) is not listed in media.json under files with that sha256: upload exactly this file to Hugging Face and list it as {"what", "sha256", "size"}
FAIL STATE: state files are stale: run python3 scripts/state.py write
Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,
nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).
PRE-ALBERT: FAIL - do not send

```
