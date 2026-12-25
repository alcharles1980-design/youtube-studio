#!/usr/bin/env bash
# Runs the repo's OWN tests (from .agent-team.yaml: ci_setup, then test). Used by CI and (--test --static) the pre-push hook.
#   bash scripts/repo_ci.sh                  setup + test, everything (CI)
#   bash scripts/repo_ci.sh --test           test only, everything (by hand; assumes the environment is ready)
#   bash scripts/repo_ci.sh --test --fast    test only, skipping the files named in tests/slow_tests.txt (by hand; says which it skipped)
#   bash scripts/repo_ci.sh --test --static  the checks that run no test file: lints and the secret scan (the pre-push hook)
# ship.sh warns when a branch changes this file: the check on GitHub reads the branch's own copy of it.
set -euo pipefail
cd "$(dirname "$0")/.."
ONLYTEST=0; FAST=""
for a in "$@"; do
  case "$a" in --test) ONLYTEST=1 ;; --fast) FAST=" --fast" ;; --static) FAST=" --no-tests" ;; *) echo "repo_ci: unknown option $a (use --test, --fast, --static)" >&2; exit 2 ;; esac
done
# Fail CLOSED (G18, 15 Dec 2026): a missing or broken .agent-team.yaml, a missing adapter, or an empty test line is an ERROR, never "nothing to run".
[ -f .agent-team.yaml ] || { echo "repo_ci: FAIL .agent-team.yaml is missing, so no test was run" >&2; exit 1; }
[ -f scripts/adapter.py ] || { echo "repo_ci: FAIL scripts/adapter.py is missing, so no test was run" >&2; exit 1; }
python3 scripts/adapter.py check >/dev/null 2>&1 || { echo "repo_ci: FAIL .agent-team.yaml does not pass scripts/adapter.py check (broken file or yaml missing), so no test was run" >&2; exit 1; }
SETUP=$(python3 scripts/adapter.py get ci_setup 2>/dev/null) || { echo "repo_ci: FAIL the adapter could not read ci_setup, so no test was run" >&2; exit 1; }
TEST=$(python3 scripts/adapter.py get test 2>/dev/null) || { echo "repo_ci: FAIL the adapter could not read test, so no test was run" >&2; exit 1; }
if [ -z "$TEST" ]; then echo "repo_ci: FAIL no 'test' line in .agent-team.yaml, so no test was run" >&2; exit 1; fi
if [ $ONLYTEST = 0 ] && [ -n "$SETUP" ]; then
  # a hung apt/pip install fails in REPO_CI_SETUP_LIMIT seconds (default 900) with its own message (23 Dec 2026: a CI shard hung 35 min in setup)
  LIMIT="${REPO_CI_SETUP_LIMIT:-900}"; t0=$(date +%s%N)
  echo "repo_ci: setup"; rc=0; timeout "$LIMIT" bash -euo pipefail -c "$SETUP" || rc=$?
  ms=$(( ($(date +%s%N) - t0) / 1000000 ))
  # 124 (or 137 after timeout -k) comes from this outer limit OR from a limit inside the setup line: only the time taken tells which
  if [ $rc = 124 ] || [ $rc = 137 ]; then
    if [ $ms -ge $(( LIMIT * 1000 )) ]; then echo "repo_ci: FAIL setup ran past $LIMIT s (apt or pip hung?), so no test was run" >&2
    else echo "repo_ci: FAIL setup stopped with exit $rc after $(( ms / 1000 )) s, inside the outer limit of $LIMIT s: one of the setup line's own time limits ran out (ci_setup in .agent-team.yaml; a slow apt mirror?), or a command was killed. No test was run" >&2; fi
    exit 1
  fi
  [ $rc = 0 ] || exit $rc
fi
echo "repo_ci: $TEST$FAST"
bash -euo pipefail -c "$TEST$FAST"
