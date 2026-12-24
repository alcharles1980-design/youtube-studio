# The ledger of review findings

Every review report's findings, one file per report in `ops/review_findings/`. Numbers come from the ledger only:
`python3 scripts/review_stats.py`. What a report must look like and every option: `python3 scripts/review_findings.py --help`.

## Which round a report belongs to (main chat, 24 Dec 2026)

- A round is the reviewed **commit**, not a number in a file name. Give it in the report: `Reviewed commit: <sha>`.
- Reports naming the same commit are parts of one round. The round FAILs if any part FAILs.
- A later commit is a later round. Rounds are ordered by when their first report was written.
- `--round` decides only for a report that names no commit.

## Kinds

A reviewer's file is never edited. Where a REAL row names no kind of the list, `ops/review_overrides.yaml` states it
with a reason; every run says how many kinds come from there.

## What is not counted

`ops/review_not_counted.yaml`, by reason. `python3 scripts/review_findings.py check <folder of reports>` names any report
that is in neither place.
