---
description: Log a compute or API spend, or show spend so far
argument-hint: [service what est_usd]   (empty = show summary)
---
If $ARGUMENTS is given, log it: `python3 scripts/records.py add costs --service <service> --what "<what>" --est <usd> --approved-by "auto ≤$3"` (or `"Albert"`); never edit `sessions/costs.csv` (frozen; `docs/RECORDS.md`). Otherwise run `python scripts/metrics.py` and reply with the spend line first.
Rule: an estimate above $3 (Albert, 19 Dec 2026; `ops/engine.json` `run_limit_usd`) needs Albert's OK BEFORE running, and the row records who approved it.
