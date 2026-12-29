#!/usr/bin/env bash
# Who still needs main? Lists every work copy of this clone whose HEAD does not contain main's head: commits behind, and whether a merge
# would conflict. Read-only: no fetch, no merge, no ref and no file is changed.
#   bash scripts/main_moved.sh             asks origin where main is, so a stale local origin/main is never shown as current
#   bash scripts/main_moved.sh --offline   trusts the local origin/main, and says so
# Exit 0 = every work copy has main; 1 = some do not; 2 = cannot tell (origin unreachable, main not fetched, a work copy unreadable).
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2
die() { echo "main_moved: CANNOT TELL: $*" >&2; exit 2; }
case "${1:-}" in ""|--offline) ;; *) die "unknown option $1 (only --offline)" ;; esac
[ $# -le 1 ] || die "only --offline"
HAVE=$(git rev-parse -q --verify 'refs/remotes/origin/main^{commit}') || die "there is no origin/main here: git fetch origin main"
if [ "${1:-}" = --offline ]; then
  echo "main_moved: OFFLINE: compared with the local origin/main ${HAVE:0:8}, which may be old"
else
  LS=$(GIT_TERMINAL_PROMPT=0 timeout "${MAIN_MOVED_TIMEOUT:-60}" git ls-remote origin refs/heads/main 2>&1) || die "origin did not answer: $(echo "$LS" | tail -n 1). (--offline compares with the local copy)"
  WANT=${LS%%[[:space:]]*}
  [ -n "$WANT" ] || die "origin has no main branch"
  [ "$WANT" = "$HAVE" ] || die "origin's main is ${WANT:0:8} but the local origin/main is ${HAVE:0:8}: run  git fetch origin main  first"
  echo "main_moved: main is ${HAVE:0:8}"
fi
LIST=$(git worktree list --porcelain) || die "git worktree list failed"
BEHIND=0; BAD=0; TOTAL=0; WT=""; HEADSHA=""; BR=""
one() {
  [ -n "$WT" ] && [ -n "$HEADSHA" ] || return 0
  TOTAL=$((TOTAL + 1))
  if [ ! -d "$WT" ]; then echo "UNREADABLE  $BR  $WT (the folder is gone: git worktree prune)"; BAD=1; return; fi
  git merge-base --is-ancestor "$HAVE" "$HEADSHA" 2>/dev/null; local rc=$? n how
  [ $rc = 0 ] && return 0
  [ $rc = 1 ] || { echo "UNREADABLE  $BR  $WT (git merge-base exit $rc)"; BAD=1; return; }
  n=$(git rev-list --count "$HEADSHA..$HAVE") || { echo "UNREADABLE  $BR  $WT"; BAD=1; return; }
  git -C "$WT" merge-tree --write-tree "$HEADSHA" "$HAVE" >/dev/null 2>&1
  case $? in 0) how="merges cleanly" ;; 1) how="WOULD CONFLICT" ;; *) how="conflict unknown"; BAD=1 ;; esac
  echo "behind $n  $how  $BR  $WT"; BEHIND=$((BEHIND + 1))
}
while IFS= read -r line; do
  case "$line" in
    "worktree "*) WT=${line#worktree } ;;
    "HEAD "*) HEADSHA=${line#HEAD } ;;
    "branch "*) BR=${line#branch refs/heads/} ;;
    detached) BR="(detached)" ;;
    "") one; WT=""; HEADSHA=""; BR="" ;;
  esac
done <<< "$LIST"
one
echo "main_moved: $BEHIND of $TOTAL work copies need main (uncommitted changes are not looked at)"
[ $BAD = 0 ] || exit 2
[ $BEHIND = 0 ] || exit 1
exit 0
