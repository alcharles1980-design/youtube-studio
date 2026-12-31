# Integrations registry: every external system we touch

Access: **API** = called from code · **MCP** = a connector the agent calls directly · **CLI** = a command-line tool.
Health: run `python scripts/check_feeds.py --integrations`.

| Id | System | Access | Plan / tier | Used for | Keys live in | Limits / gotchas | Card |
|---|---|---|---|---|---|---|---|
| youtube | YouTube Data API v3 + Analytics | API | free (quota) | upload, thumbnails, captions, analytics | Supabase `app_config` (planned) | since 2 Nov 2026 an API upload is PUBLIC unless the call sets private (`channel/POLICY.md`, second read); uploading is Albert's | [youtube](youtube.md) |
| nexlev | NexLev | MCP | free | niche research, outliers, RPM | connector | 5 niche searches a day | [nexlev](nexlev.md) |
| kie | Kie.ai | API | prepaid credits | Seedance / Kling / Veo clips | `~/.config/kie/kie.env` (move to Supabase) | check credit first | [kie](kie.md) |
| huggingface | Hugging Face | API + CLI | pay as you go | GPU jobs (Wan), media storage | env `HF_TOKEN` | set a timeout; approval above $3 ($1 until 19 Dec 2026) | [others](others.md) |
| elevenlabs | ElevenLabs | API | not subscribed | premium voice (planned) | Supabase `app_config` (planned) | character quota | [others](others.md) |
| gemini | Google Gemini | API | free tier | video watching (claude-video) | workspace env file (move to Supabase) | 503 when overloaded | [others](others.md) |
| supabase | Supabase (oscillation-analytics) | API + MCP | free | key store `app_config` | connector | 1,000-row cap | [supabase](supabase.md) |
| github | GitHub | API + CLI | Free | this repo, Actions | session proxy | — | [others](others.md) |
| public-data | SEC EDGAR, US Treasury, BLS, FRED | API | free, no key (BLS: free key wanted) | the facts in our videos (`pipeline/facts/facts.py`; `data/SOURCES.md`) | none | SEC: 10 requests a second, a contact in the User-Agent; FRED: licence per series | [public-data](public-data.md) |
| cloudflare-images | Cloudflare Workers AI through our `cu-imagegen` worker | API | free allowance (10,000 neurons a day) | every background picture (`pipeline/cf_image.py`; model FLUX.2 klein 4B, Apache 2.0: commercial use allowed) | `~/.config/cu/imagegen.env` (`CU_IMG_KEY`; move to Supabase) | one maker for all pictures: if it stops, no new backgrounds (fallback not set up) | [others](others.md) |
| vidiq | vidIQ | MCP | 150 credits a cycle on the current plan (100 left on 14 Dec 2026; refilled 13 Jan 2027) | keywords, outliers, transcripts (5 credits a call) | connector | ask Albert before more than a handful of calls | [others](others.md) |
| chatterbox | Chatterbox voice engine (Resemble AI, archived) on Hugging Face Jobs | package + weights | free (MIT) | the channel's voice (`pipeline/voice/`) | none | pinned to 0.1.7 and a weights revision; no copy of the weights of our own yet (Albert's call) | [others](others.md) |
| gemini-watch | The watch tool (claude-video, MIT) with the Gemini engine | CLI + API | free tier: 20 requests a day, renewed at midnight Pacific time | reading inside a rival's video for research (`pipeline/research/watch_notes.py`); checking our own renders | `~/.config/watch/.env` (never in git; move to Supabase) | the video's address is sent to Google, public videos only; a whole video in one call times out; notes are never a source for a fact | [others](others.md) |
| share-page | Our download page: Cloudflare Worker `cu-share` + private R2 bucket (not yet deployed, 30 Dec 2026) | API (our Worker) | free (R2 10 GB-month, Workers 100,000 requests a day) | one private page a video for whoever uploads it (`scripts/share_page.py`) | `~/.config/cu/share.env` | link and password; take pages down once uploaded | [share-page](share-page.md) |

## Adding one
Run `/new-integration <name>`. It uses the `integration-onboarding` skill and the `integrator` agent, and creates a card from `_template.md`.
