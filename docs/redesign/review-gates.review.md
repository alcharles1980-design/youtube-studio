# Review of the redesign spec for the chief of staff, fourth version
Area: review-gates
Reviewer: fresh-context reviewer agent (Claude, did not write the spec or the code), 2 Jan 2027
Spec sha256: 18412eea10f98000b87032c6859c81f7be621955e55eedb27e81e8b1e70ecbf9
Redesign verdict: APPROVE
(The reviewer wrote ACCEPT, the word the main chat asked for; the tool reads APPROVE. Nothing else was changed; the original is review-gates.review4.md.)
REAL findings: 0

Both faults of the third review are mended at the cause. I built the changed part in /tmp/rev4/r (the third review's 65-line trial, with the deleted list now compared with main), reworded the two rule pages as the page asks, and ran both. No path found to tick a box, publish, spend, pass a limit, loosen a check or answer a question outside the two. Four small points for the builder; none needs another version of the page.

## Findings
| No. | Label | Where | What |
|---|---|---|---|
| design4-1 | safe-but-noted | invariant 5, "the copy on main" | Say which main: `origin/main`. A branch cut before a reversal reached main fails the check until main is merged in. That is right, but the message must say so ("main holds his reversal of <id>; bring main in: bash scripts/merge_main.sh"), or a helper may hunt for a fault that is not there. |
| design4-2 | safe-but-noted | Tests, "No page names a counted id's rule as awaiting Albert" | Only one side is tested. After "reverse it" the two pages would still say "answered for Albert by the chief of staff" if the helper forgets them; the page does ask for it ("a reversal undoes the work in the same change"), but no test looks. Add the other side: an id under `taken_back` may not be called "answered for Albert" on a live page. |
| design4-3 | safe-but-noted | invariant 5, `taken_back` | A reversal row can never leave or change once it is on main, and its id must stay in `MAY_ANSWER`. So a typing error in his words cannot be corrected, and taking a reversed id off the allow list would fail every check. It errs on his side. Compare by `id` alone if corrections of the words should be allowed, and say in the code that a reversed id stays on the list. |
| design4-4 | cosmetic | Not goals, "rules" | The page says the chief decides nothing about rules, yet `date-clock-us-eastern` confirms a line on a rule page. It is our own working rule, already in force, and the list names it, so nothing hangs on it. "New rules or changes of rules" would be exact. |

## The five questions
**1. Are the two answered at the cause?** Yes.
- The deleted list (design3-1): the table, invariant 5 and the tests now say the same thing, both ways. Run, with a reversal on main: deleting the list FAILS the check, so the two-merge path stops at its first step. The same holds when the list is kept but the reversal is dropped, moved to the other id, or hidden behind "off".
- The comparison really runs where it must: `ship.sh` fetches main before its repo lints, and the GitHub jobs that run `check_repo.py` check out the whole history (`fetch-depth: 0`). "Without main the check passes" is a rare case, and the page states it.
- The rule pages (design3-2): both lines are in this change, and only the RIGHTS.md line is left to `rights-reread`. I searched the live pages again: no third line calls either question "awaiting Albert". With the new words `rules.py show` says "approved: ours", not "awaiting Albert" and not "albert", so nothing is signed as him.

**2. Contradictions left inside the page?** None that matters. The two ids, "outside the two", the agent card's "two ids", the commands, the failure table and invariants 1, 3, 5 and 7 agree. "The engine's pages do not move when main moves" holds: only `check` reads main.

**3. Can the chief do what it must not?** No path found. Neither question has a video, `covers` or `stop`, so no box, STOP or approval reads the answer. Nothing in money, publishing or approval reads the list. A helper who rewords the question and the row together is stopped only by the merge review, and the page says so.

**4. Are the claims about today's code true?** All I checked:
- both questions are open, "later", with a yes beside them; the plain yes of `helper-tools-go-ahead` is this branch's own edit of main's text;
- `approve.py record --ask` and `close` need a video and `covers`, so main's text needs no delegated case for these two;
- the hook still writes his text; the RIGHTS.md proposal names row 9 too, and no re-read has a timer;
- `snapshot()['queue_albert']` marks the questions that clear a STOP; `load_asks()` marks "delegated", which is why `check` must take the unmarked questions, as the page now says;
- 9 + 7 + 6 + 4 + 2 + 2 = 30 REAL in six reviews; the mandate, `ops/chief/` and `chief.py` are not on main, so their removal takes nothing from it.

**5. Buildable in one go, with a test per refusal?** Yes. About 70 lines here. "One test per invariant and per failure case (the deleted list both ways), and each guard broken once" covers the refusals. The message on today's questions: 10 lines, 1,531 characters (limits 15 and 1,800).

## Trying to break it
| Attempt | Counted | Check |
|---|---|---|
| List deleted, main has a reversal | none | FAIL |
| List deleted, main has no reversal, or no list | none | PASS |
| Reversal row dropped, list kept | both | FAIL |
| Status "off" and the reversal dropped | none | FAIL |
| Reversal moved to the other id | one | FAIL |
| Reversal new here, not yet on main | the other only | PASS |
| Reversal dropped, no main to read | both | PASS, and says it did not compare |
| Question reworded after the answer | the other only | FAIL |
| He answered the question himself | the other only | PASS |
| Outside id; id twice; edited answer; "1 Jan 2027" | never the bad row | FAIL |
| Empty file, a list, a word, a key twice, bare `on`, mistyped `taken_back` id | none | FAIL |
| `off`, bare or quoted | none | PASS |

## Evidence
Trial: /tmp/rev4/r (`scripts/chief.py`, one call in `scripts/engine.py`, the two reworded pages); cases: /tmp/rev4/t.py. With the two rows in place these pass there: test_state_asks, test_state_show, test_rules_kb, test_approve_close, test_pm; `rules.py check` is clean after a rebuild of `channel/CURRENT_RULES.md` (the rewording makes that rebuild necessary). Not run: the whole suite, a run on GitHub, the other page rewordings.

Verdict: PASS
