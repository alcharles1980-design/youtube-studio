# records/: written by scripts, never by hand (docs/RECORDS.md)

- `legacy.sha256`: the hash of the frozen `sessions/costs.csv`.
- `costs/<YYYY-MM>.jsonl`: cost events main holds, one per line; a landing adds lines at the end (`python3 scripts/records.py fold`).
