---
name: data-feed-onboarding
description: Add a new data source or feed (an API endpoint, a table, a file drop, a live stream) with a catalogue entry, a contract, a freshness check and an audit. Use when Albert says add, pull in or start using <data>, or before building on any dataset not in data/feeds.yaml.
version: 1.0.0
last_verified: 2026-12-09
---
1. If the source system is new, run `integration-onboarding` first.
2. Add an entry to `data/feeds.yaml` (id, source, what, kind, url/table/path, timestamp_path, max_age_hours, consumers).
3. Write `data/contracts/<id>.md` from the template: grain, timestamp meaning, knowable-at time, expected rows, schema, checks.
4. Run `python scripts/check_feeds.py --only <id>`. It must print OK.
5. Run the **data-auditor** on a sample (completeness, caps, duplicates, look-ahead). Its verdict goes in the contract.
6. Add the row to `data/CATALOG.md`. Note the storage plan (git under 50MB, Hugging Face for larger).

## Gotchas
- Bar timestamps can mean the bar's start or end. Confirm which before any look-ahead check.
