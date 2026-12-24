#!/usr/bin/env bash
# The one command that merges main into a branch (builders and the main chat). All of it is in scripts/merge_main.py.
#   bash scripts/merge_main.sh              merge origin/main, settle record and generated pages, commit
#   bash scripts/merge_main.sh --continue   after you resolved what it listed (git add the files first)
exec python3 "$(dirname "$0")/merge_main.py" "$@"
