#!/usr/bin/env bash
# The ONLY way work reaches main (setup review, 14 Dec 2026; rebuilt 15 Dec after two fresh reviews). Three pull requests were merged
# on red one evening, one of them a second before its check run even existed. main's protection now requires the job "test" (22 Dec 2026), but an
# admin token can bypass it, so this script is still the rule: a merge happens only after the validate-agent-team run FOR THIS EXACT COMMIT exists
# and has finished green. It is a convention that the hooks and the protection back up, not a lock against an admin.
#
#   bash scripts/ship.sh "<title>" [--body-file FILE] [--no-merge] [--checks-changed "<reason>"] [--no-review-check "<reason>"]
#   ... --review-after "<what you checked>"        small low-risk change: ship on GitHub's tests, fresh review AFTER the merge (limits and the debt record:
#                                                  scripts/review_after.py; Albert, 23 Dec 2026)
#   ... --train FILE                               only from scripts/ship_train.sh: a train/ branch of reviewed branches (FILE lists them)
# Exit 0 shipped, 1 stopped. SHIP_VERDICT_FILE (set by scripts/ship_train.sh): "red" or "checks" is written there when THIS code failed its tests or
# checks, and nothing for any other stop (queue, network, main red).
# No cloud suite is needed after a merge of main: GitHub's check on the pull request tests the branch merged with main, and that is the gate (23 Dec 2026).
# The cloud suite is for builders, before hand-off.
#   bash scripts/ship.sh --resume                  carry on from where a run stopped (waiting, merging, main's run); runs no local test
#   bash scripts/ship.sh --disarm                  switch this branch's auto-merge off (a cut-off ship left it on; pushes are refused until then)
#   bash scripts/ship.sh --disarm --force-local-clear   LAST RESORT, GitHub cannot confirm: clears the local block only (see the PR page first)
#   bash scripts/ship.sh --prepare                 rebuild the generated pages (lessons, cards, current rules, state) and commit only those;
#                                                  a real ship does this by itself before its checks. Stops, committing nothing, if such a page was
#                                                  already changed or untracked, or a generator fails. --preflight only reports what would be rebuilt.
#   ... --fix-red-main "<why>"                     only for the ship that repairs a red main (docs/SHIPPING.md)
#   bash scripts/ship.sh --preflight               every LOCAL step (retro fingerprint first, then lints, state, retro, session end); collects ALL failures and
#                                                  lists them at the end; pushes nothing, opens nothing (17 Dec 2026: three rounds of fix-one-fail-one before a ship)
#   bash scripts/ship.sh --preflight-fast          only the quick steps (disk, retro, state, handoff, lessons, rules, dependencies; under 2 minutes), ALL failures listed
#                                                  (20 Dec 2026, PILOT_LESSONS 171-172). A real ship and --preflight run these FIRST and stop before the long check if any fail.
#
# Steps (22 Dec 2026, docs/SHIPPING.md): 1 refuse on main, a dirty tree, or a missing jq;  2 list any change to the checks themselves (needs
# --checks-changed "<why>", which goes into the pull request text);  3 preflight: disk, main's last finished run is not red, review, retro,
# state, handoff, lints, the fix-rounds rule, fail-first ("Fixes:" commits), evidence lint, id claims, session end. NO local test suite (only
# fail-first runs the tests of each fix commit): GitHub runs every test;
# 4 push (the pre-push hook is told this exact commit passed preflight);  5 open the pull request;  6 wait for the run for that exact commit
# (a MISSING run is not a pass; 30 minutes, SHIP_TIMEOUT);  7 merge (merge commit, never squash, pinned to that commit) only on success, and
# only if main is still not red;  8 give up the ship queue, then watch main's run on the merge commit (a red main blocks the next ship).
# When GitHub itself can hold the merge (auto-merge allowed AND main requires "test"), step 7 is GitHub's: ship switches auto-merge
# on for the PR and only reports. It never outlives the run: every exit without a merge switches it off again (red, main red, timeout, a stop,
# a signal). The record AUTO=1 (<git common dir>/ship-state-<branch>) makes .githooks/pre-push refuse any other push to the branch while it is,
# or may still be, on (a run killed outright cannot switch it off). Before step 3 a real ship also moves FINISHED sessions that are
# already on main to sessions/archive/ (one commit; the archive-session job no longer pushes to main).
# TIME: the sharded run on GitHub takes about 8 minutes (up to 15), then main's run the same again, so allow 45 minutes. Run it in the
# background. If it is cut off, every stop prints the command that carries on: --resume.
# State for --resume is kept inside .git/ (untracked). Last line: "SHIPPED: PR N merged, main green at <sha>" or the reason (exit 1).
# One ship at a time and a fresh review first (21 Dec 2026; scripts/agents.py, docs/AGENTS_PARALLEL.md): a real ship and --resume take the repo-wide
# ship lock, and refuse unless  agents.py reviewed <branch> <report> <commit>  covers the code at HEAD (--no-review-check "why" is logged).
# A --preflight takes no lock and only notes a missing review.
# Test hooks (env): GH = the gh command (a stub in tests); SHIP_REPO = owner/repo; SHIP_TEST_CMD (an EXTRA local check, unset by default), SHIP_SESSION_CMD; SHIP_POLL, SHIP_TIMEOUT
# (seconds). Each use of a test hook that skips a check prints one loud line (listed in integrations/SECRETS.md). No token is printed.
set -uo pipefail
cd "$(dirname "$0")/.."
GH="${GH:-gh}"
POLL="${SHIP_POLL:-15}"; TIMEOUT="${SHIP_TIMEOUT:-1800}"   # 30 min (19 Dec 2026: the full suite on GitHub took 16 min and a 15-min wait stopped a green ship)
[ "$GH" = gh ] || echo "ship: !!! GH=$GH: this program stands in for gh (a test hook) !!!" >&2
CHECK_NAME="validate-agent-team"
REQUIRED="test"            # the one job main's protection requires (.github/workflows/validate.yml, docs/SHIPPING.md)
RESUME_CMD="bash scripts/ship.sh --resume"
# every call that leaves this machine has a time limit (24 Dec 2026)
NET_S="${SHIP_NET_SECONDS:-120}"
gitnet() { timeout --foreground -k 10 "$NET_S" git "$@"; }
ghx() { timeout --foreground -k 10 "$NET_S" $GH "$@"; }
die() { echo "ship: STOPPED: $*" >&2; exit 1; }
# (NOTCODE=1: never for a stop that is not this code (red main, a review owed, the id push): splitting a train would not help)
NOTCODE=0
verdict() { [ $NOTCODE = 1 ] || [ -z "${SHIP_VERDICT_FILE:-}" ] || echo "$1" > "$SHIP_VERDICT_FILE"; }
# soft: a local-step failure. A real ship stops at the first one (die); --preflight records it and goes on, so ONE run lists every failure.
soft() { if [ "$PREFLIGHT" = 1 ] || [ "${COLLECT:-0}" = 1 ]; then FAILS+=("$*"); echo "ship: PREFLIGHT FAIL: $*" >&2; else verdict checks; die "$*"; fi; }
loud() { echo "ship: !!! $* !!!" >&2; }

TITLE=""; BODYFILE=""; MERGE=1; RESUME=0; REASON=""; REASON_SET=0; PREFLIGHT=0; DISARM=0; FAST=0; COLLECT=0; FAILS=(); FORCE=0; PREP=0; PR_HEAD=""; PR_MSHA=""; NOREVIEW=""; NOREVIEW_SET=0; AFTER=""; TRAIN=""; PRNUM=""; RERAN=" "; RERUN_RID=""; RERUN_ATT=0; KEEP=0; PR_OPEN=0; FIXMAIN=""
while [ $# -gt 0 ]; do
  case "$1" in
    --body-file) BODYFILE="${2:-}"; [ -f "$BODYFILE" ] || die "--body-file needs an existing file"; shift 2 ;;
    --no-merge) MERGE=0; shift ;;
    --resume) RESUME=1; shift ;;
    --disarm) DISARM=1; shift ;;
    --force-local-clear) FORCE=1; shift ;;
    --prepare) PREP=1; shift ;;
    --preflight) PREFLIGHT=1; shift ;;
    --preflight-fast) PREFLIGHT=1; FAST=1; shift ;;
    --checks-changed) REASON="${2:-}"; [ -n "$REASON" ] || die "--checks-changed needs the reason in words"; REASON_SET=1; shift 2 ;;
    --review-after) AFTER="${2:-}"; [ "$(wc -w <<<"$AFTER")" -ge 5 ] || die "--review-after needs what you checked yourself, in words (at least five)"; shift 2 ;;
    --train) TRAIN="${2:-}"; [ -f "$TRAIN" ] || die "--train needs the train list file (scripts/ship_train.sh writes it)"; TRAIN=$(cd "$(dirname "$TRAIN")" && pwd)/$(basename "$TRAIN"); shift 2 ;;
    --no-review-check) NOREVIEW="${2:-}"; [ -n "$NOREVIEW" ] || die "--no-review-check needs the reason in words"; NOREVIEW_SET=1; shift 2 ;;
    --fix-red-main) FIXMAIN="${2:-}"; [ "$(wc -w <<<"$FIXMAIN")" -ge 3 ] || die "--fix-red-main needs the reason in words (at least three)"; shift 2 ;;
    -h|--help) awk 'NR > 1 { if (!/^#/) exit; print }' "$0"; exit 0 ;;
    -*) die "unknown option $1. Usage: bash scripts/ship.sh \"<title>\" [--body-file F] [--no-merge] [--checks-changed \"why\"]   or   --resume" ;;
    *) [ -z "$TITLE" ] && TITLE="$1" || die "one title only (quote it)"; shift ;;
  esac
