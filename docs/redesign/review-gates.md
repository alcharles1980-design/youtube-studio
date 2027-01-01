# Redesign: the chief of staff (area review-gates, 1 Jan 2027; second version)
Albert, 1 Jan 2027 15:50 ET, asked whether to stop it: "No, keep the chief of staff." The first version of this page was rejected (6 REAL, kept in `docs/reviews/review-gates.review.md`); this one answers each.
Six reviews, 30 REAL findings, five failed fix rounds. The code this replaces: `scripts/chief.py` at 997723dd.

## The cause
Each version let a tool **make** a decision at run time and write it to a file that the engine then trusted. So each version had to prove who ran the tool, on which copy, with which question, and that nobody changed the file afterwards. In a repo where every helper can write every file, that cannot be proved. Each fix closed one way in and left the next.

## The new design in one line
The chief decides nothing at run time. Its answers are one written list, `ops/chief_answers.yaml`, and a row takes effect for the project the way a line of code does: a fresh reviewer reads it, then it is merged.

## Goal
A routine question that did not need Albert stops waiting on him; he sees each answer given for him, with its reason and how to undo it, and one word of his undoes it.

## Not goals
- Deciding anything about review rounds, scripts, pictures, openings, titles, thumbnails, spending, publishing, accounts, privacy, what the rights are, rules or deletion.
- The order of work. Which topic comes next is Albert's (`channel/ENGINE.md`; `follow-launch-order` is open). Inside the agreed videos the main chat follows the order of jobs in AGENTS.md. Nothing here changes either.
- Stopping a helper from editing a file in its own work copy. Nothing here claims to. The guard is the review before the merge, as for every other file. `ops/asks.yaml` is a record file that may change after a review; the match of `ask` and `default` covers what was answered, and a change of `why`, `unblocks`, `source` or `blocks` does not undo an answer. Said here, not prevented.

## What he asked for that this does not do yet
He accepted option 2 (`memory/DECISIONS.md`): the chief decides alone on review rounds, scripts that meet the standard, pictures, titles, thumbnails, video order, fixes and spending inside the limits. This version does none of those. None of the questions it may answer holds up work today, so it shortens his list; it does not yet stop work from waiting. He is told this in one plain message. Each further job is a change of its own with its own review, in this order: (1) accept a script that has every PASS the standard asks for; (2) a further review round when the last one found faults that were fixed; (3) pictures. Each must keep to this page's idea: a written, reviewed rule, never a free decision at run time.

## The list
The head of the file says: every value is a quoted string, `status` and `date` included.
Each row of `answers:` holds exactly these strings, none empty: `id`, `ask`, `answer`, `why`, `undo`, `date`. Nothing else; an unknown or missing field makes the row invalid. `ask` and `answer` are the question's `ask` and `default` in `ops/asks.yaml` as they stand, copied letter for letter (the "(ours)" mark included).
`taken_back:` holds rows of `id`, `words`, `source`, `date`: his own words undoing an answer. An id in it can never be answered for him again.
`status: on` or `off`. Off, missing or unreadable: no row counts.

