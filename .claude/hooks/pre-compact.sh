#!/usr/bin/env bash
# PreCompact: snapshots the session state before context is compacted, so nothing is lost.
source "$(dirname "$0")/lib.sh"
SF=$(session_file)
command -v python3 >/dev/null && [ -f "$ROOT/scripts/engine.py" ] && [ -f "$ROOT/scripts/state.py" ] && [ -f "$ROOT/channel/CONTENT_GUIDE.md" ] && python3 "$ROOT/scripts/state.py" write >/dev/null 2>&1      # the snapshot is of generated state, so it is current
[ -f "$SF" ] || exit 0
mkdir -p "$ROOT/sessions/logs"
cp "$SF" "$ROOT/sessions/logs/$(python3 -c "import sys;sys.path.insert(0,'$ROOT/scripts');import clock;print(clock.now().strftime('%Y-%m-%dT%H%M'))" 2>/dev/null || date -u +%Y-%m-%dT%H%M)-$SLUG-precompact.md"
ledger compact "snapshot saved"
echo "State snapshot saved. After compaction, run python3 scripts/state.py show before continuing."
exit 0
