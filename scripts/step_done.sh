#!/usr/bin/env bash
# Close ONE agent step so the repo is handoff-ready at every step, not only at the end of a task
# (Albert, 18 Dec 2026 18:18 ET: "I want to make sure that all of our project managers, sub-agents and skills and everything is being updated live real time as we go along for handover.").
# Run by the showrunner (main chat) right after each sub-agent hands back, and after each review save:
#   bash scripts/step_done.sh "<what this step did>" [--next "<the exact next command>"]
# It: files the step's lessons on the agent cards and the inbox (learn.py), rebuilds the session file / state.json / STATE.md Now block / board
# (state.py write, with the next step when given), commits everything with the step's message, pushes the branch, and prints the pm.py check.
# It never ticks a box, never writes Albert's words, never merges. Exit 1 when the commit or the push failed.
set -uo pipefail
msg="${1:?usage: bash scripts/step_done.sh \"<what this step did>\" [--next \"<command>\"]}"; shift || true
next=""
if [ "${1:-}" = "--next" ]; then next="${2:-}"; fi
cd "$(git rev-parse --show-toplevel)" || exit 1
branch=$(git rev-parse --abbrev-ref HEAD)
[ "$branch" = "main" ] && { echo "step_done: on main; work goes on a branch" >&2; exit 1; }
python3 scripts/learn.py >/dev/null 2>&1 || echo "step_done: learn.py reported a problem (run it alone to see)" >&2
[ -n "$next" ] && python3 scripts/state.py next "$next" >/dev/null 2>&1
python3 scripts/state.py write >/dev/null 2>&1 || { echo "step_done: state.py write failed" >&2; exit 1; }
git add -A
if ! git diff --cached --quiet; then
  git -c user.name=Claude -c user.email=noreply@anthropic.com commit -q -m "step: $msg

Co-Authored-By: Claude <noreply@anthropic.com>" || { echo "step_done: commit refused (read the hook message above)" >&2; exit 1; }
fi
git -c push.negotiate=true push -q origin "$branch" 2>&1 | tail -2 || true
if [ "$(git rev-parse HEAD)" != "$(git ls-remote origin "refs/heads/$branch" | cut -f1)" ]; then echo "step_done: push did not reach origin" >&2; exit 1; fi
echo "step_done: $branch at $(git rev-parse --short HEAD), pushed; state, session file and agent cards current"
python3 scripts/pm.py check 2>&1 | tail -1