done
[ $FORCE = 0 ] || [ $DISARM = 1 ] || die "--force-local-clear only goes with --disarm"
[ $RESUME = 1 ] || [ $PREFLIGHT = 1 ] || [ $DISARM = 1 ] || [ $PREP = 1 ] || [ -n "$TITLE" ] || die "give a title: bash scripts/ship.sh \"<title>\" [--body-file F] [--no-merge]   (or --resume)"
case "${TITLE,,}" in *"[skip ci]"*|*"[ci skip]"*|*"[no ci]"*|*"[skip actions]"*|*"[actions skip]"*) die "the title carries a skip mark: it goes into main's merge commit, and main would get no run" ;; esac
command -v jq >/dev/null || die "jq is not installed (sudo apt-get install -y jq). Nothing was done."

# a local branch or tag of this name is read before the remote's main by every short name below, and by the review checks
for r in refs/heads/origin/main refs/tags/origin/main; do
  ! git show-ref --verify -q "$r" || die "a local ref named origin/main exists ($r) and git would read it instead of the remote's main: delete it (git update-ref -d $r)"
done
BRANCH=$(git branch --show-current)
[ -n "$BRANCH" ] || die "no branch is checked out: switch to a branch first (git switch <branch>)"
head_now() { HEAD0=$(git rev-parse --verify 'HEAD^{commit}') && [ -n "$HEAD0" ] || die "git cannot say which commit this folder is at: nothing was pushed"; }
head_now      # the commit that is reviewed and checked; only this one is pushed
clean_tree() { local s; s=$(git status --porcelain --untracked-files=no) && [ -z "$s" ]; }      # a git status that fails is not a clean tree
same_head() { [ "$(git rev-parse HEAD)" = "$HEAD0" ] || die "HEAD moved during this ship (checked $HEAD0, now $(git rev-parse HEAD)): a commit landed after the review and check. Nothing was pushed. Review the new code and ship again."; }
case "$BRANCH" in main|master) die "you are on $BRANCH. Work on a branch, then ship it." ;; esac
[ -z "$TRAIN" ] || [[ "$BRANCH" == train/* ]] || die "--train is only for a train/ branch made by scripts/ship_train.sh (you are on $BRANCH)"
[ -z "$TRAIN" ] || [ -z "$AFTER$NOREVIEW" ] || die "--train takes no --review-after or --no-review-check: every branch in a train has its own review"
[ -z "$AFTER" ] || [ -z "$NOREVIEW" ] || die "--review-after and --no-review-check do not go together"
SLUG=$(echo "$BRANCH" | tr '/ ' '--')
GITDIR=$(git rev-parse --absolute-git-dir) && [ -n "$GITDIR" ] || die "git cannot say where its folder is"
COMMONDIR=$(git rev-parse --git-common-dir) && [ -n "$COMMONDIR" ] && COMMONDIR=$(cd "$COMMONDIR" && pwd) && [ -n "$COMMONDIR" ] || die "git cannot say where its common folder is"      # shared by every worktree: .githooks/pre-push reads the record from here
STATE="$COMMONDIR/ship-state-$SLUG"; REASONF="$GITDIR/ship-reason-$SLUG"     # inside .git: never tracked

REPO="${SHIP_REPO:-}"
if [ -z "$REPO" ]; then
  REPO=$(git remote get-url origin 2>/dev/null | sed -E 's#^(git@github\.com:|https://([^@/]*@)?github\.com/)##; s#\.git$##')
  case "$REPO" in */*) ;; *) die "cannot read owner/repo from origin ($REPO). Set SHIP_REPO=owner/repo." ;; esac
fi
OWNER="${REPO%%/*}"
[ ! -e "$STATE" ] || { [ -f "$STATE" ] && [ -r "$STATE" ]; } || die "$STATE cannot be read, so what an earlier run left on (auto-merge) is not known"
state_get() { local line out=""; [ -e "$STATE" ] || return 0; while IFS= read -r line; do [[ "$line" != "$1="* ]] || out=${line#*=}; done < "$STATE"; [ -z "$out" ] || printf '%s\n' "$out"; }
state_set() { local line keep=""
  if [ -e "$STATE" ]; then while IFS= read -r line; do [[ "$line" == "$1="* ]] || keep+="$line"$'\n'; done < "$STATE"; fi
  printf '%s%s=%s\n' "$keep" "$1" "$2" > "$STATE.new" && mv "$STATE.new" "$STATE" || { loud "the record $STATE could not be written ($1=$2)"; return 1; }
  [ "$1" != PHASE ] || [ ! -f scripts/agents.py ] || python3 scripts/agents.py ship-phase "$BRANCH" "$2"; }

# A yes is the word "true", not an exit status: a jq that answered nothing with status 0 must not switch a block off or a merge on.
jq_true() { [ "$(jq -r "$@" 2>/dev/null)" = true ]; }
pr_json() { ghx api "repos/$REPO/pulls/$1" 2>/dev/null; }
pr_armed() {  # 0 armed, 1 not armed, 2 GitHub's answer could not be read (never taken as "not armed")
  local a; a=$(pr_json "$1" | jq -r '.auto_merge != null' 2>/dev/null) || return 2; case "$a" in true) return 0 ;; false) return 1 ;; *) return 2 ;; esac; }
# merged_sha PR SHA -> the merge commit, only when PR is merged with exactly SHA as its head; status 2 = GitHub's answer could not be read
merged_sha() { local j; j=$(pr_json "$1") && [ -n "$j" ] || return 2
  local a; a=$(jq -r --arg s "$2" 'if has("merged") | not then error elif .merged == true and .head.sha == $s then .merge_commit_sha // "no" else "no" end' <<<"$j" 2>/dev/null) && [ -n "$a" ] || return 2
  [ "$a" = no ] || echo "$a"; }
# find_pr -> "<number> <head>" of the open pull request from this branch INTO MAIN (head and base both checked), "" when there is none; status 2 =
# GitHub's answer could not be read (never taken as "none")
find_pr() { local j; j=$(ghx api "repos/$REPO/pulls?head=$OWNER:$BRANCH&base=main&state=open" 2>/dev/null) && [ -n "$j" ] || return 2
  local a; a=$(jq -r --arg b "$BRANCH" 'if type != "array" then error else ([.[] | select(.base.ref == "main" and .head.ref == $b)][0] | if . then "\(.number) \(.head.sha)" else "none" end) end' <<<"$j" 2>/dev/null) && [ -n "$a" ] || return 2
  [ "$a" = none ] || echo "$a"; }
skip_marked() { local re=$'\\[(skip ci|ci skip|no ci|skip actions|actions skip)\\]|(^|\n)skip-checks: *true' low=${1,,}; [[ "$low" =~ $re ]]; }

# --- auto-merge never outlives its run (22 Dec 2026, fresh review 1) ---
# GitHub keeps auto-merge on across later pushes, and scripts/step_done.sh pushes after every agent step: an armed PR left behind would merge an
# unreviewed commit on green. ARMED = the PR whose auto-merge this run must leave off; on_exit switches it off on EVERY exit without a merge.
ARMED=""; LOCKED=0
disarm() {  # disarm PR -> 0 only when GitHub CONFIRMS it is off (or the PR is merged). Otherwise AUTO stays 1 and pre-push goes on refusing.
  local j head
  ghx pr merge "$1" --repo "$REPO" --disable-auto >/dev/null 2>&1
  j=$(pr_json "$1")
  if [ -n "$j" ] && jq_true '.merged == true' <<<"$j"; then
    state_set AUTO 0; ARMED=""; head=$(jq -r '.head.sha // empty' <<<"$j")
    echo "ship: PR $1 is already merged (head ${head:-unknown})"
    [ -z "$(state_get SHA)" ] || [ "$head" = "$(state_get SHA)" ] || loud "PR $1 was merged at $head, NOT the commit this ship checked ($(state_get SHA)): review what went in"
    return 0
  fi
  if [ -n "$j" ] && jq_true 'has("auto_merge") and .auto_merge == null' <<<"$j"; then
    state_set AUTO 0; ARMED=""; echo "ship: auto-merge of PR $1 is off"; return 0
  fi
  loud "auto-merge of PR $1 could NOT be switched off (or GitHub did not confirm it). GitHub may still merge it. Pushes to $BRANCH stay blocked. Try:  bash scripts/ship.sh --disarm  , or switch it off on the PR page. Last resort, ONLY once the PR page shows auto-merge off:  bash scripts/ship.sh --disarm --force-local-clear"
  return 1
}
arm_record() {      # without the record the push hook cannot block, so nothing is switched on without it
  ARMED="$1"      # first: if the record fails, the stop below still asks GitHub to switch off what an earlier run (or a person) left on
  state_set PR "$1" && state_set AUTO 1 && state_set RUNNER $$ || die "the record of auto-merge for PR $1 could not be written (disk full?), so it is not switched on by this run. Look at the PR page, free space, then:  $RESUME_CMD"; }     # written BEFORE gh is asked: a kill in between still blocks pushes
