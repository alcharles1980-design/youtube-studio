# Scheduled jobs registry: everything that runs without anyone watching

Every unattended job is listed here, wherever it runs (GitHub Actions, Cloudflare cron, Supabase pg_cron, Claude scheduled tasks, Hugging Face jobs). A job not listed here does not officially exist.

| Job | Project | Where it runs | Schedule (ET) | Writes / outputs | Feeds used | Alert on failure | Owner doc |
|---|---|---|---|---|---|---|---|
| secret-scan-full-history | all | GitHub Actions `secret-scan.yml` | Sun 04:23 | fails the run if any commit leaks a secret | — | GitHub failure email/app | .github/workflows/secret-scan.yml |
| feed-health | all | GitHub Actions `health.yml` | weekdays 08:40 | GitHub issue if STALE/FAIL | all | GitHub issue → phone | data/CATALOG.md |
| weekly maintenance | all | Claude scheduled task | Sun | /status, /health, /skills-review report | — | push notification | playbooks/operations/weekly-maintenance.md |
| engine pass (**ON from 20 Dec 2026, Albert 20:57 ET: "switch on the overnight engine"**) | youtube-studio | Claude scheduled task "Capital Unwrapped overnight engine" (a fresh session each time, cloud) | 23:13, 02:13, 05:13 ET | one pass of the production engine per firing: steps that need no one (ENGINE.md section 9 left column), committed and shipped on its own branch; `content/BOARD.md`; one phone message (moved / waiting on Albert / spent) | Hugging Face (GPU and CPU jobs within the spend limits) | the pass's own closing message; a missing message is the alert | channel/ENGINE.md section 7 and its 20 Dec 2026 line (the prompt) |
| monthly review (**OFF: proposed**) | youtube-studio | Claude scheduled task | 1st of the month | `scripts/scoreboard.py report`, the demand scan, `business/TRACKER.md` row; policy re-check every second month | — | closing message | channel/GROWTH.md section 6 |
| coach weekly (**manual, no cron; documented 14 Dec 2026**) | youtube-studio | the coach agent, started by hand (or by the weekly maintenance run) | weekly | works `evals/INBOX.md`; `python3 scripts/evals.py run`, `lessons`, `scorecard`; one line to Albert | — | the coach's closing line; a missing weekly line is the alert | evals/README.md, learning/LOOP.md section 6 |
| weekly PM sweep (**manual until scheduled jobs are switched on; added 17 Dec 2026**) | youtube-studio | the project-manager agent, started by hand (or by the weekly maintenance run) | weekly | `python3 scripts/pm.py sweep`, then `report`; one message to Albert (what is overdue, what he must answer first, what was spent); writes no file | — | the closing message; a missing weekly message is the alert | .claude/agents/project-manager.md, channel/ENGINE.md section 7 |
| learning-loop | all | GitHub Actions `learn.yml` | nightly ~02:17 (07:17 UTC) | `learning/QUEUE.md`, report | — | GitHub failure email | learning/LOOP.md |
| structure study (nightly; **still wanted? open ask `structure-study-continue`**; added 14 Dec 2026, it was missing) | youtube-studio | Claude scheduled task, in the work copy `/home/claude/youtube-studio-structure-study-A` (branch `structure-study-A`, not merged, 3 uncommitted files) | nightly 03:10 (08:10 UTC) | `research/structure/notes/A` in that work copy | Gemini free allowance (20 requests a day) | the task's own message | research/structure/README.md |
| HF build wake-ups (**approved 21 Dec 2026, Albert: "Hourly wake-ups (Recommended)"; only while the build runs**) | youtube-studio | the main chat's own scheduled wake-up (a session, not a cron) | hourly, ET | each wake-up runs `python3 scripts/watchdog.py check` and `python3 scripts/status_now.py`, then does the next step the engine names; never ticks Albert's box, never uploads, never falls back from cloud to local by itself | — | the session's closing line ("next wake-up: ...") | channel/RULES.md R20 |

## Rules
- Every job writes a heartbeat (a row or file with a timestamp) and has a matching entry in `data/feeds.yaml`, so `/health` notices when it stops.
- Every failure must reach Albert's phone: a GitHub issue (GitHub mobile app), a Claude push notification, or an email. A silent failure is a bug.
- Times are in ET and must be correct across DST. Note it if the platform cron runs in UTC.
- Changing a live job's schedule or target needs Albert's OK.
- 14 Dec 2026 (setup review): `python3 scripts/state.py show` lists these rows and every other live work copy; a scheduled task or work copy that is not listed here is a finding, not a secret. A task should read its OWN work copy's session file (`python3 scripts/state.py show` there), never the main folder's.
