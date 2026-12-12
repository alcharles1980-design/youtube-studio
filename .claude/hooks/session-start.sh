#!/usr/bin/env bash
# SessionStart: whatever this prints is added to Claude's context. Loads the goals.
source "$(dirname "$0")/lib.sh"
show() { if [ -f "$1" ]; then echo "=== ${1#$ROOT/} ==="; head -n "${2:-80}" "$1"; echo; fi; }

SF=$(session_file)
# Git hooks are a per-computer setting: switch them on in every session, so no clone runs without guardrails
if [ -d "$ROOT/.githooks" ] && [ "$(git -C "$ROOT" config --get core.hooksPath)" != ".githooks" ]; then
  git -C "$ROOT" config core.hooksPath .githooks && echo "Guardrails: git hooks switched on for this clone (.githooks)."
fi
bash "$ROOT/scripts/fingerprint.sh" "$ROOT" > "$(marker_file)" 2>/dev/null   # baseline: work done after this needs a retro
echo "Session started $(date -u +%Y-%m-%dT%H:%MZ) | branch: ${BRANCH:-?}"
echo "Uncommitted changes: $(git -C "$ROOT" status --porcelain 2>/dev/null | wc -l | tr -d ' ')"
[ -f "$SF" ] || echo "No session file for this branch yet. Run /new-session <objective> first."
echo
show "$SF" 60
STATE_F=$(adapter state_file)
if [ -n "$STATE_F" ] && [ -f "$ROOT/$STATE_F" ]; then show "$ROOT/$STATE_F" 60; else show "$ROOT/docs/HANDOVER.md" 60; fi
START_CMD=$(adapter session_start)
if [ -n "$START_CMD" ]; then
  echo "=== This repo's own session start: $START_CMD ==="
  (cd "$ROOT" && timeout 90 bash -c "$START_CMD" 2>&1 | head -n 40) || true; echo
fi
show "$ROOT/memory/MEMORY.md" 150
show "$ROOT/projects/$(grep -m1 '^Project:' "$SF" 2>/dev/null | cut -d: -f2- | trim)/PROJECT.md" 60
show "$ROOT/projects/REGISTRY.md" 30
# Other chats working right now (avoids two chats editing the same files)
OTHERS=""
for f in "$ROOT"/sessions/active/*.md; do
  [ -e "$f" ] && [ "$f" != "$SF" ] && OTHERS="$OTHERS
- $(basename "$f" .md): $(grep -m1 '^Objective:' "$f" | cut -d: -f2-)"
done
[ -n "$OTHERS" ] && { echo "=== Other active sessions (avoid editing the same files) ==="; echo "${OTHERS#?}"; echo; }
N=$(grep -c '| candidate |' "$ROOT/.claude/skills/BACKLOG.md" 2>/dev/null || true); N=${N:-0}
[ "${N:-0}" -gt 0 ] && echo "Skill backlog: $N candidate(s) waiting. Run /skills-review when there is time."
if [ ! -f "$ROOT/.env" ] && grep -q '^  - id:' "$ROOT/data/feeds.yaml" 2>/dev/null; then
  echo "No .env found: feeds that need keys will be skipped by /health (key locations: integrations/SECRETS.md or the private template)."
fi
ledger session_start "$(grep -m1 '^Objective:' "$SF" 2>/dev/null | cut -d: -f2- | trim)"
if command -v python3 >/dev/null; then
  python3 "$ROOT/scripts/learn.py" >/dev/null 2>&1
  [ -f "$ROOT/learning/QUEUE.md" ] && grep -q '\*\*' "$ROOT/learning/QUEUE.md" && { echo "=== Learning queue (urgent first) ==="; head -n 20 "$ROOT/learning/QUEUE.md"; echo; }
fi
echo "Reminder: open every reply with 'Objective: ... | Task: ...' from the session file."
exit 0
