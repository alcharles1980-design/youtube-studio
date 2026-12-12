# AQA (alpha-quant-analytics): charter

- **Repo:** alcharles1980-design/alpha-quant-analytics (**PUBLIC**) · **Live:** alpha-quant-analytics.alcharles1980.workers.dev · **Status:** active
- **Purpose:** a single-file React 18 quant trading platform (about 38.5k lines, v314+, 75 routes, 4 Workers): screeners, Most Actives, hidden liquidity, volume profile, 13F, Correlation Finder.

## Constraints
- Supabase oscillation-analytics is on the **FREE plan (512MB)** and stays free. Run the storage budget check before any bulk write.
- Build with `node build.js` (`dist/` is gitignored). Releases follow `playbooks/engineering/full-sweep.md` (never skip the version bump).
- Correlation Finder: new features go into hourly AND daily modes, with the CollapseStage docs updated in the same pass.
- The public repo means security-reviewer runs before every push. Any leaked key is rotated.
- Deploy flow: if it deploys from main, set `git config agentteam.allowMainPush true`.

## Integrations and feeds
alpaca (incl. BOATS overnight), supabase (pg_cron triggers workflow_dispatch), cloudflare, sec (13F), tipranks (mobile API) · feeds: alpaca_bars_*, adv_lists

## Known failure classes
The PostgREST 1,000-row cap (three live instances found), pool saturation, anchor edits landing in the wrong component, missed call sites.
