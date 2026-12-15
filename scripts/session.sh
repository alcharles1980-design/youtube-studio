#!/usr/bin/env bash
# Session start/end WITHOUT Claude Code hooks: for claude.ai chats, GPT/Codex/Gemini, Cursor, or a human.
# These do what the Claude Code hooks do automatically.
#   bash scripts/session.sh start      print goals, active sessions, skill backlog, feed health (= SessionStart)
#   bash scripts/session.sh end        check the handoff checklist; nonzero exit if incomplete (= Stop gate)
#   bash scripts/session.sh status     the generated state digest (python3 scripts/state.py show)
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
    # Freshness is CONTENT, never file times (a fresh clone gives every file today's time): the generated files must equal what the engine and git say now
    if [ -f "$ROOT/scripts/engine.py" ] && [ -f "$ROOT/scripts/state.py" ] && [ -f "$ROOT/channel/CONTENT_GUIDE.md" ]; then chk "generated state is current (scripts/state.py check)" "python3 '$ROOT/scripts/state.py' check >/dev/null 2>&1"; fi
    chk "Next step filled in"                 "awk '/^## Next step/{f=1;next} /^## /{f=0} f && /[A-Za-z]/' '$SF' | grep -qv '<exact'"
    chk "state.json exists"                   "[ -f '${SF%.md}.state.json' ]"
    # the newest retro's work fingerprint must equal the repo's now, or nothing changed since the session started (same rule as the Stop hook)
    FPNOW=$(bash "$ROOT/scripts/fingerprint.sh" "$ROOT"); FPSTART=$(cat "$(marker_file)" 2>/dev/null || echo unknown)
    FPRETRO=$(tail -n 1 "$ROOT/learning/retros/$SLUG.jsonl" 2>/dev/null | python3 -c "import sys,json
try: print(json.loads(sys.stdin.read()).get('fingerprint',''))
except Exception: print('')" 2>/dev/null)
    chk "retro written for the work as it is now" "[ '$FPNOW' = '$FPRETRO' ] || [ '$FPNOW' = '$FPSTART' ]"
    python3 "$ROOT/scripts/learn.py" --check-urgent >/dev/null 2>&1; U=$?
    chk "no urgent learning items"             "[ $U -ne 3 ]"
    END_CMD=$(adapter session_end)
    if [ -n "$END_CMD" ]; then chk "repo's own hand-off check ($END_CMD)" "(cd '$ROOT' && bash -c \"$END_CMD\" >/dev/null 2>&1)"; fi
    chk "nothing uncommitted"                 "[ -z \"\$(git -C '$ROOT' status --porcelain -- . ':!sessions/ledger' ':!sessions/logs')\" ]"
    ledger session_end_manual "missing=$MISS"
    [ $MISS = 0 ] && echo "Handoff complete." || { echo "Incomplete: see continuity/PROTOCOL.md."; exit 1; }
    ;;
  status)
    if [ -f "$ROOT/scripts/engine.py" ] && [ -f "$ROOT/scripts/state.py" ] && [ -f "$ROOT/channel/CONTENT_GUIDE.md" ]; then python3 "$ROOT/scripts/state.py" show 2>/dev/null | head -n 60 && exit 0; fi
    for f in "$ROOT"/sessions/active/*.md; do
      [ -e "$f" ] || continue
      echo "$(basename "$f" .md): $(grep -m1 '^Objective:' "$f" | cut -d: -f2- | trim) | $(grep -m1 '^Status:' "$f" | cut -d: -f2- | trim)"
    done
    ;;
  *) echo "usage: session.sh start|end|status"; exit 1 ;;
esac
