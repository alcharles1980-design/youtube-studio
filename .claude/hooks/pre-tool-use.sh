#!/usr/bin/env bash
# PreToolUse guardrail. Exit 2 blocks the call; the stderr text is shown to Claude.
# THIS IS A SPEED BUMP, NOT THE ENFORCEMENT. It reads the text of one command: a script that builds the call from strings
# (python -c "...'ma'+'in'...", a file written first and run later, base64 into sh) gets past any pattern, and these hooks did not
# fire at all in the cloud session on 14 Dec 2026. What really stops a bad merge or a publish: scripts/ship.sh (waits for a green
# run on the exact commit), the git hooks, CI, and the fact that NO YouTube upload credential exists in this workspace
# (integrations/SECRETS.md). Never rely on this file alone, and never say it is the enforcement.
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
  # Paid compute and deploys: approval needed (standing rule: state the cost if it is above $3; $1 until 19 Dec 2026)
  grep -Eq '(hf jobs|huggingface-cli .*jobs|modal run|runpod|--gpu|a100|h100)' <<<"$CMD" \
    && ask "Paid compute. State the estimated cost; runs above \$3 need Albert's OK."
  grep -Eq '(wrangler (deploy|publish)|netlify deploy --prod|supabase (db push|functions deploy))' <<<"$CMD" \
    && ask "Production deploy. Confirm that verifier and reviewer have passed."
  grep -Eqi '(drop table|truncate table|delete from [a-z_]+ *;)' <<<"$CMD" \
    && ask "Destructive SQL. Confirm the target and that a backup exists."
  # Live trading endpoint (paper-api.alpaca.markets and data.alpaca.markets are fine)
  grep -Eq '(^|[^-a-z.])api\.alpaca\.markets' <<<"$CMD" && block "live Alpaca endpoint. Research only: use paper-api or data."
  grep -Eq 'rm -rf (/|~|\$HOME|\.)( |$)' <<<"$CMD" && block "destructive rm -rf."
  # Normalise before matching: quotes removed ("main", 'main'), blanks squeezed, newlines read as ";".
  NCMD=$(tr -d "\"'" <<<"$CMD" | tr '\n' ';' | tr -s ' \t' ' ')
  GIT_GLOBAL='git( +(-C|-c|--git-dir|--work-tree|--exec-path)[ =]*[^ ;&|]+| +--[a-z-]+(=[^ ;&|]+)?)*'
  # Every "git [-C x] push ..." in the command, one per line, global options dropped so the rules below see "git push ...".
  PUSHES=$(grep -oE "$GIT_GLOBAL +push( [^;&|]*)?" <<<"$NCMD" | sed -E "s/^$GIT_GLOBAL +push/git push/")
  if [ -n "$PUSHES" ]; then
    grep -Eq '(^| )(--force|--force-with-lease(=[^ ]*)?|-f|--mirror|--delete|-d)( |=|$)' <<<"$PUSHES" && block "force push, mirror push or branch deletion by push. Branches are removed by the delete-merged-branches workflow."
    grep -Eq ' \+[^ ]' <<<"$PUSHES" && block "force push (a + refspec)."
    grep -Eq '(^| )--no-verify( |$)' <<<"$PUSHES" && block "push with --no-verify skips the pre-push checks. Fix what they report (bash scripts/repo_ci.sh --test --static)."
    grep -Eq 'git push( +-[^ ]+)* +[^ -][^ ]* +([^ ]*:)?(refs/heads/)?(main|master)( |$)' <<<"$PUSHES" && block "direct push to main. Use a branch and: bash scripts/ship.sh \"<title>\"."
    case "$(git -C "$ROOT" branch --show-current 2>/dev/null)" in main|master) grep -Eq '(^| )--dry-run( |$)' <<<"$PUSHES" || block "you are on main: a push from here goes to main. Switch to a branch and ship it (bash scripts/ship.sh)." ;; esac
  fi
  grep -Eq 'git push .*(--force|--force-with-lease|-f)( |=|$)' <<<"$NCMD" && block "force push."
  grep -Eq 'git( [^;&|]*)? (commit|merge|rebase|cherry-pick|am)( [^;&|]*)? --no-verify( |$)' <<<"$NCMD" \
    && ask "--no-verify skips the pre-commit checks (secrets, syntax). Only for a proven false positive; Albert approves and the message says why."
  # The git hooks are switched on by core.hooksPath=.githooks: do not change it to anything else.
  if grep -Eqi 'core\.hookspath' <<<"$NCMD" && ! grep -Eqi 'core\.hookspath[ =]+\.githooks( |;|$)' <<<"$NCMD"; then block "core.hooksPath may only be .githooks (it switches the guard hooks off otherwise)."; fi
  # GitHub writes that reach main without the green-run wait: merges, main's ref, file writes, protection, secrets, hooks, repo settings.
  # Only scripts/ship.sh merges (it never shows its calls here). A typed merge, whatever tool types it, is blocked.
  grep -Eq '(^|[ ;&|(])gh +pr +(merge|close)( |$)' <<<"$NCMD" && block "gh pr merge is blocked: merge only with bash scripts/ship.sh (it waits for the green run on the exact commit)."
  GH_TOOL='(^|[ ;&|(])(gh +api|curl|wget|http|python3?|node)( |$)'
  GH_WRITE='(-X|--request|--method)[ =]*(PUT|PATCH|DELETE|POST)|(^| )(-f|-F|--field|--raw-field|--input|-d|--data[a-z-]*|--json)( |=)|requests?\.(put|patch|delete|post)|\.(put|patch|delete)\('
  GH_TARGET='pulls/[0-9]+/merge|git/refs[^;&|]*(main|master)|repos/[^ /]+/[^ /]+/contents/|branches/[^ /]+/protection|rulesets|actions/secrets|repos/[^ /]+/[^ /]+/hooks'
  if grep -Eqi "$GH_TOOL" <<<"$NCMD" && grep -Eqi "$GH_WRITE" <<<"$NCMD" && grep -Eqi "$GH_TARGET" <<<"$NCMD"; then
    block "a GitHub write that can reach main (merge, main's ref, file contents, protection, secrets, hooks) is blocked. Merge only with bash scripts/ship.sh."
  fi
  grep -Eqi '(gh +api|curl)[^;&|]*(-X|--request|--method)[ =]*(PATCH|DELETE)[^;&|]*repos/[^ /]+/[^ /]+( |$)' <<<"$NCMD" && block "changing or deleting the repository itself through the API is Albert's."
  grep -Eqi 'allowmainpush|allow_main_push' <<<"$NCMD" && ask "That setting switches off the main-push block (git hook) for this repo. Only Albert turns it on."
  grep -Eqi 'pg_sleep' <<<"$CMD" && block "pg_sleep (standing rule: fire pg_net, then poll in a later call)."
  grep -Eq 'git add (-A|\.)( |$)' <<<"$CMD" && [ -n "$(git ls-files --others --exclude-standard | grep -E '\.env|secret|credential')" ] \
    && block "a secret-looking untracked file would be staged."
