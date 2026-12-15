# Round 2 contracts (the lead, 15 Dec 2026). Every round-2 builder reads this first. These are fixed: build to them exactly.

Why: in round 1 six builders each guessed what the others would build, and the pieces did not fit (one tool expected JSON fields
another never wrote; one test read live data another builder then changed). Seven fresh reviews all said FIX FIRST.

The aim is not tamper-proof (an agent with write access can change anything). The aim is: the right way is ONE easy command,
a departure is VISIBLE to Albert and to the next agent, and no file needs to be kept in step by hand. Prefer one simple general
check over many special cases. Remove a mechanism rather than patch it when it cannot be made sound cheaply.

## C1. `python3 scripts/engine.py check --json`  (builder A2 writes it; builder D2 reads it; nobody matches on message text)
{"exit_code": 0|1|3, "stop": <int>, "warn": <int>,
 "items": [{"level": "STOP"|"WARN", "code": "<stable-kebab-code>", "video": "<content folder name or ''>",
            "box": "<that box's text, first 80 characters, or ''>", "message": "<plain words>",
            "listed": true|false, "ask": "<id in ops/asks.yaml or ''>"}]}
- The process exit code equals "exit_code". 0: no STOP. 3: every STOP is listed. 1: at least one STOP is not listed.
  2: the engine itself failed (a file it could not read); the reason goes to stderr.
- "listed" is true for a STOP only when an OPEN ask in ops/asks.yaml names that same video AND the ask's `covers` phrase is
  found in that box's text. Matching by video alone is not enough (a forged tick on another box must exit 1).
- The repo check accepts exit 0 and 3, and fails on 1 and 2.
- The legacy-exception mechanism is REMOVED (ops/legacy_exceptions.yaml and its code). A ticked approval with no recorded
  words of Albert's is a STOP that holds THAT ONE video until `approve.py record` writes his words. It is "listed" through
  its ask (`pilot-opening-words`). Other videos are not held by it.
- `engine.py next --json`: nothing may call it and treat a crash as an answer. Either it works and has a test, or it is gone.
- One source for "may this video move": state.py, the board, `next`, `start`, `brief` all call the engine's one function.

## C2. Albert's word on a status box  (builder B2a's scripts/approve.py is the ONLY writer; builder A2's engine reads)
- yes:  **Albert (15 Dec 2026):** "his words"            the box becomes [x] if it is one of his boxes
- no:   **Albert (15 Dec 2026, no):** "his words"        the box stays [ ]; the engine says: rework, then ask again
- asked: (asked 15 Dec 2026)                               written only by `approve.py ask`, at the moment the question is sent
- Every row in memory/APPROVALS.md has: date, video, box, his words, yes/no, source (where and when he said it: required).
- Words are never invented, completed or tidied. A question of his is not an approval and is not put in the ledger.

## C3. The round limit  (A2 owns the number and the function; B2a's tools call it)
- One number: `max_fix_rounds` in ops/engine.json (3: "at most 3 rounds, then Albert decides"), read ONLY through
  `engine.round_limit()`. A test (A2) fails if the file says anything but 3.
- Rounds allowed for a video = 3 + the number of recorded yes-words of Albert's on that video's gate-4 rounds box, each
  dated on or after the latest scored round before it. One word allows ONE more scored round, not unlimited rounds.
- Rounds are counted from evals/gate_log.csv rows written by `review.py save` AND the saved audit files: take the larger.
  Renaming, moving or deleting an audit file must not lower the count.

## C4. Append-only files  (builder D2 builds ONE check, tests/test_append_only.py, run by the repo check)
Files: memory/APPROVALS.md (table rows), evals/gate_log.csv (rows), sessions/costs.csv (rows), memory/CORRECTIONS.md (the
lines under its heading for Albert's exact words).
Rule: every such line in origin/main's version must still be present, unchanged and in the same order, in the working copy.
New lines only at the end. If origin/main cannot be read, fetch it; if that fails, FAIL with a plain message (never skip).
One-time exception, pinned in tests/append_only_baseline.txt: `<path> <sha256 of the version on main before this change>`.
While main's copy of a file still has that exact hash, the file is not compared (tonight's corrections to old rows and the
new column land once). After the merge the hash no longer matches and the rule holds for good.
The validate workflow keeps `fetch-depth: 0`.

## C5. evals/gate_log.csv  (builder B2b owns the file and every reader; builder B2a's review.py appends rows)
- The present header keeps its order. ONE new last column: `report_sha256` (64 hex characters of the saved report file).
- `review.py save` fills it. `contract_check` counts a review file as evidence ONLY when the file's sha256 equals the
  `report_sha256` of a gate_log row for that video and kind. A report typed by hand, or changed after it was saved, does not count.
- Rows for reviews saved before 15 Dec 2026: B2b fills the column with the hash of the audit file as it is on disk now, and
  says so in the row's note ("hash taken 15 Dec 2026"). Rows with no saved file keep it empty and never count as evidence.

## C6. Dates: every date or time shown to a person or written into a file comes from scripts/clock.py (US Eastern).
Tracked files that are GENERATED (session files, state.json, the Now block, the board, lesson cards, the lessons index)
contain NO clock time and NO commit id: writing them twice in a row, or after a commit that changes nothing they read, must
change no file. (`show` may print the live time and commit; it writes nothing.)

## C7. Questions for Albert: only builder A2 edits ops/asks.yaml. Everyone else writes new questions, in plain words a phone
reader understands, to /tmp/setup_review/asks_from_<your letter>.yaml (id, question, why it matters, blocks: now |
first-upload | later, a suggested default marked as ours, source as a repo path).

## C8. What Albert sees  (A2): `python3 scripts/state.py show` prints
- the asks that block work NOW first (blocks: now), oldest first inside each group, then a count of the rest;
- a section "Recorded as Albert's words in the last 7 days" read from memory/APPROVALS.md (date, video, box, words), so a
  false row would be seen by him;
- `python3 scripts/evals.py inbox --count` as one line.

## C9. The session ledger (sessions/ledger/*.csv) stops being a tracked file (the lead removes it from git; D2 adds it to
.gitignore). Nothing that runs as part of a check, of `session.sh end` or of `ship.sh` may write to a tracked file.

## Rules for every builder
- Work only in your own work copy and only in your own files. Do not commit, push or switch branches: the lead commits.
- No WebFetch. No paid job. Never print, log or write a key or token. Never write words as if Albert said them, except
  obviously fake words in a test's scratch folder such as "TEST ONLY not Albert". Never tick a box in a real status page.
- Rule pages change only by dated additions (Albert, 13 Dec 2026: "do not overwrite existing rules only improve and add too").
- Every fix has a test that FAILS on the code before your fix. Before you change anything, make an untouched copy:
  `git clone -q /tmp/wt/INT /tmp/setup_review/<x>_before` (commit 32c48c3). Run each new test there and show it fails.
  Then break the fixed code in a scratch copy (one mutation per fix) and show the test catches it. Delete both copies at the end.
- Tests must pass in a fresh clone with only requirements-tests.txt installed and no media, and must not read live data that
  another change can alter: build a small fixture inside the test.
- Run your own tests while you work. Run `python3 tests/check_repo.py` (about 4 minutes) ONCE at the end and report what
  still fails and whose file it is.
- Write notes to /tmp/setup_review/fix2_<your letter>.md: each finding -> what changed (file:line) -> the test -> proof it
  failed before; what you did not close and why; "For another builder". Reply to the lead in under 250 words.