## Which questions may be on it
An allow list in the code, `MAY_ANSWER`, fixed at these four ids: helper-tools-go-ahead, date-clock-us-eastern, stop-saving-correction-text, rights-reread. The first two keep what already runs; the third saves less; the fourth only adds a dated check and decides nothing about rights. All four can be undone and have a yes beside them (the plain yes of helper-tools-go-ahead is this branch's own edit of our suggestion, and stays).
Left to him, with the reason: reread-30-60-90 (names a video with an open investigation), bundle-private-detail (his privacy, and what is sent cannot be taken back), upload-reminders (already inside his one yes to `launch-safe-settings`), archive-old-decisions (changes what every agent must read, rule pages included), trademark-search (needs his country), coach-weekly-run (uses his allowance every week), lab-terms-read (legal terms), feed-health-alert (its suggestion is "Either", not a choice). A fifth id is a code change with its own fresh review.
A test runs every allowed id through the guards on the real question file.

## Invariants
1. **A row counts only if all of these hold:** status is on; its id is in `MAY_ANSWER` and not in `taken_back`; the id stands once in the list; the row's shape is right; the question exists, is open, has no `stop`, no `video` and no `covers`; `ask` and `answer` equal the question's text now; and `taken_back` has no fault (invariant 5). Any other row does not count, and the question is Albert's.
2. **A question reworded after its answer is his again at once,** because the texts no longer match.
3. **One function decides this,** `chief.counted(asks)`. The engine and the check both call it; no second reading exists.
4. **It never stops the engine.** `counted` never raises: any wrong type, broken file or missing file gives no answers. The engine calls it only when `scripts/chief.py` exists, and treats a failed import as no answers (small test repos hold no such file).
5. **The check fails aloud** (`tests/check_repo.py` runs it, so a bad list cannot merge) for: a list that exists and cannot be read; any repeated or unknown key, at any level (a strict reader, as the money settings have); a row of the wrong shape; a repeated id; an id outside `MAY_ANSWER`, under `answers` or `taken_back`; a `taken_back` row without all four fields filled; and a well-formed row that does not count. Three rows that do not count are in order and pass: every row while status is "off"; a row whose id is under `taken_back` (it stays as history); a row whose question he has answered since.
   A fault in `taken_back` means no row counts at all, so his reversal is never lost without a sound.
   The check also compares `taken_back` with the copy on main, when main can be read: a row that main has and this copy lacks is a fault. Without main the check says so and passes; then only the merge review holds it.
6. **No box, record or limit reads it.** A counted question gets the status "delegated" in `engine.load_asks()`; that is the only effect. It is not "open", so it lists no stop and covers no box; `approve.py` and `albert_queue` need no delegated case for boxes, since such questions have no `covers`.
7. **His word wins.** When he answers the question, `ops/asks.yaml` says answered and the row no longer counts.
8. **Nothing is signed as him.** The list, the message and the check say "answered for you by the chief of staff". `memory/APPROVALS.md` and `ops/asks.yaml` are never written.

## Commands (`scripts/chief.py`, read only; it writes no file)
`list`: every counted answer, its reason, how to undo it. `brief`: the message for Albert: answers dated since a day given with `--since YYYY-MM-DD`, then the questions that are his, those holding up work first, each with our suggestion. `check`: invariant 5.
Who does what: the chief-of-staff agent proposes a row on a branch; a fresh reviewer, never the one who wrote it, reads it; the main chat merges, and runs `brief` once a day when there is something new or something holds up work. Whoever hears "reverse it" adds his words under `taken_back` the same hour; the switch to "off" needs nobody's permission, and back to "on" needs his words.

## Failure cases
| Case | Result |
|---|---|
| A helper types a row for a question outside the eight | does not count; check fails |
| A helper rewords the question or the suggestion, in any order | texts differ: his again; check fails |
| A helper rewords both the question and the row to match | counts only in that copy; the merge review sees a changed question and a changed row. Stated, not prevented |
| Two branches add the same row | the id stands twice: does not count; check fails |
| The list is deleted | no answers; the engine runs; check passes |
| The list is empty, a list, a word, or has wrong types | no answers; the engine runs; check fails |
| A `taken_back` id is mistyped, or the key is written twice | no answers; check fails |
| Status is "off" | no answers; check passes |
| He says "reverse it" | the id goes under `taken_back` with his words; the question is open again; the old row stays as history; check passes |

## What is removed
`ops/mandate.yaml`, `ops/chief/`, `ops/chief_backtest.json`, and in `scripts/chief.py`: decide, reverse, record, queue, may, off, orders of work, kinds, lanes, the exam, signatures, file names, the reading of main, the forbidden-word lists. The changes to `scripts/approve.py` go back to main's text. The engine keeps one call. `scripts/chief.py` and `ops/chief_answers.yaml` join this area in `ops/fix_areas.yaml`. Expected size: under 80 lines of code.
The exam result (27 of 31) stays in `docs/CHIEF_OF_STAFF.md` as history, marked as not used.

## Live pages to reword in the same change
| Page | New wording |
|---|---|
| AGENTS.md, "Before a question goes to Albert" | "The chief of staff's answers are in `ops/chief_answers.yaml` (`python3 scripts/chief.py list`). Every other question is his. Ask one thing at a time, with our suggestion." |
| `.claude/agents/chief-of-staff.md` | proposes rows for the four ids, writes the brief, decides nothing |
| `channel/ENGINE.md` (the dated line of 31 Dec), `channel/TEAM.md`, `channel/AGENT_STANDARDS.md` | the same in one line each; no mandate, no `queue`, `may`, `decide` |
| `docs/CHIEF_OF_STAFF.md` | rewritten to this page; the old exam result as history |
| `memory/DECISIONS.md` | a dated line: what was built, what was dropped, his words of 1 Jan |
| `tests/test_page_commands.py` | the line about `queue` goes |

## Tests
No live page names a removed command or file (AGENTS.md included). One test per invariant and per failure case, and each guard of invariant 1 broken once in a copy to show the test turns red.