other_run_owns() {  # another ship that is still running switched it on: leave it to that run
  local p; p=$(state_get RUNNER)
  [ -n "$p" ] && [ "$p" != $$ ] && kill -0 "$p" 2>/dev/null && grep -q 'ship\.sh' "/proc/$p/cmdline" 2>/dev/null
}
on_exit() {
  trap '' INT TERM HUP
  if [ -n "$ARMED" ] && ! disarm "$ARMED"; then      # it may still merge: no other branch ships alongside it
    KEEP=1; [ $LOCKED = 0 ] || [ ! -f scripts/agents.py ] || python3 scripts/agents.py ship-phase "$BRANCH" pushed
  fi
  [ $LOCKED = 0 ] || [ $KEEP = 1 ] || python3 scripts/agents.py ship-release "$BRANCH" $$
}

if [ $DISARM = 1 ]; then
  PR=$(state_get PR)
  if [ -z "$PR" ]; then
    if found=$(find_pr); then PR=${found% *}
    else [ $FORCE = 1 ] || die "GitHub could not be read, so whether a pull request of $BRANCH has auto-merge on is NOT known. Try again, or look at the PR page."; fi
  fi
  if [ -n "$PR" ] && disarm "$PR"; then exit 0; fi
  if [ $FORCE = 0 ]; then
    [ -n "$PR" ] || die "no pull request on record or open for $BRANCH: nothing to switch off"
    exit 1
  fi
  loud "--force-local-clear: clearing the LOCAL block WITHOUT GitHub's confirmation. If auto-merge of PR ${PR:-unknown} is still on, GitHub will merge whatever is pushed to $BRANCH next, unreviewed. The PR page must show auto-merge OFF."
  state_set AUTO 0
  exit 0
fi

