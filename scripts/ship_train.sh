#!/usr/bin/env bash
# Several reviewed branches, one run of the tests, one merge (Albert, 23 Dec 2026 20:28 ET: "Yes, ship in batches (Recommended)").
#
#   AGENT_ID=<your id> bash scripts/ship_train.sh <branch> <branch> ... [--checks-changed "<why>"]
#   AGENT_ID=<your id> bash scripts/ship_train.sh --ready       every local branch whose recorded PASS review is not on main yet
# Rhythm (docs/SHIPPING.md): the main chat runs it every 20 minutes while branches are ready, or at once when three are. Nothing schedules it.
#
# Run from any clean worktree of this clone. Each branch must have a recorded PASS review that still covers it (scripts/agents.py reviewed).
# The branches are merged in the order given, with scripts/merge_main.sh's rules, into a train/ branch cut from origin/main in a scratch worktree.
# A branch that cannot join (no review, a conflict, or a code file that main or an earlier branch also changed) is LEFT OUT and named.
# Then scripts/ship.sh --train ships it. If GitHub's check (or a local check) is red, the train is split in halves and each half shipped by itself,
# until the branch that breaks it is alone: it is named, and the others ship. Each try is one more run of the check on GitHub.
# Exit 0: every branch shipped. 1: some were left out or broke (listed), or the train stopped (queue, network, red main).
# Test hooks: GH, SHIP_REPO and the other ship.sh hooks pass through.
set -uo pipefail
cd "$(dirname "$0")/.."
ROOT="$PWD"; GH="${GH:-gh}"
# every call that leaves this machine has a time limit (24 Dec 2026)
NET_S="${SHIP_NET_SECONDS:-120}"
gitnet() { timeout --foreground -k 10 "$NET_S" git "$@"; }
ghx() { timeout --foreground -k 10 "$NET_S" $GH "$@"; }
pushnet() { timeout --foreground -k 10 "${SHIP_PUSH_SECONDS:-900}" git "$@"; }
die() { echo "train: STOPPED: $*" >&2; exit 1; }
BRANCHES=(); SHIPARGS=(); READY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --checks-changed) [ -n "${2:-}" ] || die "--checks-changed needs the reason in words"; SHIPARGS+=(--checks-changed "$2"); shift 2 ;;
    --ready) READY=1; shift ;;
    -*) die "unknown option $1. Usage: bash scripts/ship_train.sh <branch> <branch> ... [--checks-changed \"why\"]" ;;
    *) BRANCHES+=("$1"); shift ;;
  esac
