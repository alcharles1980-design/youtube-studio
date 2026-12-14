# What the top videos do (Gemini watched them, 12 Dec 2026)

Since 14 Dec 2026 the runner is `python3 pipeline/research/watch_notes.py` (list, output folder and tool as arguments; `watchrun.py` was removed).
Method (12 Dec): `watchrun.py` sent each proof video (watchlist.json) to Gemini in 5-minute parts through the /watch tool
(tools/claude-video, GEMINI_API_KEY in ~/.config/watch/.env). One file per part: key points with timestamps, hook,
scene-by-scene visuals, pacing, weak spots. Gemini free tier = 20 parts a day; whole videos in one call time out here.
Done: BlackRock, Costco, Enron, Buffett (whole); stock market 10/17 min, index funds 5/14, US debt 5/15.
To do (as written on 12 Dec): the rest of those three, Medallion, compounding, Lehman.
The notes here are named name_NN.md in 5-minute parts by the old runner, which was removed on 14 Dec 2026. The new
runner names a note by the seconds it covers and does NOT pick these up: a run on this list would watch the 33 finished
parts again (about a day and a half of the free allowance), so only run it for videos not yet noted, in a new folder
(`python3 pipeline/research/watch_notes.py run research/video-notes/watchlist.json --out <new folder> --ask notes`).
These notes are research on what viewers expect. Our scripts come from primary sources, never from these videos.

## Patterns across the videos
- **Pace:** the picture changes every 2-4 seconds (1.5 s in montages); talking heads rarely hold past 6-8 s.
  A 15-minute video needs roughly 250-400 visual beats: our pipeline must make charts, the Analyst and B-roll fast.
- **Hook (first 30 s):** a huge number made concrete ("$10.6T, more than half of US GDP"; "$500 a second since
  year 1 still falls short"), then a twist or tension ("it was all a scam"; "it's not who you think").
- **Visual language:** cream/paper-texture charts, big bold numbers, document and filing screenshots with
  highlights, archive footage, simple analogies acted out (lemonade stand, village IOUs, Monopoly board).
- **Common weak spots we can beat:** wrong or unsourced figures on screen (an Nvidia stake shown as 74.77%), no
  dates on numbers, one-sided claims presented as settled, key mechanisms only sketched (Buffett's float, Enron's
  accounting). Our edge: correct, dated, sourced numbers on screen and the mechanism explained properly.
