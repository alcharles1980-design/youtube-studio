# The ledger of review findings

Every review report's findings, one file per report in `ops/review_findings/`. Numbers come from the ledger only:
`python3 scripts/review_stats.py`. What a report must look like and every option: `python3 scripts/review_findings.py --help`.

## Which round a report belongs to (main chat, 24 Dec 2026)

- A round is the reviewed **commit**. Give it in the report: `Reviewed commit: <sha>`.
- Reports of one commit are parts of one round. The round FAILs if any part FAILs or holds a REAL finding.
- Rounds are ordered by ancestry, read from git when the report is added and stored: the ancestor is the earlier round.
- Only where neither commit is an ancestor of the other: by committer date, then sha, and the change is then left out of
  every change figure (first pass, rounds to pass, failed rounds, size) and named.
- No file time and no number in a file name orders anything. Where the names run against the order, one line says so.
- A commit git does not know is refused unless its date is stated (`--commit-date`); the row says "stated".
- Commits written as a range or a list ("a..b", "a to b", "a, b and c") are meant oldest first. Where git knows every id, the one that
  all the others are ancestors of is taken, wherever it stands; otherwise the last. `add` says one line when that is not the last
  written, and when git could not check the order.
- Two reports were filed before that rule and are held under the first id of their list (a file is written once):
  `stall_review3_confirm_B` (read by the rule it would be one more failed round of stall-watch and one more in the total: 2.43 to 2.48 failed rounds a change, and rounds to the first PASS 2.94 to 3.0)
  and `ladder_review2` (no figure moves). `check <folder>` names both.
- A report that names no commit: `--commit <sha>` states it, or `--round N` joins it to a round already held.

## What counts once

A finding is counted once, where it was first reported REAL. "NOT CLOSED (REAL)" is the earlier finding still open and
"REAL, now CLOSED" one found and fixed: each is new only when no REAL row of the change has its id. So give a finding
that is still open its old id, and a new finding a new one.

## What is withheld, and named

- A change whose first round held is numbered above 1 in its own report names (the digits after the last "review"): left out of
  every change figure (first pass, rounds to pass, failed rounds, size) and named.
- A change with a review numbered below its last one not held: left out of rounds-to-pass; failed rounds read "at least".
- A change with no size at its first review (an empty size, or 0) is left out of the findings per 100 changed lines and named. `add`
  leaves the size empty when git cannot count it, and when the reviewed commit is already on main: the count against main is then 0
  whatever the change was. Six rows written before that hold 0 and keep it (a file is written once): `r21g_review1` (in the seed),
  `film_review1`, `ladder_review3`, `ladder_review4`, `ledger_review5` and `pmcap_review1`. Each one's reviewed commit is on main, so
  its 0 says nothing about the change: read it as "not known".
- Totals of findings and kinds are of what is held; the line "NOT COUNTED" names what is not.
- Not detectable: a missing first review whose report has no number in its name counts as a first review; a missing LATEST review
  changes nothing printed. Both figures are right only for the reports held.

## Kinds

A reviewer's file is never edited. Where a REAL row names no kind of the list, `ops/review_overrides.yaml` states it
with a reason; every run says how many kinds come from there.

## What is not counted

`ops/review_not_counted.yaml`, by reason. `python3 scripts/review_findings.py check <folder of reports>` names any report
that is in neither place.

## At ship time

The shipper saves the PASS report as `docs/reviews/<name>.md` and then adds it to the ledger:
`python3 scripts/review_findings.py add docs/reviews/<name>.md --change <change id>`, and commits both.

An attack report is never a round, even when it carries a Verdict line: add it with `--source "early attack"`. `add` refuses a report
that says it is an attack until the source is stated, and `check` prints the command with the option. "Says it is an attack" means: the
word attack in the file name, or in the first 12 lines one of "attack pass", "early attack", "unlogged attack", "not a counted round",
"not a counted review", "(not counted)". The bare word in the text is not enough: five real counted reviews mention an attack in their
first lines. An attack report whose name and first lines say none of this is filed as a round, and nothing notices.

Until the fast-merge change is on main, the new `ops/review_findings/<name>.csv` counts as code to the fresh-review gate, and
`agents.py ship-review` refuses: "code changed after the reviewed commit". So:

