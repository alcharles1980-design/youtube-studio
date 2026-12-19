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
- Spend: up to $3 a run may go ahead (Albert, 19 Dec 2026; it was $1); above $3 state the cost and wait for Albert's OK.
- Platform rules in `channel/POLICY.md` (original value, AI disclosure, no investment advice, licensed music only).
- Albert works from an Android phone: every deliverable must be viewable on a phone.
- Never commit keys (integrations/SECRETS.md).

## Architecture (5 lines max; link docs for detail)
- `channel/`: the channel bible (niche, voice, style, policy). `pipeline/PIPELINE.md`: the stages and the tool for each.
- `pipeline/render/`: Python + FFmpeg renderers that draw animated explainers frame by frame (no GPU needed).
- `content/<yyyy-mm-dd-slug>/`: one folder per video (brief, script, metadata, status). Big media goes to Hugging Face storage, not git.
- `.claude/skills/yt-*`: the 11 YouTube skills (MIT, jakeschincariol/youtube-agent-skill) for scripts, packaging, SEO, chapters, Shorts, retention, audits.
- Upload: Albert uploads by hand. YouTube Data API is planned; since 2 Nov 2026 an API upload is public unless the call sets private (`channel/POLICY.md`, second read), so any upload tool sets private itself and is run only by him.

## Integrations and feeds used
- Integrations: youtube-data-api (planned), nexlev (MCP), kie-ai, huggingface, elevenlabs (planned), gemini, github
- Feeds: none yet (channel analytics once a channel is live)

## Key docs
- `channel/CHANNEL.md` · `pipeline/PIPELINE.md` · `channel/QUALITY_STANDARD.md` (the process) · `research/` · `business/TRACKER.md`
- `channel/ENGINE.md` (how agents run production) · `channel/GROWTH.md` (the target in numbers; after publishing) · `channel/LAUNCH.md` (channel setup) · `content/BOARD.md` (the live picture)

## Definition of done for the current phase (Phase 1: setup)
- Repo set up from agent-team-template, channel bible drafted, pipeline documented, one pilot video folder complete end to end, integrations carded, PR merged by Albert.

## The phase after setup (proposed 13 Dec 2026, system review; Albert confirms)
- Phase 1 was met on 13 Dec 2026: the pilot is final at v6 (not uploaded: no channel yet).
- **Launch and run:** the channel exists and the pilot is public (`channel/LAUNCH.md`); the engine (`channel/ENGINE.md`)
  runs to the first 30 videos (objective 3); every video is logged at 48 hours, 7 days and 28 days
  (`scripts/scoreboard.py`); done when the Partner Programme bar is reached (`channel/GROWTH.md` section 1) or the
  30-video review says to change course.
