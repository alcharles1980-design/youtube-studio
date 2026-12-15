#!/usr/bin/env bash
# Shared helpers for all hooks (and scripts/session.sh outside Claude Code).
ROOT="${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
# The secret patterns sit beside the git hooks (found from this file, so a sandbox CLAUDE_PROJECT_DIR does not hide them). The one shell reader
# (.githooks/secret_patterns.sh) fails CLOSED: secret_scan returns 2 when the list is missing or broken, and secret_mask then hides every long run.
SECRET_PATTERNS_FILE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../.githooks/secret-patterns.txt"
SECRET_PATTERNS="$SECRET_PATTERNS_FILE"
SECRET_READER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../../.githooks/secret_patterns.sh"
if [ -r "$SECRET_READER" ]; then . "$SECRET_READER"
else
  # The shared reader is missing: say so in ONE plain line and fail CLOSED (scan = block, mask = hide every long run), never a raw shell error the caller ignores.
  echo "secret patterns: the shared reader .githooks/secret_patterns.sh is missing, so secrets cannot be checked and every scan will BLOCK. Restore it: git checkout -- .githooks" >&2
  secret_list_ok() { return 1; }
  secret_scan() { return 2; }
  secret_scan_dir() { return 2; }
  secret_mask() { sed -E -e 's#[A-Za-z0-9_+/=.-]{32,}#[masked]#g'; }
fi
BRANCH=$(git -C "$ROOT" branch --show-current 2>/dev/null || echo "")
SLUG=$(echo "${BRANCH:-default}" | tr '/ ' '--')

# One session file per branch, so parallel chats (each in its own worktree) never collide.
session_file() {
  local f="$ROOT/sessions/active/$SLUG.md"
  if [ -f "$f" ]; then echo "$f"; elif [ -f "$ROOT/sessions/ACTIVE.md" ]; then echo "$ROOT/sessions/ACTIVE.md"; else echo "$f"; fi
}

# Mask anything key-shaped before text is written to a file (sessions/ledger holds command text; a pasted key must never be written down).
# Same list and same reader as the git pre-commit; with an unusable list, any run of 32+ token characters is masked (fail closed).
mask_secrets() { secret_mask | sed -E -e 's#(Bearer|[Tt]oken|[Aa]pi-?[Kk]ey|[Ss]ecret|[Pp]assword)([ =:]+)[A-Za-z0-9_.+/=-]{20,}#\1\2[masked]#g'; }

# Work ledger, one file per branch (so branches never conflict when merged): utc,branch,event,detail
ledger() {
  mkdir -p "$ROOT/sessions/ledger"
  local L="$ROOT/sessions/ledger/$SLUG.csv"
  [ -f "$L" ] || echo "utc,branch,event,detail" > "$L"
  local d; d=$(printf '%s' "$2" | mask_secrets); d="${d//\"/\'}"; d="${d//$'\n'/ }"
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
