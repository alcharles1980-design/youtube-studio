# Secrets policy: where keys live (never the values)

| Secret | Lives in | Read by |
|---|---|---|
| YouTube OAuth (client id, secret, refresh token) | Supabase `app_config` (`yt_client_id`, `yt_client_secret`, `yt_refresh_token`) — planned | upload script via env |
| Kie.ai | `~/.config/kie/kie.env` (`KIE_API_KEY`) → move to `app_config.kie_api_key` and rotate | `pipeline/kie_client.py` |
| Gemini | `~/.config/watch/.env`, `/home/claude/.env.gemini` → move to `app_config.gemini_api_key` and rotate | claude-video |
| ElevenLabs | `app_config.elevenlabs_api_key` — planned | voice step |
| Hugging Face | env `HF_TOKEN` / `~/.cache/huggingface/token` | hf CLI, job launchers (voice: `pipeline/voice/launch_job.py`) |
| Cloudflare Workers AI (images) | `~/.config/cu/imagegen.env` (`CU_IMG_KEY`, mode 600) → move to `app_config.cu_imagegen_key` | `pipeline/cf_image.py` |
| GitHub sync | Actions secret `SYNC_TOKEN` | sync workflow |
| Anthropic (PR review) | Actions secret `ANTHROPIC_API_KEY` | claude-review workflow |

Rules:
1. Never write a value into a file, a chat, a handoff bundle or a skill. The hooks and handoff.sh block key-shaped strings.
2. A leak into a public repo means rotate the key, not just delete it.
3. Use `.env` locally only (gitignored, and blocked from agent reads). Copy `.env.example` to start.
