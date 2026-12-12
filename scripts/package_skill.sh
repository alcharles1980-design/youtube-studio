#!/usr/bin/env bash
# Packages .claude/skills/<name>/ as dist/<name>.skill (a zip with SKILL.md at the top level),
# ready to upload to claude.ai or to share with another agent runtime.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NAME="${1:?usage: package_skill.sh <skill-name>}"
SRC="$ROOT/.claude/skills/$NAME"
[ -f "$SRC/SKILL.md" ] || { echo "No SKILL.md in $SRC"; exit 1; }
grep -Eq '(\b(AKIA|PK|AK)[A-Z0-9]{16,}\b|sk-[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{30,})' -r "$SRC" && { echo "Secret-like string in skill. Aborting."; exit 1; }
mkdir -p "$ROOT/dist"
(cd "$SRC/.." && zip -qr "$ROOT/dist/$NAME.skill" "$NAME")
echo "dist/$NAME.skill"
