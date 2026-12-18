#!/usr/bin/env bash
# Builds HANDOFF_BUNDLE.md: one self-contained file for an AI that has NO access to the repo (a phone chat, GPT, Gemini).
# The work is done by `python3 scripts/state.py bundle` (one place, tested): state and instructions FIRST, then the rules,
# the video's status page, the open asks and the decisions; every other page is a pointer with its word count.
#   bash scripts/handoff.sh [project]            default bundle, at most ~15,000 words
#   bash scripts/handoff.sh [project] --full     every standards page too (about 50,000 words: only for a tool with a big window)
#   bash scripts/handoff.sh [project] --external drop lines naming private repos, storage and claude.ai links (ask Albert first: ops/asks.yaml bundle-private-detail)
# It refuses (and writes nothing) when a key-shaped string is found, and says which source file holds it.
# After it: send HANDOFF_BUNDLE.md and continuity/BOOTSTRAP_PROMPT.md. The other AI hands work back as described in continuity/INTAKE.md.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PROJECT="youtube-studio"; ARGS=()
for a in "$@"; do case "$a" in --*) ARGS+=("$a");; *) PROJECT="$a";; esac; done
if [ -f "$ROOT/scripts/engine.py" ] && [ -f "$ROOT/scripts/state.py" ] && [ -f "$ROOT/channel/CONTENT_GUIDE.md" ]; then
  cd "$ROOT" && exec python3 scripts/state.py bundle --project "$PROJECT" "${ARGS[@]+"${ARGS[@]}"}"
fi
# ---- repos without the production engine (the shared template's other repos): the older bundle, kept as it was
set -- "$PROJECT"

