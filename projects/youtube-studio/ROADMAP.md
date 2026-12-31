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
6. ~~The old watch runner (watchrun.py in research/video-notes): take the watch list, output folder and tool path as arguments.~~ Done 14 Dec 2026: `pipeline/research/watch_notes.py`.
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

## After the system review (13 Dec 2026): what the engine still lacks, in order of value
The review's report: `research/2026-12-13_system-review.md`. Built that day: the engine and board (`channel/ENGINE.md`),
gate 11b safety (`pipeline/qa/safety_check.py`, compliance review), upload extras and captions
(`pipeline/publish/publish_prep.py`), the results log (`scripts/scoreboard.py`, `channel/GROWTH.md`), the launch list
(`channel/LAUNCH.md`), the publish guard, CI running the repo check.
1. **The channel itself** (Albert: `channel/LAUNCH.md`). Nothing earns until it exists; the pilot is waiting on it.
2. **The pilot's last 20 seconds for video 2 onwards**: every new video's close is built as the template now has it (end
   card 15-20 s, naming a video that will exist). No tool is missing; it is checked by `publish_prep.py` and gate 11b.
3. **Numbers in without typing**: once the channel exists and is connected to vidIQ or Nexlev, fill
   `business/scoreboard.csv` from their "my channel" analytics tools instead of by hand (a feed card in `data/` first).
4. **Upload as a private draft by API** (Phase 3 `upload`): needs a Google Cloud project, OAuth, and YouTube's API audit
   before API uploads can be public; needs Albert's yes; the publish guard's rule changes only by his decision.
   (Changed 2 Nov 2026: the audit is no longer needed for a public upload and an upload with no privacy setting is
   public, so the tool must set private itself and be run only by Albert: `channel/POLICY.md` second read, point A.)
5. **A real retention loop**: `/yt-retention` on the first exports; the hook and chapter rules get their first test
   against real viewers at 3 videos (rewrite `channel/voice.md` then, as Phase 2 says).
6. **Community tab, comments and a second language** (GROWTH.md section 7): levers not pulled; decide after 5 videos.

## After the gap audit (14 Dec 2026): the skeleton, what is ours, the evidence
Record: `research/2026-12-14_gap-audit.md`. Built that day: `channel/VALUE.md`, `channel/EVIDENCE.md`, `data/SOURCES.md`,
`pipeline/facts/facts.py`, `research/structure/` and `pipeline/research/structure_study.py`, blueprint versions and
Evidence blocks, structure choices per video, POLICY's third read, the upload-day check.
1. **The first full structure study: company stories** (18 videos, `research/structure/sample_A.csv`; two coders;
   `compare A --write`). Blocked on transcripts until 17 Dec (free allowance) unless Albert spends vidIQ credits.
   Then one study per type before that type's first video: disasters (Madoff is 4th), founders, explainers.
2. **Tighten the three unreliable codebook fields** (when the question is stated, how many parts, where the turn
   lands): they need transcripts, not notes, and sharper questions.
3. **Video 2 uses all of it for real:** the value plan, our own pull, structure choices, the viewer test, the
   upload-day check. Afterwards: which checks earned their place.
4. **Readers for 13F holdings and Form 4** (founders and investors) and a page-saver for sources, when a video first needs them.
5. **Albert's decisions** (gap audit, "Still open"): title mix cap, a cleared source for share prices, research-lab
   results in videos, logos, an economy-news fast lane, the audience, a real SEC contact address, a free BLS key.
6. **A measured pace study** (rule R1 rests on a tool that failed our own test): frame differences on rival videos, hits against ordinary.
7. **A second picture maker** as a fallback (one maker draws every background), and rotating the two pasted keys.

## After the agents-and-tools research (13 Dec 2026): the team, in the order it earns its keep
Record: `research/2026-12-13_agents-and-tools.md`. Built that day, all on trial: the claims ledger and
`pipeline/qa/contract_check.py`; 15 specialist agents and `channel/TEAM.md`; the handoff note; the training loop
(`evals/`, `scripts/evals.py`); the review pack (`pipeline/qa/review_pack.py`); the voice engine pinned; the policy
page's second read.
1. **Video 2 is the trial.** Use the ledger from the first fact, the three contract checks, a handoff note per stage
   and a gate-log row per section. Afterwards: did Albert's notes fall (target 4 or fewer; the pilot's v5 had 8)?
   Which checks fired, which were noise? Then Albert confirms, changes or drops each part.
