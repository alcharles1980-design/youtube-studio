#!/usr/bin/env bash
# SessionEnd: regenerate the state (scripts/state.py write: from the engine and git, never from memory), archive a dated copy of the session file, then run the learning digest so the next session
# starts with the updated memory, skill lessons and queue.
source "$(dirname "$0")/lib.sh"
SF=$(session_file)
command -v python3 >/dev/null && [ -f "$ROOT/scripts/engine.py" ] && [ -f "$ROOT/scripts/state.py" ] && [ -f "$ROOT/channel/CONTENT_GUIDE.md" ] && python3 "$ROOT/scripts/state.py" write >/dev/null 2>&1
if [ -f "$SF" ]; then
  mkdir -p "$ROOT/sessions/logs"
  cp "$SF" "$ROOT/sessions/logs/$(python3 -c "import sys;sys.path.insert(0,'$ROOT/scripts');import clock;print(clock.today().isoformat())" 2>/dev/null || date -u +%Y-%m-%d)-$SLUG-end.md"
fi
command -v python3 >/dev/null && python3 "$ROOT/scripts/learn.py" >/dev/null 2>&1
ledger session_end "$(grep -m1 '^Status:' "$SF" 2>/dev/null | cut -d: -f2- | trim)"
exit 0
