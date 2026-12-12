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

## GitHub (`github`)
- This repo; later a scheduled Action for publishing. In cloud sessions use the session's git proxy (no token needed).

## Supabase (`supabase`)
- The key store (`app_config`) shared with Albert's other projects: see `supabase.md`.
