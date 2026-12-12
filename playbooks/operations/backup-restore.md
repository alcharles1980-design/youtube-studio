# Playbook: backups and restore (the repo is backed up by GitHub; everything else is not)

| What | Where | Backup | Restore test |
|---|---|---|---|
| Code, memory, sessions, skills | GitHub | automatic (every push) | clone it |
| Supabase oscillation-analytics (FREE plan: no point-in-time recovery) | Supabase | weekly `pg_dump` of the key tables (app_config, claude_reference, screener and lab tables) to a private Hugging Face dataset | quarterly: restore into a scratch project and count the rows |
| Supabase gridbot-pro / Positive Minds | Supabase | per plan, plus a weekly dump of critical tables | quarterly |
| Large research data | Hugging Face datasets | versioned by HF | reload one file |
| Claude account skills | claude.ai | `scripts/package_skill.sh` exports kept in `dist/` (gitignored); keep copies on HF or Drive | re-upload one |
| Cloudflare Worker config | repo (wrangler.toml) + secrets list in SECRETS.md | git | redeploy to a preview |

Rules: never dump secrets into a backup (exclude the `app_config` key rows, or encrypt them). Log each backup run in `ops/SCHEDULES.md`. A backup that has never been restored doesn't count.