done
if [ $READY = 1 ]; then
  gitnet fetch -q origin main || die "git fetch origin main failed"
  common=$(git rev-parse --git-common-dir) && [ -n "$common" ] && common=$(cd "$common" && pwd) && [ -n "$common" ] || die "git cannot say where its common folder is, so which branches are ready is not known"
  R="$common/agents/reviews.json"
  # an unreadable list, or a jq that fails, is never "nothing is waiting"
  ROWS=""
  if [ -e "$R" ]; then
    # the first line "read" is jq's proof that it read the list: nothing at all is not an empty list
    ROWS=$(jq -r 'if type != "object" then error else "read", (to_entries | sort_by(.value.at)[] | "\(.key) \(.value.commit)") end' "$R") && [[ "$ROWS" == read* ]] || die "the list of reviews ($R) could not be read (above), so which branches are ready is not known"
    ROWS=${ROWS#read}
  fi
  # oldest review first; a branch that is gone, or whose reviewed commit is already on main, is not ready
  while IFS=' ' read -r b sha; do
    [ -n "$b" ] || continue
    git rev-parse -q --verify "refs/heads/$b" >/dev/null; rc=$?
    [ $rc -le 1 ] || die "git cannot look up the branch $b, so which branches are ready is not known"
    [ $rc = 0 ] && ! git merge-base --is-ancestor "$sha" origin/main 2>/dev/null && BRANCHES+=("$b")
  done <<< "$ROWS"
  [ ${#BRANCHES[@]} -ge 1 ] || { echo "train: no reviewed branch is waiting"; exit 0; }
  echo "train: ready: ${BRANCHES[*]}"
fi
[ ${#BRANCHES[@]} -ge 1 ] || die "name the branches to ship"
COMMON=$(git rev-parse --git-common-dir) && [ -n "$COMMON" ] && COMMON=$(cd "$COMMON" && pwd) && [ -n "$COMMON" ] || die "git cannot say where its common folder is"
TMP=$(mktemp -d) || die "no temporary folder"; WT="$TMP/train"; N=0
SHIPPED=(); LEFT=()
drop() { git -C "$ROOT" worktree remove --force "$WT" >/dev/null 2>&1; rm -rf "$WT"; }
trap 'drop; rm -rf "$TMP"; git -C "$ROOT" worktree prune >/dev/null 2>&1' EXIT
trap 'exit 130' INT TERM HUP

# build NAME branch... -> a train/ worktree at $WT, $LIST and ABOARD
build() {
  local b sha before why
  drop
  gitnet -C "$ROOT" fetch -q origin main || die "git fetch origin main failed"
  git -C "$ROOT" worktree add -q -b "$NAME" "$WT" origin/main || die "could not make the train worktree"
  LIST="$COMMON/ship-train-${NAME//\//-}"; : > "$LIST"; ABOARD=()
  for b in "$@"; do
    sha=$(git -C "$ROOT" rev-parse -q --verify "refs/heads/$b^{commit}") || { LEFT+=("$b: no such branch here"); continue; }
    before=$(git -C "$WT" rev-parse HEAD) || die "git cannot read the train worktree"
    if ! why=$(cd "$WT" && python3 "$ROOT/scripts/merge_main.py" --from "$sha" --train 2>&1); then
      git -C "$WT" merge --abort >/dev/null 2>&1; git -C "$WT" reset -q --hard "$before"
      LEFT+=("$b: it does not merge by itself: $(echo "$why" | tail -n 6 | tr '\n' ' ' | cut -c1-300)"); continue
    fi
    echo "$b $sha" >> "$LIST"
    if ! { why=$(cd "$WT" && python3 "$ROOT/scripts/agents.py" ship-review "$NAME" --train "$LIST" 2>&1) && [[ "$why" == *"ship: review record ok"* ]]; }; then
      git -C "$WT" reset -q --hard "$before"; sed -i '$d' "$LIST"
      LEFT+=("$b: $(echo "$why" | tail -n 3 | tr '\n' ' ' | cut -c1-400)"); continue
    fi
    ABOARD+=("$b")
  done
}

ship_set() {  # ship_set branch...
  local NAME LIST ABOARD v half
  N=$((N + 1)); NAME="train/$(TZ=America/New_York date +%m%d-%H%M%S)-$$-$N"
  build "$@"
  if [ ${#ABOARD[@]} -eq 0 ]; then git -C "$ROOT" worktree remove --force "$WT" >/dev/null 2>&1; git -C "$ROOT" branch -qD "$NAME" >/dev/null 2>&1; return; fi
  echo "train: $NAME carries: ${ABOARD[*]}"
  : > "$TMP/verdict"
  if (cd "$WT" && SHIP_VERDICT_FILE="$TMP/verdict" bash scripts/ship.sh "Train: ${ABOARD[*]}" --train "$LIST" ${SHIPARGS[@]+"${SHIPARGS[@]}"}); then
    SHIPPED+=("${ABOARD[@]}"); drop; git -C "$ROOT" branch -qD "$NAME" >/dev/null 2>&1; rm -f "$LIST"; return
  fi
  v=$(cat "$TMP/verdict")
  if [ "$v" = merged ]; then      # the merge is in; only main's run is red or unfinished
    SHIPPED+=("${ABOARD[@]}")
    die "the train $NAME is MERGED (on main: ${SHIPPED[*]}), but main's run is red or did not finish (above). Look: bash scripts/ci_status.sh"
  fi
  # "no pull request" is the file not there, or read and holding none: a file that cannot be read keeps the branch
  sf="$COMMON/ship-state-$(echo "$NAME" | tr '/ ' '--')"; has=0; [ ! -e "$sf" ] || { grep -q '^PR=.' "$sf" 2>/dev/null && has=1 || { [ $? = 1 ] || has=1; }; }
  if [ -z "$v" ] && [ $has = 0 ]; then      # no pull request: nothing --resume could carry on
    drop; git -C "$ROOT" branch -qD "$NAME" >/dev/null 2>&1; pushnet -C "$ROOT" push -q origin --delete "$NAME" >/dev/null 2>&1; rm -f "$LIST"
    die "the train $NAME did not ship for a reason that is not its code (above), before it had a pull request. Shipped so far: ${SHIPPED[*]:-nothing}. When that is put right, run the train again."
  fi
  [ -n "$v" ] || die "the train $NAME did not ship for a reason that is not its code (above). Shipped so far: ${SHIPPED[*]:-nothing}. The branch is kept: finish it in a worktree of it with  bash scripts/ship.sh --resume , or run the train again."
  close_pr "$NAME"; drop; git -C "$ROOT" branch -qD "$NAME" >/dev/null 2>&1; rm -f "$LIST"
  if [ ${#ABOARD[@]} -eq 1 ]; then
    echo "train: ${ABOARD[0]} BREAKS the check by itself on main ($v): it is left out" >&2
    LEFT+=("${ABOARD[0]}: its ${v} by itself on top of main"); return
  fi
  half=$(( (${#ABOARD[@]} + 1) / 2 ))
  echo "train: the check failed ($v) with ${#ABOARD[@]} branches: splitting to find which" >&2
  local set_=("${ABOARD[@]}")
  ship_set "${set_[@]:0:$half}"
  ship_set "${set_[@]:$half}"
}
close_pr() {  # a failed train's pull request and branch on origin are of no further use
  local repo="${SHIP_REPO:-}" pr
  [ -n "$repo" ] || repo=$(git -C "$ROOT" remote get-url origin | sed -E 's#^(git@github\.com:|https://([^@/]*@)?github\.com/)##; s#\.git$##')
  pr=$(ghx api "repos/$repo/pulls?head=${repo%%/*}:$1&base=main&state=open" 2>/dev/null | jq -er 'if type != "array" then error else .[0].number // "" end' 2>/dev/null) || { pr=""; echo "train: GitHub could not be read: look for an open pull request of $1 and close it by hand" >&2; }
  [ -z "$pr" ] || ghx api -X PATCH "repos/$repo/pulls/$pr" -f state=closed >/dev/null 2>&1 || echo "train: close pull request $pr by hand" >&2
  pushnet -C "$ROOT" push -q origin --delete "$1" >/dev/null 2>&1 || true
}

ship_set "${BRANCHES[@]}"
echo "train: shipped (${#SHIPPED[@]}): ${SHIPPED[*]:-nothing}"
[ ${#LEFT[@]} -eq 0 ] || { echo "train: NOT shipped:" >&2; for l in "${LEFT[@]}"; do echo "  - $l" >&2; done; exit 1; }
