> Historical (v1 hook, 12 Dec 2026). The current voice and opening process: channel/QUALITY_STANDARD.md and pipeline/voice/README.md.

# Buffett pilot: first 48 seconds (render test, 12 Dec 2026)

How it was made (all free, in the workspace):
1. Voice: Kokoro am_fenrir 0.9, one call per whole sentence (splitting mid-sentence sounds wrong); each beat's
   time = its share of the sentence's words. 16 beats = 48 s.
2. Picture: page.py writes hook.html: one JS scene function per beat, render(t) draws any moment; ink drawings,
   Anton numbers, Analyst faces from the brand skill. Every scene animates (counters, growth, pops).
3. shoot.py steps the clock at 30 fps in headless Chromium, JPEG frames straight into ffmpeg (x264 veryfast),
   then the narration is muxed in. 1,440 frames rendered in about 80 s.
Learned: measured pace is about 210-230 words a minute; 16 beats took 48 s (not the 36 s estimated).
Next: turn the scene functions into reusable templates driven by beats.csv.
