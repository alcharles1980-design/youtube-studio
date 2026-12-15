# Secrets policy: where keys live (never the values)

| Secret | Lives in | Read by |
|---|---|---|
| YouTube OAuth (client id, secret, refresh token) | **Nowhere in this workspace, on purpose.** Planned: Albert's own machine only | nothing here (see "No upload credential" below) |
| Kie.ai | `~/.config/kie/kie.env` (`KIE_API_KEY`) → move to `app_config.kie_api_key` and rotate | `pipeline/kie_client.py` |
| Gemini | `~/.config/watch/.env`, `/home/claude/.env.gemini` → move to `app_config.gemini_api_key` and rotate | claude-video |
| ElevenLabs | `app_config.elevenlabs_api_key` — planned | voice step |
| Hugging Face | env `HF_TOKEN` / `~/.cache/huggingface/token` | hf CLI, job launchers (voice: `pipeline/voice/launch_job.py`) |
| Cloudflare Workers AI (images) | `~/.config/cu/imagegen.env` (`CU_IMG_KEY`, mode 600) → move to `app_config.cu_imagegen_key` | `pipeline/cf_image.py` |
| GitHub sync | Actions secret `SYNC_TOKEN` | sync workflow |
| Anthropic (PR review, learning loop) | Actions secret `ANTHROPIC_API_KEY` (optional: both workflows skip without it; claude-review then shows green with a warning and reviews nothing) | claude-review, learning-loop |
| vidIQ, NexLev | the connector's own sign-in on claude.ai (no key in this repo) | MCP tools |

Rules:
1. Never write a value into a file, a chat, a handoff bundle or a skill. The git pre-commit, the Claude hooks and handoff.sh block key-shaped strings; the one list of patterns is `.githooks/secret-patterns.txt` (Google/YouTube `AIza`, Anthropic, xAI, Hugging Face, GitHub, AWS, JWT, Supabase, Slack, Groq, and `api_key = '24+ characters'` assignments).
2. A leak into a public repo means rotate the key, not just delete it.
3. Use `.env` locally only (gitignored, and blocked from agent reads). Copy `.env.example` to start. `.env.*`, `*.pem`, `*.key` and `secrets/` are gitignored and blocked at commit too.
4. `HANDOFF_BUNDLE.md` (built by `scripts/handoff.sh`) is a paste-in file for another LLM. It is never committed (gitignored and blocked by the pre-commit): it copies repo text and session state, and a committed copy goes stale.
5. The commit ledger (`sessions/ledger/*.csv`) is tracked by git and holds command text: key-shaped strings are masked before they are written (`mask_secrets` in `.claude/hooks/lib.sh`, `mask()` in `publish_guard.py`). Albert's own words in "correction" rows are still stored (first 160 characters): Albert decides whether to stop tracking the ledger.

## Fresh workspace: how each key comes back (a new cloud session has none of them)
| Key | Restore path today |
|---|---|
| Hugging Face token | **Recorded.** The lab's key handoff: in `quant-research-lab`, `python tools/resources.py restore --code CODE` (a single-use code minted with `select ops.key_handoff_mint('read');`; each use pushes to Albert's phone). Written in `projects/youtube-studio/RUNBOOK.md` and `integrations/others.md`. |
| Cloudflare image worker key (`~/.config/cu/imagegen.env`, `CU_IMG_KEY`) | **NO recorded restore path.** RUNBOOK.md says "Cloudflare image key into ~/.config/cu/imagegen.env" but not where the value comes from. Albert re-creates it from the `cu-imagegen` worker's secret in his Cloudflare dashboard. A finding for Albert; do not invent a path. |
| Kie.ai (`~/.config/kie/kie.env`, `KIE_API_KEY`) | **NO recorded restore path.** Albert pastes it or issues a new one at kie.ai. The old value was chat-pasted: rotate it. |
| Gemini (`~/.config/watch/.env`, `/home/claude/.env.gemini`) | **NO recorded restore path** (claude-video's key). Same as Kie.ai: re-issue in Google AI Studio and rotate the chat-pasted one. |
| vidIQ / NexLev | Connector sign-in on claude.ai, no key to restore. Sign in again in the new session's connectors. |
| ElevenLabs, YouTube OAuth | Not in use. |
| Actions secrets (`SYNC_TOKEN`, `ANTHROPIC_API_KEY`, and the feed-health keys `APCA_KEY`, `APCA_SECRET`, `POLYGON_API_KEY`, `FINNHUB_KEY`, `SUPABASE_URL`, `SUPABASE_READ_KEY`) | Live on GitHub (Settings, Secrets). A workspace cannot list them. Whether they are all set is unknown from here: **Albert checks** (feed-health has never run). |

Until a restore path is written for the NO rows, a fresh session cannot make pictures (Cloudflare), clips (Kie.ai) or video notes (Gemini) without Albert's help.

## No upload credential in this workspace (the real barrier)
Every publishing rule in this repo (ENGINE.md section 5) is backed by a pattern guard (`.claude/hooks/publish_guard.py`) and a shell guard (`.claude/hooks/pre-tool-use.sh`). Both read text. Neither can stop a script that builds the call from strings, a file written first and run later, a browser, or an odd tool name, and Claude Code's hooks did not fire at all in the cloud session of 14 Dec 2026. **The barrier that holds is that no YouTube OAuth client, secret or refresh token exists anywhere an agent can read** (not in `~/.config`, not in Supabase `app_config`, not in a connector the agent can call with write scope). Keep it that way: when uploading is built, the token stays on Albert's machine. The same goes for merging: `scripts/ship.sh` is how work reaches main, backed by CI on the exact commit, and GitHub branch protection is unavailable on this plan (private repo, free plan), so it is a convention, not a lock.

## Albert decides
- **Hugging Face token scope.** HF jobs receive the whole local token as a job secret (`pipeline/voice/launch_job.py`, `hf_wan_launch.py`: `secrets={'HF_TOKEN': ...}`) and run code that is partly unpinned (`job_full.py` is downloaded from the dataset at run time). Both reviews advise a **fine-grained token** limited to the one dataset (read + write) for jobs, `huggingface_hub` pinned, the image pinned by digest, and the dataset confirmed private. Not changed: the token and the job files are not this round's.
- Rotate the chat-pasted Kie.ai and Gemini keys.
- Whether `sessions/ledger/` stays tracked (it carries the first 160 characters of his correcting messages).
- GitHub Pro (or making the repo public) to get real branch protection; until then `scripts/ship.sh` is a convention.
