# Look up before, save after (one search over everything we know)

Albert, 31 Dec 2026 22:12 ET: "We need to be able to RAG easily all of these rules, checklists, pointers, conditions, styles ... and also known faults, flaws, and errors and bugs ... an instant indexing, ragging method also of checking and learning before doing something in an efficient way."

| When | Command | What holds it |
|---|---|---|
| Before any task | `python3 scripts/kb.py before <agent> <stage> "<the task>" --video content/<folder>` | `scripts/agents.py`: a registered writer's first commit is refused until it has run this |
| A question | `python3 scripts/kb.py find "<plain words>"` (`--kind flaw,lesson`, `--here`) | |
| Something went wrong | `python3 scripts/kb.py learn "<what>" --fix "<instead>" --agent <a> --stage <s>` | |
| A review fails | nothing: `scripts/review.py save` files each REAL finding as a lesson itself | |
| The cause is fixed | `python3 scripts/kb.py lock <id> --by "<check, test or page>"`, or `--once "<why it cannot come back>"` | `scripts/handoff_check.py` (so a ship too) fails while a lesson of the branch is open |

- **What it reads:** rules, checklists, style pages and examples, flaw lists, the problem register, lessons, Albert's corrections and approvals, decisions, REAL and other findings of every saved review, how-to pages, runbook, agent cards, skills, the ideas inbox.
- **Instant:** nothing is built by hand. Every call compares the pages by content and reads only what is new. Every work copy on the machine is read from disk, so one helper's lesson is found by the next helper at once, before any commit or merge. Another machine sees it after a push and `git fetch`.
- **Never an outdated rule:** main's pages are the base. From another branch only what it added or changed is read; a text main has since changed or dropped is left out. A hit that is not on main yet says `[only on branch ...]`: it is not in force everywhere. Lines marked superseded are ranked down and say NOT IN FORCE.
- **How it searches:** by words (BM25) and by meaning (a 30 MB model on this machine, `pip install model2vec`: no key, no cost), joined by rank. Without the model it is words only and says so.
- **The pages stay the truth.** A card is the nearest few lines, never the whole list: the full list for a stage is still `python3 scripts/rules.py for <agent> <stage>` (docs/RULES_KB.md).
- **At every skill and agent level:** the card is asked for by agent name and stage, and skills and agent cards are searched too. A lesson is saved once, with its agent and stage; the agent's own card page is not edited for it.
- **Lessons** are in `learning/live/<branch>.jsonl`, which only grows; the same words again count as a recurrence.

## How far it is proven (31 Dec 2026)
`python3 scripts/kb.py eval`, 24 plain questions written before the tool was tuned, a right answer in the first 8: words 20, meaning 21, both 21 (22 until 1 Jan 2027: one old "right answer" was a withdrawn rule); `rules.py find` on the same questions 15. The builder wrote the questions, and a pattern decides what counts as right, so this does not prove new questions: someone else writes `rules/kb_unseen.json` (same shape) and it is scored apart. Time: about 1 second a search against 6 to 9 for `rules.py find`.

## What the first fresh review changed (1 Jan 2027)
- Its own 20 unseen questions: 15 in the first 8 (words alone 16). Ask with the page's likely words when a plain question finds nothing.
- A section under a SUPERSEDED heading, and every line `scripts/rules.py` takes out, is marked NOT IN FORCE and never shown on the card.
- Lessons have one reader (`all_lessons`): every branch on GitHub and every work copy, joined by the time each row was written.
- `from-review` goes by the report's own count of REAL: 0 files nothing, more is never filed, and a difference is printed with the way to file the rest.
- A lesson that comes back is OPEN again, with what had held it written beside it. No value of a lesson may carry a key. A damaged index builds itself again.
