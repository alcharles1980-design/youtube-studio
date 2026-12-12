# Alpaca Markets

- **Id:** alpaca · **Access:** API · **Plan:** Algo Trader Plus, on AQA's **paper** account. Always use this key.
- **Auth:** headers `APCA-API-KEY-ID` / `APCA-API-SECRET-KEY` · **Keys:** Supabase project oscillation-analytics, table `app_config`, rows `alpaca_key`, `alpaca_secret`
- **Base URLs:** data `https://data.alpaca.markets` · paper trading `https://paper-api.alpaca.markets` · ~~live `api.alpaca.markets`~~ **blocked by hook**

## What we use it for
Stock bars, trades and quotes (SIP), options chains and trades, overnight (Blue Ocean) data, and the live SIP capture.

## Gotchas
- Real page cap is about 2,000 rows even with `limit=10000`. Loop until `next_page_token` is null.
- Options trades `/v1beta1/options/trades`: `start=` is required, with no `end`/`feed`. `c` is a STRING; guard it with `Array.isArray`.
- Exchange codes are letters, not integers.
- Basic-plan history: SIP returns 403 for today, so start lookbacks from yesterday (not an issue on Algo Trader Plus, but code defensively).
- Timestamps are UTC. The session is 9:30–16:00 ET; handle DST.

## Health check
`curl -s -H "APCA-API-KEY-ID: $APCA_KEY" -H "APCA-API-SECRET-KEY: $APCA_SECRET" "https://data.alpaca.markets/v2/stocks/SPY/bars?timeframe=1Day&limit=1"`

## Handoff notes
Research only. Never place live orders, and never change the cycles bot's settings.
