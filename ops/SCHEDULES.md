# Scheduled jobs registry: everything that runs without anyone watching

Every unattended job is listed here, wherever it runs (GitHub Actions, Cloudflare cron, Supabase pg_cron, Claude scheduled tasks, Hugging Face jobs). A job not listed here does not officially exist.

| Job | Project | Where it runs | Schedule (ET) | Writes / outputs | Feeds used | Alert on failure | Owner doc |
|---|---|---|---|---|---|---|---|
| secret-scan-full-history | all | GitHub Actions `secret-scan.yml` | Sun 04:23 | fails the run if any commit leaks a secret | — | GitHub failure email/app | .github/workflows/secret-scan.yml |
| feed-health | all | GitHub Actions `health.yml` | weekdays 08:40 | GitHub issue if STALE/FAIL | all | GitHub issue → phone | data/CATALOG.md |
| cycles bot profit-taker sheet | lab | <fill in> | nightly | settings sheet | alpaca_bars_daily | <fill in> | projects/quant-research-lab |
| +5% touch list | lab | <fill in> | evening | evening sheet + dashboard tab | alpaca_bars_1min | <fill in> | |
| gamma morning map / 5-min snapshots / evening scoring (EXP-0238) | lab | <fill in> | pre-open / intraday / evening | daily/gamma/levels/log.csv | alpaca_options | <fill in> | docs/GAMMA.md |
| ADV list rebuild | lab / AQA | <fill in> | <fill in> | Supabase claude_reference | alpaca_bars_daily | <fill in> | |
| weekly maintenance | all | Claude scheduled task | Sun | /status, /health, /skills-review report | — | push notification | playbooks/operations/weekly-maintenance.md |

## Rules
- Every job writes a heartbeat (a row or file with a timestamp) and has a matching entry in `data/feeds.yaml`, so `/health` notices when it stops.
- Every failure must reach Albert's phone: a GitHub issue (GitHub mobile app), a Claude push notification, or an email. A silent failure is a bug.
- Times are in ET and must be correct across DST. Note it if the platform cron runs in UTC.
- Changing a live job's schedule or target needs Albert's OK.
