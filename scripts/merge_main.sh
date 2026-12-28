#!/usr/bin/env bash
# The one command that merges main into a branch. All of it is in scripts/merge_main.py.
exec python3 "$(dirname "$0")/merge_main.py" "$@"
