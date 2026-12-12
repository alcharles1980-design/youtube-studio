#!/usr/bin/env bash
# Copies the repo's voice profile to where the upstream yt-* skills look for it.
set -e; mkdir -p ~/.claude/youtube; cp "$(dirname "$0")/../channel/voice.md" ~/.claude/youtube/voice.md; echo "voice.md synced"
