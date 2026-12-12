#!/usr/bin/env bash
# PostToolUse: logs every change to the session log and syntax-checks edited files.
# Exit 2 sends stderr back to Claude so it fixes the problem straight away.
INPUT=$(cat)
ROOT="${CLAUDE_PROJECT_DIR:-$(pwd)}"
command -v jq >/dev/null || exit 0
TOOL=$(jq -r '.tool_name // ""' <<<"$INPUT")
FILE=$(jq -r '.tool_input.file_path // ""' <<<"$INPUT")
CMD=$(jq -r '.tool_input.command // ""' <<<"$INPUT" | head -c 160 | tr '\n' ' ')

# Learning loop signal: which skills get used
if [ "$TOOL" = "Skill" ]; then
  source "$(dirname "$0")/lib.sh"
  ledger skill_used "$(jq -r '.tool_input.skill // .tool_input.name // .tool_input.command // "?"' <<<"$INPUT")"
  exit 0
fi

LOG="$ROOT/sessions/logs/$(date -u +%Y-%m-%d).log"
mkdir -p "$(dirname "$LOG")"
echo "$(date -u +%H:%M:%S) $TOOL ${FILE:-$CMD}" >> "$LOG"

# Flag silent truncation: a result of exactly 1,000 or 2,000 rows is almost always a cap
OUT=$(jq -r '.tool_response | tostring' <<<"$INPUT" 2>/dev/null | head -c 20000)
if grep -Eq '\b(1000|2000) (rows|records|bars|items)\b' <<<"$OUT"; then
  echo "Warning: the result has exactly 1,000/2,000 rows, a likely silent cap. Paginate and re-check the counts." >&2
  exit 2
fi

[ -n "$FILE" ] && [ -f "$FILE" ] || exit 0
ERR=""
case "$FILE" in
  *.py)   ERR=$(python3 -m py_compile "$FILE" 2>&1) ;;
  *.sh)   ERR=$(bash -n "$FILE" 2>&1) ;;
  *.json) ERR=$(jq empty "$FILE" 2>&1) ;;
  *.js|*.mjs) command -v node >/dev/null && ERR=$(node --check "$FILE" 2>&1) ;;
esac
if [ -n "$ERR" ]; then echo "Syntax check failed for $FILE:" >&2; echo "$ERR" >&2; exit 2; fi
exit 0
