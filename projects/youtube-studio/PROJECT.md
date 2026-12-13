# YouTube Studio: charter (changes rarely)

- **Repo:** alcharles1980-design/youtube-studio (private) · **Channel(s):** none live yet · **Status:** active (building)
- **One-line purpose:** a faceless YouTube channel business where Claude makes everything: research, script, visuals, voice, edit, thumbnail, packaging, upload and review.
- **Owner:** Albert · **Primary agents:** researcher, builder, verifier, reviewer, skill-smith

## Objectives (numbered and measurable)
1. A repeatable pipeline that turns a topic into a finished, uploaded video with Albert only approving (target: one Short in under 1 hour of Albert's time, later under 10 minutes).
2. Cost per finished video tracked in `sessions/costs.csv`; target under $6 for a 60-second Short, under $20 for a 10-minute video.
3. A niche chosen from data (NexLev + the research notes in `research/`), then 30 videos published before judging it.
4. Every video makes the next one cheaper: a retro after each video, lessons into the skills (learning loop).

## Scope
- In: niche research, scripts, animated visuals, AI clips, voiceover, captions, music, thumbnails, titles/descriptions/chapters, upload automation, analytics review, business tracking.
- Out (for now): on-camera content, live streams, sponsorship sales, the recipe Reels (they live in recipe-studio).

## Constraints
- Spend: up to $1 a run may go ahead; above $1 state the cost and wait for Albert's OK.
- Platform rules in `channel/POLICY.md` (original value, AI disclosure, no investment advice, licensed music only).
- Albert works from an Android phone: every deliverable must be viewable on a phone.
- Never commit keys (integrations/SECRETS.md).

## Architecture (5 lines max; link docs for detail)
- `channel/`: the channel bible (niche, voice, style, policy). `pipeline/PIPELINE.md`: the stages and the tool for each.
- `pipeline/render/`: Python + FFmpeg renderers that draw animated explainers frame by frame (no GPU needed).
- `content/<yyyy-mm-dd-slug>/`: one folder per video (brief, script, metadata, status). Big media goes to Hugging Face storage, not git.
- `.claude/skills/yt-*`: the 11 YouTube skills (MIT, jakeschincariol/youtube-agent-skill) for scripts, packaging, SEO, chapters, Shorts, retention, audits.
- Upload: YouTube Data API (planned; videos stay private until Google's API audit passes).

## Integrations and feeds used
- Integrations: youtube-data-api (planned), nexlev (MCP), kie-ai, huggingface, elevenlabs (planned), gemini, github
- Feeds: none yet (channel analytics once a channel is live)

## Key docs
- `channel/CHANNEL.md` · `pipeline/PIPELINE.md` · `channel/QUALITY_STANDARD.md` (the process) · `research/` · `business/TRACKER.md`

## Definition of done for the current phase (Phase 1: setup)
- Repo set up from agent-team-template, channel bible drafted, pipeline documented, one pilot video folder complete end to end, integrations carded, PR merged by Albert.
