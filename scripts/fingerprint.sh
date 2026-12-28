#!/usr/bin/env bash
# Prints a short fingerprint of the repo's WORK CONTENT (every non-housekeeping file's content hash).
# Committing does not change it; editing, adding or removing a real file does.
# Housekeeping paths (sessions/, learning/, memory/, skill BACKLOG and LEARNINGS) are excluded, so writing
# the retro, the session file or the learning digest never counts as new work.
# 17 Dec 2026 (ship failed twice: the retro's fingerprint went stale when learn.py and state.py wrote after it): every GENERATED
# file is excluded too: what `scripts/state.py write` makes (sessions/active/*, content/BOARD.md, projects/*/STATE.md) and what
# `scripts/learn.py` / `evals.py lessons|cards --write` make (evals/INBOX.md, evals/LESSONS_INDEX.md, learning/*). evals/gate_log.csv is
# NOT excluded: review.py writes it when a review round is launched or saved, which is real work.
# 28 Dec 2026: what `review.py save code` writes (docs/reviews/, ops/fix_rounds.csv) is a record too: saving a review after the retro is not new work.
# Cost rows (sessions/costs.csv) are already under sessions/.
# Used by: retro.py (stored in each retro), SessionStart (baseline), the Stop hook and session.sh end.
ROOT="${1:-${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}}"
cd "$ROOT" 2>/dev/null || { echo none; exit 0; }
git rev-parse --git-dir >/dev/null 2>&1 || { echo none; exit 0; }
EX=(-- . ':(exclude)sessions' ':(exclude)learning' ':(exclude)memory'
    ':(exclude).claude/skills/BACKLOG.md' ':(glob,exclude)**/LEARNINGS.md'
    ':(exclude)content/BOARD.md' ':(exclude)channel/CURRENT_RULES.md' ':(glob,exclude)projects/*/STATE.md'
    ':(exclude)evals/INBOX.md' ':(exclude)evals/LESSONS_INDEX.md'
    ':(exclude)docs/reviews' ':(exclude)ops/fix_rounds.csv')
{
  # tracked files: hash as staged in the index (no hashing work needed)
  git ls-files -s "${EX[@]}" | awk -F'\t' '{split($1,a," "); print $2 "\t" a[2]}'
  # modified or untracked files: hash the working copy (one process for all paths)
  PATHS=$(git ls-files -m -o --exclude-standard "${EX[@]}")
  if [ -n "$PATHS" ]; then
    EXIST=$(printf '%s\n' "$PATHS" | while IFS= read -r f; do [ -f "$f" ] && printf '%s\n' "$f"; done)
    DELETED=$(printf '%s\n' "$PATHS" | while IFS= read -r f; do [ -f "$f" ] || printf '%s\tDELETED\n' "$f"; done)
    [ -n "$EXIST" ] && paste <(printf '%s\n' "$EXIST") <(printf '%s\n' "$EXIST" | git hash-object --stdin-paths)
    [ -n "$DELETED" ] && printf '%s\n' "$DELETED"
  fi
} | awk -F'\t' '{h[$1]=$2} END {for (k in h) print k "\t" h[k]}' | LC_ALL=C sort | sha1sum | cut -c1-16
