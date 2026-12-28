Area: cloud checks (prebuilt image), second look at the fixes of R1 and R2 only
REAL findings: 0
Reviewed: 9e9e737d (change = 5b7de1f1..9e9e737d)

| id | label | what | proof |
|---|---|---|---|
| R1 | fixed | `sessions/costs.csv` is main's 2988 lines, unchanged and first, then this branch's rows. Against 5b7de1f1: 0 rows lost, 0 doubled, 28 added = the 14 ESTIMATE and 14 ACTUAL rows of the gate run on 5b7de1f1. | `python3 tests/test_append_only.py`: exit 0, "this copy keeps every protected line"; line-by-line count of the file at origin/main, 5b7de1f1 and HEAD |
| R2 | fixed | `tests/test_hooks.sh` passes; its sandbox drops the live inbox rows and keeps the file's header. | `bash tests/test_hooks.sh` in a clean clone of 9e9e737d: exit 0, 143 ok, 0 FAIL |
| R2b | holds | The hooks test is not blind. (a) One overdue inbox row (i004, due 2026-12-27) added to the SANDBOX's inbox before the last Stop check: red, "1 urgent". (b) The step that records the repeated correction as resolved taken out: red, "1 urgent". The live rows are still read by the real learn.py; only the sandbox copy drops them. | the same test in two scratch copies with those faults: exit 1 each, single FAIL "stop after resolution" |
| N1 | safe-but-noted | The 19 inbox rows due 2026-12-27 are still overdue in the repo itself, so a real session's Stop hook and learn.py keep asking for them. This is separate from the test. | first review, `evals.inbox_state()`: 19 overdue; the diff does not touch evals/INBOX.md |

The rest of the diff is records: content/BOARD.md (spend line; `state.py check` in the clean clone: current), ops/fix_rounds.csv (one row), docs/reviews/ci-image_review.md (identical to the first report). No image, job or gate code changed since 5b7de1f1.

Not reached: the cloud gate for 9e9e737d was being launched during this look; its result was not read. The uncommitted lines in sessions/costs.csv are its ESTIMATE rows. The open points of the first review stand (the job program has not yet run on the image).

Verdict: PASS
