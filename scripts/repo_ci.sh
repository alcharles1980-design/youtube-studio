#!/usr/bin/env bash
# Runs the repo's OWN tests (from .agent-team.yaml: ci_setup, then test). Used by CI, scripts/ship.sh and the pre-push hook.
#   bash scripts/repo_ci.sh                  setup + test, everything (CI)
#   bash scripts/repo_ci.sh --test           test only, everything (ship.sh's one local run; assumes the environment is ready)
#   bash scripts/repo_ci.sh --test --fast    test only, skipping the files named in tests/slow_tests.txt (the pre-push hook; says which it skipped)
# ship.sh warns when a branch changes this file: the check on GitHub reads the branch's own copy of it.
set -euo pipefail
cd "$(dirname "$0")/.."
ONLYTEST=0; FAST=""
for a in "$@"; do
  case "$a" in --test) ONLYTEST=1 ;; --fast) FAST=" --fast" ;; *) echo "repo_ci: unknown option $a (use --test and/or --fast)" >&2; exit 2 ;; esac
done
SETUP=$(python3 scripts/adapter.py get ci_setup 2>/dev/null || true)
TEST=$(python3 scripts/adapter.py get test 2>/dev/null || true)
if [ -z "$TEST" ]; then echo "repo_ci: no 'test' in .agent-team.yaml, nothing to run"; exit 0; fi
if [ $ONLYTEST = 0 ] && [ -n "$SETUP" ]; then
  echo "repo_ci: setup"; bash -euo pipefail -c "$SETUP"
fi
echo "repo_ci: $TEST$FAST"
bash -euo pipefail -c "$TEST$FAST"
