#!/usr/bin/env bash
# Runs the repo's OWN tests (from .agent-team.yaml: ci_setup, then test). Used by CI and the pre-push hook.
#   bash scripts/repo_ci.sh            setup + test (CI)
#   bash scripts/repo_ci.sh --test     test only (pre-push; assumes the environment is ready)
set -euo pipefail
cd "$(dirname "$0")/.."
SETUP=$(python3 scripts/adapter.py get ci_setup 2>/dev/null || true)
TEST=$(python3 scripts/adapter.py get test 2>/dev/null || true)
if [ -z "$TEST" ]; then echo "repo_ci: no 'test' in .agent-team.yaml, nothing to run"; exit 0; fi
if [ "${1:-}" != "--test" ] && [ -n "$SETUP" ]; then
  echo "repo_ci: setup"; bash -euo pipefail -c "$SETUP"
fi
echo "repo_ci: $TEST"
bash -euo pipefail -c "$TEST"
