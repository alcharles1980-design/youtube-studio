#!/usr/bin/env bash
# SessionEnd: archive a dated copy of the session file, then run the learning digest so the next session
# starts with the updated memory, skill lessons and queue.
source "$(dirname "$0")/lib.sh"
SF=$(session_file)
if [ -f "$SF" ]; then
  mkdir -p "$ROOT/sessions/logs"
  cp "$SF" "$ROOT/sessions/logs/$(date -u +%Y-%m-%d)-$SLUG-end.md"
fi
command -v python3 >/dev/null && python3 "$ROOT/scripts/learn.py" >/dev/null 2>&1
ledger session_end "$(grep -m1 '^Status:' "$SF" 2>/dev/null | cut -d: -f2- | trim)"
exit 0
