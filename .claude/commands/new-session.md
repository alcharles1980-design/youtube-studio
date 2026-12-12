---
description: Start a new working session (one per chat or branch) with its own objective line
argument-hint: <objective in a few words>
---
1. If no work branch exists for this objective, create one: `git switch -c <short-slug-from-objective>`.
2. Copy `sessions/_template.md` to `sessions/active/<branch-slug>.md` (with `/` replaced by `-`). Fill in `Objective: $ARGUMENTS`, today's date and the branch.
3. Read the other files in `sessions/active/`. If another session touches the same files, warn Albert.
4. Run the **planner** agent.
