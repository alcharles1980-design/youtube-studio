# Opening test v2: checks on the film (render-engineer, 31 Dec 2026)

Film: WORK/anthropic/opening-test-v2.mp4 (sha256 a11a32008fa08c00, 69.8 s), phone copy opening-test-phone-v2.mp4. v1 kept as opening-test-v1.mp4. Nothing uploaded.
Filmed on Hugging Face: run anthropic-film-20261231T181834-7d3960, 5 of 6 parts (1 cached), cpu-upgrade, 11.25 job minutes, actual $0.0056, stated worst case $0.15.

## opening_check.py (run by render_video.py --opening)
```
41 visible changes in 69.8 s = 35.3 a minute (target 25+; a change counts when 25%+ of the pixels move)
longest stretch without a change: 4.2 s (target <= 4 s)
  SLOW: 4.2 s from 10.4 s
PACE: FAIL
LOUDNESS: -16.2 LUFS (target -16 +/- 1): PASS
CONTACT SHEET (a still every second; look at every one): /home/claude/youtube-studio-anth-pics/WORK/anthropic/opening-test-contact.jpg
NUMBER HOLDS: 8 declared, all hold 2.5 s+ with no undeclared scene change inside: PASS
  NOTE scene film: the hold times are typed by hand in visuals/hook_page.py, which this film is not built from. Each was tested for a cut on the film; whether they are the stretches that show a number is NOT JUDGED (compare them with the hook graphics of visuals/SCENES.yaml).
OPENING CHECK: FAIL
```
## Text fit, hook page
48 samples, 252 text boxes, 0 FAIL (text_fit.analyse on hook.html; text_fit.py measure skips the hook).

## Labels, read from frames of the film
- "Shown: NASA's Discover supercomputer, 2010": fading in 50.2 s, full about 50.3 to 51.8 s, gone 52.1 s (picture 50.13 to 52.13). Full strength about 1.5 s.
- Name card "Dario Amodei, chief executive": full only about 37.6 to 38.2 s.

## Pictures-stage precheck (5 FAIL of 27), none measured on the hook film
- variety_check, unique_images: need the body page (no voice/body.wav).
- text_fit: the video-wide record needs the body page; the hook is measured above.
- scene_similarity: 5 of 285 pictures have no embedding (torch is not on this machine).
- contract render (12 FAIL at the art-director's run): body page, pictures pack, scrap report, pictures review; and SCREEN-CHANGED (fact review r4 is stamped on the screens before the two fixes of 02cbb317).
