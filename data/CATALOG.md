# Data catalogue: every dataset and feed, its owner and its rules

The machine-readable list is in `feeds.yaml`. Check freshness with `python scripts/check_feeds.py` (`--dry-run` to list without calling anything).

| Feed id | Source | What | Freshness | Contract | Consumers |
|---|---|---|---|---|---|
| (none yet) | YouTube Analytics API | views, retention, revenue per video | daily | — | /yt-retention, business/TRACKER.md |
| sec_edgar | SEC EDGAR company facts | a company's yearly figures from its filings | on demand, per video | `pipeline/facts/facts.py selftest` | claims.yaml of each video |
| treasury_debt | US Treasury Fiscal Data | federal debt, daily | daily | manifest per pull | claims.yaml |
| share_page | our download-page Worker | health only, no data | on demand | — | integrations/share-page.md |

**The facts in our videos:** `data/SOURCES.md` (every kind of fact, its source, how a pull is kept, and whether it may be shown).

## Rules for all data
- **Time:** store UTC; YouTube Analytics reports in the channel's time zone, so record which.
- **Completeness:** state the expected rows (e.g. 390 per symbol per regular day) and check against them.
- **No look-ahead:** every feature is stamped with when it became *knowable*, not just its event time.
- **Lineage:** every derived dataset records its source feed ids, the query or script, the commit and the run time.
- **Storage:** big data goes to Hugging Face datasets or storage, not git. In git: small CSV/JSON plus parquet under 50MB.
- **Universe:** inverse ETFs are excluded from list reports. Keep delisted names in history to avoid survivorship bias.

## Adding a feed
Run `/new-feed <name>`. It uses the `data-feed-onboarding` skill: a feeds.yaml entry, a contract, a health check, and a data-auditor pass.
