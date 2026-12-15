#!/usr/bin/env bash
# The ONLY way work reaches main (setup review, 14 Dec 2026). Three pull requests were merged on red that evening, one of them
# a second before its check run even existed, and GitHub cannot enforce a rule here (private repo, free plan). So this script
# is the rule: a merge happens only after the validate-agent-team run FOR THIS EXACT COMMIT exists and has finished green.
#
#   bash scripts/ship.sh "<title>" [--body-file FILE] [--no-merge]
#
# 1 refuses on main or with uncommitted changes to tracked files;  2 runs the repo test (scripts/repo_ci.sh --test), `python3 scripts/state.py check`
# when that script exists, refuses a branch with no retro, and runs the end-of-session checks (scripts/session.sh end);  3 pushes the branch;  4 opens the pull request (REST);
# 5 waits for the run for that head SHA (a MISSING run is not a pass; 15 minutes at most);  6 merges (merge commit, pinned to
# that SHA, never a squash) only on success;  7 waits for main's run on the merge commit.
# Last line: "SHIPPED: PR N merged, main green at <sha>" or the exact reason it stopped (exit 1).
# Test hooks (env): GH = the gh command (a stub in tests); SHIP_REPO = owner/repo; SHIP_TEST_CMD; SHIP_POLL and SHIP_TIMEOUT (seconds).
# It never prints a token. Branch protection is not available on this plan: this is a convention that the hooks back up
# (the Claude hook blocks typed merge calls), not a lock.
set -uo pipefail
cd "$(dirname "$0")/.."
GH="${GH:-gh}"
POLL="${SHIP_POLL:-15}"; TIMEOUT="${SHIP_TIMEOUT:-900}"
CHECK_NAME="validate-agent-team"
die() { echo "ship: STOPPED: $*" >&2; exit 1; }

TITLE=""; BODYFILE=""; MERGE=1
while [ $# -gt 0 ]; do
  case "$1" in
    --body-file) BODYFILE="${2:-}"; [ -f "$BODYFILE" ] || die "--body-file needs an existing file"; shift 2 ;;
    --no-merge) MERGE=0; shift ;;
    -h|--help) sed -n '2,18p' "$0"; exit 0 ;;
    -*) die "unknown option $1. Usage: bash scripts/ship.sh \"<title>\" [--body-file F] [--no-merge]" ;;
    *) [ -z "$TITLE" ] && TITLE="$1" || die "one title only (quote it)"; shift ;;
  esac
done
[ -n "$TITLE" ] || die "give a title: bash scripts/ship.sh \"<title>\" [--body-file F] [--no-merge]"

BRANCH=$(git branch --show-current)
[ -n "$BRANCH" ] || die "detached HEAD: switch to a branch first"
case "$BRANCH" in main|master) die "you are on $BRANCH. Work on a branch, then ship it." ;; esac
[ -z "$(git status --porcelain --untracked-files=no)" ] || die "uncommitted changes to tracked files. Commit them first (git status)."

