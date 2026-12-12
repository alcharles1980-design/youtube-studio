# Data contract: <feed id>

- **Source / endpoint:** · **Owner:** · **Consumers:**
- **Grain:** one row per <symbol × minute / day / trade>
- **Time zone and stamp:** <UTC, bar start or bar end?> · **Knowable at:** <when the value can first be used>
- **Expected volume:** <rows per symbol per day> · **History available from:**
- **Delay:** <real-time / 15 min / end of day>

## Schema
| Column | Type | Nullable | Meaning | Check |
|---|---|---|---|---|

## Quality checks (data-auditor runs these)
- [ ] row count matches the expected volume
- [ ] no duplicates on (key, timestamp)
- [ ] no gaps inside the session
- [ ] split- and dividend-adjusted? <yes/no, and how>
- [ ] last timestamp within the freshness window

## Known issues
- 
