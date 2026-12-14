# YouTube Studio: roadmap

## Before video 2 (from the cold-start test, 13 Dec 2026): tooling a new topic needs
Each item is a gap a fresh session hit when planning "How index funds took over Wall Street". Fix in this order:
1. ~~Render engine: pilot-only scene kinds~~ DONE 13 Dec 2026: timeline, float, ruler, years, formula, paper card and end
   card take their words, numbers and sources from the spec; `build.py` stops when a field is missing (engine README).
2. ~~Check-stills prep tool~~ DONE: `pipeline/qa/stills_prep.py` (timings on a zz- copy, the sentence-to-overlay map,
   sheets) and, since 13 Dec 2026, `pipeline/qa/seam_stills.py` (gate 7b: hold map and seam sheets).
3. ~~Opening test~~ DONE 13 Dec 2026: `render_video.py VIDEO WORK --opening` -> `WORK/opening-test.mp4` and a phone copy
   (uses `voice/hook_mix.wav` when it exists).
4. Shorts: a 9:16 re-layout, burned-in captions, a new voiced first line, folder convention, link to the long video.
   Until then Shorts are blocked (QUALITY_STANDARD section 3).
5. ~~Hook page~~ DONE 13 Dec 2026: `content/_template/visuals/hook_page.py`, seven scene types from a SCENES list, with the
   pilot's crossfade and punch layer; its header is the how-to note.
6. `research/video-notes/watchrun.py`: take the watch list, output folder and tool path as arguments.
7. `listen_check.py`: the NUMBER? flag fired when Whisper wrote digits for spoken words. Partly fixed 13 Dec 2026: Whisper's
   "10 ,000" is joined and only a script number missing from what was heard is flagged ("a hundred" -> "100" no longer
   fires), and "11 dollars and 50 cents" is read as 11.50. Done.
8. A stills check that flags stamps past x 1920 and stamps overlapping each other or the headline (v5 review: 3 cases;
   v6 draft: the headline strip over the paper card). Partly covered 13 Dec 2026 by the seam sheets of `seam_stills.py`
   (looked at by eye). Still open: an automatic overlap check that reads every overlay's box from the page (DOM).
9. Shorts plan and tools: research/2026-12-13_shorts-tools.md (on hold: Albert).
10. A watch-and-listen AI reviewer that is actually reliable: `gemini_review.py` failed its v5 test (0 of 4 notes, 3
    invented slips). Retry only with a new model or prompt, scored against Albert's v5 notes (`PILOT_LESSONS.md` rows 7-12,
    26-27, 36-37) before it becomes a gate again.
Done on 13 Dec 2026: voice job crash (ONLY) fixed; `pipeline/voice/launch_job.py`; seeds job writes its own tar;
assemble.py writes hook_sentences.json / body_sentences.json; listen_check path; UPLOAD template; zz- copies ignored.

## Phase 1: setup (now)
- [x] Repo from agent-team-template; project registered
- [x] Channel bible draft (`channel/`), pipeline doc, video folder template, production playbook
- [x] youtube-agent-skill (11 skills) installed in the repo
- [x] Research saved: niches, top earners, video tools, AI clip pricing
- [ ] Albert merges the setup PR

## Phase 2: first channel
- [ ] Choose the niche from `research/` (decision in memory/DECISIONS.md)
- [ ] Channel name, Google account, branding (logo, banner, colours in `channel/STYLE.md`)
- [ ] Rewrite `channel/voice.md` once three videos exist
- [ ] Google Cloud project + YouTube Data API + OAuth refresh token; start the API compliance audit

## Phase 3: the pipeline as skills (one per stage; skill-smith)
- [ ] `video-render`: script beats → animated scenes (pipeline/render) → MP4
- [ ] `voiceover`: Chatterbox voice D at the R13 settings (pipeline/voice/: four takes, pick_takes.py, gaps by meaning), timed per line
- [ ] `ai-clips`: Kie.ai (Seedance/Kling/Veo) and Wan for realistic shots, with cost quotes
- [ ] `thumbnail`: designed in code, checked with /yt-package
- [ ] `upload`: YouTube Data API with schedule, thumbnail, captions; GitHub Action for scheduled publishing
- [ ] `video-end-to-end`: topic → uploaded private video, one command

## Phase 4: run and learn
- [ ] 30 videos on the chosen niche (Shorts + long), retro after each
- [ ] Weekly /yt-retention and /yt-audit on real analytics; business tracker updated
- [ ] Decide: scale, change niche, or add a second channel (same repo, `channel/<name>/`)
