---
description: Log a compute or API spend, or show spend so far
argument-hint: [service what est_usd]   (empty = show summary)
---
If $ARGUMENTS is given, append a row to `sessions/costs.csv` (utc, branch, project, service, what, est_usd, actual_usd blank, approved_by = "auto ≤$3" or "Albert"). Otherwise run `python scripts/metrics.py` and reply with the spend line first.
Rule: an estimate above $3 (Albert, 19 Dec 2026; `ops/engine.json` `run_limit_usd`) needs Albert's OK BEFORE running, and the row records who approved it.
