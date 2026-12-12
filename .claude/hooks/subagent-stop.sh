#!/usr/bin/env bash
# SubagentStop: records each agent hand-off in the ledger, so you can see who did what.
INPUT=$(cat)
source "$(dirname "$0")/lib.sh"
AGENT=$(command -v jq >/dev/null && jq -r '.agent_type // .subagent_type // "subagent"' <<<"$INPUT" 2>/dev/null || echo subagent)
ledger agent_done "$AGENT"
exit 0
