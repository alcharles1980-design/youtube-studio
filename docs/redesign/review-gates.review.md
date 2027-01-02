# Review of the redesign spec for the chief of staff, second version
Area: review-gates
Reviewer: fresh-context reviewer agent (Claude, did not write the spec or the code), 1 Jan 2027
Spec sha256: a67f838409a915e84a71b3bd352d2a4c1ba2614bed3e1a017025aa2ff79758f7
Redesign verdict: REJECT
REAL findings: 3

The safety side holds. I found no way to tick a box, publish, spend, pass a limit, loosen a check or answer a question outside the four. The three faults are in what happens after a row counts: nobody does the work, and the daily message can miss an answer or be far too long. Each is mended by a few lines in the spec; none needs a new design. I built a small version (54 lines) in my own clone, /tmp/rv2/r, from 3713f0f3, and ran it on the real questions.

## Findings
| No. | Label | Where | What |
|---|---|---|---|
| 1 | REAL | invariant 6; "Who does what"; the allow list | Two of the four answers are a yes to work not yet done. Once the row counts, the question leaves every list and nothing says who does the work, so he reads "answered: yes" while nothing has changed. |
| 2 | REAL | `brief --since`; the row's `date` | The message picks answers by the day written in the row, not the day they took effect. A row merged after a later message was sent is never shown to him. |
| 3 | REAL | `brief`, "then the questions that are his" | No limit on how many. Today that is 86 questions, about 15,900 characters, each day. The old tool showed five and a count; the spec drops that without a word. |
| 4 | safe-but-noted | invariants 1, 3 and 5; "What is removed" | The comparison of `taken_back` with main is called a fault, and a fault in `taken_back` means no row counts. Read literally, the engine must read main, which the spec says is removed. |
| 5 | safe-but-noted | the list's format | `status: off` typed without quotation marks switches the answers off but turns the check red, so the switch cannot be merged until somebody adds them. |
| 6 | safe-but-noted | `rights-reread` | The question says the first four rows; channel/RIGHTS.md proposes rows 1 to 4 and 9. The answer covers only the four. |
| 7 | cosmetic | failure table, row 1 | "outside the eight" should be "outside the four". |

### 1. REAL: an answer that closes the question and leaves the work undone
- `stop-saving-correction-text`: the answer is "Yes", stop saving. `.claude/hooks/user-prompt-submit.sh` line 18 still runs `ledger correction "$(echo "$PROMPT" | head -c 160)"`. The files are kept out of git (`.gitignore`, `sessions/ledger/*.csv`), but they are still written.
- `rights-reread`: the answer is "Yes", re-read every 90 days. channel/RIGHTS.md line 64 says nothing there has a timer, and calls it a proposal "awaiting Albert". The spec says this answer "only adds a dated check"; no part of the change adds one.

Run with four good rows: all four become "delegated", `chief.py check` passes, and after `state.py write` neither question is on content/BOARD.md. The hook and the rights page are unchanged. The open question was the only place that kept the work in sight. The old agent card said the main chat "carries the decisions out"; the new wording drops that. The pages to reword name neither channel/RIGHTS.md nor the "awaiting Albert" line on dates in channel/QUALITY_STANDARD.md (line 123).

So the message tells him a thing is settled that has not happened, and the reversal has the same gap: the id moves, and nobody is told to undo the work.
Fix: a row may be added only in the same change that does what it says (the hook line removed; the re-read check added; the two "awaiting" lines reworded), and the reviewer checks that. Say it under "Who does what" and add a test for these two. Or start with the two that keep what already runs, and add the others with their work. Say also that a reversal undoes the work.

### 2. REAL: an answer he is never shown
Path: a row is written on a branch with date 1 Jan. Its review takes two days. The message goes out on 2 Jan. The row is merged on 3 Jan. The next message runs with `--since 2027-01-02`, and the answer is not in it, that day or ever. Run: four rows dated 2027-01-01, all counted, `brief --since 2027-01-02` -> "ANSWERED FOR YOU (0)". Reviews here often take days, so this is the ordinary case. The stated goal is that "he sees each answer given for him".

Two more holes in the same place:
- Nothing writes down when the last message went out, so a new chat has to guess the day.
- `date` only has to be a filled string. A row dated "1 Jan 2027" counts and the check passes, but compared as text it comes before every "2027-..." day, so it is never shown.

