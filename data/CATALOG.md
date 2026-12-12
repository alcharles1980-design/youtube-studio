# Data catalogue: every dataset and feed, its owner and its rules

The machine-readable list is in `feeds.yaml`. Check freshness with `python scripts/check_feeds.py` (`--dry-run` to list without calling anything).

| Feed id | Source | What | Freshness | Contract | Consumers |
|---|---|---|---|---|---|
| alpaca_bars_1min | Alpaca SIP | 1-min bars | ≤72h | [contracts/alpaca_bars.md](contracts/alpaca_bars.md) | lab, charts |
| alpaca_bars_daily | Alpaca | daily bars | ≤96h | same | ADV lists |
| alpaca_options | Alpaca | options chains and trades | ≤72h | — | gamma, touch odds |
| polygon_aggs | Polygon | history cross-check | ≤96h | — | data-auditor |
| finnhub_earnings | Finnhub | earnings dates | ≤1 week | — | exclusions |
| adv_lists | Supabase | four ADV lists | ≤8 days | — | reports |
| gamma_levels_log | lab file | gamma log | ≤72h | — | EXP-0238 |

## Rules for all data
- **Time:** store UTC, and convert to ET only for display. The regular session is 09:30–16:00 ET; know the half days.
- **Completeness:** state the expected rows (e.g. 390 per symbol per regular day) and check against them.
- **No look-ahead:** every feature is stamped with when it became *knowable*, not just its event time.
- **Lineage:** every derived dataset records its source feed ids, the query or script, the commit and the run time.
- **Storage:** big data goes to Hugging Face datasets or storage, not git. In git: small CSV/JSON plus parquet under 50MB.
- **Universe:** inverse ETFs are excluded from list reports. Keep delisted names in history to avoid survivorship bias.

## Adding a feed
Run `/new-feed <name>`. It uses the `data-feed-onboarding` skill: a feeds.yaml entry, a contract, a health check, and a data-auditor pass.
