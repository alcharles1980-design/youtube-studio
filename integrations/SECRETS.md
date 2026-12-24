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
1. Never write a value into a file, a chat, a handoff bundle or a skill. The git pre-commit, the Claude hooks and handoff.sh block key-shaped strings; the one list of patterns is `.githooks/secret-patterns.txt` (Google/YouTube `AIza`, Anthropic, OpenAI incl. `sk-proj-`, xAI, Hugging Face, GitHub, AWS, JWT, Supabase, Slack, Groq, Telegram bot tokens, `NAME_KEY=` / `_TOKEN=` / `_SECRET=` with an unquoted 24+ character value, `?key=` / `&token=` in a URL, and quoted `api_key = '24+ characters'` assignments). It is read only through `.githooks/secret_patterns.sh` and `.githooks/secret_patterns.py`, which FAIL CLOSED: a missing, empty or broken list blocks the commit, the write and the packaging instead of switching the scan off. `.gitleaks.toml` is generated from it (`python3 .githooks/gen_gitleaks.py`; `tests/test_machinery_secrets.py` fails when they disagree).
   What the scans do not read: commit and tag messages, the name of an empty file, a key split over two lines, a UTF-16 file (more limits: docs/SHIPPING.md, "Secret scan").
   Paths left out of the commit and push scans, because they must name key shapes: `tests/test_hooks.sh`, `tests/test_machinery_secrets.py`, `.githooks/secret-patterns.txt`.
2. A leak into a public repo means rotate the key, not just delete it.
3. Use `.env` locally only (gitignored, and blocked from agent reads). Copy `.env.example` to start. `.env.*`, `*.pem`, `*.key` and `secrets/` are gitignored and blocked at commit too.
4. `HANDOFF_BUNDLE.md` (built by `scripts/handoff.sh`) is a paste-in file for another LLM. It is never committed (gitignored and blocked by the pre-commit): it copies repo text and session state, and a committed copy goes stale.
5. The command ledger (`sessions/ledger/*.csv`) is no longer tracked by git (`.gitignore`), and key-shaped strings are masked before they are written (`mask_secrets` in `.claude/hooks/lib.sh`, `mask()` in `publish_guard.py`). It lives only in the workspace that wrote it.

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
- GitHub Pro (or making the repo public) to get real branch protection; until then `scripts/ship.sh` is a convention.

## Switches that skip a check (every one prints a loud `!!!` line when used, except where a tool cannot)
| Switch | Skips | Loud line? |
|---|---|---|
| `git commit --no-verify` | pre-commit (secret scan, syntax, board rebuild) and the commit-msg trailer rule | No (git skips the hook). The Claude hook `pre-tool-use.sh` asks Albert first; CI still scans the commit |
| `git push --no-verify` | pre-push (main block, quick static guards) | No (git skips the hook). The Claude hook blocks it; CI and `scripts/ship.sh` still wait for the full check on GitHub |
| `git config agentteam.allowMainPush true` or `allow_main_push: true` in `.agent-team.yaml` | the block on pushing to main | Yes, on each push to main (`pre-push`); the Claude hook asks before the setting is typed |
| `AGENT_TEAM_PREPUSH_TESTED=<commit>` | pre-push's checks for that exact commit (set only by `scripts/ship.sh`, which has just run its preflight on it) | Yes |
| `AGENT_TEAM_PREPUSH_FULL=1` | not a skip: it ADDS the fast repo test and the hook self-tests to pre-push | Yes |
| `ship.sh --review-after "<what you checked>"` | the fresh review before the merge, for small low-risk changes only (limits in `scripts/review_after.py`); recorded as owed in `ops/review_debt.csv` | Yes |
| `SHIP_TEST_CMD=...` | `ship.sh`'s one local repo check (replaced by that command) | Yes |
| `SHIP_SESSION_CMD=...` | `ship.sh`'s end-of-session checks (replaced) | Yes |
| `SHIP_NO_RETRO_CHECK=1` | `ship.sh`'s retro check | Yes |
| `GH=<program>` | `ship.sh` talks to that program instead of `gh` (a test stand-in) | Yes, when it is not `gh` |
| `ship.sh --checks-changed "<why>"` | not a skip: it lets a branch that edits the checks themselves (`validate.yml`, `scripts/repo_ci.sh`, `tests/check_repo.py`, the `test` / `ci_setup` lines) go on; the file list and the reason go into the pull request text | Yes (the list) |
| `install.sh --overwrite PATH` / `--overwrite-all` | the refusal to replace a shared file changed in this repo | Yes |
| `python3 tests/check_repo.py --fast` | the test files named in `tests/slow_tests.txt` (the pre-push hook uses it only with `AGENT_TEAM_PREPUSH_FULL=1`; ship.sh and CI do not) | Yes: it prints which it skipped |
| `tests/legacy_handoffs.txt`, `tests/append_only_baseline.txt`, `tests/optional_imports.txt`, `tests/slow_tests.txt` | one rule each, for the files named | They are tracked: any addition shows in the diff |
| jq missing | the Claude hooks that parse JSON (`pre-tool-use.sh`) | One line on stderr ("guardrail skipped"). `publish_guard.py` needs no jq |
| `commit-msg` `Agent:` trailer rule | OURS (the setup review, 14 Dec 2026), not Albert's; merges and reverts are exempt | n/a |
Not switches but worth knowing: a script that builds a git or GitHub call from strings, a file written first and run later, or a tool with an odd name gets past every text pattern in `.claude/hooks/` (said in their headers). The barriers that hold are `scripts/ship.sh` plus CI on the exact commit, and that no upload credential exists in this workspace.
