# Change ids: which change is this? (scripts/change.py, step 1 of the tracking system)

## The id
- A change is **CR156**: CR and the number of its change request on GitHub. GitHub gives the number, so two branches can never take the same one.
- Its card is `records/changes/CR156.json`, one line, on the change's branch: id, number, branch, title, opened time (UTC), who opened it, the main commit it started from, and `continues`.

## What to type
| You want | Type |
|---|---|
| Give this branch its card (after its change request exists) | `python3 scripts/change.py open` |
| The same, when GitHub cannot be read | `python3 scripts/change.py open --number 156` |
| Which change is this? | `python3 scripts/change.py current` |
| One card, or all of them | `python3 scripts/change.py show CR156` or `list` (add `--all` to include origin's branches, as last fetched) |

`open` writes the card and commits it. Push it with your next push. Only `open` without `--number` uses the network.

If the commit is refused because you hold leases and the card is not one of them, take the lease the message names and run `open` again.

**A card added after a review was recorded makes that review stale** until the tools count cards as records. For a branch that is already reviewed, do not run `open`: state `--change CR156`.

## How "current" answers
It is **stated, never guessed**, in this order:
1. `--change CR156`
2. the `YS_CHANGE` environment value
3. the one card **this branch added** (not on main) whose `branch` field is this branch.

It never reads report file names, commit trailers, patch content or other branches' rows. So a card that arrived with a merge is not "this change".

It refuses, and says what to type, when: there is no card or more than one; the copy is not on a branch (give `--change`); the copy is shallow; origin/main is missing; the card is damaged. A tool that asks must then stop, not carry on without an id. Exit 1 = refused, 2 = could not check.

In another tool: `from change import current, is_id, NoChange`.

## A second card
A branch whose change has not landed gets another card only with `--continues CR156` (change request closed and reopened, branch re-cut or renamed). The newer card is then the current one, and the link is written down, so a new number is not a fresh start.

Not caught: work moved to a **new branch name** while the old branch still exists looks like new work (or a stacked branch). State `--continues` yourself.
Over-caught: a stacked branch whose parent branch was deleted before it landed is read as a rename, and `open` asks for `--continues`.
A stated `--change` is taken at its word: it is not compared with the cards.

## Names that come from the id
| Thing | Name | Note |
|---|---|---|
| Change | CR156 | |
| Review round | CR156-r2 | parts a, b, c (CR156-r2a, r2b) are **one** round |
| Review report | `docs/reviews/CR156_review2a.md` | |
| Early attack, not logged | CR156-a1 | never counted as a round |
| Finding | CR156-r2a.3 | plain number inside the report, so it cannot be mistaken for a rule or lesson id |
| Fix commit | `Fixes: CR156-r2a.3` | for searching only; a guard reads only the stated field |

These are the naming scheme. **The tools do not all read it yet:** in a `Fixes:` line write exactly what `review.py save` prints, and if the save step refuses a report name ending in a, b or c, save the round as one file, `CR156_review2.md`.

## Not built yet (later steps of the same study)
- `--change` filling itself in inside the review, findings and after-pass tools (each needs a small patch on its own branch).
- Releases numbered `r<N>` (the position on main).
- A record per video cut of what made it (cut manifest).
- `trace.py`, the one lookup command.
- The generated status board.
