#!/usr/bin/env bash
# after_voice.sh content/<folder>: free gates, then the cloud listen and pictures jobs together, one table, the next command (scripts/after_voice.py).
exec python3 "$(cd "$(dirname "$0")" && pwd)/after_voice.py" "$@"
