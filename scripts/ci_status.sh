#!/usr/bin/env bash
# CI status for a repo: latest workflow runs, and for any failure the failed step and its error lines.
#   bash scripts/ci_status.sh [owner/repo] [branch] [how-many]
# Auth: in a Claude cloud session the GitHub API is authenticated by the session proxy for attached repos,
# so plain curl works without a token (the gh CLI does not). Elsewhere, set GITHUB_TOKEN.
set -uo pipefail
REPO="${1:-$(git remote get-url origin 2>/dev/null | sed -E 's#(git@github.com:|https://github.com/)##; s#\.git$##')}"
BRANCH="${2:-}"; N="${3:-8}"
case "$REPO" in */*) ;; *) echo "ci_status: cannot read owner/repo from origin ('$REPO'): pass it, e.g. bash scripts/ci_status.sh alcharles1980-design/youtube-studio"; exit 1 ;; esac
case "$(git remote get-url origin 2>/dev/null)" in /*|file:*|.*) [ -z "${1:-}" ] && { echo "ci_status: origin is a local path, not GitHub: pass owner/repo, e.g. bash scripts/ci_status.sh alcharles1980-design/youtube-studio"; exit 1; } ;; esac
API="https://api.github.com/repos/$REPO"
H=(-s -H "Accept: application/vnd.github+json"); [ -n "${GITHUB_TOKEN:-}" ] && H+=(-H "Authorization: Bearer $GITHUB_TOKEN")
Q="per_page=$N"; [ -n "$BRANCH" ] && Q="$Q&branch=$BRANCH"
RUNS=$(curl "${H[@]}" "$API/actions/runs?$Q")
if ! jq -e '.workflow_runs' >/dev/null 2>&1 <<<"$RUNS"; then
  echo "Cannot read Actions for $REPO: $(jq -r '.message // "no response"' <<<"$RUNS" 2>/dev/null)"; exit 1
fi
echo "CI for $REPO${BRANCH:+ ($BRANCH)}"
jq -r '.workflow_runs[] | [(.conclusion // .status), .name, .head_branch, .head_sha[:7], .created_at[5:16]] | @tsv' <<<"$RUNS" \
  | awk -F'\t' '{icon = ($1=="success") ? "✓" : ($1=="failure" ? "✗" : "…"); printf "%s %-22s %-24s %s %s\n", icon, $2, $3, $4, $5}'
for RID in $(jq -r '.workflow_runs[] | select(.conclusion=="failure") | .id' <<<"$RUNS" | head -3); do
  curl "${H[@]}" "$API/actions/runs/$RID/jobs" | jq -r '.jobs[] | select(.conclusion=="failure") | "\(.id)\t\(.name)\t\([.steps[]|select(.conclusion=="failure")|.name]|join(", "))"' |
  while IFS=$'\t' read -r JID JNAME STEP; do
    echo; echo "✗ run $RID · job \"$JNAME\" · failed step: $STEP"
    curl "${H[@]}" -L "$API/actions/jobs/$JID/logs" | grep -E '##\[error\]|FAIL|Error|error:|fatal' | sed -E 's/^[0-9TZ:.-]+ //' | head -8
  done
done
