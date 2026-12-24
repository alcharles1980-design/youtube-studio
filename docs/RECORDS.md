# The money ledger

A cost row counts in every work copy the moment it is logged. Nobody appends to `sessions/costs.csv` any more.

| Where a row is | Who writes it | Who sees it |
|---|---|---|
| This clone's spool, `<git common dir>/ys_records/costs/<id>.json` | the launchers, `records.py add` | every work copy of this clone |
| GitHub branch `records`, `costs/<month>/<id>.json` | `records.py sync` (after each row, and at hand-off) | every machine that fetches |
| `records/costs/<month>.jsonl` on main | a landing: `records.py fold` | every copy of main |
| `sessions/costs.csv` (frozen) | nobody (old branches: `adopt-legacy`) | every copy |

One reader: `pipeline/qa/spend.py` (`read()` is the union, one row per event id; `spend()` adds it up).
A row's columns and the counting rules are unchanged.

## Commands
- Spend: `python3 pipeline/qa/spend.py --month 2026-12` (also `--video`, `--branch`, `--kind tooling`).
- Log by hand: `python3 scripts/records.py add costs --service huggingface --what "..." --est 0.10`.
- `records.py status` (what is only on this machine) · `check` · `show costs --month 2026-12`.
- `records.py adopt-worktrees --dry-run`: cost rows that exist only in some work copy's CSV; without `--dry-run` they become events.
- `records.py adopt-legacy`: an old branch added rows to the CSV; they become events and the file is restored.
- Roll back: `records.py export-legacy` FIRST (every event goes back into the CSV), then revert.

## Money safety
- Before a paid launch the guard reads GitHub's ledger (at most 60 s old) and takes the larger of Albert's month and the UTC month.
- A damaged cost record refuses every paid launch and names the file. Other work goes on.
- Another machine logged this week and GitHub unread for 30 minutes: one run limit is added to the totals, and the guard says so.
- The spool cannot be written: the row goes to `sessions/costs.csv`, loudly (`adopt-legacy` later). Neither: nothing is launched.
- GitHub unreachable: the row is safe in the spool; the next row or hand-off pushes it.

## Not yet moved
The review log (`ops/fix_rounds.csv`) still works as before. It moves to one file per event after the per-change counting lands.

## The guard proves each source was read (early attack pass, 23 Dec 2026)
Before money is spent, `records.unproven()` must be empty. Anything it cannot prove it read refuses the launch:
- the work copy is a git copy; `sessions/costs.csv` (here and at main) has its column names and eight columns in every row;
- the spool and `records/costs/` can be listed (a folder that cannot be read is not an empty one); no month file is empty;
- a ledger ref that exists but is broken refuses (the next online read repairs it);
- with an origin: GitHub has been read at least once, main's ref is there, and the `records` ref is there if the branch was seen.
Unread for over a day, or over 30 minutes while another machine is spending: one run limit is added to the totals.
Every door that publishes (`add`, `sync`, `fold`, `export-legacy`) scans the whole row for keys, and writes nothing if the pattern list cannot be loaded.
Month files merge by keeping both sides (`records/costs/.gitattributes`); the same event twice counts once. GitHub's merge button ignores that: merge with `scripts/merge_main.py`.
A row and the same row with `actual_usd` filled in count once. `adopt-worktrees` names every row it does not adopt and exits 1.
