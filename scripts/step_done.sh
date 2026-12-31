#!/usr/bin/env bash
# Close ONE agent step so the repo is handoff-ready at every step, not only at the end of a task
# (Albert, 18 Dec 2026 18:18 ET: "I want to make sure that all of our project managers, sub-agents and skills and everything is being updated live real time as we go along for handover.").
# Run by the showrunner (main chat) right after each sub-agent hands back, and after each review save:
#   bash scripts/step_done.sh "<what this step did>" [--next "<the exact next command>"] [--add <path>]... [--agent <specialist>]
# It: files the step's lessons on the agent cards and the inbox (learn.py), rebuilds the session file / state.json / STATE.md Now block / board
# (state.py write, with the next step when given), commits everything with the step's message, pushes the branch, and prints the pm.py check.
# Its only ticks are scripts/status_sync.py's (a box a check proves, never one of Albert's); it never writes his words, never merges. Exit 1 when the commit or the push failed.
set -uo pipefail
# (19 Dec 2026, parallel parts) Part files that other art-directors are still writing (content/*/visuals/parts/NN_*.py) are drafts: they are
# never swept in by `git add -A`; a part is committed when its builder hands back: --add content/<folder>/visuals/parts/NN_name.py
msg="${1:?usage: bash scripts/step_done.sh \"<what this step did>\" [--next \"<command>\"] [--add <path>]...}"; shift || true
# With --add, only the named paths and the state this step rebuilds are committed (other agents still at work in the same folder keep their
# unfinished files out of the commit); --agent NAME adds the "Agent: NAME" trailer the commit-msg hook asks for on a specialist's files.
next=""; agent=""; adds=()
while [ $# -gt 0 ]; do
  case "$1" in
    --next) next="${2:?step_done: --next needs the command}"; shift 2 ;;
    --add) adds+=("${2:?step_done: --add needs a path}"); shift 2 ;;
    --agent) agent="${2:?step_done: --agent needs a name}"; shift 2 ;;
    *) echo "step_done: unknown option $1" >&2; exit 2 ;;
  esac
done
cd "$(git rev-parse --show-toplevel)" || exit 1
branch=$(git rev-parse --abbrev-ref HEAD)
[ "$branch" = "main" ] && { echo "step_done: on main; work goes on a branch" >&2; exit 1; }
python3 scripts/learn.py >/dev/null 2>&1 || echo "step_done: learn.py reported a problem (run it alone to see)" >&2
[ -n "$next" ] && python3 scripts/state.py next "$next" >/dev/null 2>&1
python3 scripts/state.py write >/dev/null 2>&1 || { echo "step_done: state.py write failed" >&2; exit 1; }
pre=$(git diff --cached --name-only)          # what was staged before this step (a refused commit gives back only what step_done staged)
undo() { git diff --cached --name-only | grep -vxF -e "$pre" -e '' | while IFS= read -r f; do git reset -q -- "$f"; done; }
if [ ${#adds[@]} -gt 0 ]; then
  for p in "${adds[@]}"; do
    if [ -e "$p" ] || git ls-files --error-unmatch -- "$p" >/dev/null 2>&1; then git add -A -- "$p" || { echo "step_done: could not add $p" >&2; undo; exit 1; }
    else echo "step_done: nothing at $p (not in the tree and not tracked): skipped" >&2; fi
  done
  for p in sessions projects content/BOARD.md channel/CURRENT_RULES.md learning evals memory .claude/skills; do [ -e "$p" ] && git add -A -- "$p"; done
else
  git add -A -- . ':(exclude,glob)content/*/visuals/parts/[0-9][0-9]_*.py'
  git add -u -- 'content/*/visuals/parts/*'      # committed parts that were changed or removed (a join) go in; new drafts stay out
fi
left=$( { git ls-files --others --exclude-standard -- 'content/*/visuals/parts/*'; git diff --name-only -- 'content/*/visuals/parts/*'; } | grep -E '/visuals/parts/[0-9][0-9]_[^/]*\.py$' | sort -u || true)
[ -n "$left" ] && echo "step_done: part drafts left out of this commit (a builder is still writing; --add one when it hands back):" && echo "$left" | sed 's/^/  /'
if ! git diff --cached --quiet; then
  trailer=""; [ -n "$agent" ] && trailer="Agent: $agent
"
  git -c user.name=Claude -c user.email=noreply@anthropic.com commit -q -m "step: $msg

${trailer}Co-Authored-By: Claude <noreply@anthropic.com>" || { echo "step_done: commit refused (read the hook message above); what this step staged is unstaged again" >&2; undo; exit 1; }
fi
# (30 Dec 2026) tick the boxes this step's work proves (scripts/status_sync.py), after the commit so the evidence names it. Only a status.md that had
# no uncommitted edit before the sync is committed here, so another agent's half-written notes are never swept in.
edited=$(git status --porcelain -- 'content/*/status.md' | cut -c4-)
python3 scripts/status_sync.py --branch --quiet || echo "step_done: status_sync reported a problem (run it alone to see)" >&2
ticked=$(git status --porcelain -- 'content/*/status.md' | cut -c4- | grep -vxF -e "$edited" -e '' || true)
if [ -n "$ticked" ]; then
  python3 scripts/state.py write >/dev/null 2>&1 || echo "step_done: state.py write failed after status_sync" >&2
  while IFS= read -r f; do git add -- "$f"; done <<<"$ticked"
  for p in sessions projects content/BOARD.md channel/CURRENT_RULES.md; do [ -e "$p" ] && git add -A -- "$p"; done
  git -c user.name=Claude -c user.email=noreply@anthropic.com commit -q -m "step: status boxes ticked by status_sync

Co-Authored-By: Claude <noreply@anthropic.com>" || { echo "step_done: the status_sync commit was refused (read the hook message above)" >&2; exit 1; }
fi
said=$(git -c push.negotiate=true push -q origin "$branch" 2>&1) || true
if [ "$(git rev-parse HEAD)" != "$(git ls-remote origin "refs/heads/$branch" | cut -f1)" ]; then tail -n 25 <<<"$said" >&2; echo "step_done: push did not reach origin (what git and the hook said is above)" >&2; exit 1; fi      # INBOX i159: two lines hid the reason
echo "step_done: $branch at $(git rev-parse --short HEAD), pushed; state, session file and agent cards current"
python3 scripts/pm.py check 2>&1 | tail -1
