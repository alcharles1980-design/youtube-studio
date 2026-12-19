# pre_albert opening: FAIL (2026-12-18 23:44 ET)

- video: /home/claude/youtube-studio-video-spacex-filings/WORK/opening-test.mp4
- sha256: 7c9b43da82e3d76c18fda9c2e152e1899c1636c51867aec47dff29eb2db415e8
- stored: not listed in media.json
- contact sheet: /home/claude/youtube-studio-video-spacex-filings/WORK/opening-test-contact.jpg

```
27 visible changes in 29.3 s = 55.2 a minute (target 25+)
longest stretch without a change: 2.7 s (target <= 4 s)
PACE: PASS
loudness -16.0 LUFS (+0.0 from -16)

NOTE hook voice compared with the 4 hook lines by content and spoken form: same
NOTE narration used for the hook: hook_mix.wav (sha256 a3a1ba8ac95a), from the video folder (voice/)
NOTE opening-test.mp4 was made from exactly the current 8 input files (by sha256, opening-test.mp4.inputs.json)
NOTE Viewer-test review file 2026-12-18_value_review_draft3o.md accepted on the full Script sha 06907713904d
NOTE PASS hook voice matches the current script (4 lines, by text and by spoken form where the voiced rows record it)
NOTE PASS hook: narration 29.38 s, timings end 29.36 s, difference +0.02 s (limit 0.5 s)
NOTE PASS hook pictures (sum of hook_durs.json): narration 29.38 s, timings end 29.36 s, difference +0.02 s (limit 0.5 s)
NOTE NUMBER HOLDS: 6 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
NOTE WARN join_check: joined-like. A warning only: Albert has not set a standard for V13; the references are two files of one video (NVIDIA hook, 14 Dec 2026), one voice, measured by this tool on 15 Dec 2026: a thin basis, to be widened with every new hook
FAIL SCORECARD: 2026-12-18_scorecard_draft3m.md read script 5510e0816d86, not the current 06907713904d: the final draft has no cold review (85+ and fact integrity PASS)
FAIL CONTRACT: SCORECARD: 2026-12-18_scorecard_draft3m.md is stale (it read script 5510e0816d86; the script now is 06907713904d): a cold review of the current version is needed (python3 scripts/review.py launch cold content/<folder> --draft N)
FAIL MEDIA: opening-test.mp4 (sha256 7c9b43da82e3) is not listed in media.json under files with that sha256: upload exactly this file to Hugging Face and list it as {"what", "sha256", "size"}
Still to do by eye and ear before sending (no script can): stills every 1-2 s looked at (to scale, in frame,
nothing clipped, right people); listen to the whole piece once (joined-up, natural, no misreads).
PRE-ALBERT: FAIL - do not send

```
