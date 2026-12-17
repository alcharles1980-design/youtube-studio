# Other integrations (short cards)

## Hugging Face (`huggingface`)
- Jobs (GPU per minute: A100 ~$2.50/h, L4 ~$0.80/h, T4 ~$0.40/h) for open video models (Wan 2.2) and storage for finished media.
- Key: env `HF_TOKEN` / `~/.cache/huggingface/token` (restored by quant-research-lab `tools/resources.py restore`). Account `Greattests`.
- Always set a job timeout (worst cost = price x timeout). Wan 2.2 TI2V-5B, 704x1280, 121 frames: ~6 min a clip on an A100.

## ElevenLabs (`elevenlabs`, planned)
- Premium narration. Starter ~$6/month (30k chars), Creator ~$22/month (100k chars ≈ 2 hours). Key would go in Supabase `app_config.elevenlabs_api_key`.
- Until chosen, Kokoro (free, local) is the voice.

## Google Gemini (`gemini`)
- Used by `claude-video` (bradautomates) to watch and describe video files. Key: workspace file `/home/claude/.env.gemini` and `~/.config/watch/.env`; move to Supabase and rotate (pasted in chat 10 Dec 2026).
- Gotcha: video models returned 503 (overloaded) twice on 10 Dec 2026; retry later or use faster-whisper + frame grabs instead.
- Gemini Flash returned 503 / quota errors 13 Dec 2026; `gemini_review` is untested (moved here from memory/MEMORY.md when it was trimmed, 17 Dec 2026).

## GitHub (`github`)
- This repo; later a scheduled Action for publishing. In cloud sessions use the session's git proxy (no token needed).

## Supabase (`supabase`)
- The key store (`app_config`) shared with Albert's other projects: see `supabase.md`.

## Cloudflare image maker (`cloudflare-images`, registered 14 Dec 2026)
- `pipeline/cf_image.py` calls our own worker `cu-imagegen`, which runs Workers AI image models. Every background comes from here.
- Model in use: FLUX.2 klein 4B. Licence: Apache 2.0, commercial use allowed (model card on Hugging Face, read 14 Dec 2026). The 9B model is non-commercial: never use `klein9` for a published picture.
- Key: `~/.config/cu/imagegen.env` (`CU_IMG_KEY`), in the chat workspace only: move to Supabase `app_config`. Free allowance 10,000 neurons a day.
- Single point of failure: no second picture maker is set up. Finished backgrounds are in git, so published videos are safe; new ones would stop.

## vidIQ (`vidiq`, registered 14 Dec 2026)
- Connector on claude.ai. Balance on 14 Dec 2026: 100 credits left of the plan's 150 a cycle; refilled 13 Jan 2027. Transcript, outliers, keyword research: 5 credits a call. `vidiq_balance` is free.
- It also has tools that publish, reply and update: those are Albert's alone (`.claude/hooks/publish_guard.py`).

## Chatterbox voice engine (`chatterbox`, registered 14 Dec 2026)
- See `pipeline/voice/README.md`, "The pin". Archived by its maker; version and weights revision are fixed in `pipeline/voice/job_full.py`.

## gemini-watch (the watch tool with the Gemini engine)
- Our own route for reading inside a YouTube video (Albert, 14 Dec 2026: our own tools first; the NexLev and vidIQ
  connectors only when he asks). Runner: `python3 pipeline/research/watch_notes.py`. Setup: `projects/youtube-studio/RUNBOOK.md`.
- Free tier: 20 requests a day for the model, renewed at midnight Pacific time (seen 14 Dec 2026: "limit: 20 requests
  per day on Free Tier"). A paid key would lift it (about $2 for a 270-minute study, an estimate): Albert's decision.
  **Albert, 14 Dec 2026, to that offer: "No need for Gemini."** Our reading: no paid key; the free allowance stays in use.
- The key sits in `~/.config/watch/.env` in the workspace and is lost on a workspace reset; it was pasted in chat once
  and still has to be rotated and stored in Supabase `app_config`. NEVER a value here.
- Gotchas: the video's address goes to Google (public videos only); a whole video in one call times out (parts of up to
  ten minutes); what the model reports is an observation, never a source for a fact in a script.