Fix: show every counted answer in each message (at most four, so short), newest first, and drop `--since`. Or keep a written, reviewed record of which ids he has been told. In both cases the check should refuse a date that is not YYYY-MM-DD.

### 3. REAL: the daily message does not fit a phone
Built as written, on today's questions: 92 lines, 2,769 words, 15,910 characters. 86 are his questions, of which 6 hold up work now. Those six alone are about 1,900 characters. As something always holds up work, the message would go out every day. He reads on a phone, and the agent's own card asks for one phone screen. The present tool gives 13 lines and 1,192 characters, by showing five questions, shortened, and a count of the rest.
Fix: write the limit into the spec: the ones that hold up work now, at most five, shortened, then one line with the count of the rest. Test the number of lines on the real question file.

### 4 to 6, in short
- 4: an engine that reads main brings back pages that change when main moves, which the first review counted as gone. It fails on the safe side and merging main clears it. Say that only `check` compares with main, that `counted` reads this copy alone, and that a list not yet on main is in order.
- 5: run: none counted, check fails. Safe, but this is the switch for an urgent moment. Read the bare word off as off, or have the fault line say "write it in quotation marks".
- 6: write in the row's reason that row 9 is not covered, or leave it to him.

## The six findings of the first design review
| No. | Answered? |
|---|---|
| 1, a question that could never count | Yes. All four allowed ids counted on the real file; a test for it is named. |
| 2, off and undo blocked the merge | Yes. Off: none counted, check passes. Taken back: three counted, check passes. |
| 3, his reversal lost silently | Yes. A mistyped id gives none counted and a failing check; repeated keys are refused; a row dropped since main is a fault (see finding 4 for the wording). |
| 4, the privacy question | Yes. Off the list, and privacy is under "Not goals". |
| 5, old instructions left behind | Mostly. AGENTS.md, the card and the other pages are listed with new wording and a test. Who carries an answer out was lost on the way (finding 1), and who was told what is still open (finding 2). |
| 6, the order of work, and what he asked for | Yes. The line is now true, and the section on what is not done is plain and honest. |

## The two findings of review 6
- Question read from the work copy, only its id checked: the cause is removed. Question and suggestion must both equal the row, each time it is read, so a reworded question is his again at once.
- Answer typed by hand or edited: an edited answer does not count and the check fails (run). A row typed to match is an ordinary change that needs a review before the merge; the spec says so openly. That is an honest limit, not a patch.

## Trying to break it
| Attempt | Result |
|---|---|
| Edited answer ("Yes, spend $50.") | that row not counted, check fails |
| Same id, new wording | not counted, his again |
| A question outside the four | not counted, check fails |
| Id twice | neither counted, check fails |
| Empty file, a word, a list, broken text | none counted, the engine runs, check fails |
| A parallel branch rewords a question after the row is merged | not counted; main's check goes red until mended |
| An old copy that lacks his reversal | the old answer shows in that copy only; check fails once main can be read |
| A reply to a question that does not exist | not counted, check fails |
| Box, limit, publishing, spending | nothing reads the list there; none of the four has a video, `covers` or `stop` |

## Claims about today's code
True: the four ids are open, marked "later", with a yes beside them, and read the same by the engine's reader and by a YAML reader. `ops/asks.yaml` is a record file (`scripts/agents.py`, RECORD_FILES); the new list would not be, so a changed row needs a new review. approve.py can go back to main's text. The strict reader for the money settings exists (`engine.load_settings`), but it is for JSON, so the YAML one has to be written (about ten lines). Under 80 lines is realistic. Not true as written: that `rights-reread` "only adds a dated check" (finding 1).

## Size and tests
Small enough for one go. Missing from the tests: the message (length, every counted answer shown), the date format, the work behind an answer, `counted` not reading main.

## Evidence
Small version: /tmp/rv2/r; cases: /tmp/rv2/w.py. Green there with four rows: test_state_asks, test_state_show, test_state_bundle, test_approve_close, test_review_1217_gates, test_pm, test_gate_order, test_final_fixes_pages; `pm.py check` 0 REAL. test_page_commands has one failure, expected until ENGINE.md stops naming `queue`. The comparison with main was not built, so its rows are by reading the spec; so are the parallel branch and the question that does not exist. The whole suite was not run.

Verdict: FAIL