REPO="${SHIP_REPO:-}"
if [ -z "$REPO" ]; then
  REPO=$(git remote get-url origin 2>/dev/null | sed -E 's#^(git@github\.com:|https://([^@/]*@)?github\.com/)##; s#\.git$##')
  case "$REPO" in */*) ;; *) die "cannot read owner/repo from origin ($REPO). Set SHIP_REPO=owner/repo." ;; esac
fi
OWNER="${REPO%%/*}"

echo "ship: running the repo test"
TESTCMD="${SHIP_TEST_CMD:-bash scripts/repo_ci.sh --test}"
bash -c "$TESTCMD" || die "the repo test failed. Fix it (re-run: $TESTCMD)."
if [ -f scripts/state.py ]; then
  python3 scripts/state.py check || die "state is stale: run python3 scripts/state.py write, commit, then ship again."
fi

# The retro belongs to the work, so it goes in BEFORE the merge (14 Dec 2026: four of four retros were written after the merge).
# Looks only for a retro file this branch itself touched, relative to main: no timestamp, no file-mtime logic.
if [ -d learning/retros ] && [ "${SHIP_NO_RETRO_CHECK:-0}" != 1 ]; then
  BASE=$(git merge-base HEAD origin/main 2>/dev/null || git merge-base HEAD main 2>/dev/null || true)
  if [ -n "$BASE" ] && [ -z "$(git diff --name-only "$BASE" HEAD -- learning/retros 2>/dev/null)" ]; then
    die "no retro on this branch (learning/retros/ has no change since it left main). Write it, commit it, ship again:  python3 scripts/retro.py --task \"<what you did>\" --outcome success|partial|fail --went-well \"...\"  then  python3 scripts/learn.py"
  fi
fi
# The end-of-session checks (session file, state, nothing uncommitted); scripts/session.sh end calls state.py check itself.
SESSION_CMD="${SHIP_SESSION_CMD:-}"
[ -z "$SESSION_CMD" ] && [ -f scripts/session.sh ] && SESSION_CMD="bash scripts/session.sh end"
if [ -n "$SESSION_CMD" ]; then
  bash -c "$SESSION_CMD" || die "the end-of-session checks failed (above). Fix what they list, commit, ship again: $SESSION_CMD"
fi
[ -z "$(git status --porcelain --untracked-files=no)" ] || die "the checks changed tracked files (a generated file?). Commit them and ship again."

SHA=$(git rev-parse HEAD)
echo "ship: pushing $BRANCH ($SHA)"
git -c push.negotiate=true push -q origin "$BRANCH" || die "push failed. If a hook blocked it: bash tests/test_hooks.sh and bash scripts/repo_ci.sh --test show why."

BODY="$TITLE"; [ -n "$BODYFILE" ] && BODY=$(cat "$BODYFILE")
BODY="$BODY

Co-Authored-By: Claude <noreply@anthropic.com>"

PR=$($GH api "repos/$REPO/pulls?head=$OWNER:$BRANCH&state=open" 2>/dev/null | jq -r '.[0].number // empty' 2>/dev/null || true)
if [ -z "$PR" ]; then
  RESP=$($GH api "repos/$REPO/pulls" -f title="$TITLE" -f head="$BRANCH" -f base=main -f body="$BODY" 2>&1) || die "could not open the pull request: $(echo "$RESP" | head -c 300)"
  PR=$(jq -r '.number // empty' <<<"$RESP" 2>/dev/null)
  [ -n "$PR" ] || die "no pull request number in GitHub's answer: $(echo "$RESP" | head -c 300)"
fi
echo "ship: pull request $PR"

# wait_run SHA EVENT -> returns 0 green, 1 red, 2 timeout. A missing run (or a missing run for EVENT) keeps waiting; it never passes.
wait_run() {
  local sha="$1" ev="$2" end=$(( $(date +%s) + TIMEOUT )) json v
  while :; do
    json=$($GH api "repos/$REPO/actions/runs?head_sha=$sha&per_page=100" 2>/dev/null) || json=""
    v=$(jq -r --arg n "$CHECK_NAME" --arg ev "$ev" '
        [.workflow_runs[]? | select(.name == $n)] as $r
        | if ($r | length) == 0 then "missing"
          elif ([$r[] | select(.status == "completed" and .conclusion != "success")] | length) > 0 then "red"
          elif ([$r[] | select(.event == $ev)] | length) == 0 then "missing"
          elif ([$r[] | select(.status != "completed")] | length) > 0 then "pending"
          else "green" end' <<<"$json" 2>/dev/null) || v="unreadable"
    case "$v" in
      green) return 0 ;;
      red) return 1 ;;
    esac
    [ "$(date +%s)" -lt "$end" ] || { WAIT_LAST="$v"; return 2; }
    sleep "$POLL"
  done
}
red_hint() { echo "ship: STOPPED: $CHECK_NAME is RED for $1. See which step: bash scripts/ci_status.sh $REPO $BRANCH 3" >&2; }

echo "ship: waiting for $CHECK_NAME on $SHA (up to $((TIMEOUT / 60)) min)"
WAIT_LAST=""
wait_run "$SHA" pull_request; rc=$?
[ $rc = 1 ] && { red_hint "$SHA"; exit 1; }
[ $rc = 2 ] && die "no finished $CHECK_NAME run for $SHA after $((TIMEOUT / 60)) min (last state: $WAIT_LAST). Not merged. Look at the Actions tab, then run ship.sh again."
echo "ship: green for $SHA"
if [ $MERGE = 0 ]; then echo "SHIPPED (not merged, --no-merge): PR $PR green at $SHA"; exit 0; fi

RESP=$($GH api -X PUT "repos/$REPO/pulls/$PR/merge" -f merge_method=merge -f sha="$SHA" 2>&1) || die "GitHub refused the merge of PR $PR: $(echo "$RESP" | head -c 300)"
MSHA=$(jq -r '.sha // empty' <<<"$RESP" 2>/dev/null)
[ -n "$MSHA" ] || die "merge answered with no commit sha: $(echo "$RESP" | head -c 300). Check PR $PR by hand."
echo "ship: merged as $MSHA; waiting for main's run"
WAIT_LAST=""
wait_run "$MSHA" push; rc=$?
[ $rc = 1 ] && { echo "MAIN RED at $MSHA: PR $PR is merged but main is red. Fix it now: bash scripts/ci_status.sh $REPO main 3" >&2; exit 1; }
[ $rc = 2 ] && die "PR $PR merged at $MSHA but main's run did not finish in $((TIMEOUT / 60)) min (last state: $WAIT_LAST). Check main before anything else."
echo "SHIPPED: PR $PR merged, main green at $MSHA"
