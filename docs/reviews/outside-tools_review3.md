# Review 3 of the skills taken from fifteen outside video tools: the stop on sound effects on every step page, and the test that holds it

Area: ship-checks
Branch ops/outside-tools, commit 0ae641e3184ef476469d88b62711de20d1b20482 (on record as ready for review). Diff read from a552853c. Same reviewer as review 2.

REAL findings: 0

| Id | Label | File and line | Failure path | Fix |
|---|---|---|---|---|
| tools3-1 | safe-but-noted | `tests/test_no_sounds_for_now.py` line 11 | If someone rewords the stop in `channel/RULES.md`, the test takes it as "sounds are allowed again" and passes with nothing checked. I reworded the line in a copy: it asked for nothing. The off switch is meant and written in the test's heading, and the pages would still carry their own lines. | Optional: switch off only on a recorded "sounds allowed again" line, and fail when neither is there. |
| tools3-2 | safe-but-noted | `tests/test_no_sounds_for_now.py` lines 13-14 | It looks for the tool's name and the stop anywhere on the page. It cannot see a page that asks for a "whoosh" without naming the tool, or a second command far from the stop. I searched for those words by hand: no live step page does so today. | None needed. |
| tools3-3 | safe-but-noted | `tests/test_no_sounds_for_now.py`; `scripts/affected.py`, hand lists | The test reads many pages it never names, but is in no hand list, and its way of listing files escapes the check that would have said so. In a scratch copy I added a page with the fault: the quick list of affected tests left this test out. The full suite runs every test file, so the fault is still caught, only later. | Add it to the hand list for tests that read the whole tree. |
| tools3-4 | cosmetic | `tests/test_no_sounds_for_now.py` line 3 | `subprocess` is imported and not used. | Drop it. |

## The questions
1. **Every live step page covered?** Yes: the voice README, the template's README and status page, the brand skill, the voice-producer's card, PIPELINE.md, the gate table and the process page. The benchmark and the checklist still mention sparse effects, but name no step and point to the rule.
2. **Is the test sound?** It would have caught the three pages: run on the files of a552853c it names all three, and PIPELINE.md too. It passes now and fails on a new page with the fault.
3. **Are the excepted pages fair?** Yes. One is the table of what each tool does, one says who owns the sounds, one asks a compliance reviewer about licences. None tells anyone to add a sound.
4. **My notes from review 2:** met. Each pointer says "a file holding `[]`" and "an opening he approved is never re-mixed"; the process page has the file wording, and the rule itself carries the exception.
5. **Anything new wrong?** Nothing that matters. The fix-rounds row matches review 2.

## What I ran
The new test on this commit, on the files of a552853c, with the rule reworded, and on a scratch clone with a faulty page; `scripts/affected.py` on that clone. `test_skill_headers`, `test_agents_paths`, `test_docs_order`, `test_rules_kb`, `test_ids`, `test_card_ownership`, `test_affected`: pass. `state.py check`: current. Trial merge with main: clean. The full suite was not run. No paid job, no edit other than this report.

Verdict: PASS
