#!/usr/bin/env bash
# Session start/end WITHOUT Claude Code hooks: for claude.ai chats, GPT/Codex/Gemini, Cursor, or a human.
# These do what the Claude Code hooks do automatically.
#   bash scripts/session.sh start      print goals, active sessions, skill backlog, feed health (= SessionStart)
#   bash scripts/session.sh end        check the handoff checklist; nonzero exit if incomplete (= Stop gate)
#   bash scripts/session.sh status     one line per active session
set -uo pipefail
source "$(dirname "$0")/../.claude/hooks/lib.sh"
SF=$(session_file)
case "${1:-start}" in
  start)
    CLAUDE_PROJECT_DIR="$ROOT" bash "$ROOT/.claude/hooks/session-start.sh"
    command -v python3 >/dev/null && python3 "$ROOT/scripts/check_feeds.py" 2>/dev/null | grep -Ev '^(OK|SKIP)' || true
    ;;
  end)
    MISS=0
    chk() { if eval "$2"; then echo "  ✓ $1"; else echo "  ✗ $1"; MISS=1; fi; }
    echo "Handoff checklist for branch $SLUG:"
    chk "session file exists"                 "[ -f '$SF' ]"
    chk "session file updated in last 60 min" "[ -n \"\$(find '$SF' -mmin -60 2>/dev/null)\" ]"
    chk "Next step filled in"                 "awk '/^## Next step/{f=1;next} /^## /{f=0} f && /[A-Za-z]/' '$SF' | grep -qv '<exact'"
    chk "state.json exists"                   "[ -f '${SF%.md}.state.json' ]"
    chk "retro written for this task (30 min)" "[ -n \"\$(find '$ROOT/learning/retros/$SLUG.jsonl' -mmin -30 2>/dev/null)\" ]"
    python3 "$ROOT/scripts/learn.py" --check-urgent >/dev/null 2>&1; U=$?
    chk "no urgent learning items"             "[ $U -ne 3 ]"
    END_CMD=$(adapter session_end)
    if [ -n "$END_CMD" ]; then chk "repo's own hand-off check ($END_CMD)" "(cd '$ROOT' && bash -c \"$END_CMD\" >/dev/null 2>&1)"; fi
    chk "nothing uncommitted"                 "[ -z \"\$(git -C '$ROOT' status --porcelain)\" ]"
    ledger session_end_manual "missing=$MISS"
    [ $MISS = 0 ] && echo "Handoff complete." || { echo "Incomplete: see continuity/PROTOCOL.md."; exit 1; }
    ;;
  status)
    for f in "$ROOT"/sessions/active/*.md; do
      [ -e "$f" ] || continue
      echo "$(basename "$f" .md): $(grep -m1 '^Objective:' "$f" | cut -d: -f2- | trim) | $(grep -m1 '^Status:' "$f" | cut -d: -f2- | trim)"
    done
    ;;
  *) echo "usage: session.sh start|end|status"; exit 1 ;;
esac
