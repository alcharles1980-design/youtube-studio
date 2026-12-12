#!/usr/bin/env bash
# PreToolUse guardrail. Exit 2 blocks the call; the stderr text is shown to Claude.
INPUT=$(cat)
command -v jq >/dev/null || { echo "jq missing: guardrail skipped" >&2; exit 0; }

TOOL=$(jq -r '.tool_name // ""' <<<"$INPUT")
CMD=$(jq -r '.tool_input.command // ""' <<<"$INPUT")
FILE=$(jq -r '.tool_input.file_path // ""' <<<"$INPUT")
BODY=$(jq -r '[.tool_input.content, .tool_input.new_string, (.tool_input.edits // [] | .[].new_string)] | map(select(.)) | join("\n")' <<<"$INPUT")

source "$(dirname "$0")/lib.sh"
block() { ledger blocked "$1"; echo "BLOCKED by pre-tool-use.sh: $1" >&2; exit 2; }
# Ask Albert instead of blocking (shows an approval prompt with the reason)
ask() {
  ledger ask "$1"
  jq -n --arg r "$1" '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"ask",permissionDecisionReason:$r}}'
  exit 0
}

if [ "$TOOL" = "Bash" ]; then
  # Paid compute and deploys: approval needed (standing rule: state the cost if it is above $1)
  grep -Eq '(hf jobs|huggingface-cli .*jobs|modal run|runpod|--gpu|a100|h100)' <<<"$CMD" \
    && ask "Paid compute. State the estimated cost; runs above \$1 need Albert's OK."
  grep -Eq '(wrangler (deploy|publish)|netlify deploy --prod|supabase (db push|functions deploy))' <<<"$CMD" \
    && ask "Production deploy. Confirm that verifier and reviewer have passed."
  grep -Eqi '(drop table|truncate table|delete from [a-z_]+ *;)' <<<"$CMD" \
    && ask "Destructive SQL. Confirm the target and that a backup exists."
  # Live trading endpoint (paper-api.alpaca.markets and data.alpaca.markets are fine)
  grep -Eq '(^|[^-a-z.])api\.alpaca\.markets' <<<"$CMD" && block "live Alpaca endpoint. Research only: use paper-api or data."
  grep -Eq 'rm -rf (/|~|\$HOME|\.)( |$)' <<<"$CMD" && block "destructive rm -rf."
  grep -Eq 'git push .*(--force|--force-with-lease|-f)( |=|$)' <<<"$CMD" && block "force push."
  grep -Eq 'git push( +-[^ ]+)* +[^ -][^ ]* +([^ ]*:)?(refs/heads/)?(main|master)( |$)' <<<"$CMD" && block "direct push to main. Use a branch and a PR."
  grep -Eqi 'pg_sleep' <<<"$CMD" && block "pg_sleep (standing rule: fire pg_net, then poll in a later call)."
  grep -Eq 'git add (-A|\.)( |$)' <<<"$CMD" && [ -n "$(git ls-files --others --exclude-standard | grep -E '\.env|secret|credential')" ] \
    && block "a secret-looking untracked file would be staged."
fi

if [ "$TOOL" != "Bash" ]; then
  case "$FILE" in *.env|*.env.*|*/secrets/*) block "writing to a secrets file ($FILE)." ;; esac
  grep -Eq -- '-----BEGIN [A-Z ]*PRIVATE KEY-----' <<<"$BODY" && block "private key in file content."
  grep -Eq '\b(AKIA|PK|AK)[A-Z0-9]{16,}\b' <<<"$BODY" && block "looks like an API key ID. Reference Supabase app_config instead."
  grep -Eq '(sk-[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{30,}|ghp_[A-Za-z0-9]{30,})' <<<"$BODY" && block "API token in file content."
  case "$FILE" in *.sql|*.py|*.js|*.ts|*.jsx|*.tsx)
    grep -Eqi 'pg_sleep' <<<"$BODY" && block "pg_sleep in code (standing rule)." ;;
  esac
  # Live trading endpoint written into code (would bypass the Bash check when the script is run later)
  case "$FILE" in *.md|*.txt) ;; *)
    grep -Eq '(^|[^-a-z.])api\.alpaca\.markets' <<<"$BODY" && block "live Alpaca endpoint in code. Use paper-api.alpaca.markets or data.alpaca.markets." ;;
  esac
fi
exit 0
