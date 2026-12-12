# Data contract: alpaca_bars_1min / alpaca_bars_daily

- **Source:** `GET /v2/stocks/{sym}/bars` (or the multi-symbol `/v2/stocks/bars`), feed=sip · **Owner:** lab · **Consumers:** forecasts, charts, ADV lists
- **Grain:** symbol × bar · **Stamp:** `t` = bar START, UTC (RFC3339) · **Knowable at:** t + bar length
- **Expected:** 390 one-minute bars per regular session (210 on half days). Extended hours add more; filter by session.
- **Adjustment:** pass `adjustment=all` for research history. Raw prices for execution simulation.

## Schema
| Column | Type | Meaning |
|---|---|---|
| t | timestamp UTC | bar start |
| o,h,l,c | float | prices |
| v | int | volume |
| n | int | trade count |
| vw | float | VWAP |

## Quality checks
- [ ] Paginated until `next_page_token` is null (the page cap is about 2,000 rows)
- [ ] Count per symbol per day equals 390 (± halts)
- [ ] No duplicate (symbol, t)
- [ ] The session filter is applied in ET with DST handled

## Known issues
- Thin names have missing minutes (no trades). Forward-fill only for display, never for features.
