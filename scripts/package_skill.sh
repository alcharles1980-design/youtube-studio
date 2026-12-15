#!/usr/bin/env bash
# Packages .claude/skills/<name>/ as dist/<name>.skill (a zip with SKILL.md at the top level),
# ready to upload to claude.ai or to share with another agent runtime.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NAME="${1:?usage: package_skill.sh <skill-name>}"
SRC="$ROOT/.claude/skills/$NAME"
[ -f "$SRC/SKILL.md" ] || { echo "No SKILL.md in $SRC"; exit 1; }
PATTERNS="$ROOT/.githooks/secret-patterns.txt"
[ -s "$PATTERNS" ] || { echo "package_skill: $PATTERNS is missing, so secrets cannot be checked. Restore it: git checkout -- .githooks/secret-patterns.txt"; exit 1; }
grep -Eqf "$PATTERNS" -r "$SRC" && { echo "Secret-like string in skill. Aborting."; exit 1; }
mkdir -p "$ROOT/dist"
(cd "$SRC/.." && zip -qr "$ROOT/dist/$NAME.skill" "$NAME")
echo "dist/$NAME.skill"
