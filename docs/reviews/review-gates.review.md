# Review of the redesign spec for the chief of staff
Area: review-gates
Reviewer: fresh-context reviewer agent (Claude, did not write the spec or the code), 1 Jan 2027
Spec sha256: ad321fa9ffb1ff1c4366ee9c46c620538a20ca912ad6784f4cada6eb32b96ea0
Redesign verdict: REJECT
REAL findings: 6

The core idea is right and should be kept: no decision at run time, one written list, text that must match the question, one deciding function. All six faults can be mended in the spec; none needs a new design. I built a small version of the spec in my own clone (/tmp/rev_redesign/r, from 19abded2) and ran it on the real questions. View formed before the six earlier reports were opened.

## Findings
| No. | Label | Where | What |
|---|---|---|---|
| 1 | REAL | "Which questions may be on it"; invariant 1 | One of the eight, `reread-30-60-90`, names a video, so invariant 1 says it can never count and invariant 5 makes the repo check fail if it is listed. |
| 2 | REAL | invariant 5; `status: off`; "He says reverse it" | Switching the list off, or taking an answer back as the spec describes, turns the repo check red, so neither can be merged. |
| 3 | REAL | `taken_back`; invariants 1, 4, 5 | Nothing checks `taken_back`. A mistyped id, or the key written twice, loses his reversal: the answer stays in force and the check passes. |
| 4 | REAL | the allow list: `bundle-private-detail` | A privacy question about his own name, with a gate on it that says to ask him first. What has been sent cannot be taken back, and the suggested "Yes" is not true of the tool today. |
| 5 | REAL | "What is removed" | The live instructions that tell every agent to let the chief decide at run time are not on the list, and the tests do not catch all of them. |
| 6 | REAL | "Not goals" | It says the order of work is already the showrunner's under the engine page. That page says which topic comes next is Albert's. The section also does not say that most of what he was offered and accepted is dropped. |
| 7 | safe-but-noted | `upload-reminders` | The open question `launch-safe-settings` covers the same reminders. If he answers there, `upload-reminders` stays open and the chief's row still counts, so "his word wins" does not hold on that road. |
| 8 | safe-but-noted | `archive-old-decisions`, `stop-saving-correction-text`, `rights-reread` | Less plain than the spec says; see below. |
| 9 | safe-but-noted | "the merge review sees a changed question" | `ops/asks.yaml` is a record file for the ship tool: it may change after the review without a new one. The text match holds the question and the suggestion; `why`, `unblocks`, `source` and `blocks` are not compared. |
| 10 | safe-but-noted | invariant 4; the engine's one call | `counted` cannot raise, but importing it can. Without the old guard on the mandate file, three existing tests fail. |
| 11 | safe-but-noted | the list's format | Unquoted `status: on` becomes true and an unquoted date becomes a date, so an honest row does not count. It fails on the safe side. |
| 12 | safe-but-noted | the fix areas | `scripts/chief.py` and the list belong to no area in `ops/fix_areas.yaml`, so later faults there are not counted by path. |
| 13 | cosmetic | the allow list; "no suggestion" | `feed-health-alert` has a suggestion ("Either."), just not a choice. "A plain yes" is true of `helper-tools-go-ahead` only because this branch rewrote its suggestion; the spec does not say that edit stays. |

### 1. REAL: one allowed question can never be answered
Its record carries `video: "2026-12-14-nvidia-jensen-huang"`. With rows for all eight, letter for letter, status on:
```
reread-30-60-90 does not count
CHIEF FAIL
```
A builder would have to drop the question, loosen the guard, or edit the question. Content also speaks for leaving it out: it is about an open investigation of a living person.
Fix: take it off the allow list and say seven (six after finding 4). Keep "no video". Add a test that every allowed id passes the guards on the real question file.

### 2. REAL: off and undo cannot be merged
Invariant 5 fails for every row that does not count and excepts only a question he has answered. Run with two good rows:
```
status off                                   -> both "does not count", CHIEF FAIL
status on, upload-reminders in taken_back    -> "does not count", CHIEF FAIL
```
`tests/check_repo.py` runs this check, so the off switch and his reversal are blocked at the moment they are needed. The failure table does not say whether the old row stays. Deleting all rows is a way round that nobody has written down. Review 3 found the same kind of fault (giving a question back left the check red).
Fix: when status is off, rows are checked for shape only and the check passes. Say that a taken-back row stays as history, is not counted, and passes. Test both.

### 3. REAL: his reversal can be lost without a sound
```
taken_back id typed "upload-reminder"        -> CHIEF PASS, the answer still counts
taken_back written twice (two edits joined)  -> the last one wins, the first id is forgotten, CHIEF PASS
```
Invariant 5 speaks only of the rows under `answers`. The repo already refuses repeated keys in its money settings for this reason.
Fix: the check also fails for a `taken_back` row whose id is not an allowed one or whose four fields are not filled, for any repeated or unknown key, and for a list that exists but cannot be read. In `counted`, any such fault in `taken_back` means no row counts.
"Can never be answered for him again" also promises too much: whoever deletes the line undoes it. Either the check compares `taken_back` with main (lines only added), or the spec says only the review holds it.

### 4. REAL: the handoff file question is his
- It asks what private detail of his may leave for another company's AI.
- `scripts/handoff.sh` says of this mode "ask Albert first", naming this question. `continuity/private_terms.txt` says his answer decides whether the list stays, grows or goes. An answer given for him would read as that permission.
- "All eight can be undone" is not true here: a file already pasted elsewhere stays there.
- The suggested yes lists four things to leave out. I built the file with `--external`. Still in it: his GitHub login inside a merge line, and the note on the two keys pasted in chat, with the services named. So "Yes" would record something the tool does not do.
Leaving more out is the safe direction, and can be done as a plain repair of the tool with no answer given for him.
Fix: take it off the list; add privacy to "Not goals".

