#!/usr/bin/env bash
# One command after a fresh review PASSED: check, save the review, record it, retro last, push, queue for shipping (docs/AFTER_PASS.md).
#   bash scripts/after_pass.sh <report> [--area A] --task "<one line>" --agent <name> [--gotcha "..."]... [--went-well "..."] [--commit SHA] [--change ID]
#        [--work-copy DIR] [--dry-run]
# It never ships or merges. Safe to run again after any stop. Do not wrap the whole command in slot.sh: it queues its own heavy steps.
# The work is Python (scripts/after_pass.py): it reads the rules of fix_rounds.py and agents.py from those files instead of copying them.
exec env PYTHONDONTWRITEBYTECODE=1 python3 "$(dirname "$0")/after_pass.py" "$@"
