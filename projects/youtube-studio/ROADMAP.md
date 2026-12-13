# YouTube Studio: roadmap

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
