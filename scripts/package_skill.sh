#!/usr/bin/env bash
# Packages .claude/skills/<name>/ as dist/<name>.skill (a zip with SKILL.md at the top level),
# ready to upload to claude.ai or to share with another agent runtime.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NAME="${1:?usage: package_skill.sh <skill-name>}"
SRC="$ROOT/.claude/skills/$NAME"
[ -f "$SRC/SKILL.md" ] || { echo "No SKILL.md in $SRC"; exit 1; }
. "$ROOT/.githooks/secret_patterns.sh"
secret_scan_dir "$SRC"; case $? in 0) echo "Secret-like string in skill. Aborting."; exit 1 ;; 1) ;; *) echo "package_skill: the secret scan could not run (see above), so nothing is packaged."; exit 1 ;; esac
mkdir -p "$ROOT/dist"
(cd "$SRC/.." && zip -qr "$ROOT/dist/$NAME.skill" "$NAME")
echo "dist/$NAME.skill"
