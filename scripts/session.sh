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
    # A fresh clone has core.hooksPath unset, so NO git hook runs (secret scan, status checks, BOARD rebuild) in a cloud chat (structure review, 17 Dec 2026): switch it on here and say so loudly.
    if [ -d "$ROOT/.githooks" ] && [ "$(git -C "$ROOT" config --get core.hooksPath 2>/dev/null)" != ".githooks" ]; then
      if git -C "$ROOT" config core.hooksPath .githooks 2>/dev/null; then echo "!!! GUARDRAILS WERE OFF: git core.hooksPath was unset, so no git hook would have run. Set it to .githooks for this clone now."
      else echo "!!! GUARDRAILS ARE OFF: git core.hooksPath is unset and could not be set. Run: git config core.hooksPath .githooks"; fi
    fi
    CLAUDE_PROJECT_DIR="$ROOT" bash "$ROOT/.claude/hooks/session-start.sh"
    command -v python3 >/dev/null && python3 "$ROOT/scripts/check_feeds.py" 2>/dev/null | grep -Ev '^(OK|SKIP)' || true
    # reviews owed after a review-after ship (count and age): a debt older than 24 hours stops every ship
    if [ -f "$ROOT/scripts/review_after.py" ]; then echo "=== reviews owed (python3 scripts/review_after.py status) ==="; timeout 30 python3 "$ROOT/scripts/review_after.py" status 2>&1 | head -n 8; fi
    # the project manager's check: printed, never blocking (exit 1 = a REAL finding for the main chat to route)
    if [ -f "$ROOT/scripts/pm.py" ]; then echo "=== python3 scripts/pm.py check ==="; timeout 90 python3 "$ROOT/scripts/pm.py" check 2>&1 | head -n 30; echo "(pm.py check exit: ${PIPESTATUS[0]}; printed, not blocking)"; fi
    ;;
  end)
    MISS=0
    chk() { if eval "$2"; then echo "  ✓ $1"; else echo "  ✗ $1"; MISS=1; fi; }
    echo "Handoff checklist for branch $SLUG:"
    chk "session file exists"                 "[ -f '$SF' ]"
    # Freshness is CONTENT, never file times (a fresh clone gives every file today's time): the generated files must equal what the engine and git say now,
    # and the session file must carry an objective and a task. Nothing here writes a tracked file (contract C9): `end` only reads.
    if [ -f "$ROOT/scripts/engine.py" ] && [ -f "$ROOT/scripts/state.py" ] && [ -f "$ROOT/channel/CONTENT_GUIDE.md" ]; then
      STATE_OUT=$(python3 "$ROOT/scripts/state.py" check 2>&1); STATE_RC=$?
      chk "generated state is current and the session has an objective (scripts/state.py check)" "[ $STATE_RC -eq 0 ]"
      [ $STATE_RC -ne 0 ] && echo "$STATE_OUT" | sed 's/^/      /'
    fi
    chk "Next step filled in"                 "awk '/^## Next step/{f=1;next} /^## /{f=0} f && /[A-Za-z]/' '$SF' | grep -qv '<exact'"
    chk "state.json exists"                   "[ -f '${SF%.md}.state.json' ]"
    # the newest retro's work fingerprint must equal the repo's now, or nothing changed since the session started (same rule as the Stop hook)
    FPNOW=$(bash "$ROOT/scripts/fingerprint.sh" "$ROOT"); FPSTART=$(cat "$(marker_file)" 2>/dev/null || echo unknown)
    FPRETRO=$(tail -n 1 "$ROOT/learning/retros/$SLUG.jsonl" 2>/dev/null | python3 -c "import sys,json
try: print(json.loads(sys.stdin.read()).get('fingerprint',''))
except Exception: print('')" 2>/dev/null)
    # scripts/merge_main.sh records "<retro fingerprint> <fingerprint after the merge>" when the merge needed no hand work: that retro still covers
    grep -qxF "$FPRETRO $FPNOW" "$ROOT/learning/carried/$SLUG.txt" 2>/dev/null && [ -n "$FPRETRO" ] && FPRETRO="$FPNOW"
    chk "retro written for the work as it is now" "[ -n '$FPNOW' ] && { [ '$FPNOW' = '$FPRETRO' ] || [ '$FPNOW' = '$FPSTART' ]; }"
    python3 "$ROOT/scripts/learn.py" --check-urgent --dry-run >/dev/null 2>&1; U=$?      # --dry-run: a check never writes a file
    chk "no urgent learning items"             "[ $U -ne 3 ]"
    END_CMD=""
    if [ -f "$ROOT/scripts/adapter.py" ]; then END_CMD=$(python3 "$ROOT/scripts/adapter.py" get session_end 2>/dev/null) || chk "the adapter can be read (python3 scripts/adapter.py get session_end)" "false"; fi
    if [ -n "$END_CMD" ]; then chk "repo's own hand-off check ($END_CMD)" "(cd '$ROOT' && bash -c \"$END_CMD\" >/dev/null 2>&1)"; fi
    # the one HANDOFF-READY check (17 Dec 2026, Albert 21:00 ET): state, engine, pm, rules, evals, session, bundle, docs, pushed. It writes no tracked file (C9).
    # state and clean are already checked above/below, so they are skipped here; during a ship (SHIP_RUNNING=1) "pushed" is skipped because ship pushes next.
    if [ -f "$ROOT/scripts/handoff_check.py" ]; then
      HC_OUT=$(python3 "$ROOT/scripts/handoff_check.py" --root "$ROOT" --skip state,clean 2>&1); HC_RC=$?
      chk "HANDOFF-READY (python3 scripts/handoff_check.py)" "[ $HC_RC -eq 0 ]"
      [ $HC_RC -ne 0 ] && echo "$HC_OUT" | grep -E 'FAIL|NOT handoff' | sed 's/^/      /'
    fi
    chk "nothing uncommitted"                 "s=\$(git -C '$ROOT' status --porcelain -- . ':!sessions/ledger' ':!sessions/logs') && [ -z \"\$s\" ]"
    # the ledger is an untracked work log (sessions/ledger is git-ignored); where it is still tracked, `end` does not write it, so a clean tree stays clean
    git -C "$ROOT" check-ignore -q "sessions/ledger/$SLUG.csv" 2>/dev/null && ledger session_end_manual "missing=$MISS"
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
