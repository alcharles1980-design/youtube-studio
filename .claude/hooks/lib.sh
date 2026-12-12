#!/usr/bin/env bash
# Shared helpers for all hooks (and scripts/session.sh outside Claude Code).
ROOT="${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
BRANCH=$(git -C "$ROOT" branch --show-current 2>/dev/null || echo "")
SLUG=$(echo "${BRANCH:-default}" | tr '/ ' '--')

# One session file per branch, so parallel chats (each in its own worktree) never collide.
session_file() {
  local f="$ROOT/sessions/active/$SLUG.md"
  if [ -f "$f" ]; then echo "$f"; elif [ -f "$ROOT/sessions/ACTIVE.md" ]; then echo "$ROOT/sessions/ACTIVE.md"; else echo "$f"; fi
}

# Work ledger, one file per branch (so branches never conflict when merged): utc,branch,event,detail
ledger() {
  mkdir -p "$ROOT/sessions/ledger"
  local L="$ROOT/sessions/ledger/$SLUG.csv"
  [ -f "$L" ] || echo "utc,branch,event,detail" > "$L"
  local d="${2//\"/\'}"; d="${d//$'\n'/ }"
  echo "$(date -u +%Y-%m-%dT%H:%M:%SZ),$SLUG,$1,\"${d:0:200}\"" >> "$L"
}

# Trim whitespace without xargs (xargs breaks on apostrophes, e.g. "chat's")
trim() { sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//'; }

# Per-branch marker holding the work fingerprint taken at SessionStart (kept inside .git, never committed)
marker_file() {
  local gd; gd=$(git -C "$ROOT" rev-parse --absolute-git-dir 2>/dev/null || echo /tmp)
  echo "$gd/agent-team-start-$SLUG"
}

# Adapter (.agent-team.yaml): where this repo already keeps things. Empty string when unset.
adapter() { python3 "$ROOT/scripts/adapter.py" get "$1" 2>/dev/null || true; }