### 5. REAL: the run-time chief survives in the instructions
Not named under "What is removed":
- AGENTS.md, the line "Before a question goes to Albert": run `chief.py may`, and what is not his "goes to the chief-of-staff agent, which decides in its own name under `ops/mandate.yaml`";
- `.claude/agents/chief-of-staff.md` (decide, queue, may, reverse), the dated line in channel/ENGINE.md, the rows in channel/TEAM.md and channel/AGENT_STANDARDS.md, the body of docs/CHIEF_OF_STAFF.md, and the mandate entry in memory/DECISIONS.md, which needs a dated line.
Every agent reads AGENTS.md first. With the small version in place, tests/test_page_commands.py had one failure, but it reads only dated lines of the older pages, so it does not read the AGENTS.md line. An agent following that line finds no command and is still told that the chief decides.
Fix: list these pages, give the new wording of each, and say who writes a row, who sends the brief and when. The old `brief --sent` knew what was new since the last message; the spec drops that without a word. Add a test that no live page names a removed command or file.

### 6. REAL: an untrue line about the order of work, and what he asked for
- channel/ENGINE.md: "Which topic comes next is Albert's to say"; `follow-launch-order` is still open. The only line there that gives the order of work to anyone is this branch's own, to the chief. A showrunner who believes the spec would take a decision that is his. What is true: AGENTS.md gives the main chat an order of jobs while an answer is awaited.
- memory/DECISIONS.md records what he accepted: the chief decides alone on review rounds, scripts that meet the standard, pictures, titles, thumbnails, video order, fixes and spending inside the limits. The spec does none of these and lists most as "Not goals" without saying he asked for them.
- None of the eight holds up work now: seven are marked "later", one "first-upload". So the goal is met for his reading list only. "Work does not wait" is not.
Fix: correct the line; add a short section "What he asked for that this does not do", and have him told in one plain message.

### 7 to 12, in short
- 7: channel/LAUNCH.md section 8 has the three reminders under the one yes for `launch-safe-settings`. Leave `upload-reminders` to that question, or write down that whoever records his answer there also closes the questions it lists.
- 8: `archive-old-decisions` changes what every agent must read and touches rule pages; the spec's own "Not goals" exclude rules. It is undoable through git, so the row must say exactly which pages move. `stop-saving-correction-text`: the ledger files are already kept out of git (.gitignore), so its reason is mostly met; words not saved meanwhile do not come back. `rights-reread`: only adds a check, so fine, but "Not goals" says nothing about rights is decided, and the rights page proposes rows 1 to 4 and 9 while the question says the first four. `date-clock-us-eastern` and `helper-tools-go-ahead` keep what already runs: fine.
- 9: the list itself is not a record file, so a changed row does need a new review. Better to compare the whole question record, as review 6 asked, or to say why not.
- 10: with no guard, test_state_asks, test_state_show and test_state_bundle failed (their small repos hold no chief.py); with "no chief.py, no answers" they passed. Write the guard into the spec.
- 11: say in the file's head that both need quotation marks, or accept both forms.
- 12: add both files to the area when building.

## Does any reader of a question's status misbehave with "delegated"?
No. Every place under scripts/, pipeline/ and tests/ that reads it was looked at: the engine (queue, listed stops, box warnings), state.py (two places), pm.py, approve.py (two places) and the tests. Nothing under pipeline/ reads it. All ask for "open", so a delegated question drops out of the queue, the bundle and the old-question warnings. The file's own status check runs before the change, so "delegated" typed into the file is still refused. Undoing the approve.py and `albert_queue` changes is safe while "no covers" holds: a question without `covers` could never be closed through approve.py anyway.
With seven valid rows: 83 open, 12 answered, 7 delegated; engine check, state write and check, and pm check (0 REAL) ran normally.

## Would it have prevented the 30 earlier findings?
| Earlier faults | Under this spec |
|---|---|
| Review rounds, scripts, pictures, titles, picks, spending, his word overridden, messages in his name, lost order of decisions | gone: the code is gone |
| Free text and lists of forbidden words | gone: the answer is the written suggestion |
| Pages that change when main moves | gone: only this copy's files are read |
| A reworded question, a typed or edited answer, a doctored mandate (reviews 1 and 6) | reworded: gone. Typed by hand: moved to the review before the merge, and said so openly |
| Questions sorted to the chief that are his (reviews 1, 2, 4) | comes back: findings 1 and 4 |
| Giving a question back leaves the check red (review 3) | comes back: finding 2 |
| Reversed matters decided again (reviews 2, 3) | mostly gone; finding 3 leaves a silent way |
| Two branches on one matter (reviews 2, 3) | stated: the row does not count and a person mends it |

## What held
Counts are right: six reviews, 30 REAL (9, 7, 6, 4, 2, 2). All eight ids exist and are open, with no `stop` and no `covers`. Two rows on one id, a changed question and a question he answered behave as the table says. The size estimate is realistic.

## Evidence
Small version: /tmp/rev_redesign/r (`scripts/chief.py`, the engine's call, `/tmp/rev_redesign/fill.py` writes the rows). Green with seven rows and the import guard: test_state_asks, test_state_show, test_state_bundle, test_state_check_json, test_final_fixes_pages, test_not_yet, test_topic_yes, test_agents_cards; also green: test_pm, test_review_1217_gates, test_approve_close. test_page_commands: one failure, expected while ENGINE.md names the removed `queue`. test_cold_start_fixes, test_gate_order and test_engine_gate4 ran while I was changing the small version, so their results are not used. The whole suite was not run.
