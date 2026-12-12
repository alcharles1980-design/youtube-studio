# Integrations registry: every external system we touch

Access: **API** = called from code · **MCP** = a connector the agent calls directly · **CLI** = a command-line tool.
Health: run `python scripts/check_feeds.py --integrations`.

| Id | System | Access | Plan / tier | Used for | Keys live in | Limits / gotchas | Card |
|---|---|---|---|---|---|---|---|
| youtube | YouTube Data API v3 + Analytics | API | free (quota) | upload, thumbnails, captions, analytics | Supabase `app_config` (planned) | private-only uploads until the API audit | [youtube](youtube.md) |
| nexlev | NexLev | MCP | free | niche research, outliers, RPM | connector | 5 niche searches a day | [nexlev](nexlev.md) |
| kie | Kie.ai | API | prepaid credits | Seedance / Kling / Veo clips | `~/.config/kie/kie.env` (move to Supabase) | check credit first | [kie](kie.md) |
| huggingface | Hugging Face | API + CLI | pay as you go | GPU jobs (Wan), media storage | env `HF_TOKEN` | set a timeout; approval above $1 | [others](others.md) |
| elevenlabs | ElevenLabs | API | not subscribed | premium voice (planned) | Supabase `app_config` (planned) | character quota | [others](others.md) |
| gemini | Google Gemini | API | free tier | video watching (claude-video) | workspace env file (move to Supabase) | 503 when overloaded | [others](others.md) |
| supabase | Supabase (oscillation-analytics) | API + MCP | free | key store `app_config` | connector | 1,000-row cap | [supabase](supabase.md) |
| github | GitHub | API + CLI | Free | this repo, Actions | session proxy | — | [others](others.md) |

## Adding one
Run `/new-integration <name>`. It uses the `integration-onboarding` skill and the `integrator` agent, and creates a card from `_template.md`.
