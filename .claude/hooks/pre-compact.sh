#!/usr/bin/env bash
# PreCompact: snapshots the session state before context is compacted, so nothing is lost.
source "$(dirname "$0")/lib.sh"
SF=$(session_file)
[ -f "$SF" ] || exit 0
mkdir -p "$ROOT/sessions/logs"
cp "$SF" "$ROOT/sessions/logs/$(date -u +%Y-%m-%dT%H%M)-$SLUG-precompact.md"
ledger compact "snapshot saved"
echo "State snapshot saved. After compaction, re-read ${SF#$ROOT/} before continuing."
exit 0
