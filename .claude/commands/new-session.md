---
description: Start a new working session (one per chat or branch) with its own objective line
argument-hint: <objective in a few words>
---
1. If no work branch exists for this objective, create one: `git switch -c <short-slug-from-objective>`.
2. `python3 scripts/state.py write` makes `sessions/active/<branch-slug>.md` (slug rule: `/` and spaces become `-`; `python3 scripts/state.py slug`). For a video branch the objective comes from the engine. For any other branch, set the objective with `python3 scripts/state.py objective "$ARGUMENTS" --task "<the first task>"` (it writes the `Objective:` and `Current task:` lines under the notes heading and regenerates; `check` fails without them).
3. Run `python3 scripts/state.py show`: it lists every live work copy. If another session touches the same files, warn Albert.
4. Run the **planner** agent.
