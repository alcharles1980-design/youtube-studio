#!/usr/bin/env bash
# Stop: the end-of-task gate. Runs whenever Claude is about to finish a reply.
# "Work happened" = the work-content fingerprint differs from the one taken at SessionStart.
# (Content-based, so committing does NOT bypass it, and a question-only session is never asked for a retro.)
# Gates, one per stop (stop_hook_active stops loops; the next stop enforces the next gate):
#   0. the generated state is stale (scripts/state.py check compares CONTENT with the engine and git, never file times) → run state.py write
#   1. work done but not wrapped up → update the session file + write the RETRO (its fingerprint must match now)
#   2. urgent learning items (a failed skill, a repeated unresolved correction) → fix with skill-smith
INPUT=$(cat)
source "$(dirname "$0")/lib.sh"
command -v jq >/dev/null || exit 0
[ "$(jq -r '.stop_hook_active // false' <<<"$INPUT")" = "true" ] && exit 0

# Generated state is regenerated here, not argued about: the next AI must never read old facts. Freshness itself is judged by content
# (`python3 scripts/state.py check`: in session.sh end and the checks on GitHub), never by file times.
STATE_NOTE=""
if command -v python3 >/dev/null && [ -f "$ROOT/scripts/engine.py" ] && [ -f "$ROOT/scripts/state.py" ] && [ -f "$ROOT/channel/CONTENT_GUIDE.md" ]; then
  if ! SOUT=$(python3 "$ROOT/scripts/state.py" write 2>&1); then
    echo "State could not be regenerated: $SOUT
Fix that first (python3 scripts/state.py write must run), then stop again." >&2
    ledger state_failed "write"; exit 2
  fi
  [ -n "$SOUT" ] && STATE_NOTE="State regenerated for you (python3 scripts/state.py write); commit these files too: $(echo "$SOUT" | tr '\n' ' ')"
  # Regenerating never papers over a missing objective: Albert's rule is that every reply opens with `Objective: ... | Task: ...`, read from the session file.
  if ! COUT=$(python3 "$ROOT/scripts/state.py" check 2>&1); then
    echo "The session file has no objective or no task (or the generated state is still not current):
$COUT" >&2
    ledger objective_missing "state check failed"; exit 2
  fi
fi

FP=$(bash "$ROOT/scripts/fingerprint.sh" "$ROOT")
START_FP=$(cat "$(marker_file)" 2>/dev/null || echo "unknown")
[ "$FP" = "$START_FP" ] && exit 0          # no work this session → nothing to wrap up

RETRO="$ROOT/learning/retros/$SLUG.jsonl"
LAST_FP=$(tail -n 1 "$RETRO" 2>/dev/null | jq -r '.fingerprint // ""' 2>/dev/null)
if [ "$LAST_FP" != "$FP" ] && ! { [ -n "$LAST_FP" ] && grep -qxF "$LAST_FP $FP" "$ROOT/learning/carried/$SLUG.txt" 2>/dev/null; }; then   # carried over a merge of main (scripts/merge_main.sh)
  SF=$(session_file)
  STATE_F=$(adapter state_file); DEC_F=$(adapter decisions_file); END_CMD=$(adapter session_end)
  echo "Wrap-up: work changed since the last retro on this branch. Before stopping:
1. Run python3 scripts/state.py write (it regenerates ${SF#$ROOT/}, its .state.json, the Now block of ${STATE_F:-projects/<p>/STATE.md} and content/BOARD.md); hand-write only under its notes heading; ${DEC_F:-memory/DECISIONS.md} if Albert decided something.${END_CMD:+ Also run this repo own hand-off check: $END_CMD}
2. Write the RETRO (learning loop):
   python scripts/retro.py --task \"<what was done>\" --outcome success|partial|fail --model <your model> \\
     --skill <skill>:ok|fail:\"lesson\":\"fix\" --gotcha \"...\" --procedure \"<name>:<steps>\" \\
     --correction \"<what Albert corrected, his words>\" --guardrail \"<rule idea>\" [--scope general]
   (Mid-task turn? A short retro is fine: --task \"<task> (in progress)\" --outcome partial.)
3. python scripts/learn.py   then commit to the working branch.${STATE_NOTE:+
$STATE_NOTE}" >&2
  ledger retro_missing "fp $FP"
  exit 2
fi

if command -v python3 >/dev/null; then
  OUT=$(python3 "$ROOT/scripts/learn.py" --check-urgent --dry-run 2>&1); RC=$?
  if [ $RC -eq 3 ]; then
    echo "Learning loop: urgent items in learning/QUEUE.md. Fix them now with skill-smith (bump the skill version, tick its LEARNINGS lines; for a repeated correction add the rule and record it in learning/RESOLVED.md), then write a short retro. $OUT" >&2
    ledger learning_urgent "$OUT"
    exit 2
  fi
fi
ledger stop "wrapped up fp $FP"
exit 0
