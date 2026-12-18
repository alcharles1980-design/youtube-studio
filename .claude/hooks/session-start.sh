#!/usr/bin/env bash
# SessionStart: whatever this prints is added to Claude's context. Loads the goals.
source "$(dirname "$0")/lib.sh"
show() { if [ -f "$1" ]; then echo "=== ${1#$ROOT/} ==="; head -n "${2:-80}" "$1"; echo; fi; }

SF=$(session_file)
# Git hooks are a per-computer setting: switch them on in every session, so no clone runs without guardrails
if [ -d "$ROOT/.githooks" ] && [ "$(git -C "$ROOT" config --get core.hooksPath)" != ".githooks" ]; then
  git -C "$ROOT" config core.hooksPath .githooks && echo "Guardrails: git hooks switched on for this clone (.githooks)."
fi
# regenerate the state first, so the baseline already contains it (otherwise the Stop hook would call the regeneration "work")
if command -v python3 >/dev/null && [ -f "$ROOT/scripts/engine.py" ] && [ -f "$ROOT/scripts/state.py" ] && [ -f "$ROOT/channel/CONTENT_GUIDE.md" ]; then python3 "$ROOT/scripts/state.py" write >/dev/null 2>&1; fi
bash "$ROOT/scripts/fingerprint.sh" "$ROOT" > "$(marker_file)" 2>/dev/null   # baseline: work done after this needs a retro
echo "Session started $(python3 -c "import sys;sys.path.insert(0,'$ROOT/scripts');import clock;print(clock.stamp())" 2>/dev/null || date -u +%Y-%m-%dT%H:%MZ) | branch: ${BRANCH:-?}"
echo "Uncommitted changes: $(git -C "$ROOT" status --porcelain 2>/dev/null | wc -l | tr -d ' ')"
echo
# The state is GENERATED from the engine and git (scripts/state.py): read this first, it is at most 60 lines.
if command -v python3 >/dev/null && [ -f "$ROOT/scripts/engine.py" ] && [ -f "$ROOT/scripts/state.py" ] && [ -f "$ROOT/channel/CONTENT_GUIDE.md" ]; then      # repos with the production engine; other repos keep their own state file
  echo "=== python3 scripts/state.py show ==="
  timeout 90 python3 "$ROOT/scripts/state.py" show --fetch 2>&1 | head -n 60; echo
else
  [ -f "$SF" ] || echo "No session file for this branch yet. Run /new-session <objective> first."
  show "$SF" 60
  STATE_F=$(adapter state_file)
  if [ -n "$STATE_F" ] && [ -f "$ROOT/$STATE_F" ]; then show "$ROOT/$STATE_F" 60; else show "$ROOT/docs/HANDOVER.md" 60; fi
fi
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
  # START ONLY READS (17 Dec 2026, cold-start review: running learn.py for real here dirtied a newcomer's tree). It writes at `session.sh end` / the session-end hook.
  LEARN_OUT=$(python3 "$ROOT/scripts/learn.py" --check-urgent --dry-run 2>&1); LEARN_RC=$?
  echo "Learning loop (read-only at start): $(echo "$LEARN_OUT" | head -n 1 | cut -c1-240)"
  [ $LEARN_RC -eq 3 ] && echo "URGENT learning items: run python3 scripts/learn.py (it writes) and fix them in this session."
  [ -f "$ROOT/learning/QUEUE.md" ] && grep -q '\*\*' "$ROOT/learning/QUEUE.md" && { echo "=== Learning queue (urgent first) ==="; head -n 20 "$ROOT/learning/QUEUE.md"; echo; }
fi
echo "Reminder: open every reply with 'Objective: ... | Task: ...' from the session file."
exit 0
