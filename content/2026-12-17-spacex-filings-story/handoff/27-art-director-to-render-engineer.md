# Handoff: art-director to render-engineer (18 Dec 2026, section 4b hook page)

1. **Done:** `visuals/hook_page.py` for the hook: 13 shots over the 4 hook paragraphs (SpaceX in our lettering on the pad image; $19.6B and $14.6B bars to scale, inside the frame, held 2.6-2.8 s each; Kwajalein atoll and a 30-second stopwatch ring; filings/NASA/FAA covers and stamp; the question in four beats with the Analyst). 6 new drawn backgrounds (visuals/background_prompts.py, each looked at; dish_rooftops redrawn as _v2 because v1 was an office). Drawn people: none; no photo, no logo file.
2. **Checks run:** pace_check --opening PASS (55 a minute, longest stretch 2.7 s) and opening_check --holds-only PASS (6 holds) on a SILENT probe render fitted to the real hook_durs.json (29.4 s; audits/hook_page_pace_real_timings.txt); stills looked at (audits/hook_stills_1..3.jpg).
3. **Open doubts:** slam words are fractions of each paragraph, not synced to spoken-word times (hook_words.json/hook_punch.json punches are read; FOLLOW THE MONEY slam at 21.78 s lands on the records shot). Pad image rocket is cropped at the frame top (background only); small blot on the rocket body is cropped by the push-in: check in the render. NOT mine: the push of this branch was refused by pre-push (the voice-producer's box 'Hook voiced' ticked without Albert's words, plus test_pipeline_voice refusing a $0.20 job).
4. **For the next stage:** `render_video.py ... --opening` (page already fitted to the real voice; re-fit NUMBER_HOLDS only if the voice is re-timed), then the real-file opening_check and pace_check.
5. **Definition of done met:** yes, apart from the real-file render checks.
6. **Suggestion:** NEW: hook_page templates should compute NUMBER_HOLDS from the shot table (opening_check reads plain literals only), so a re-timed voice cannot leave stale holds.

Boxes for the showrunner (evidence): section 4b "visuals/hook_page.py built" ticked, with the dated line in status.md.
