# AI Research Lab (quant-research-lab): charter

- **Repo:** alcharles1980-design/quant-research-lab · **Working branch:** hindsight-oracle · **Status:** active
- **Purpose:** research only. Calibrated forecasts and validated edges for US equities. No live orders.

## Objectives: five forecasts, each judged on its own (8 Nov 2026)
1. The next day's range
2. Touch odds
3. The volatility regime
4. The likely return for the day
5. The likelihood of a green or a red day
(Return and green/red are each measured from the previous close, the open and the 9 am price.)

## Constraints
- Research only. The cycles bot is de-linked from the core objective; Albert applies its settings himself.
- Compute up to $1 a run without asking. Costs are $0.005 a share round trip.
- Focus universe: the four ADV lists. SNXX is the focus name.
- Standard: docs/RESEARCH_PROTOCOL.md (investigate negatives, validate positives, independent reviewer, A–E).

## Integrations and feeds
- Integrations: alpaca, polygon, supabase, huggingface, finnhub, sec, github
- Feeds: alpaca_bars_1min, alpaca_bars_daily, alpaca_options, adv_lists, gamma_levels_log, finnhub_earnings

## Key docs
docs/HANDOVER.md · kb/learnings.md · docs/RESEARCH_PROTOCOL.md · docs/SPECIAL_CHART.md · docs/TRENDLINES.md · docs/PATTERNS.md · docs/GAMMA.md
