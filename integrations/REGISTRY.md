# Integrations registry: every external system we touch

Access: **API** = called from code · **MCP** = a connector the agent calls directly · **CLI** = a command-line tool.
Health: run `python scripts/check_feeds.py --integrations`.

| Id | System | Access | Plan / tier | Used for | Keys live in | Limits / gotchas | Card |
|---|---|---|---|---|---|---|---|
| alpaca | Alpaca Markets | API | Algo Trader Plus (paper) | bars, trades, quotes, options, overnight | Supabase `app_config` (alpaca_key/secret) | ~2,000 rows a page; paper only; see card | [alpaca](alpaca.md) |
| polygon | Polygon.io | API | Developer | history, aggregates | env `POLYGON_API_KEY` | plan delay | [others](others.md) |
| supabase | Supabase (oscillation-analytics, gridbot-pro, Positive Minds) | API + MCP | free / paid per project | DB, RPC, Edge Functions, app_config | project settings | 1,000-row cap; 512MB on free | [supabase](supabase.md) |
| cloudflare | Cloudflare Workers / Pages / D1 / R2 | API + MCP + CLI | Workers Paid | AQA hosting, workers, cron | Wrangler secrets | deploy needs approval | [others](others.md) |
| huggingface | Hugging Face | API + CLI | account | GPU jobs, model and dataset storage | env `HF_TOKEN` | cost: approval above $1 | [others](others.md) |
| finnhub | Finnhub | API | free | earnings-date cross-checks | `app_config.finnhub_api_key` | free-plan rate limit | [others](others.md) |
| sec | SEC EDGAR | API | free | filings, insider data | none (User-Agent header required) | 10 req/s | [others](others.md) |
| github | GitHub | API + CLI | Free | repos, Actions, PRs | `gh auth` / `SYNC_TOKEN` | AQA repo is PUBLIC | [others](others.md) |
| netlify | Netlify | MCP | — | Private Banking Mastery site | connector | deploy needs approval | — |
| eodhd / lseg / spglobal | Market data and research | MCP (plugins) | per connector | fundamentals, research | connector | credits per call | [others](others.md) |

## Adding one
Run `/new-integration <name>`. It uses the `integration-onboarding` skill and the `integrator` agent, and creates a card from `_template.md`.
