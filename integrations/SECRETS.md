# Secrets policy: where keys live (never the values)

| Secret | Lives in | Read by |
|---|---|---|
| Alpaca key / secret | Supabase oscillation-analytics → `app_config` (`alpaca_key`, `alpaca_secret`) | scripts via env `APCA_KEY` / `APCA_SECRET` after a fetch |
| Finnhub | `app_config.finnhub_api_key` | env `FINNHUB_KEY` |
| Polygon | env `POLYGON_API_KEY` / GitHub Actions secret | scripts |
| Hugging Face | env `HF_TOKEN` | hf CLI, scripts |
| Supabase service role | GitHub Actions secret `SUPABASE_READ_KEY` / Worker secret / local .env | server-side only (health checks read RLS-protected tables) |
| Cloudflare | `wrangler secret` | Workers |
| GitHub sync | Actions secret `SYNC_TOKEN` | sync workflow |
| Anthropic (PR review) | Actions secret `ANTHROPIC_API_KEY` | claude-review workflow |

Rules:
1. Never write a value into a file, a chat, a handoff bundle or a skill. The hooks and handoff.sh block key-shaped strings.
2. A leak into a public repo means rotate the key, not just delete it.
3. Use `.env` locally only (gitignored, and blocked from agent reads). Copy `.env.example` to start.
