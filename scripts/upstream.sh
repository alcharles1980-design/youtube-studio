#!/usr/bin/env bash
# Sends general lessons from a project repo back to the template (agent-team), so every repo benefits.
#   bash scripts/upstream.sh /path/to/agent-team-template
# Copies: learning/UPSTREAM.md lines, and LEARNINGS.md of SHARED skills (skills that also exist in the template).
# Opens a branch in the template; its skill-smith reviews and merges them, then sync-to-projects sends them out.
set -euo pipefail
SRC="$(git rev-parse --show-toplevel)"
TPL="${1:?usage: upstream.sh /path/to/agent-team-template}"
REPO=$(basename "$SRC"); B="upstream/$REPO-$(TZ=America/New_York date +%F)"
git -C "$TPL" switch -c "$B"
mkdir -p "$TPL/learning/from-projects"
[ -f "$SRC/learning/UPSTREAM.md" ] && cp "$SRC/learning/UPSTREAM.md" "$TPL/learning/from-projects/$REPO.md"
for lf in "$SRC"/.claude/skills/*/LEARNINGS.md; do
  [ -e "$lf" ] || continue
  n=$(basename "$(dirname "$lf")")
  [ -d "$TPL/.claude/skills/$n" ] || continue        # project-only skills stay in the project
  { echo; echo "## From $REPO ($(TZ=America/New_York date +%F))"; grep '^- \[ \]' "$lf" || true; } >> "$TPL/.claude/skills/$n/LEARNINGS.md"
done
git -C "$TPL" add -A
git -C "$TPL" diff --cached --quiet && { echo "Nothing to upstream."; exit 0; }
git -C "$TPL" -c user.name=agent-team-bot -c user.email=bot@users.noreply.github.com commit -qm "upstream: lessons from $REPO"
echo "Committed on $TPL branch $B. Push it and open a PR; then run /learn in the template."
