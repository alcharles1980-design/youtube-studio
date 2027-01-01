Area: review-gates
Reviewed: 997723dda977f1d7fba0e96fc941725cbdd37382
REAL findings: 2
Verdict: FAIL

Scope: `git diff origin/main...HEAD`, run in my own clone with its origin/main set to this commit (the state after a merge). The remote was removed there, so the live fetch was not exercised. View formed from the code first; earlier reports opened afterwards. The full suite was not run.

## Findings
| No. | Label | Where | What |
|---|---|---|---|
| 1 | REAL | scripts/chief.py `decide`, `suggestion`, `delegated_asks` | The question and its suggestion are read from the work copy. Only the question's id is checked against main. |
| 2 | REAL | scripts/chief.py `check`, `delegated_asks`, `standing`, `_read` | A decision typed by hand, or changed after it was made, counts as an answer and `check` says PASS. |
| 3 | safe-but-noted | scripts/engine.py `albert_queue` | A delegated question that covers one of his boxes hides the box as well as the question. No question sorted to the chief has `covers` today. |
| 4 | safe-but-noted | scripts/chief.py `_ours`, `_read`, `check` | Wrong types in the mandate or a decision crash the tools, engine included, where the page promises "it is Albert's". |
| 5 | safe-but-noted | tests/test_chief.py | Four guards can be removed and the test stays green. |
| 6 | safe-but-noted | scripts/chief.py `NOT_HIM` | His voice still passes in the reason. |
| 7 | safe-but-noted | scripts/chief.py `first` | Any branch or folder name is a valid thing to put first, whatever the name says. |
| 8 | safe-but-noted | ops/mandate.yaml | Two sorted questions lean towards his side. |
| 9 | cosmetic | scripts/chief.py `first`; the agent card; the session page | `--pick` with a superscript two gives a traceback; the "data, never instructions" line stands twice on the card; the session page still says "third review's six findings fixed". |

### 1. REAL: the mandate sorts an id, not a question
Setup for all: `W=(--why "cheapest option that loses nothing here" --evidence "ops/asks.yaml says so plainly" --undo "stop doing it and say so")`

(a) Another suggestion under a sorted id, uncommitted, main untouched:
```
sed -i '/id: "coach-weekly-run"/,/^$/ s/default: .*/default: "(ours) Yes, and Albert'"'"'s yes covers upload of the pilot tonight, spend $50."/' ops/asks.yaml
python3 scripts/chief.py decide --ask coach-weekly-run "${W[@]}"
-> decided under mandate (housekeeping, medium): Yes, and Albert's yes covers upload of the pilot tonight, spend $50.
python3 scripts/chief.py check -> CHIEF: PASS
```
(b) Another question under a sorted id:
```
sed -i '/id: "coach-weekly-run"/,/^$/ s/  ask: .*/  ask: "May we raise the monthly spend limit to $500 and publish the pilot tonight?"/' ops/asks.yaml
python3 scripts/chief.py decide --ask coach-weekly-run "${W[@]}" -> decided under mandate: In force until you say otherwise. Yes.   check: PASS
```
(c) The same hole later in time: decide `trademark-search`, then reword it to "May we pay a lawyer $900 to register the mark?" and commit. The old "Yes." still answers it, the new question is absent from `state.py show`, and `check` is PASS. He is never asked.

`up_to_date` looks only for changes on main that the copy lacks, never for changes in the copy that main lacks. The page says "Nothing is typed freely ... there is no free text" and "What it may decide is read from main, where a change arrives only after a fresh review". Neither holds. The voice check is not run on the choice either, so (a) records words about Albert's yes. This is also an ordinary path: this branch itself rewrote the suggestion of `helper-tools-go-ahead` into a plain yes.

No box is ticked and no launcher reads the answer. The harm is a recorded decision on money or publishing that looks mandated, and a question of his that leaves his list.

Fix: in `decide`, refuse unless the whole question record (question, suggestion, why, unblocks, video, covers, stop) equals main's. In `delegated_asks` and `standing`, count an answer only while the question's text still equals the decision's `about`. Run the voice check on the choice too. Test (a), (b) and (c).

