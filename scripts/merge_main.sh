#!/usr/bin/env bash
# The one command that merges main into a branch (builders and the main chat). All of it is in scripts/merge_main.py.
#   bash scripts/merge_main.sh              merge origin/main (built beside your tree, one fast-forward), then the generated pages
#   bash scripts/merge_main.sh --verify     after a merge by hand: is every line of both sides still there?
exec python3 "$(dirname "$0")/merge_main.py" "$@"
