#!/usr/bin/env bash
# Parallel chats need separate working folders. Two chats in ONE checkout share the same
# files and branch and will overwrite each other. Git worktrees give each chat its own folder + branch.
#   bash scripts/worktree.sh new <branch> [objective]   create ../<repo>-<branch> on a new branch + session file
#   bash scripts/worktree.sh list                       show every worktree and its objective
#   bash scripts/worktree.sh done <branch>              remove the worktree (after the branch is merged or pushed)
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
REPO=$(basename "$ROOT")
cmd="${1:-list}"
case "$cmd" in
  new)
    B="${2:?branch name}"; OBJ="${3:-<fill in>}"
    SLUG=$(echo "$B" | tr '/ ' '--')
    DIR="$(dirname "$ROOT")/$REPO-$SLUG"
    git -C "$ROOT" worktree add -b "$B" "$DIR"
    mkdir -p "$DIR/sessions/active"
    OBJ="$OBJ" B="$B" python3 - "$ROOT/sessions/_template.md" "$DIR/sessions/active/$SLUG.md" <<'PY2'
import os, sys, datetime
t = open(sys.argv[1]).read()
t = t.replace("<the whole chat's goal, one line>", os.environ["OBJ"]).replace("<git branch>", os.environ["B"]).replace("<YYYY-MM-DD>", datetime.date.today().isoformat())
open(sys.argv[2], "w").write(t)
PY2
    echo "Worktree ready: $DIR"
    echo "Open the new chat there:  cd $DIR && claude"
    ;;
  list)
    git -C "$ROOT" worktree list | while read -r path sha br; do
      b=$(echo "$br" | tr -d '[]'); s=$(echo "$b" | tr '/ ' '--')
      obj=$(grep -m1 '^Objective:' "$path/sessions/active/$s.md" 2>/dev/null | cut -d: -f2- | sed -e 's/^ *//' || true)
      echo "$b  →  ${obj:-(no session file)}  [$path]"
    done
    ;;
  done)
    B="${2:?branch name}"; SLUG=$(echo "$B" | tr '/ ' '--')
    DIR="$(dirname "$ROOT")/$REPO-$SLUG"
    [ -n "$(git -C "$DIR" status --porcelain)" ] && { echo "Uncommitted changes in $DIR. Commit or run /handover first."; exit 1; }
    git -C "$ROOT" worktree remove "$DIR" && echo "Removed $DIR (branch $B kept)."
    ;;
  *) echo "usage: worktree.sh new|list|done"; exit 1 ;;
esac