1. See that nothing else changed: `git diff --name-only <reviewed commit> HEAD` names only the saved report, the ledger file
   and other records. Anything else needs a new review.
2. Ship naming both files:
   `bash scripts/ship.sh "<title>" --no-review-check "added after the PASS review: ops/review_findings/<name>.csv and docs/reviews/<name>.md, nothing else"`

The flag switches off the whole review check for that ship and is logged, so step 1 is the check.

## What `check <folder>` compares

Only the reports that the folder holds. `check docs/reviews` therefore compares the reports kept in the repo (the PASS reports saved at
ship time); most ledger files were written from reports that live outside the repo, and its line counts them as "not in docs/reviews
(not compared)". A report held twice (by its sha256 or its name) or a finding row held twice stops every command: it would be counted twice. So does a finding row with no id. A kind in `ops/finding_kinds.yaml` holds `title` and `aliases` and no other key (another key is refused, not dropped). The same holds for an entry of `ops/review_overrides.yaml` (report, row, kind, reason); a report listed under two reasons in `ops/review_not_counted.yaml` is refused (the last reason won in silence). `kb.py check` runs the same whole-folder reading. `review_stats.py | head`, `review_findings.py kinds | head` and `kb.py index | head` end in silence when the reader closes the pipe (it was a traceback, or "CANNOT RUN: Broken pipe").

Every ledger file that `add` wrote is compared, row by row (ids, labels, kinds), with its report read again, where the
folder holds that report unchanged. A lost or altered row is a fault naming the file and the first row that differs.
A whole lost file shows as a report that is in neither place, when the folder holds the report.
Such a fault means one of two things: the ledger file was edited (restore it from git), or the reader now reads that saved report
differently (then change the reader so that saved reports read as they did).

## One validator for every value (attack 4, 24 Dec 2026)
`fault(field, value)` in `scripts/review_findings.py` holds every value a person types (the options of `add`) and every cell a ledger
file holds. It is used when a row is WRITTEN and when it is READ, so a value stored as typed is refused at `add` and named by `check`
and by `review_stats.py`:
- a date is a day of the calendar written YYYY-MM-DD, from 2026-01-01 (the year the repo began) to today on Albert's clock ("20261224",
  a year typed one too high, "2026-W52-4" are refused; an early attack's `--date` goes through the same rule);
- a commit is its full id (40 characters). A report that names a short id git does not know is added with `--commit <the full id>`
  and `--commit-date`; the full id stands for the short one;
- a number (`--round`, `--lines`, `--days`) is ASCII digits; an option given twice is refused; change, source, label, kind, verdict,
  the sha256 and the commit's moment each have their rule; free words (description, files, caught by, prevention) are text on one line;
- a finding row agrees with the review row of its report on date, change, round, source and commit.
`tests/test_review_findings.py` `test_finding_typed_values` is generated from the validator's own table: a field with no row of wrong
values fails it. A wrong argument, a lost output and an error nobody foresaw end in one named line, never a traceback.

## The identity of a report is its content
A finding is the same finding when its change, its reviewed commit, and its id, label and words are the same (capitals and spaces
aside). The same report saved again under another name (an empty line added, other line ends, a note added), split in two files, or
copied with more rows is refused by `add`, naming the report that holds it; two ledger files that hold such a row (two branches, a
clean merge) stop `check`, `review_stats.py` and `kb.py check`. Not the same: other words under the same id (two reviewers), the same
words at another commit (still open a round later), another change. A report with no finding row has no content to compare: two
PASS reports of one commit under two names are two parts of one round (that changes no count of findings or failed rounds).
A report with two `Reviewed:` lines that name different commits is refused (which round it belongs to cannot be told).

## What no check notices

- A hand-edited page (`learning/PROBLEMS.md`, `memory/CORRECTIONS.md`, `memory/MEMORY.md`, `memory/ARCHIVE.md`,
  `evals/INBOX.md`, `channel/PILOT_LESSONS.md`, `channel/SCRIPT_FLAWS.md`) states no row count, so a lost line is caught
  only by git history.
- Optional sources (a skill's `LEARNINGS.md`, the retros) may vanish without a fault.
- `ops/fix_rounds.csv` belongs to the old round counter and is being replaced: a lost line there is not noticed.
- The seed, `ops/review_findings/0_seed.csv`, is compared by nothing but git history: it was made by hand and records less
  than its reports say.

