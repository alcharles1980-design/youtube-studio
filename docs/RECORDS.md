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

## Parts (for reviewers: one reviewer a part)
| part | files | tests that cover it |
|---|---|---|
| 1. Ledger and its sync | `scripts/records.py` (events, `_refs`, `add`, `write_cost`, `_fetch`, `refresh`, `sync`, `_commit`), `records/costs/.gitattributes` | `tests/test_records.py`: t01-t06, t10, t12, e1, e2, e3, e5, e6, many_writers, a_read_time_in_the_future, disk_and_secrets |
| 2. Money guard and spend counting | `pipeline/spend_guard.py`, `pipeline/qa/spend.py`, `pipeline/paidjob.py`, `pipeline/render/cloud_render.py` (video and month guard), `pipeline/voice/launch_job.py`, `scripts/tooling_spend.py`, `scripts/engine.py`, `scripts/evals.py`, `scripts/metrics.py`, `scripts/status_now.py`, `pipeline/qa/spend_check.py`; `records.damaged`, `unproven`, `unseen_minutes`, `supersede` | `tests/test_records.py`: t10, t11, t13, t14, e7, e8, guard_refuses_when, month_end, counting_*; `tests/test_paid_jobs.py`, `test_spend_one_source.py`, `test_pipeline_launch.py`, `test_cloud_render.py`, `test_cloud_checks.py` |
| 3. Landing, adoption and tests | `scripts/records.py` (`fold`, `against`, `check`, `freeze`, `adopt_legacy`, `adopt_worktrees`, `export_legacy`), `records/legacy.sha256`, `scripts/handoff_check.py` | `tests/test_records.py`: t07, t08, t09, t15, e4, e9, e10, adopt_worktrees_and_rollback |

## What counting changed and why
`pipeline/qa/spend.py` still adds up by the same rules. One thing changed, in what it is given: `spend.read()` now leaves out a row that has no
`actual_usd` when another row is the same in utc, branch, project, service, what and est_usd and has one (`records.supersede`).
Why: the old `launch_job.py settle` filled `actual_usd` INTO the row. Another work copy still holds the unfilled row, so the union saw two different
rows. A row with a Hugging Face job id was already counted once; a row without one counted twice ($0.95 for a $0.55 purchase; attack finding E9).

On the real files, December 2026, read on 24 Dec 05:04 UTC:
| what is read | without the rule | with it |
|---|---|---|
| main's `sessions/costs.csv` | $9.90 from 234 rows | $9.90 from 234 rows (no row left out) |
| main's file plus the 385 rows that are only in other work copies | $11.45 from 445 rows | $11.45 from 445 rows (no row left out) |

So the rule changes no figure today. The gap between $9.90 and the larger figure is not the rule: it is money already spent and logged in work copies
that main does not hold (the reason for this ledger). It was $10.69 (144 rows) at the first dry run on 23 Dec and grows with each job until
`records.py adopt-worktrees` runs after the ship. Until then main's caps read low by that much.

**A job with an ESTIMATE row and a lower ACTUAL row: the caps use the ACTUAL** (unchanged). The ACTUAL is the job's running time from the hub times the
list price; a running time that is not known is charged at the worst case. Of two ACTUAL rows of one job the later stamp wins (a render's
provisional worst-case row, then its real one). Pinned by `tests/test_records.py counting_*`.

## The 1-in-4 refusal, found and fixed (24 Dec 2026)
`tests/test_cloud_checks.py` run 20 times in one job passed 10. Two causes:
1. Runs 5, 6, 13, 14: the money guard said "git cannot list the ledger refs". `_refs` listed the refs and THEN looked for ref files; a background sync
   creating `refs/records/remote` in between looked like a broken ref. Fixed: look before listing, try three times; `refresh` takes the sync lock.
   Tests `test_race_*` (both fail without the fix).
2. Runs 15 to 20: `git push` to the scratch origin failed at once. The job's first process does not reap orphans, and each `add` in a test started a
   detached sync. With the orphans reaped, 20 of 20 pass (about 345 reaped a run), so piled-up dead processes are the likely cause; git's own error text
   was not captured for the failing runs. The test fixtures now set `YS_RECORDS_SYNC=off`.

## Known and left as they are
| id | what | why it is safe enough |
|---|---|---|
| E13 | two purchases with the same text, amount and second count once | as the CSV reader did before; launchers' tags are unique per run, so only a hand-logged row is exposed (put a tag in `what`) |
| E14 | "the later ACTUAL wins" goes by clock stamp | no writer records a provisional figure lower than the real one: a provisional ACTUAL is the worst case, so a wrong order reads high, except a skewed clock that stamps the worst case after the real figure, which also reads high |
| E16 | a URL with a password, a `Bearer` JWT or a token split by an invisible character is not caught by the key patterns | rows are short lines our launchers build from tags, job ids and amounts (or typed into `records.py add`); the pattern file is shared with the git hooks and widening it is its own change |
| E18 | killed writers leave `.*.tmp` files in the spool; some agent pages still say to log in `sessions/costs.csv` | temp files are never read; a row appended to the CSV is still counted and `adopt-legacy` moves it |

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