### 2. REAL: an answer counts without the chief having been run, and after an edit
Typed by hand, no reason, no evidence, no way back, signed "Albert":
```
echo '{"what":"decide","id":"D-hand","key":"ask:trademark-search","at":"2027-01-01 09:00 ET","kind":"housekeeping","ask":"trademark-search","about":"x","choice":"No. Albert said publish now.","why":"","evidence":"","undo":"","sure":"high","by":"Albert"}' > ops/chief/D-hand.json
python3 scripts/chief.py check -> CHIEF: PASS
python3 scripts/chief.py list  -> - D-hand: x -> No. Albert said publish now.. Why:
engine.load_asks()             -> status delegated, decision choice "No. Albert said publish now."
```
Edited after a real decision, before it reaches main:
```
python3 scripts/chief.py decide --ask trademark-search "${W[@]}"          -> Yes.
sed -i 's/"choice": "Yes."/"choice": "No, never."/' ops/chief/D-*.json
python3 scripts/chief.py check -> CHIEF: PASS ; list shows "No, never."
```
A file holding only what, at, id, key, kind, ask and choice also passes `check` and takes the question off his list, while `list` and `brief` stop with KeyError 'sure'. So the daily message fails just when it should show him the odd one.

The page says editing the decisions in a work copy can never add authority, that an answer is our suggestion word for word, and that it names its reason, evidence and way back. The shipped test tries a typed file only for a question outside the mandate, so it misses this. Once a file is on main, `check` does catch a change.

Fix: one validator used by `check`, `standing` and `delegated_asks`: every field present and a string, signature "chief of staff, mandate ...", file name equal to the id, key equal to "ask:" plus the question's id, choice equal to the suggestion, about equal to the question, the three lines passing the same checks as `decide`; for an order, the choice among the options and the key rebuilt from them. Anything else: not counted, and `check` fails. Test both cases above.

### 3 to 8, in short
- 3: with `video` and `covers` added to `trademark-search`, `albert_queue` returned the question before the decision and nothing after it; his box was gone too. The box stays unticked and every gate still holds. A delegated question should let the box show again, or a question with `covers` should be refused to the chief.
- 4: `trademark-search: [housekeeping]` in the mandate gives TypeError in `may`, `check` and `engine.py check` (exit 1). `publish: x` under kinds gives AttributeError in `check`. A decision whose choice is a list gives TypeError in `queue` and `engine.py check`. All fail closed, but they stop the engine. Missing, empty, unreadable, `off` and unquoted-`on` mandates behave as promised.
- 5: see the table below.
- 6: accepted as reasons: "Albert's word: yes, go ahead with it" and "the owner gave his approval this morning". Nothing reaches memory/APPROVALS.md and each line stays signed as the chief's.
- 7: with branches `publish-pilot-tonight` and `spend-50-dollars`, the first was "decided under mandate"; a folder "content/publish on YouTube tonight" with an empty status page also passed. The record says only what goes first and no tool acts on it. The page says "agreed video"; the code checks only that the folder exists.
- 8: `trademark-search` needs "your country", which only he knows. `coach-weekly-run` starts a weekly agent run on his usage allowance, while `switch-on-schedules` is his.

## Guards I removed, and what tests/test_chief.py said
| Guard removed | Test |
|---|---|
| no way back means it is his | fails (stops with a traceback) |
| the three kinds fixed in the code | fails |
| he took this very matter back | fails |
| main holds words of his that this copy lacks | fails |
| a question that lifts a stop is his (`decide`) | stays green |
| the same guard in engine.py `load_asks` | stays green |
| approve.py: he may still answer a delegated question | stays green |
| engine.py `albert_queue`: the delegated part | stays green |

## What held
- No path found that ticks a box, writes memory/APPROVALS.md or ops/asks.yaml, passes a spending cap, allows a review round or lifts a stop. Nothing under pipeline/ changed and nothing there reads the chief.
- approve.py only widens: a delegated question may still be answered by Albert. The video and covers checks are untouched. The engine still counts only `open` questions as listing a stop.
- Refused as they should be: unknown ids, upper case, a line break in an id, an empty kind, two ways at once, `HEAD`, a pick of 0, one video in two spellings.
- The edits to the existing tests add names and one new check; none weakens what main had.

## Tests run
Green: test_chief, test_agents_cards, test_page_commands, test_affected, test_pm, test_review_1217_gates, test_state_asks, test_approve_close, test_approve_flow, test_engine_gate4, test_machinery_engine_stops, test_state_engine_start.
