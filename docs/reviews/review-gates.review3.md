# Review of the redesign spec for the chief of staff, third version
Area: review-gates
Reviewer: fresh-context reviewer agent (Claude, did not write the spec or the code), 2 Jan 2027
Spec sha256: b3b17e576390bee46b7fa1dd2daacbddbd933dd97977c67274586f1aedf29340
Redesign verdict: REJECT
REAL findings: 2

The design is sound and small, and I found no way to tick a box, publish, spend, pass a limit, loosen a check or answer a question outside the two. Two faults remain, both mended by a line or two in the page: the page contradicts itself on a deleted list, in a way that can lose his reversal; and one of the two answers does leave work behind, which the page files under the wrong question. I built a small version (65 lines) in /tmp/rev3/r from a781dabb and ran it on the real questions.

## Findings
| No. | Label | Where | What |
|---|---|---|---|
| design3-1 | REAL | failure table, "The list is deleted"; invariant 5 | The table says a deleted list passes the check. Invariant 5 says a reversal that main holds and this copy lacks is a fault. Built as the table says, his reversal is lost without a sound and the old answer counts again. |
| design3-2 | REAL | "Which questions may be on it"; "Live pages to reword" | "An answer leaves no work behind it" is not true of `date-clock-us-eastern`. Two rule pages still call that rule "awaiting Albert". The page gives the QUALITY_STANDARD line to `rights-reread`, a later change, so nobody rewords it now. |
| design3-3 | safe-but-noted | `brief`, "the questions of his that hold up work now" | The source is not named. `engine.albert_queue` alone misses questions that clear a STOP; `engine.snapshot()['queue_albert']` has them marked. Name the second. |
| design3-4 | safe-but-noted | invariant 3 | `check` must pass `counted` the questions as written in the file. After `load_asks()` a counted question is already "delegated", no longer open, so every good row would fail the check. One sentence; a test of a good row would catch it. |
| design3-5 | cosmetic | Goal against `brief` | The goal says he sees each answer "with its reason". The brief line holds the answer and its undo; only `list` gives the reason. |
| design3-6 | cosmetic | failure table, "Two branches add the same row" | Two identical rows added at the same place merge into one, which counts and passes. "Stands twice" holds only when they differ or sit apart. Safe either way. |

### design3-1. REAL: a deleted list loses his reversal
Run, with a reversal of `date-clock-us-eastern` on main:

| Step | Counted | Check |
|---|---|---|
| The reversal row alone is dropped | both | FAIL, "taken_back lost" (right) |
| The whole file is deleted | none | PASS, as the failure table asks |
| That is merged, then a list is written again with the old row | both | PASS |

The last line is the harm: he said "reverse it", and the answer given for him is in force again with every check green. Main no longer holds his words, so the comparison has nothing to compare. Invariant 5 promises that "his reversal is never lost without a sound". The page also asks for one test per failure case, so a test would hold the wrong side in place.
It needs two merges and two reviewers who miss it, so it is not likely; but the page demands both results, and a builder must break one.
Fix: in the table write "no answers; the engine runs; the check passes only if main's copy holds no `taken_back` row, else it fails", and test both.

### design3-2. REAL: one of the two answers leaves work, filed under the wrong question
- The page says both answers keep what runs, "so an answer leaves no work behind it", and that the "awaiting Albert" lines in `channel/RIGHTS.md` and `channel/QUALITY_STANDARD.md` belong to the later `rights-reread` change.
- In `channel/QUALITY_STANDARD.md` the words "awaiting Albert" stand once, on line 123: "**Dates (ours, 14 Dec 2026, awaiting Albert):** the repo's one clock is US Eastern". That is the date-clock question, allowed now. It has nothing to do with the re-read of rights.
- `channel/PILOT_LESSONS.md` line 154 says the same of the dates and is named nowhere.
- `python3 scripts/rules.py show KB-335e8bd5` prints "approved: awaiting Albert (ours, AWAITING Albert)".

Path: the change is built as written. The message tells him the date question is answered, and it leaves his list. Every agent that looks the rule up is still told it waits for his word. The tests pass, because none looks for this. It is the smaller of the two faults (the clock itself runs as the answer says), but it is the last review's first fault again, in a row the page says is free of it.
Fix: add both lines to "Live pages to reword" in this change, for example "(ours, 14 Dec 2026; answered for him by the chief of staff, he can reverse it)", never as his approval. Leave only the RIGHTS.md line with `rights-reread`. Test that no live page calls a counted question "awaiting Albert".

## The five questions
**1. Are the three answered at the cause?**
- Work not done: yes as a rule (an id joins the list only with its work), and the two that need work are out. One leftover: design3-2.
- An answer he is never shown: yes. Every counted answer is in every message, no "since" day, and a wrong date form is refused.
- No length limit: yes. On today's questions: 10 lines, 1,531 characters, two answers and five questions. Limit 15 and 1,800.

**2. Contradictions left by the edits?** One that matters (design3-1). The number of ids, the commands, the table's "outside the two" and the agent card's "two ids" agree.

**3. Can the chief do what it must not?** No path found. Neither question has a video, `covers` or `stop`, so no box reads it. Nothing in money, publishing or approval reads the list. "The tools stay" keeps the guards; it loosens none. A helper who rewords question and row together is stopped only by the merge review, and the page says so.

**4. Are the claims about today's code true?** All I checked, but one:
- True: both ids are open, marked "later", with a yes beside them and no video, `covers` or `stop`; the hook still writes his text (`user-prompt-submit.sh`), to files kept out of git; RIGHTS.md has no timer for the re-read and its proposal names row 9 too; `upload-reminders` is inside `launch-safe-settings`; `feed-health-alert` suggests "Either"; `reread-30-60-90` names a video; main's `approve.py` knows no delegated case and needs none here; the plain yes of `helper-tools-go-ahead` is this branch's edit; 30 REAL over six reviews.
- False: the place of the "awaiting Albert" line (design3-2).

**5. Small enough, with a test for every refusal?** Yes, one go: 65 lines here. "One test per invariant and per failure case, each guard broken once" covers the refusals. Add the two tests named above.

## Trying to break it
| Attempt | Counted | Check |
|---|---|---|
| Two good rows | both | PASS |
| `off` bare, or in quotation marks | none | PASS |
| `on` bare | none | FAIL |
| A question outside the two | none | FAIL |
| Edited answer ("Yes, spend $50.") | the other only | FAIL |
| Id twice | the other only | FAIL |
| Date "1 Jan 2027" | the other only | FAIL |
| Empty file, a list, a word, a key twice | none | FAIL |
| Taken back | the other only | PASS |
| Mistyped `taken_back` id | none | FAIL |

## Evidence
Trial: /tmp/rev3/r (`scripts/chief.py`, one call in `scripts/engine.py`); cases: /tmp/rev3/t.py. With the two rows in place these pass there: test_state_asks, test_state_show, test_approve_close, test_review_1217_gates, test_pm, test_gate_order. Not run: the whole suite, a run on GitHub, and the page rewording, which is read only.

Verdict: FAIL
