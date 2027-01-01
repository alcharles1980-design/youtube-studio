# Redesign: the chief of staff (area review-gates, 1 Jan 2027)
Six reviews, 30 REAL findings, five failed fix rounds. The code this replaces: `scripts/chief.py` at 997723dd.

## The cause
Each version let a tool **make** a decision at run time and write it to a file that the engine then trusted. So each version had to prove who ran the tool, on which copy, with which question, and that nobody changed the file afterwards. In a repo where every helper can write every file, that cannot be proved. Each fix closed one way in and left the next.

## The new design in one line
The chief decides nothing at run time. Its answers are one written list, `ops/chief_answers.yaml`, and a row takes effect for the project the way a line of code does: a fresh reviewer reads it, then it is merged.

## Goal
A routine question that did not need Albert stops waiting on him; he sees each answer given for him, with its reason and how to undo it, and one word of his undoes it.

## Not goals
- Deciding anything about review rounds, scripts, pictures, openings, titles, thumbnails, spending, publishing, accounts, rights, rules or deletion.
- Recording the order of work. The showrunner already sets it under `channel/ENGINE.md`; no tool is needed.
- Stopping a helper from editing a file in its own work copy. Nothing here claims to. The guard is the review before the merge, as for every other file.

## The list
Each row of `answers:` holds exactly these strings, none empty: `id`, `ask`, `answer`, `why`, `undo`, `date`. Nothing else; an unknown or missing field makes the row invalid. `ask` and `answer` are the question's `ask` and `default` in `ops/asks.yaml` as they stand, copied letter for letter (the "(ours)" mark included).
`taken_back:` holds rows of `id`, `words`, `source`, `date`: his own words undoing an answer. An id in it can never be answered for him again.
`status: on` or `off`. Off, missing or unreadable: no row counts.

## Which questions may be on it
An allow list in the code, `MAY_ANSWER`, fixed at these eight ids: helper-tools-go-ahead, upload-reminders, date-clock-us-eastern, bundle-private-detail, stop-saving-correction-text, archive-old-decisions, rights-reread, reread-30-60-90. All eight are records, clocks or reminders, can be undone, and have a plain yes beside them.
Left to him though the old version took them: trademark-search (it needs his country), coach-weekly-run (it uses his allowance every week), lab-terms-read (legal terms), feed-health-alert (no suggestion). A ninth id is a code change with its own fresh review.

## Invariants
1. **A row counts only if all of these hold:** status is on; its id is in `MAY_ANSWER` and not in `taken_back`; the id stands once in the list; the row's shape is right; the question exists, is open, has no `stop`, no `video` and no `covers`; `ask` and `answer` equal the question's text now. Any other row does not count, and the question is Albert's.
2. **A question reworded after its answer is his again at once,** because the texts no longer match.
3. **One function decides this,** `chief.counted(asks)`. The engine and the check both call it; no second reading exists.
4. **It never raises.** Any wrong type, broken file or missing file gives no answers, never a stopped engine.
5. **The check fails aloud** for every row that does not count, except one whose question he has answered since. `tests/check_repo.py` runs it, so a bad row cannot merge.
6. **No box, record or limit reads it.** A counted question gets the status "delegated" in `engine.load_asks()`; that is the only effect. It is not "open", so it lists no stop and covers no box; `approve.py` and `albert_queue` need no delegated case for boxes, since such questions have no `covers`.
7. **His word wins.** When he answers the question, `ops/asks.yaml` says answered and the row no longer counts.
8. **Nothing is signed as him.** The list, the message and the check say "answered for you by the chief of staff". `memory/APPROVALS.md` and `ops/asks.yaml` are never written.

## Commands (`scripts/chief.py`, read only; it writes no file)
`list`: every counted answer, its reason, how to undo it. `brief`: the same plus the questions that are his, those holding up work first. `check`: invariant 5.
Adding an answer or taking one back is an edit of the list by hand, on a branch, reviewed and merged.

## Failure cases
| Case | Result |
|---|---|
| A helper types a row for a question outside the eight | does not count; check fails |
| A helper rewords the question or the suggestion, in any order | texts differ: his again; check fails |
| A helper rewords both the question and the row to match | counts only in that copy; the merge review sees a changed question and a changed row. Stated, not prevented |
| Two branches add the same row | the id stands twice: does not count; check fails |
| The list is deleted, empty, a list, a word, or has wrong types | no answers; the engine runs |
| He says "reverse it" | the id goes under `taken_back` with his words; the question is open again |

## What is removed
`ops/mandate.yaml`, `ops/chief/`, `ops/chief_backtest.json`, and in `scripts/chief.py`: decide, reverse, record, queue, may, off, orders of work, kinds, lanes, the exam, signatures, file names, the reading of main, the forbidden-word lists. The changes to `scripts/approve.py` go back to main's text. The engine keeps one call. Expected size: under 80 lines of code.
The exam result (27 of 31) stays in `docs/CHIEF_OF_STAFF.md` as history, marked as not used.

## Tests
One test per invariant and per failure case, and each guard of invariant 1 broken once in a copy to show the test turns red.

## Paused, 1 Jan 2027
The spec above was rejected by its review (6 REAL, `docs/redesign/review-gates.review.md`). What would be left answers six small questions that hold up no work, so building goes on only if Albert wants it after being told so.
