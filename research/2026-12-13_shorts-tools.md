# Shorts: rules, tools and a build plan (13 Dec 2026)

Albert, 13 Dec 2026 03:48 ET: "hold" on making Shorts until he has seen v5; research the tools meanwhile.
Nothing here is installed or adopted yet. Outside repos were read for ideas only (QUALITY_STANDARD section 5).

## YouTube's rules that shape the tool (checked 13 Dec 2026)
- A Short is any square or vertical video of 3 minutes or less (YouTube Help 15424877). 1080x1920 is the standard size.
- Shorts in the feed earn from Shorts-feed ads, separately from long-form (YouTube Help 12504220).
- The "Related video" setting in YouTube Studio puts a clickable link on a Short to any long video on the channel
  (YouTube blog, related-videos traffic guide). Every Short we post links to its long video this way.
- Reused content: the policy is about other people's material and mass-produced, templated uploads. YouTube has not
  said anything specific about Shorts cut from your own long videos (Search Engine Journal, Oct 2026; Outlierkit).
  So each Short must be a real new piece: its own first line, re-laid pictures, captions, not a raw crop.
- Data on whether Shorts lift long videos is mixed: Metricool (2026, ~800k videos) finds the Shorts feed drives 61% of
  views and a steady Shorts habit lines up with higher long-form views; AIR Media-Tech (18,000 channels) finds
  long-form-only channels grew faster in some categories (science and tech +16%). Treat Shorts as a test and watch
  our own analytics.

## Tools looked at (ideas only)
| Tool | What it does | Licence | Take |
|---|---|---|---|
| captacity (unconv) | Whisper word timings + MoviePy captions for Shorts | MIT | idea: one highlighted word at a time |
| ai-video-captions (nicolaigaina) | faster-whisper word timings, pysubs2 ASS with per-word animation, FFmpeg burn | see repo | closest to what we need; we already have faster-whisper |
| subcap | aligns a known transcript to audio (wav2vec2), ASS, FFmpeg | see PyPI | idea: we know the exact script, so align it rather than transcribe |
| UACE, captify, shortcap | similar caption engines | various | nothing we need beyond the above |
None is needed as a dependency: our ffmpeg already has libass (the `ass` and `subtitles` filters), and
`pipeline/qa/listen_check.py` already runs faster-whisper. pysubs2 (small, MIT) is optional; plain ASS text is enough.

## Build plan (after Albert has seen v5 and says go)
1. **9:16 page**: a portrait version of the render engine's page (1080x1920): background cropped to the subject's
   side, headline strip at the top, cards stacked in the middle third, captions in the lower third (the old pilot's
   Shorts layout: caption box near y 1650), nothing in the bottom ~250 px where YouTube puts its buttons.
2. **Captions**: word timings from faster-whisper on our own voice, snapped to the script's exact words (we know them),
   2-4 words a line, the current word highlighted in the brand yellow, Anton font; burned in with ffmpeg's `ass` filter.
3. **A new first line** voiced for each Short (R13, four takes), surprise in under 2 seconds; the rest reuses the
   long video's takes for that passage.
4. **Folder**: `content/<video>/shorts/NN-<slug>/` with its own spec, lines, status.md (template boxes, "n/a (Short)"
   for chapters) and UPLOAD.md with the Related video link noted.
5. **Gates**: the same as a video, sized down: script cold review, pictures cold review, the whole Short as its
   opening test for Albert.
Candidate moments from v5 (Albert to choose): paid $7.3B to hold $176B; the 1/8-of-a-dollar grudge that cost ~$100B;
the locked door in 1951; the loan where the lender pays you; cheaper than the US government; "not a day's experience".
