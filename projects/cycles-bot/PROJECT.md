# The cycles bot (mbot): charter

- **Repo:** alcharles1980-design/mbot (private) · **Status:** LIVE MONEY · **Supabase:** gridbot-pro `nvnroghvievrazoplihe` · **Stats DB:** `stats`, reached through an Edge Function
- **Purpose:** an automated limit-order cycles bot on Alpaca. Ranges are buy-entry → profit-taker exits. It never closes a filled range at a loss. It runs alpha and beta configurations.

## HARD constraints (for every agent and every LLM)
- **Claude and other agents NEVER change the bot's settings or code in production.** They propose; Albert applies the settings himself, nightly.
- Settings stay fixed for the whole bot day. Nothing changes mid-day.
- Work here is research and analysis only: profit-taker sheets, range analysis, issue diagnosis.

## Current settings model
- Profit taker = 10% of the next session's swing forecast (adopted Nov 2026). The nightly settings sheet includes SNXX.
- Ladder: 0.1% increments, $15 a range, compounding.

## Known issues and gotchas
- The `stats` trades table runs one day behind.
- Wash-trade blocking (v13.32). Alpaca's order-to-trade flag led to the switch to whole shares.

## Related
The lab's forecasts feed the profit-taker sheet (projects/quant-research-lab), but the lab's objectives are de-linked from the bot.
