<!-- agent-team:begin (managed by agent-team-template; `install.sh --update` refreshes this block; edit above or below it) -->
## Agent-team layer (shared across Albert's repos)
This repo's own rules above come first. The agent-team layer adds:
- **Where this repo keeps things:** `.agent-team.yaml` maps the continuity layers to this repo's own files (handover, decisions, session commands, tests). `python scripts/adapter.py show` prints the mapping.
- **Per-chat state:** `sessions/active/<branch>.md` holds the objective, current task and exact next step for each chat or branch. One chat = one branch = one worktree (`scripts/worktree.sh`).
- **After every task, a retro:** `python scripts/retro.py …` then `python scripts/learn.py` (see `learning/LOOP.md`). Workflow and agent lessons go there; this repo's own catalogue (see `native_learning` in `.agent-team.yaml`) still takes the findings it is built for.
- **Guardrails for every tool:** git hooks in `.githooks/` (secrets, big files, main-branch pushes, syntax) and `.claude/` hooks for Claude Code. No hooks running? Use `bash scripts/session.sh start|end`.
- **Open every reply with** `Objective: … | Task: …`. Universal rules: `.claude/CLAUDE.md` (and `continuity/PROTOCOL.md` for hand-offs to any LLM).
<!-- agent-team:end -->