# --- the generated pages (lesson index and cards, current rules, state): three ships of 22 Dec 2026 failed preflight only because they were stale ---
generated_left() {  # changed or untracked files that the generators own, one per line
  git status --porcelain -z --no-renames --untracked-files=all 2>/dev/null | tr '\0' '\n' | cut -c4- | grep -E '^(evals/LESSONS_INDEX\.md|learning/agents/[^/]+\.md|channel/CURRENT_RULES\.md|content/BOARD\.md|projects/[^/]+/STATE\.md|sessions/active/[^/]+(\.md|\.state\.json))$'
}
GENERATORS=("evals.py lessons --write" "evals.py cards --write" "rules.py build" "state.py write")
has_generators() { local c; for c in "${GENERATORS[@]}"; do [ ! -f "scripts/${c%% *}" ] || return 0; done; return 1; }
prepare() {  # rebuild them and commit ONLY what the generators changed; the caller has seen a clean tracked tree
  local cmd out files=() before=()
  has_generators || return 0
  # a generated page that already differs (another chat's untracked session notes, a scratch STATE.md) is not ours to commit, and a generator could overwrite it
  mapfile -t before < <(generated_left)
  [ ${#before[@]} -eq 0 ] || die "prepare: these generated pages were already changed or untracked before the generators ran, so nothing was rebuilt or committed: ${before[*]}. Commit them yourself or move them out of this folder, then run again."
  for cmd in "${GENERATORS[@]}"; do
    [ -f "scripts/${cmd%% *}" ] || continue
    out=$(python3 scripts/$cmd 2>&1) && continue
    out="prepare: python3 scripts/$cmd failed, so nothing was committed: $(echo "$out" | tail -n 2 | tr '\n' ' ' | cut -c1-300). Pages the generators had already rewritten are left in place: $(generated_left | tr '\n' ' ') (see: git status; undo a tracked one: git checkout -- <file>)."
    [ $PREP = 0 ] || die "$out"
    FAILS+=("$out"); echo "ship: $out" >&2; return 0      # a real ship: listed with the quick checks below, which stop it before any push
  done
  mapfile -t files < <(generated_left)
  if [ ${#files[@]} -gt 0 ]; then
    same_head
    git add -- "${files[@]}" && git commit -qm "prepare: rebuild generated pages" -- "${files[@]}" || die "prepare: could not commit the generated pages (git status)"
    head_now
    echo "ship: prepare committed ${#files[@]} generated page(s): ${files[*]}"
  else echo "ship: prepare: the generated pages are current"; fi
  clean_tree || die "prepare changed tracked files that are not generated pages; nothing more was done: $(git status --porcelain --untracked-files=no | tr '\n' ' ')"
}
prepare_dry() {  # --preflight: say what a real ship would rebuild, using each generator's own check (writes nothing)
  local stale=() before=() out p
  has_generators || return 0
  mapfile -t before < <(generated_left)
  [ ${#before[@]} -eq 0 ] || soft "a real ship will refuse to prepare: these generated pages are changed or untracked: ${before[*]}. Commit them or move them out of this folder."
  if [ -f scripts/evals.py ]; then
    python3 scripts/evals.py lessons --check >/dev/null 2>&1 || stale+=("evals/LESSONS_INDEX.md")
    python3 scripts/evals.py cards --check >/dev/null 2>&1 || stale+=("the lesson cards (learning/agents/*.md)")
  fi
  [ ! -f scripts/rules.py ] || python3 scripts/rules.py check >/dev/null 2>&1 || stale+=("channel/CURRENT_RULES.md")
  if [ -f scripts/state.py ] && ! out=$(python3 scripts/state.py check 2>/dev/null); then
    while IFS= read -r p; do [[ " ${stale[*]} " == *" $p "* ]] || stale+=("$p"); done < <(sed -n 's/^  - \([^ ]*\).*/\1/p' <<<"$out")
  fi
  if [ ${#stale[@]} -gt 0 ]; then echo "ship: prepare (dry run): would rebuild: $(printf '%s; ' "${stale[@]}")a real ship rebuilds these itself."
  else echo "ship: prepare (dry run): nothing to rebuild"; fi
}
if [ $PREP = 1 ]; then
  clean_tree || die "uncommitted changes to tracked files. Commit them first: the generated pages are built from committed work (git status)."
  prepare
  exit 0
fi
if [ $PREFLIGHT = 0 ]; then
  trap on_exit EXIT
  trap '[ $PR_OPEN = 0 ] || KEEP=1; exit 130' INT TERM HUP
  [ "$(state_get AUTO)" != 1 ] || other_run_owns || ARMED=$(state_get PR)       # left on by a run that was cut off: any stop from here switches it off
fi
clean_tree || soft "uncommitted changes to tracked files. Commit them first (git status)."

# --- one ship at a time, repo-wide (every worktree of this clone). The lock is released when this run ends, except when it is cut off or times
# out with a pull request open: then the branch keeps its turn for --resume. ---
# A --resume of a ship that is already merged only watches main's run: it takes no turn (22 Dec 2026).
MERGED_RESUME=0
if [ $RESUME = 1 ] && grep -q '^MSHA=.' "$STATE" 2>/dev/null && [ "$(sed -n 's/^PHASE=//p' "$STATE" | tail -n 1)" = merged ]; then MERGED_RESUME=1; fi
if [ $PREFLIGHT = 0 ] && [ $MERGED_RESUME = 0 ] && [ -f scripts/agents.py ]; then
  python3 scripts/agents.py ship-acquire "$BRANCH" $$ || die "no turn in the ship queue (above). Nothing was run."
  LOCKED=1
elif [ $PREFLIGHT = 0 ] && [ ! -f scripts/agents.py ]; then echo "ship: scripts/agents.py is not in this copy: NO ship lock and NO review check"; fi

# Finished sessions that are already on main move to sessions/archive/ with this ship (22 Dec 2026: the bot that pushed this to main itself
# would be refused by branch protection). Never this branch's own session, never main's; only a session whose copy on main says it is done.
if [ $PREFLIGHT = 0 ] && [ $RESUME = 0 ] && [ -z "$TRAIN" ] && [ -d sessions/active ] && clean_tree; then
  gitnet fetch -q origin main 2>/dev/null || true
  ARCHIVED=""
  for f in sessions/active/*.md; do
    s=$(basename "$f" .md)
    [ -f "$f" ] && [ "$s" != "$SLUG" ] && [ "$s" != main ] || continue
    grep -qiE '^Status:[[:space:]]*done' "$f" && git show "origin/main:$f" 2>/dev/null | grep -qiE '^Status:[[:space:]]*done' || continue
    mkdir -p sessions/archive
    for g in "$f" "sessions/active/$s.state.json"; do
      [ ! -f "$g" ] || git mv "$g" "sessions/archive/$(TZ=America/New_York date +%F)-$(basename "$g")" || die "could not archive $g"
    done
    ARCHIVED="$ARCHIVED $s"
  done
  if [ -n "$ARCHIVED" ]; then
    git commit -qm "archive finished session(s):$ARCHIVED" || die "could not commit the archived session(s):$ARCHIVED (git status)"
    echo "ship: archived finished session(s):$ARCHIVED"
    head_now
  fi
fi

if [ $PREFLIGHT = 0 ] && [ $RESUME = 0 ] && [ -z "$TRAIN" ] && clean_tree; then prepare; fi
[ $PREFLIGHT = 0 ] || prepare_dry

if [ $MERGED_RESUME = 0 ] && ! gitnet fetch -q origin main 2>/dev/null; then
  why="git fetch origin main failed, so the review, the debts and the checks cannot be judged against main as it is now"
  [ -z "$AFTER" ] || why="--review-after needs main as it is now (the record of reviews owed). $why"
  if [ $PREFLIGHT = 1 ]; then soft "$why"; else [ $RESUME = 0 ] || KEEP=1; die "$why. Nothing was pushed or merged. Run it again."; fi
fi
git show-ref --verify -q refs/remotes/origin/main; has=$?
case $has in 0) BASE=$(git merge-base HEAD refs/remotes/origin/main) || BASE="" ;; 1) BASE=$(git merge-base HEAD main) || BASE="" ;; *) die "git cannot say whether there is an origin/main" ;; esac
[ -n "$BASE" ] || die "cannot find where this branch left main (no origin/main here and it could not be fetched). Check: git fetch origin main"

# A verdict is its words, not only an exit status of 0: a checker that ends quietly has checked nothing (sweep of 24 Dec 2026).
review_ok() { [[ "$1" == *"ship: review record ok"* || "$1" == *"NO REVIEW CHECK"* ]]; }
owed_ok() { OD=$(python3 scripts/review_after.py overdue 2>&1) && [[ "$OD" == *"review-after: nothing overdue"* ]] || { OD=${OD:-"review_after.py overdue gave no answer"}; return 1; }; }
after_ok() { RV=$(python3 scripts/review_after.py check --base origin/main 2>&1) && [[ "$RV" == *"review-after: allowed"* ]] || { RV=${RV:-"review_after.py check gave no answer"}; return 1; }; }
# --- the checks themselves: a branch could change the check so that it always passes ---
changed_checks() {
  local f out
  # any workflow: a job named "test" in any of them satisfies main's required check
  out=$(git diff --name-only "$BASE" HEAD -- .github/workflows/ 2>/dev/null | sed 's/^/ /' | tr -d '\n') || out=" .github/workflows/(could-not-be-read)"
  # the second line (21 Dec 2026, PILOT_LESSONS 224): a guard cannot be edited and then judge itself unseen
  for f in scripts/repo_ci.sh tests/check_repo.py tests/tree_guard.py ops/kept_branches.txt scripts/agents.py .githooks/pre-commit \
           scripts/ship.sh scripts/fix_rounds.py scripts/failfirst.py scripts/evidence_lint.py scripts/tempcap.py pipeline/render/engine/heavylock.py scripts/ids.py ops/fix_areas.yaml \
           pipeline/render/engine/diskcheck.py scripts/approve.py tests/temp_caps.txt tests/evidence_baseline.txt tests/slow_tests.txt \
           .githooks/pre-push .githooks/secret-patterns.txt .githooks/secret_patterns.sh .githooks/secret_patterns.py .githooks/gen_gitleaks.py .gitleaks.toml scripts/scan_merges.sh .githooks/verify_merges.sh scripts/ship_state.jq scripts/merge_main.py scripts/merge_main.sh scripts/ship_train.sh scripts/review_after.py scripts/adapter.py ops/review_after_allow.yaml .gitleaksignore scripts/pm.py tests/test_append_only.py; do
    git diff --quiet "$BASE" HEAD -- "$f" 2>/dev/null || out="$out $f"
  done
  git diff --quiet "$BASE" HEAD -- scripts/ci_shards.py 2>/dev/null || out="$out scripts/ci_shards.py"    # it decides which tests each CI job runs
  local old new
  yml_lines() { awk '/^(test|ci_setup):/{p=1;print;next} /^[^ \t#]/{p=0} p'; }
  old=$(git show "$BASE:.agent-team.yaml" 2>/dev/null | yml_lines); new=$( [ -f .agent-team.yaml ] && yml_lines < .agent-team.yaml )
  [ "$old" = "$new" ] || out="$out .agent-team.yaml(test/ci_setup)"
  echo "$out"
}
CHK=$(changed_checks)
if [ -n "${CHK// /}" ]; then
  [ $REASON_SET = 1 ] || [ ! -f "$REASONF" ] || { REASON=$(cat "$REASONF"); REASON_SET=1; }
  echo "ship: !!! THIS BRANCH CHANGES THE CHECKS THAT JUDGE IT !!!" >&2
  for f in $CHK; do echo "ship:     $f" >&2; done
  echo "ship: the green run on GitHub comes from the branch's own copy of these files, so it proves nothing about them." >&2
  [ $REASON_SET = 1 ] || soft "say why, and have Albert or a fresh reviewer read the diff of those files: add  --checks-changed \"<reason>\"  (the reason goes into the pull request text)."
  [ $PREFLIGHT = 1 ] || printf '%s' "$REASON" > "$REASONF"      # a preflight writes nothing
fi

# --- state kept between runs (inside .git) ---
# wait_run SHA EVENT -> 0 green, 1 red, 2 timeout, 3 main turned red while GitHub holds the merge, 4 the armed PR merged or its head left SHA (PR_HEAD),
# 5 the pull request run of SHA was cancelled (two polls in a row, so a run being replaced is not read as one). A missing run (or a missing run for EVENT) keeps waiting; it never passes.
# 6 the pull request cannot be merged (a conflict with main: GitHub runs nothing for it, so waiting is pointless; 23 Dec 2026: a ship waited 30 minutes on one).
# A red run whose failed jobs all broke in their SETUP (apt or pip on a slow mirror), before any test, is re-run once by itself (23 Dec 2026).
setup_only_failure() {  # setup_only_failure RUN_ID -> 0 when every failed job (the gate job "test" aside) failed before its first test
  local jobs id step log n=0
  jobs=$(ghx api "repos/$REPO/actions/runs/$1/jobs?per_page=100" 2>/dev/null) || return 1
  while IFS=$'\t' read -r id step; do
    [ -n "$id" ] || continue
    n=$((n + 1))
    case "$step" in "Set up "*|"Run actions/checkout"*|"Run sudo apt-get"*) continue ;; esac
    log=$(ghx api "repos/$REPO/actions/jobs/$id/logs" 2>/dev/null) || return 1
    grep -q 'repo_ci: setup' <<<"$log" && ! grep -q 'repo_ci: python3 ' <<<"$log" || return 1      # repo_ci.sh prints the test line only after setup
  done < <(jq -r --arg g "$REQUIRED" '.jobs[]? | select(.name != $g and (.conclusion == "failure" or .conclusion == "timed_out" or .conclusion == "cancelled"))
             | [.id, ([.steps[]? | select(.conclusion == "failure" or .conclusion == "timed_out" or .conclusion == "cancelled") | .name][0] // "?")] | @tsv' <<<"$jobs" 2>/dev/null)
  [ $n -gt 0 ]
}
WAIT_LAST=""
wait_run() {
  local sha="$1" ev="$2" end=$(( $(date +%s) + TIMEOUT )) json v rid rstat lastp=0 now j canc=0 att
  while :; do
    j=""; [ "$ev" != pull_request ] || [ -z "$PRNUM" ] || j=$(pr_json "$PRNUM")      # one read a poll, for both questions below
    ! jq -e '.merged != true and (.mergeable == false or .mergeable_state == "dirty")' >/dev/null 2>&1 <<<"${j:-null}" || return 6
    if [ -n "$ARMED" ] && [ "$ev" = pull_request ]; then      # a push that beat the guard moves the head, cancels SHA's run, and GitHub merges the new one on green
      PR_MSHA=""; PR_HEAD=$(jq -r '.head.sha // empty' <<<"$j" 2>/dev/null)
      [ -z "$PR_HEAD" ] || [ "$PR_HEAD" = "$sha" ] || return 4
      PR_MSHA=$(jq -r 'if .merged == true then .merge_commit_sha // empty else empty end' <<<"$j" 2>/dev/null); [ -z "$PR_MSHA" ] || return 4
    fi
    if [ -n "$ARMED" ] && [ -z "$FIXMAIN" ]; then      # GitHub merges by itself, so main is watched here, not only before arming
      WAIT_MAIN=$(main_state); case "$WAIT_MAIN" in red*) return 3 ;; esac
    fi
    json=$(ghx api "repos/$REPO/actions/runs?head_sha=$sha&per_page=100" 2>/dev/null) || json=""
    read -r v rid rstat <<<"$(jq -r --arg n "$CHECK_NAME" --arg ev "$ev" -f scripts/ship_state.jq <<<"$json" 2>/dev/null)" || v="unreadable"
    [ -n "$v" ] || v="unreadable"
    if [ "$v" = red ] && [ -n "$rid" ]; then
      att=$(jq -r --arg id "$rid" '[.workflow_runs[]? | select((.id | tostring) == $id) | .run_attempt // 1][0] // 1' <<<"$json" 2>/dev/null); att=${att:-1}
      if [ "$rid" = "$RERUN_RID" ] && [ "$att" -le "$RERUN_ATT" ]; then v="pending"      # GitHub has not started the second try yet
      elif [[ "$RERAN" != *" $ev "* ]] && [ "$att" -le 1 ] && setup_only_failure "$rid"; then      # once per run, also across --resume
        RERAN="$RERAN$ev "
        if ghx run rerun "$rid" --repo "$REPO" --failed >/dev/null 2>&1; then
          loud "run $rid failed only in its setup step (no test had started): the failed job(s) are being re-run, once"
          RERUN_RID="$rid"; RERUN_ATT="$att"; end=$(( $(date +%s) + TIMEOUT )); v="pending"
        else loud "run $rid failed only in its setup step, but it could not be re-run from here (gh run rerun $rid --failed)"; fi
      fi
    fi
    case "$v" in
      green) return 0 ;;
      red) return 1 ;;
      cancelled) [ "$ev" != pull_request ] || { canc=$((canc + 1)); [ $canc -lt 2 ] || return 5; } ;;
      *) canc=0 ;;
    esac
    now=$(date +%s)
    [ "$now" -lt "$end" ] || { WAIT_LAST="$v"; return 2; }
    [ $((now - lastp)) -ge 60 ] && { echo "ship: still waiting (run state: $v; run ${rid:-none} ${rstat:-})"; lastp=$now; }
    sleep "$POLL"
  done
}
red_hint() { echo "ship: STOPPED: $CHECK_NAME is RED for $1. See which step: bash scripts/ci_status.sh $REPO $BRANCH 3" >&2; }
mins() { echo $(( (TIMEOUT + 59) / 60 )); }
# main_state -> "green" | "red <run id> <sha>" | "unreadable". Judged on the newest FINISHED run of a push to main; a newer one still going does not count.
main_state() {
  local json out
  json=$(ghx api "repos/$REPO/actions/runs?branch=main&event=push&per_page=50" 2>/dev/null) || json=""
  out=$(jq -r --arg n "$CHECK_NAME" 'if (.workflow_runs | type) != "array" then "unreadable" else
      ([.workflow_runs[] | select(.name == $n and .status == "completed" and .conclusion != "cancelled")] | max_by(.id)) as $r
      | if $r == null or $r.conclusion == "success" then "green" else "red \($r.id) \($r.head_sha // "unknown-commit")" end end' <<<"$json" 2>/dev/null) || out=""
  echo "${out:-unreadable}"
}
red_main_text() { echo "main is RED (its last finished $CHECK_NAME run: $1). Look: bash scripts/ci_status.sh $REPO main 3 . If THIS ship is the repair, add  --fix-red-main \"<why>\""; }
# auto_ready: true only when GitHub will HOLD the merge until the required job is green. Auto-merge allowed without that protection would
# merge at once, on red, so both are read; anything unreadable means "no" and the ship merges itself.
auto_ready() {
  [ "$(ghx api "repos/$REPO" 2>/dev/null | jq -r '.allow_auto_merge' 2>/dev/null)" = true ] || return 1
  ghx api "repos/$REPO/branches/main" 2>/dev/null | jq_true --arg c "$REQUIRED" '.protection.required_status_checks | ((.contexts // []) + [.checks[]?.context]) | index($c) != null' && return 0
  ghx api "repos/$REPO/rules/branches/main" 2>/dev/null | jq_true --arg c "$REQUIRED" '[.[]? | select(.type == "required_status_checks") | .parameters.required_status_checks[]?.context] | index($c) != null'
}
# The ship queue is given up as soon as the merge is in: main's run is watched without holding everyone else up.
release_turn() { [ ! -f scripts/agents.py ] || python3 scripts/agents.py ship-release "$BRANCH" $$; PR_OPEN=0; KEEP=0; }

wait_main() {  # wait_main MSHA PR
  local MSHA="$1" PR="$2" rc
  echo "ship: waiting for main's run on $MSHA"
  wait_run "$MSHA" push; rc=$?
  [ $rc = 0 ] || verdict merged      # the code IS on main: a train must not report it as not shipped
  [ $rc = 1 ] && { echo "MAIN RED at $MSHA: PR $PR is merged but main is red, and the next ship is blocked until it is green. Fix it now: bash scripts/ci_status.sh $REPO main 3" >&2; exit 1; }
  [ $rc = 2 ] && die "PR $PR merged at $MSHA but main's run did not finish in $(mins) min (last state: $WAIT_LAST). The ship queue is free; a red main blocks the next ship. Carry on waiting:  $RESUME_CMD"
  state_set PHASE done
  echo "SHIPPED: PR $PR merged, main green at $MSHA"; exit 0
}
merged_now() {  # merged_now PR MSHA: record it, free the queue, watch main
  state_set PHASE merged; state_set MSHA "$2"; state_set AUTO 0; ARMED=""
  echo "ship: merged as $2"
  release_turn
  echo "ship: the ship queue is free; watching main's run"
  wait_main "$2" "$1"
}
main_gate() {  # main_gate: stop here unless main may be merged onto
  local MS; MS=$(main_state)      # main may have turned red since this ship started
  case "$MS" in
    green) ;;
    red*) [ -n "$FIXMAIN" ] || die "not merged: $(red_main_text "${MS#red }")" ;;
    *) KEEP=1; die "not merged: main's latest run could not be read from GitHub. To try again:  $RESUME_CMD" ;;
  esac
}
holds_turn() { [ ! -f scripts/agents.py ] || python3 scripts/agents.py ship-holds "$BRANCH" $$; }
dirty_text() { echo "PR $1 has a merge conflict with main, so GitHub will not run its check. merge main: bash scripts/merge_main.sh , then ship again."; }
merge_and_wait() {  # merge_and_wait PR SHA
  local PR="$1" SHA="$2" rc RESP MSHA mg AUTO=0 end head j
  mg=$(pr_json "$PR" | jq -r 'if .mergeable == false then "false" else "ok" end' 2>/dev/null || true)
  [ "$mg" != "false" ] || die "$(dirty_text "$PR")"
  [ "$(pr_json "$PR" | jq -r '.mergeable_state // ""' 2>/dev/null)" != dirty ] || die "$(dirty_text "$PR")"
  PRNUM="$PR"
  AS=0; pr_armed "$PR" || AS=$?
  [ $AS != 2 ] || arm_record "$PR"      # unreadable: treated as possibly on, so any stop switches it off
  if [ $AS = 0 ]; then
    if [ $MERGE = 1 ]; then AUTO=1; arm_record "$PR"; else arm_record "$PR"; disarm "$PR" || die "--no-merge, but auto-merge of PR $PR is still on (above)."; fi
  elif [ $MERGE = 1 ] && auto_ready; then
    main_gate
    holds_turn || die "not merged: this run no longer holds the ship queue (above)."
    arm_record "$PR"
    if ghx pr merge "$PR" --repo "$REPO" --auto --merge --match-head-commit "$SHA" >/dev/null 2>&1; then AUTO=1
    else
      disarm "$PR" >/dev/null || die "GitHub did not say whether auto-merge of PR $PR is on (above). To carry on:  $RESUME_CMD"
      echo "ship: auto-merge could not be switched on for PR $PR; this run waits and merges itself"
    fi
  fi
  [ $AUTO = 0 ] || echo "ship: auto-merge is on: GitHub merges PR $PR when $REQUIRED is green. Any stop without a merge switches it off; pushes to $BRANCH are refused while it is on."
  if [ $AUTO = 1 ]; then      # a push whose guard read AUTO=0 just before arming may have landed
    head=$(pr_json "$PR" | jq -r '.head.sha // empty' 2>/dev/null)
    [ -z "$head" ] || [ "$head" = "$SHA" ] || die "PR $PR is at $head, not the checked commit $SHA: a push landed while auto-merge was switched on. Review the new commit and ship again."
  fi
  echo "ship: waiting for $CHECK_NAME on $SHA (up to $(mins) min)"
  wait_run "$SHA" pull_request; rc=$?
  [ $rc = 1 ] && { red_hint "$SHA"; verdict red; exit 1; }
  [ $rc = 6 ] && die "$(dirty_text "$PR")"
  if [ $rc = 3 ]; then
    MSHA=$(merged_sha "$PR" "$SHA"); [ -z "$MSHA" ] || merged_now "$PR" "$MSHA"
    die "not merged: $(red_main_text "${WAIT_MAIN#red }")"
  fi
  if [ $rc = 4 ]; then
    [ -z "$PR_MSHA" ] || [ "$PR_HEAD" != "$SHA" ] || merged_now "$PR" "$PR_MSHA"      # the same reading that showed it
    die "PR $PR left the checked commit $SHA while GitHub held the merge (head now ${PR_HEAD:-unknown}): a push landed after arming. Review the new commit and ship again; if it is already merged, check what went in."
  fi
  if [ $rc = 5 ]; then
    head=$(pr_json "$PR" | jq -r '.head.sha // empty' 2>/dev/null)
    [ -z "$head" ] || [ "$head" = "$SHA" ] || die "PR $PR moved to $head and the run for the checked commit $SHA was cancelled. Not merged by this ship. Review the new commit and ship again."
    MSHA=$(merged_sha "$PR" "$SHA"); [ -z "$MSHA" ] || merged_now "$PR" "$MSHA"
    KEEP=1; die "the $CHECK_NAME run for $SHA was CANCELLED (neither green nor red). Not merged. Start it again on the Actions tab (Re-run), then:  $RESUME_CMD"
  fi
  [ $rc != 2 ] || KEEP=1
  [ $rc = 2 ] && die "no finished $CHECK_NAME run for $SHA after $(mins) min (last state: $WAIT_LAST). Not merged. Look at the Actions tab; to carry on waiting:  $RESUME_CMD"
  echo "ship: green for $SHA"
  state_set PHASE green
  if [ $MERGE = 0 ]; then echo "SHIPPED (not merged, --no-merge): PR $PR green at $SHA"; exit 0; fi
  if [ $AUTO = 1 ]; then
    end=$(( $(date +%s) + TIMEOUT ))
    while :; do
      j=$(pr_json "$PR")      # one reading, so a merge that lands between two cannot look like "switched off"
      MSHA=$(jq -r --arg s "$SHA" 'if .merged == true and .head.sha == $s then .merge_commit_sha // empty else empty end' <<<"$j" 2>/dev/null); [ -z "$MSHA" ] || merged_now "$PR" "$MSHA"
      head=$(jq -r '.head.sha // empty' <<<"$j" 2>/dev/null)
      [ -z "$head" ] || [ "$head" = "$SHA" ] || die "PR $PR moved to $head while GitHub was to merge $SHA. If it is already merged, check what went in."
      ! jq -e 'has("auto_merge") and .auto_merge == null and .merged != true' >/dev/null 2>&1 <<<"$j" || die "auto-merge of PR $PR was switched off by someone else. To carry on:  $RESUME_CMD"
      main_gate
      holds_turn || die "not merged: this run no longer holds the ship queue (above)."
      [ "$(date +%s)" -lt "$end" ] || { KEEP=1; die "PR $PR is green but GitHub has not merged it after $(mins) min (look at the PR page). To carry on:  $RESUME_CMD"; }
      sleep "$POLL"
    done
  fi
  main_gate
  holds_turn || die "not merged: this run no longer holds the ship queue (above)."
  if RESP=$(ghx api -X PUT "repos/$REPO/pulls/$PR/merge" -f merge_method=merge -f sha="$SHA" 2>&1); then
    MSHA=$(jq -r '.sha // empty' <<<"$RESP" 2>/dev/null)
    [ -n "$MSHA" ] || die "merge answered with no commit sha: $(echo "$RESP" | head -c 300). Check PR $PR by hand."
  else
    MSHA=$(merged_sha "$PR" "$SHA")      # someone (auto-merge, a click) merged this very commit first
    [ -n "$MSHA" ] || die "GitHub refused the merge of PR $PR: $(echo "$RESP" | head -c 300). To try again:  $RESUME_CMD"
  fi
  merged_now "$PR" "$MSHA"
}

# --- --resume: no local tests; re-read the exact commit and carry on waiting and merging ---
# what an earlier run recorded speaks only for the commit it recorded
record_is_head() {
  local was at; was=$(state_get SHA); at=$(git rev-parse --verify 'HEAD^{commit}') || die "git cannot say which commit this folder is at"
  [ -n "$was" ] || die "PR $(state_get PR) is recorded as merged, but not at which commit, so it cannot be told whether this folder has shipped. Look at the PR page, or ship: bash scripts/ship.sh \"<title>\""
  [ "$at" != "$was" ] || return 0
  # moved on, but holding nothing main lacks (main merged or pulled after the ship): there is nothing to ship, so only main's run is left to watch
  gitnet fetch -q origin main 2>/dev/null && git merge-base --is-ancestor "$at" refs/remotes/origin/main && return 0
  die "PR $(state_get PR) was merged at $was, but this folder is at $at, which has NOT shipped by that record. Ship it: bash scripts/ship.sh \"<title>\""
}
if [ $RESUME = 1 ]; then
  if [ "$(state_get PHASE)" = merged ] && [ -n "$(state_get MSHA)" ]; then record_is_head; fi
  PR_OPEN=1; [ ! -f scripts/agents.py ] || python3 scripts/agents.py ship-phase "$BRANCH" "$(state_get PHASE | grep . || echo pushed)"
  if [ "$(state_get PHASE)" = merged ] && [ -n "$(state_get MSHA)" ]; then
    echo "ship: resuming: PR $(state_get PR) was merged; waiting for main's run"; wait_main "$(state_get MSHA)" "$(state_get PR)"
  fi
  found=$(find_pr) || { KEEP=1; die "GitHub could not be read, so it is not known what there is to resume. To try again:  $RESUME_CMD"; }
  if [ -z "$found" ] && [ -n "$(state_get PR)" ] && [ -n "$(state_get SHA)" ]; then     # GitHub may have merged it while no ship was running
    MSHA=$(merged_sha "$(state_get PR)" "$(state_get SHA)") || { KEEP=1; die "GitHub could not be read, so whether PR $(state_get PR) was merged is not known. To try again:  $RESUME_CMD"; }
    [ -z "$MSHA" ] || { record_is_head; merged_now "$(state_get PR)" "$MSHA"; }
  fi
  [ -n "$found" ] || die "no open pull request from $BRANCH into main, and nothing recorded as merged. Nothing to resume: run  bash scripts/ship.sh \"<title>\""
  PR=${found% *}; PSHA=${found#* }
  AS=0; pr_armed "$PR" || AS=$?
  [ $AS = 1 ] || { [ "$(state_get PR)" = "$PR" ] || state_set SHA "$PSHA"; arm_record "$PR"; }      # any stop below switches it off
  LOCAL=$(git rev-parse HEAD)
  [ "$LOCAL" = "$PSHA" ] || die "this folder is at $LOCAL but PR $PR is at $PSHA. Push or pull so they match (the check must be for the exact commit), or run a full ship.sh."
  MSG=$(git log -1 --format=%B "$PSHA" --) && [ -n "$MSG" ] || die "git cannot read the message of $PSHA"
  ! skip_marked "$MSG" || die "PR $PR is at $PSHA, whose message carries a skip mark: GitHub starts no run for it, so waiting is pointless. Ship it instead (it adds the commit that starts the run):  bash scripts/ship.sh \"<title>\""
  RARGS=("$BRANCH"); [ $NOREVIEW_SET = 0 ] || RARGS+=(--no-review-check "$NOREVIEW")
  if [ -f scripts/review_after.py ]; then owed_ok || die "not merged: $OD"; fi
  if [ "$(state_get REVIEWAFTER)" = "$PSHA" ]; then
    after_ok || die "not merged: $RV"      # debts may have appeared since the first run
    loud "review-after ship: no review yet; it is recorded as owed in ops/review_debt.csv"
  else
    [ ! -f "$(state_get TRAIN)" ] || RARGS=("$BRANCH" --train "$(state_get TRAIN)")
    if [ -f scripts/agents.py ]; then
      RV=$(python3 scripts/agents.py ship-review "${RARGS[@]}" 2>&1) && review_ok "$RV" || die "not merged: no fresh review. $RV"
      echo "$RV"
    fi
  fi
  [ "$(git rev-parse HEAD)" = "$PSHA" ] || die "HEAD moved while resuming: not merged."
  state_set PR "$PR"; state_set SHA "$PSHA"      # this is now the checked commit (it may be newer than the cut-off run's)
  echo "ship: resuming PR $PR at $PSHA (no local tests are run again)"
  merge_and_wait "$PR" "$PSHA"
fi

# --- the local check, ONCE ---
step_clean() {  # step_clean <what ran> <command>: nothing run here may write a tracked file (contract C9)
  local ch; ch=$(git status --porcelain --untracked-files=no) || ch="(git status failed, so it cannot be told)"
  [ -z "$ch" ] || soft "$1 changed tracked file(s):$(echo "$ch" | sed 's/^/ /' | tr '\n' ' ')  See it: git diff -- <file>. A check must not write a tracked file: if the change is real work, commit it and ship again; if not, the step that wrote it is wrong (re-run it by hand: $2)."
}
# --- the FAST steps (20 Dec 2026, PILOT_LESSONS 171-172): disk, retro, state, handoff, lessons, rules, dependencies. Under 2 minutes. Four full ships
# (about 25 minutes each, when the ship still ran the tests itself) stopped at the very end on a missing retro, a next-step line, the lesson cards and a lessons index that differed between machines.
# Every failure is collected and listed together; none of them lets the later steps start.
COLLECT=1
MINGB="${SHIP_MIN_FREE_GB:-6}"; [ "$MINGB" = 6 ] || loud "SHIP_MIN_FREE_GB=$MINGB: the disk preflight limit is changed"
FREEGB=$(df -Pk . | awk 'NR==2{printf "%.1f", $4/1048576}')
[ -z "${SHIP_FAKE_FREE_GB:-}" ] || { FREEGB="$SHIP_FAKE_FREE_GB"; loud "SHIP_FAKE_FREE_GB=$FREEGB: the free disk space is faked (a test hook)"; }
if awk -v f="$FREEGB" -v m="$MINGB" 'BEGIN{exit !(f+0 < m+0)}'; then
  echo "ship: STOPPED AT ONCE: only $FREEGB GB free (need $MINGB GB; the clone-based tests need room for --local clones). Nothing was run." >&2
  echo "ship:   free space, as a DRY RUN first (deletes nothing):  python3 scripts/media_prune.py clean" >&2
  [ ! -f scripts/media_prune.py ] || timeout 90 python3 scripts/media_prune.py clean 2>&1 | tail -n 4 | sed 's/^/ship:     /' >&2
  echo "ship:   the biggest folders under WORK and /tmp:" >&2
  python3 - <<'PY' 2>&1 | sed 's/^/ship:   /' >&2
import sys; sys.path.insert(0, 'pipeline/render/engine')
try:
    import diskcheck; print(diskcheck.report() or '(nothing found)')
except Exception as e: print('(diskcheck not available: ' + str(e)[:80] + ')')
PY
  exit 1
fi
echo "ship: disk ok ($FREEGB GB free)"
# A fresh review of the code as it is now (21 Dec 2026). The one that judges is scripts/agents.py (ship-review).
if [ -n "$AFTER" ]; then
  if after_ok; then loud "REVIEW AFTER THE MERGE: $AFTER"
  else soft "$RV"; fi
elif [ -f scripts/agents.py ]; then
  RARGS=("$BRANCH"); [ $NOREVIEW_SET = 0 ] || [ $PREFLIGHT = 1 ] || RARGS+=(--no-review-check "$NOREVIEW")
  [ -z "$TRAIN" ] || RARGS+=(--train "$TRAIN")
  if ! { RV=$(python3 scripts/agents.py ship-review "${RARGS[@]}" 2>&1) && review_ok "$RV"; }; then
    RV=${RV:-"agents.py ship-review gave no answer: no review is taken as recorded"}
    if [ $PREFLIGHT = 1 ]; then echo "ship: NOTE (a real ship will refuse): $RV"; else soft "$RV"; fi
  else echo "$RV"; fi
fi
# A review owed for more than 24 hours stops every ship (not this code's fault: no verdict for a train).
if [ -f scripts/review_after.py ] && ! owed_ok; then NOTCODE=1; soft "$OD"; fi
# A red main blocks the next ship at its start (22 Dec 2026: no ship waits in the queue for the previous one's run on main any more).
MS=$(main_state); MAINNOTE=""
case "$MS" in
  green) echo "ship: main's last finished run is green" ;;
  red*) if [ -n "$FIXMAIN" ]; then loud "main is red and this ship is declared its repair: $FIXMAIN"; else NOTCODE=1; soft "$(red_main_text "${MS#red }")"; fi ;;
  *) MAINNOTE=" (main's run on GitHub could NOT be read)"; loud "main's latest run could not be read; it is checked again before the merge" ;;
esac
# The retro fingerprint FIRST (17 Dec 2026): it costs a second and is the failure that ended three ships after the 2-minute tests. The same rule as session.sh end:
# the newest retro line of this branch carries the fingerprint of the work as it is now, or nothing changed since the session started.
[ -z "$TRAIN" ] || loud "a train: no session, retro, state or handoff check of its own (each branch in it passed its review); GitHub runs every test"
if [ -z "$TRAIN" ] && [ -f scripts/fingerprint.sh ] && [ -f .claude/hooks/lib.sh ] && [ -d learning/retros ] && [ "${SHIP_NO_RETRO_CHECK:-0}" != 1 ] && [ -f "learning/retros/$SLUG.jsonl" ]; then
  FPNOW=$(bash scripts/fingerprint.sh "$PWD" 2>/dev/null)
  FPSTART=$( ( source .claude/hooks/lib.sh; cat "$(marker_file)" 2>/dev/null ) || echo unknown)
  FPRETRO=$(tail -n 1 "learning/retros/$SLUG.jsonl" 2>/dev/null | python3 -c "import sys,json
try: print(json.loads(sys.stdin.read()).get('fingerprint',''))
except Exception: print('')" 2>/dev/null)
  [ -z "$FPRETRO" ] || ! grep -qxF "$FPRETRO $FPNOW" "learning/carried/$SLUG.txt" 2>/dev/null || FPRETRO="$FPNOW"      # carried over a merge of main (scripts/merge_main.sh)
  { [ -n "$FPNOW" ] && { [ "$FPNOW" = "$FPRETRO" ] || [ "$FPNOW" = "$FPSTART" ]; }; } || soft "the newest retro (learning/retros/$SLUG.jsonl) was written for different work than the repo holds now (retro fingerprint ${FPRETRO:-none}, now $FPNOW). Write the retro again for the work as it is:  python3 scripts/retro.py --task \"<what you did>\" --outcome success|partial|fail --went-well \"...\"  then commit it."
fi
if [ -n "$TRAIN" ]; then :
elif [ -f scripts/state.py ]; then
  python3 scripts/state.py check >/dev/null 2>&1 || soft "state is stale: run python3 scripts/state.py write, commit, then ship again (or: bash scripts/ship.sh --prepare)."
else echo "ship: scripts/state.py is not in this copy: the state check was NOT run"; fi
# The retro belongs to the work, so it goes in BEFORE the merge. A retro on this branch = a retro line added on this branch with real
# content (task and outcome filled in), in a new retro file, in learning/retros/<branch>.jsonl, or naming this branch.
if [ -z "$TRAIN" ] && [ -d learning/retros ] && [ "${SHIP_NO_RETRO_CHECK:-0}" != 1 ]; then
  OK=$(BASE="$BASE" BRANCH="$BRANCH" SLUG="$SLUG" python3 - <<'PY'
import json, os, subprocess
base, branch, slug = os.environ["BASE"], os.environ["BRANCH"], os.environ["SLUG"]
g = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True).stdout
new_files = set(g("diff", "--name-only", "--diff-filter=A", base, "HEAD", "--", "learning/retros").split())
for f in g("diff", "--name-only", "--diff-filter=AM", base, "HEAD", "--", "learning/retros").split():
    if not f.endswith(".jsonl"): continue
    for line in g("diff", "-U0", base, "HEAD", "--", f).splitlines():
        if not line.startswith("+") or line.startswith("+++"): continue
        try: r = json.loads(line[1:])
        except ValueError: continue
        if not isinstance(r, dict) or not str(r.get("task", "")).strip() or not str(r.get("outcome", "")).strip(): continue
        if f in new_files or f.endswith("/" + slug + ".jsonl") or r.get("branch") == branch: print("yes"); raise SystemExit
PY
)
  [ "$OK" = yes ] || soft "no retro on this branch (a retro line with a task and an outcome, added on this branch). Write it, commit it, ship again:  python3 scripts/retro.py --task \"<what you did>\" --outcome success|partial|fail --went-well \"...\"  then  python3 scripts/learn.py"
elif [ "${SHIP_NO_RETRO_CHECK:-0}" = 1 ]; then loud "SHIP_NO_RETRO_CHECK=1: the retro check is skipped"; fi
if [ -z "$TRAIN" ] && [ -f scripts/handoff_check.py ]; then
  HCO=$(python3 scripts/handoff_check.py --before-push --skip state 2>&1) || soft "handoff check failed (python3 scripts/handoff_check.py --before-push): $(echo "$HCO" | grep -E '^ *FAIL' | head -n 6 | tr '\n' ' ' | cut -c1-600)"
fi
if [ -f scripts/evals.py ]; then
  python3 scripts/evals.py lessons --check >/dev/null 2>&1 || soft "the lessons index is stale or differs from a fresh build: python3 scripts/evals.py lessons --write, commit."
  python3 scripts/evals.py cards --check >/dev/null 2>&1 || soft "the lesson cards are stale: python3 scripts/evals.py cards --write, commit."
fi
if [ -f scripts/rules.py ]; then
  python3 scripts/rules.py lint >/dev/null 2>&1 || soft "rules lint failed (copied record text): python3 scripts/rules.py lint"
fi
if [ -f tests/test_machinery_deps.py ]; then
  python3 tests/test_machinery_deps.py >/dev/null 2>&1 || soft "the dependency guard failed: python3 tests/test_machinery_deps.py"
fi
if [ -f tests/check_repo.py ]; then   # 20 Dec 2026: dead doc paths and the other lints failed a long run at its end; --no-tests runs them in about a minute
  CRL=$(python3 tests/check_repo.py --no-tests 2>&1) || soft "the repo lints failed (python3 tests/check_repo.py --no-tests): $(echo "$CRL" | grep -vE '^(ok|tests run|took|  ok)' | grep -v 'NO TEST FILE' | head -n 6 | tr '\n' ' ' | cut -c1-600)"
fi
if [ -f .githooks/verify_merges.sh ] || git cat-file -e refs/remotes/origin/main:.githooks/verify_merges.sh 2>/dev/null; then   # the merges of this branch, judged by main's tool (24 Dec 2026)
  { VM=$(bash .githooks/verify_merges.sh "$BASE" HEAD 2>&1) && [[ "$VM" == *"merge_main: checked"* || "$VM" == *"NOT checked"* ]]; } || soft "the merge check (bash .githooks/verify_merges.sh $BASE HEAD): $(echo "$VM" | head -n 6 | tr '\n' ' ' | cut -c1-900)"
fi
if [ -f scripts/fix_rounds.py ]; then   # Q4 (21 Dec 2026, PILOT_LESSONS 220): failed fix rounds freeze a change until a reviewed redesign; the limit is LIMIT in scripts/fix_rounds.py
  FRO=$(python3 scripts/fix_rounds.py check --base "$BASE" 2>&1) || soft "the fix-rounds rule (python3 scripts/fix_rounds.py check --base $BASE): $(echo "$FRO" | head -n 4 | tr '\n' ' ' | cut -c1-900)"
fi
if [ -f scripts/failfirst.py ]; then   # Q3 (21 Dec 2026, PILOT_LESSONS 221): each "Fixes:" commit's test fails on the parent code and passes on HEAD
  FFO=$(python3 scripts/failfirst.py --base "$BASE" 2>&1) || soft "fail-first (python3 scripts/failfirst.py --base $BASE): $(echo "$FFO" | head -n 4 | tr '\n' ' ' | cut -c1-900)"
fi
if [ -f scripts/evidence_lint.py ]; then   # Q13 (21 Dec 2026, PILOT_LESSONS 222): a progress claim in a status file quotes its evidence
  EVL=$(python3 scripts/evidence_lint.py 2>&1) || soft "progress claims without evidence (python3 scripts/evidence_lint.py): $(echo "$EVL" | head -n 3 | tr '\n' ' ' | cut -c1-600)"
fi
if [ -f scripts/ids.py ]; then   # 21 Dec 2026, PILOT_LESSONS 224: rule, lesson and INBOX ids come from one allocator, so two branches never mint the same one
  [ $PREFLIGHT = 1 ] || timeout -k 10 "${SHIP_IDS_SECONDS:-300}" python3 scripts/ids.py sync >/dev/null 2>&1 || loud "the id claims could not be fetched from origin: checking the local claims only"
  IDO=$(python3 scripts/ids.py check --base "$BASE" 2>&1) || soft "id clash (python3 scripts/ids.py check --base $BASE): $(echo "$IDO" | head -n 4 | tr '\n' ' ' | cut -c1-600)"
  [ $PREFLIGHT = 1 ] || [ ${#FAILS[@]} -gt 0 ] || timeout -k 10 "${SHIP_IDS_SECONDS:-300}" python3 scripts/ids.py sync --push >/dev/null || { NOTCODE=1; soft "the id claims could not be pushed (python3 scripts/ids.py sync --push)"; }
fi
COLLECT=0
if [ ${#FAILS[@]} -gt 0 ] && { [ $FAST = 1 ] || [ $PREFLIGHT = 0 ]; }; then
  echo "FAST CHECKS FAILED: ${#FAILS[@]} failure(s); nothing was pushed:" >&2
  i=0; for f in "${FAILS[@]}"; do i=$((i + 1)); echo "  $i. $f" >&2; done
  verdict checks; exit 1
fi
if [ $FAST = 1 ]; then echo "FAST PREFLIGHT OK: every quick step passed$MAINNOTE; state.py and session end were not run (bash scripts/ship.sh --preflight, or ship)"; exit 0; fi

# No full suite here (22 Dec 2026: it took 23-31 minutes and GitHub runs the same tests on the same commit). The merge needs that run green.
TESTCMD="${SHIP_TEST_CMD:-}"
if [ -n "$TESTCMD" ]; then
  loud "SHIP_TEST_CMD is set: an extra local check runs: $TESTCMD"
  echo "ship: running the repo check once"
  bash -c "$TESTCMD" || soft "the repo check failed. Fix it (re-run: $TESTCMD)."
  step_clean "the repo check" "$TESTCMD"
else echo "ship: no local test suite; GitHub runs every test on the pushed commit and the merge waits for it"; fi
if [ -n "$TRAIN" ]; then :
elif [ -f scripts/state.py ]; then
  python3 scripts/state.py check || soft "state is stale: run python3 scripts/state.py write, commit, then ship again (or: bash scripts/ship.sh --prepare)."
  step_clean "state.py check" "python3 scripts/state.py check"
else echo "ship: scripts/state.py is not in this copy: the state check was NOT run"; fi

SESSION_CMD="${SHIP_SESSION_CMD:-}"
if [ -n "$TRAIN" ]; then SESSION_CMD=""
elif [ -n "$SESSION_CMD" ]; then loud "SHIP_SESSION_CMD is set: the end-of-session checks are replaced by: $SESSION_CMD"
elif [ -f scripts/session.sh ]; then SESSION_CMD="bash scripts/session.sh end"
else echo "ship: scripts/session.sh is not in this copy: the end-of-session checks were NOT run"; fi
if [ -n "$SESSION_CMD" ]; then
  SHIP_RUNNING=1 bash -c "$SESSION_CMD" || soft "the end-of-session checks failed (above). Fix what they list, commit, ship again: $SESSION_CMD"
  step_clean "the end-of-session checks" "$SESSION_CMD"
fi

if [ $PREFLIGHT = 1 ]; then
  if [ ${#FAILS[@]} -eq 0 ]; then echo "PREFLIGHT OK: every local step passed$MAINNOTE; nothing was pushed (run: bash scripts/ship.sh \"<title>\")"; exit 0; fi
  echo "PREFLIGHT FAILED: ${#FAILS[@]} failure(s); nothing was pushed:" >&2
  i=0; for f in "${FAILS[@]}"; do i=$((i + 1)); echo "  $i. $f" >&2; done
  verdict checks; exit 1
fi
same_head
if [ -n "$AFTER" ]; then      # the debt is committed with what it is owed for, so it reaches main with the change
  python3 scripts/review_after.py record "$HEAD0" "$AFTER" --base origin/main || die "the review debt could not be recorded: nothing was pushed"
  DEBT=$(git status --porcelain -- ops/review_debt.csv) || die "git status failed, so the review debt cannot be seen: nothing was pushed"
  if [ -n "$DEBT" ]; then
    git add -- ops/review_debt.csv && git commit -qm "review-after: review owed for $HEAD0" -- ops/review_debt.csv || die "the review debt could not be committed: nothing was pushed"
    head_now
  fi
fi
# GitHub starts no run for a head whose message carries a skip mark (scripts/merge_main.sh puts one), so the wait below would never end.
MSG=$(git log -1 --format=%B "$HEAD0" --) && [ -n "$MSG" ] || die "git cannot read the message of $HEAD0: nothing was pushed"
if skip_marked "$MSG"; then
  same_head
  git commit -q --allow-empty -m "ship: start GitHub's checks (the commit before this one carries a skip mark)" || die "could not add the commit that starts GitHub's run: nothing was pushed"
  head_now
  echo "ship: added an empty commit: GitHub starts no run for a commit marked to skip it"
fi
SHA="$HEAD0"
found=$(find_pr) || die "not pushed: GitHub could not be read, so whether a pull request of $BRANCH has auto-merge on is not known. Run it again."
OLD=${found% *}; [ -n "$OLD" ] || OLD="$ARMED"
if [ -n "$OLD" ] && { [ -n "$ARMED" ] || { AS=0; pr_armed "$OLD" || AS=$?; [ $AS != 1 ]; }; }; then
  ARMED="$OLD"; disarm "$OLD" || die "not pushed: auto-merge of PR $OLD is still on, so GitHub could merge the new commit before this ship's checks (above)."
fi
echo "ship: pushing $BRANCH ($SHA)"
AGENT_TEAM_PREPUSH_TESTED="$SHA" timeout --foreground -k 10 "${SHIP_PUSH_SECONDS:-900}" git push -q origin "$SHA:refs/heads/$BRANCH" || die "push failed. If a hook blocked it, read its message above (preflight again: bash scripts/ship.sh --preflight)."

BODY="$TITLE"; [ -n "$BODYFILE" ] && BODY=$(cat "$BODYFILE")
[ -z "${CHK// /}" ] || BODY="$BODY

CHECKS CHANGED by this branch:$CHK
Reason: $REASON"
[ $NOREVIEW_SET = 0 ] || BODY="$BODY

NO REVIEW CHECK for this ship. Reason: $NOREVIEW"
[ -z "$FIXMAIN" ] || BODY="$BODY

SHIPPED ONTO A RED MAIN as its repair. Reason: $FIXMAIN"
[ -z "$AFTER" ] || BODY="$BODY

REVIEW AFTER THE MERGE (ops/review_debt.csv). Self-check: $AFTER"
[ -z "$TRAIN" ] || BODY="$BODY

TRAIN of reviewed branches:
$(cat "$TRAIN")"
BODY="$BODY

Co-Authored-By: Claude <noreply@anthropic.com>"

found=$(find_pr) || die "the commit is pushed, but GitHub could not be read, so no pull request was opened. Ship again."
PR=${found% *}
if [ -z "$PR" ]; then
  RESP=$(ghx api "repos/$REPO/pulls" -f title="$TITLE" -f head="$BRANCH" -f base=main -f body="$BODY" 2>&1) || die "could not open the pull request: $(echo "$RESP" | head -c 300)"
  PR=$(jq -r '.number // empty' <<<"$RESP" 2>/dev/null)
  [ -n "$PR" ] || die "no pull request number in GitHub's answer: $(echo "$RESP" | head -c 300)"
fi
PR_OPEN=1
state_set PR "$PR"; state_set SHA "$SHA"; state_set PHASE pushed
state_set REVIEWAFTER "${AFTER:+$SHA}"; state_set TRAIN "$TRAIN"
echo "ship: pull request $PR  (if this run is cut off:  $RESUME_CMD)"
merge_and_wait "$PR" "$SHA"