fi

if [ "$TOOL" != "Bash" ]; then
  case "$FILE" in *.env|*.env.*|*/secrets/*) block "writing to a secrets file ($FILE)." ;; esac
  grep -Eq -- '-----BEGIN [A-Z ]*PRIVATE KEY-----' <<<"$BODY" && block "private key in file content."
  grep -Eq '\b(AKIA|PK|AK)[A-Z0-9]{16,}\b' <<<"$BODY" && block "looks like an API key ID. Reference Supabase app_config instead."
  # the same patterns the git pre-commit uses (.githooks/secret-patterns.txt: Google/YouTube AIza, Anthropic, xAI, Hugging Face, GitHub, JWT ...)
  secret_scan <<<"$BODY"; case $? in 0) block "API token or key in file content." ;; 1) ;; *) block "the secret scan cannot run (the list .githooks/secret-patterns.txt is missing or has a broken pattern), so this write is refused until it is restored." ;; esac
  case "$FILE" in *.sql|*.py|*.js|*.ts|*.jsx|*.tsx)
    grep -Eqi 'pg_sleep' <<<"$BODY" && block "pg_sleep in code (standing rule)." ;;
  esac
  # Live trading endpoint written into code (would bypass the Bash check when the script is run later)
  case "$FILE" in *.md|*.txt) ;; *)
    grep -Eq '(^|[^-a-z.])api\.alpaca\.markets' <<<"$BODY" && block "live Alpaca endpoint in code. Use paper-api.alpaca.markets or data.alpaca.markets." ;;
  esac
fi
exit 0
