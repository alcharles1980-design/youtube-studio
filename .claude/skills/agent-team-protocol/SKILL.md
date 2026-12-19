---
name: agent-team-protocol
description: How to work in any of Albert's repos that use the agent-team structure when Claude Code hooks are NOT running, e.g. a claude.ai chat on his phone, a cloud session, or a non-Claude tool. Use at the start and end of any work in quant-research-lab, AQA, positive-minds-cms, recipe-studio or another repo with an AGENTS.md, and whenever Albert says resume, pick up, handover or continue.
version: 1.1.1
last_verified: 2026-12-09
---
# Working the agent-team way without hooks

In a claude.ai chat, nothing runs by itself. Do by hand what the hooks would do.

## Start (= SessionStart hook)
1. Clone or open the repo and read `AGENTS.md`, then follow its reading order.
2. Run `bash scripts/session.sh start` if you have a shell. If not, read `sessions/active/<branch>.md`, `projects/<p>/STATE.md`, `memory/MEMORY.md` and `memory/DECISIONS.md`.
3. Open with `Objective: … | Task: …` and restate the next step.
4. Parallel chats: each one works on its own branch. Check `sessions/active/` for overlap before editing shared files.

## During (= PreToolUse / PostToolUse hooks)
- Never call `api.alpaca.markets` (live). Never push to main or force-push. Never write a key. No `pg_sleep`.
- State the cost of any compute; above $3 needs Albert's OK ($1 until 19 Dec 2026). Deploys and destructive SQL also need his OK.
- After editing code, run it or syntax-check it. Treat exactly 1,000 or 2,000 rows as truncated until proven otherwise.
- Use the agent roles as hats, in order: planner → researcher → builder → verifier → reviewer (in a fresh context, or a subagent if available) → archivist.

## End (= Stop / SessionEnd hooks)
1. Follow the archivist steps (`.claude/agents/archivist.md`): session file + state.json, project STATE, MEMORY, DECISIONS, skill BACKLOG.
2. Write the task retro: `python scripts/retro.py …` (see the `retro` skill), then `python scripts/learn.py`. Fix any Urgent items (skill-smith steps) before finishing.
3. Run `bash scripts/session.sh end`. It must say "Handoff complete."
4. Commit to the working branch and push the branch (git hooks enforce the secret scan and the main-branch block).
5. If the work moves to another LLM, run `bash scripts/handoff.sh <project>` and send the bundle.

## Gotchas
- `.claude/commands/*` don't exist in claude.ai chats. Open the command file and follow its text instead.