2. **Turn the 27 lessons held by words only into checks or examples, and prove the 29 that only name a tool**
   (`evals/LESSONS_INDEX.md`; the coach, at most one change a week, each with a golden case). First golden cases for the
   12 specialists that have none.
3. **By video 5:** script rules as lint (Vale or our own `ai_tells.py` grown; textstat for sentence length); OCR of
   stills against the ledger and for phone-size legibility; captions against the audio by word error rate; Albert's
   notes compared with what the reviewers said (the judge check); the first scorecard read.
4. **The voice's future (Albert's decisions):** our own copy of the five weight files (3.2 GB, private); a blind test
   of a successor (Qwen3-TTS, VoxCPM2: named in the research, not tried by us) against voice D on real lines.
5. **By video 10** (needs the channel and viewers): the retention curve by API mapped to script lines
   (a retention-map script, to write); the Test and compare routine; scheduled passes; first level changes.
6. **By video 30:** a second language (after English works; names and numbers need a pronunciation check); a
   planted-flaw test (10 known flaws, 8 found, at most 1 invented) before any video-watching model is trusted; split
   or merge agents by the scorecard.
Not planned: a new render engine (ours does the same job as the ones surveyed), outside skill packs, an "AI boss" over
the engine, more than 15 specialists without a measured reason.

## Phase 1: setup (done)
- [x] Repo from agent-team-template; project registered
- [x] Channel bible draft (`channel/`), pipeline doc, video folder template, production playbook
- [x] youtube-agent-skill (11 skills) installed in the repo
- [x] Research saved: niches, top earners, video tools, AI clip pricing
- [x] Setup merged (11 Dec 2026; STATE.md)

## Phase 2: first channel
- [x] Choose the niche from `research/` (12 Dec 2026: markets, companies, finance and investing explained; memory/DECISIONS.md)
- [x] Channel name and branding (Capital Unwrapped; look locked 12 Dec 2026, `channel/STYLE.md`, `channel/brand/kit/`)
- [ ] Google account chosen and the channel created (Albert: `channel/LAUNCH.md` sections 1-4)
- [ ] Rewrite `channel/voice.md` once three videos exist
- [ ] Google Cloud project + YouTube Data API + OAuth refresh token; start the API compliance audit (since 2 Nov 2026 the audit is not needed for uploads within the default quota: `channel/POLICY.md` second read)

## Phase 3: the pipeline as skills (one per stage; skill-smith)
- [ ] `video-render`: script beats → animated scenes (pipeline/render) → MP4
- [ ] `voiceover`: Chatterbox voice D at the R13 settings (pipeline/voice/: four takes, pick_takes.py, gaps by meaning), timed per line
- [ ] `ai-clips`: Kie.ai (Seedance/Kling/Veo) and Wan for realistic shots, with cost quotes
- [ ] `thumbnail`: designed in code, checked with /yt-package. First (31 Dec 2026, P130): bring SpaceX v7's `make_concepts.py` into the template as the thumbnail maker and retire the two old ones
- [ ] `upload`: YouTube Data API with schedule, thumbnail, captions; GitHub Action for scheduled publishing
- [ ] `video-end-to-end`: topic → uploaded private video, one command

## Phase 4: run and learn (how: `channel/ENGINE.md`; the target in numbers: `channel/GROWTH.md`)
- [ ] 30 videos on the chosen niche (Shorts + long), retro after each
- [ ] Weekly /yt-retention and /yt-audit on real analytics; business tracker updated
- [ ] Decide: scale, change niche, or add a second channel (same repo, `channel/<name>/`)

## After the setup review (14 Dec 2026, ours)
- Done tonight in this round: generated state, Albert's queue file, the rebuilt bundle and the intake procedure (see CHANGELOG).
- Next: run a second cold-start and a bundle-only test after the five fix branches merge; copy the eleven reviews into `research/process/2026-12-14_setup_review/`; add `state.py check` to the checks on GitHub (builder D's `tests/check_repo.py`); decide with Albert the two bundle questions in `ops/asks.yaml`.
