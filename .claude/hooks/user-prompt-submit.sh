#!/usr/bin/env bash
# UserPromptSubmit: (1) re-inject the objective line so parallel chats don't drift;
# (2) notice when Albert is CORRECTING the agent, so the lesson is captured in the retro (learning loop).
INPUT=$(cat)
source "$(dirname "$0")/lib.sh"
F=$(session_file)
if [ -f "$F" ]; then
  OBJ=$(grep -m1 -i '^Objective:' "$F" | cut -d: -f2- | trim)
  TASK=$(grep -m1 -i '^Current task:' "$F" | cut -d: -f2- | trim)
  echo "Objective: ${OBJ:-?} | Task: ${TASK:-?}"
else
  echo "No session file for branch '$SLUG'. Suggest /new-session."
fi

PROMPT=$(command -v jq >/dev/null && jq -r '.prompt // ""' <<<"$INPUT" 2>/dev/null || echo "")
LOWER=$(echo "$PROMPT" | tr '[:upper:]' '[:lower:]' | head -c 2000 | sed -E 's/^no (problem|worries|rush|need|thanks)[^a-z]*//')
if echo "$LOWER" | grep -Eq "(^no[,.!]? |^nope|that'?s (not|wrong)|that is (not|wrong)|(is|was|it'?s) (wrong|incorrect)|i (said|told you|asked( you)?) (to|not|for)|not what i (said|asked|meant|wanted)|you (missed|forgot|ignored|didn'?t)|(told|said|asked) .*(already|before|again)|don'?t do that|stop doing|i meant|too (fast|slow)|repeats|not (captivating|joined)|already gone over|should not have happened)"; then
  ledger correction "$(echo "$PROMPT" | head -c 160)"
  echo "Learning loop: this looks like a correction from Albert. Fix it, then record it in this task's retro (--correction \"…\" in his words; plus --skill <name>:fail:\"lesson\":\"fix\" if a skill caused it). Repeated corrections become rules."
fi
exit 0
