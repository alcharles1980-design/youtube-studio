#!/usr/bin/env bash
# PreToolUse guard for this channel (13 Dec 2026): publishing is Albert's alone (channel/ENGINE.md section 5,
# "Anything public or permanent"). Exit 2 blocks the call; the stderr text is shown to the agent.
# Blocks: connector tools that upload, publish, post, edit or delete on a public account; write calls to the YouTube API.
# Asks first: code that would upload to or change things on YouTube (building an upload tool needs Albert's yes).
# A separate file from pre-tool-use.sh so that a template update cannot overwrite it; tests/check_repo.py tests it.
INPUT=$(cat)
command -v jq >/dev/null || { echo "jq missing: publish guard skipped" >&2; exit 0; }
TOOL=$(jq -r '.tool_name // ""' <<<"$INPUT")
CMD=$(jq -r '.tool_input.command // ""' <<<"$INPUT")
FILE=$(jq -r '.tool_input.file_path // ""' <<<"$INPUT")
BODY=$(jq -r '[.tool_input.content, .tool_input.new_string, (.tool_input.edits // [] | .[].new_string)] | map(select(.)) | join("\n")' <<<"$INPUT")
source "$(dirname "$0")/lib.sh"
WHY="Publishing is Albert's alone (channel/ENGINE.md section 5): prepare the files and UPLOAD.md, then ask him."
block() { ledger blocked "publish-guard: $1"; echo "BLOCKED by publish-guard.sh: $1 $WHY" >&2; exit 2; }
ask() {
  ledger ask "publish-guard: $1"
  jq -n --arg r "$1" '{hookSpecificOutput:{hookEventName:"PreToolUse",permissionDecision:"ask",permissionDecisionReason:$r}}'
  exit 0
}

case "$TOOL" in
  mcp__*)
    # Any connector (vidIQ, Nexlev, a YouTube server ...): tools that put something in public, change it or remove it.
    grep -Eqi '(video_upload|upload_video|update_video|videos?_(insert|update|delete)|set_thumbnail|reply_to_comment|comment_(remove|delete|post|reply)|post_comment|social_post_publish|publish_(reel|post|video|short)|playlist_?items?_(insert|delete|update))' <<<"$TOOL" \
      && block "$TOOL would publish, change or remove something on a public account."
    ;;
  Bash)
    if grep -Eqi 'googleapis\.com/(upload/)?youtube/v3/' <<<"$CMD" \
       && grep -Eqi '(-X *"?(POST|PUT|PATCH|DELETE)|--request[ =]"?(POST|PUT|PATCH|DELETE)| -d | --data| -F | --form| -T | --upload-file|uploadType=)' <<<"$CMD"; then
      block "a write call to the YouTube API."
    fi
    grep -Eqi '(^|[ /;&|])(youtube-upload|youtubeuploader)( |$)' <<<"$CMD" && block "a YouTube upload tool."
    ;;
  *)
    case "$FILE" in *.md|*.txt|*.csv|*.srt|*/.claude/hooks/*|.claude/hooks/*|*/tests/*|tests/*) ;; *)
      grep -Eq '(videos\(\)\.(insert|update|delete)|commentThreads\(\)\.insert|comments\(\)\.(insert|delete)|thumbnails\(\)\.set|googleapis\.com/upload/youtube|youtube/v3/videos\?[^ ]*uploadType)' <<<"$BODY" \
        && ask "This code would upload to or change things on YouTube. Building it needs Albert's yes (projects/youtube-studio/ROADMAP.md, upload tool)." ;;
    esac
    ;;
esac
exit 0