PROJECT="${1:-}"
BRANCH=$(git -C "$ROOT" branch --show-current 2>/dev/null || echo default)
SLUG=$(echo "${BRANCH:-default}" | tr '/ ' '--')
OUT="$ROOT/HANDOFF_BUNDLE.md"
SRC=()
sec() { # sec <title> <file> [max lines]
  [ -f "$2" ] || return 0
  SRC+=("$2")
  printf '\n\n---\n## %s\n_Source: %s_\n\n' "$1" "${2#$ROOT/}"
  head -n "${3:-400}" "$2"
}
{
  echo "# HANDOFF BUNDLE"
  echo "Generated $(python3 -c "import sys;sys.path.insert(0,'$ROOT/scripts');import clock;print(clock.stamp())" 2>/dev/null || echo unknown) · branch \`$BRANCH\` · last commit \`$(git -C "$ROOT" log -1 --format='%h %s' 2>/dev/null || echo none)\`"
  echo
  echo "Read in order. Rules first. If you can't access the repo, this file is the complete state."
  sec "RULES (non-negotiable)" "$ROOT/AGENTS.md"
  sec "Continuity protocol" "$ROOT/continuity/PROTOCOL.md" 60
  if [ -f "$ROOT/sessions/active/$SLUG.md" ]; then sec "Session file (in flight)" "$ROOT/sessions/active/$SLUG.md"
  else for f in "$ROOT"/sessions/active/*.md; do sec "Session file: $(basename "$f")" "$f" 80; done; fi
  sec "Machine state" "$ROOT/sessions/active/$SLUG.state.json"
  ST=$(python3 "$ROOT/scripts/adapter.py" get state_file 2>/dev/null); DF=$(python3 "$ROOT/scripts/adapter.py" get decisions_file 2>/dev/null)
  LF=$(python3 "$ROOT/scripts/adapter.py" get learnings_file 2>/dev/null)
  [ -f "$ROOT/.agent-team.yaml" ] && sec "Where this repo keeps things (.agent-team.yaml)" "$ROOT/.agent-team.yaml"
  [ -n "$ST" ] && [ "$ST" != "projects/$PROJECT/STATE.md" ] && sec "Project state ($ST)" "$ROOT/$ST" 250
  [ -n "$DF" ] && [ "$DF" != "memory/DECISIONS.md" ] && sec "Decisions ($DF): never re-decide" "$ROOT/$DF" 200
  [ -n "$LF" ] && [ "$LF" != "memory/MEMORY.md" ] && sec "Repo learnings ($LF)" "$ROOT/$LF" 200
  if [ -n "$PROJECT" ]; then
    for f in PROJECT STATE ROADMAP RUNBOOK; do sec "Project $PROJECT: $f" "$ROOT/projects/$PROJECT/$f.md" 200; done
  else sec "Project registry" "$ROOT/projects/REGISTRY.md"; fi
  sec "Repo-specific rules (root CLAUDE.md)" "$ROOT/CLAUDE.md" 150
  for f in channel/ENGINE.md channel/VALUE.md channel/EVIDENCE.md data/SOURCES.md channel/TEAM.md evals/README.md channel/GROWTH.md channel/LAUNCH.md channel/POLICY.md content/BOARD.md channel/PRODUCTION_PROCESS.md channel/QUALITY_STANDARD.md channel/PACKAGING.md channel/CONTENT_GUIDE.md channel/BENCHMARK.md channel/FIRST_CUT.md channel/PILOT_LESSONS.md channel/RULES.md channel/SCRIPT_FLAWS.md channel/CHECKLIST.md channel/POLICY.md; do
    [ -f "$ROOT/$f" ] && sec "Content standard: $f (minimum for every video and post)" "$ROOT/$f" 400
  done
  # (read-only: the bundle never runs learn.py for real; run it yourself at the end of a task)
  sec "Open learning items (fix urgent ones first)" "$ROOT/learning/QUEUE.md" 60
  sec "Decisions (never re-decide)" "$ROOT/memory/DECISIONS.md"
  sec "Learnings and gotchas" "$ROOT/memory/MEMORY.md"
  sec "Integrations" "$ROOT/integrations/REGISTRY.md"
  sec "Data feeds" "$ROOT/data/CATALOG.md"
  sec "Skills available" "$ROOT/.claude/skills/INDEX.md"
  printf '\n\n---\n## Recent commits\n```\n'; git -C "$ROOT" log -15 --format='%h %ad %s' --date=short 2>/dev/null; printf '```\n'
  printf '\n## Uncommitted changes\n```\n'; git -C "$ROOT" status --short 2>/dev/null | head -40; printf '```\n'
  sec "How to take over (paste with this bundle)" "$ROOT/continuity/BOOTSTRAP_PROMPT.md"
} > "$OUT"
# Safety: refuse to emit a bundle that contains something key-shaped. ONE list for the whole repo: .githooks/secret-patterns.txt (the pre-commit hook, the hooks,
# the repo check and `python3 scripts/state.py bundle` read the same file). FAIL CLOSED: a missing or empty list, or a pattern grep cannot read, stops the bundle.
PAT="$ROOT/.githooks/secret-patterns.txt"
refuse() { rm -f "$OUT"; echo "ABORTED: $1" >&2; exit 1; }
[ -s "$PAT" ] || refuse "the shared list of key patterns .githooks/secret-patterns.txt is missing or empty, so keys cannot be checked. Restore it: git checkout -- .githooks/secret-patterns.txt"
echo "" | grep -Eqf "$PAT"; [ $? -le 1 ] || refuse ".githooks/secret-patterns.txt has a pattern grep cannot read, so keys cannot be checked reliably. Fix that file."
for f in "${SRC[@]}"; do
  grep -Eqf "$PAT" "$f" && refuse "a key-shaped string is in the source ${f#$ROOT/} (patterns: .githooks/secret-patterns.txt). Nothing was written. Remove it from that file, then run again."
done
grep -Eqf "$PAT" "$OUT" && refuse "a key-shaped string is in the git log or status output that was added to the bundle (patterns: .githooks/secret-patterns.txt). Nothing was written."
echo "Wrote ${OUT#$ROOT/} ($(wc -l < "$OUT") lines). Paste it into any LLM together with continuity/BOOTSTRAP_PROMPT.md."
