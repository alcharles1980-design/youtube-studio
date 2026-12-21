#!/usr/bin/env bash
# Installs or updates the agent-team structure in a repo.
#   bash scripts/install.sh <repo> [--project <name>] [--public]   first install; never overwrites existing files
#   bash scripts/install.sh <repo> --update [--public]              refresh SHARED files only
#       An update REFUSES (changes nothing, exits 3, lists the files) when a shared file in the repo differs from the template's
#       AND was changed here since it was installed (or the repo has no .agent-team-manifest, so that cannot be known). To go on:
#         --overwrite PATH   (repeatable; a folder name covers everything under it)   or   --overwrite-all
#       --dry-run (only with --update; alone it is refused, since a first install has no dry run) prints that list and changes NOTHING.
#       A template change to AGENTS.md is reported like any other shared file (a repo that keeps its own AGENTS.md is merged, not overwritten).
#       --overwrite and --overwrite-all print one loud line each: they replace local changes. The manifest (.agent-team-manifest: sha256 of each file as installed) is written by install and update.
#
#   --project <name>  copy ONLY that project's charter (other projects' charters stay in the template)
#   --public          for public repos (e.g. AQA): no project registry of other repos, no Supabase project ids,
#                     no key-location map. Integration cards keep only the gotchas.
#
# --update never touches the repo's own: sessions/, memory/, learning/ data, projects/, ops/, data/feeds.yaml,
# skills BACKLOG, skills' LEARNINGS.md, project-made skills and their INDEX rows, root CLAUDE.md, .env, settings.local.json
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
DST="${1:?usage: install.sh <repo> [--update] [--project <name>] [--public]}"; shift
MODE="install"; PROJECT=""; PUBLIC=0; ALLOW=(); ALLOW_ALL=0; DRYRUN=0
while [ $# -gt 0 ]; do
  case "$1" in --update) MODE="update";; --project) PROJECT="${2:?--project needs a name}"; shift;; --public) PUBLIC=1;;
    --overwrite) ALLOW+=("${2:?--overwrite needs a path}"); shift;; --overwrite-all) ALLOW_ALL=1;; --dry-run) DRYRUN=1;;
    *) echo "unknown option $1"; exit 1;; esac; shift
done
[ "$DRYRUN" = 0 ] || [ "$MODE" = update ] || { echo "install: --dry-run works only with --update (a first install only creates files that are missing and overwrites nothing). Nothing was changed."; exit 2; }
[ "$ALLOW_ALL" = 0 ] || echo "install: !!! --overwrite-all: every locally changed shared file will be replaced by the template's !!!" >&2
[ ${#ALLOW[@]} = 0 ] || echo "install: !!! --overwrite: replacing local changes in: ${ALLOW[*]} !!!" >&2
[ -d "$DST/.git" ] || [ -f "$DST/.git" ] || { echo "Not a git repo: $DST"; exit 1; }
[ -d "$SRC/projects/agent-team-template" ] && [ -f "$SRC/VERSION" ] || { echo "Run install.sh from the agent-team-template repo, not from a repo it was installed into ($SRC)."; exit 1; }
VER=$(cat "$SRC/VERSION")

SHARED_DIRS=".claude/agents .claude/hooks .claude/commands .githooks .github/ISSUE_TEMPLATE playbooks templates continuity tests"
SHARED_FILES="GEMINI.md .claude/CLAUDE.md .claude/settings.json .gitattributes requirements-agent-team.txt
  .github/PULL_REQUEST_TEMPLATE.md .github/workflows/validate.yml .github/workflows/health.yml
  .github/workflows/archive-session.yml .github/workflows/learn.yml .github/workflows/secret-scan.yml
  scripts/__init__.py scripts/handoff.sh scripts/check_feeds.py scripts/package_skill.sh scripts/install.sh
  scripts/session.sh scripts/worktree.sh scripts/metrics.py scripts/manifest.py scripts/fingerprint.sh
  scripts/retro.py scripts/learn.py scripts/skill_lint.py scripts/upstream.sh scripts/ci_status.sh
  scripts/adapter.py scripts/repo_ci.sh scripts/ship.sh scripts/clock.py data/contracts/_TEMPLATE.md
  learning/LOOP.md learning/retro.schema.json"

COPIED=$(mktemp)   # every file this run copies (only these are scrubbed by --public; the repo's own files are never touched)
MANIFEST="$DST/.agent-team-manifest"; DRY=0; REFUSED=$(mktemp)
sha_of() { sha256sum "$1" | cut -d' ' -f1; }
allowed() { local a; for a in ${ALLOW[@]+"${ALLOW[@]}"}; do [ "$1" = "$a" ] && return 0; case "$1" in "${a%/}"/*) return 0 ;; esac; done; return 1; }
# blocked <rel>: 0 when an update would overwrite a file that differs from the template's AND was changed here since install
blocked() {
  [ "$MODE" = update ] && [ -e "$DST/$1" ] || return 1
  cmp -s "$SRC/$1" "$DST/$1" && return 1
  [ "$ALLOW_ALL" = 1 ] && return 1
  allowed "$1" && return 1
  local rec; rec=$(awk -v p="$1" 'substr($0, 67) == p { print substr($0, 1, 64) }' "$MANIFEST" 2>/dev/null | head -n 1)
  [ -n "$rec" ] && [ "$(sha_of "$DST/$1")" = "$rec" ] && return 1
  return 0
}
copy_file()  { if blocked "$1"; then echo "$1" >> "$REFUSED"; return; fi; [ "$DRY" = 1 ] && return; mkdir -p "$(dirname "$DST/$1")"; cp "$SRC/$1" "$DST/$1"; echo "$1" >> "$COPIED"; }
copy_new()   { [ -e "$DST/$1" ] || copy_file "$1"; }
# Copy a directory tree; LEARNINGS.md (per-repo lesson logs) is never copied either way
copy_tree()  { # copy_tree <rel-dir> <overwrite 0|1>
  ( cd "$SRC" && find "$1" -type f ! -name LEARNINGS.md ) | while IFS= read -r f; do
    if [ "$2" = 1 ] || [ ! -e "$DST/$f" ]; then
      if blocked "$f"; then echo "$f" >> "$REFUSED"; continue; fi
      [ "$DRY" = 1 ] && continue
      mkdir -p "$DST/$(dirname "$f")"; cp "$SRC/$f" "$DST/$f"; echo "$f" >> "$COPIED"
    fi
  done
}
# INDEX.md: template rows + the repo's own project-made skill rows (kept under "## Project skills")
merge_index() {
  [ "$DRY" = 1 ] && return
  python3 - "$SRC/.claude/skills/INDEX.md" "$DST/.claude/skills/INDEX.md" <<'PY'
import sys, re, pathlib
src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
tpl = src.read_text()
names = set(re.findall(r"^\| ([a-z0-9-]+) \|", tpl, re.M))
own = []
if dst.exists():
    own = [l for l in dst.read_text().splitlines()
           if (m := re.match(r"^\| ([a-z0-9-]+) \|", l)) and m.group(1) not in names and m.group(1) != "Skill"]
out = tpl.rstrip() + ("\n\n## Project skills (made in this repo)\n| Skill | Use when | Project | Version | Last verified |\n|---|---|---|---|---|\n" + "\n".join(own) + "\n" if own else "\n")
dst.parent.mkdir(parents=True, exist_ok=True); dst.write_text(out)
PY
}

# AGENTS.md: ours if the repo has none (or ours, from an earlier install); otherwise keep THEIRS and insert/refresh
# a marked agent-team block, so the repo's own entry point and rules stay first.
merge_agents() {
  local A="$DST/AGENTS.md"
  # the repo's AGENTS.md is the template's own (or ours from an earlier install): a whole-file copy, subject to the same "changed here" refusal as every
  # shared file, in the dry pass too, so a template change to it is REPORTED, never skipped without a word
  if [ ! -e "$A" ] || head -n 1 "$A" | grep -q '^# AGENTS.md: the universal entry point'; then copy_file AGENTS.md; return; fi
  [ "$DRY" = 1 ] && return
  local BEFORE; BEFORE=$(sha_of "$A")
  python3 - "$A" "$SRC/templates/agents-block.md" <<'PY'
import sys, re, pathlib
a, b = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]).read_text().strip() + "\n"
t = a.read_text()
if "<!-- agent-team:begin" in t:
    t = re.sub(r"<!-- agent-team:begin.*?<!-- agent-team:end -->\n?", lambda m: b, t, flags=re.S)
else:
    t = t.rstrip() + "\n\n" + b
a.write_text(t)
PY
  [ "$BEFORE" = "$(sha_of "$A")" ] || echo "install: AGENTS.md is the repo's own: only its marked agent-team block was refreshed from the template (the rest is yours); see: git diff AGENTS.md"
  echo "AGENTS.md" >> "$COPIED"; : > "$COPIED.merged"
}
# .agent-team.yaml: created once from the template, with project/public filled in; never overwritten
make_adapter() {
  [ -e "$DST/.agent-team.yaml" ] && return
  sed -e "s/^project: \"\"/project: \"${PROJECT}\"/" -e "s/^public: false/public: $([ "$PUBLIC" = 1 ] && echo true || echo false)/" \
    "$SRC/templates/agent-team.yaml" > "$DST/.agent-team.yaml"
  # Detect what the repo already has, so nothing gets a second copy
  local found=""
  for f in HANDOVER.md docs/HANDOVER.md STATE.md; do [ -f "$DST/$f" ] && { echo "state_file: $f" >> "$DST/.agent-team.yaml"; found="$found $f"; break; }; done
  for f in DECISIONS.md docs/DECISIONS.md; do [ -f "$DST/$f" ] && { echo "decisions_file: $f" >> "$DST/.agent-team.yaml"; found="$found $f"; break; }; done
  for f in docs/LEARNINGS.md LEARNINGS.md; do [ -f "$DST/$f" ] && { echo "learnings_file: $f" >> "$DST/.agent-team.yaml"; found="$found $f"; break; }; done
  [ -f "$DST/tools/session.py" ] && printf 'session_start: python tools/session.py start\nsession_end: python tools/session.py end\n' >> "$DST/.agent-team.yaml" && found="$found tools/session.py"
  if [ -d "$DST/tests" ] && ls "$DST"/tests/test_*.py >/dev/null 2>&1; then
    echo "test: python -m pytest -q tests/" >> "$DST/.agent-team.yaml"; found="$found pytest"
    [ -f "$DST/requirements.txt" ] && printf 'ci_setup: |\n  pip install -q -r requirements.txt\n' >> "$DST/.agent-team.yaml"
  fi
  echo "Created .agent-team.yaml${found:+ (found in this repo:$found)}. Review it: python scripts/adapter.py show"
}

do_update() {
  OLD=$(cat "$DST/.agent-team-version" 2>/dev/null || echo none)
  for d in $SHARED_DIRS; do copy_tree "$d" 1; done
  for s in "$SRC"/.claude/skills/*/; do copy_tree ".claude/skills/$(basename "$s")" 1; done
  for f in $SHARED_FILES; do copy_file "$f"; done
  [ "$PUBLIC" = 1 ] || copy_tree integrations 1
  copy_new .gitleaks.toml
  merge_index; merge_agents
  [ "$DRY" = 1 ] && return
  echo "$VER" > "$DST/.agent-team-version"
  echo "Updated the shared files in $DST: $OLD → $VER (repo-specific state untouched)."
}
if [ "$MODE" = update ]; then
  DRY=1; do_update; DRY=0               # pass 1 changes nothing: it only finds the files an update would overwrite although they changed here
  if [ -s "$REFUSED" ]; then
    echo "install: the update would OVERWRITE $(sort -u "$REFUSED" | wc -l | tr -d ' ') file(s) that differ from the template and were changed in this repo since they were installed:" >&2
    sort -u "$REFUSED" | sed 's/^/  /' >&2
    echo "Nothing was changed. See a difference:  diff $SRC/<file> $DST/<file>" >&2
    echo "To overwrite chosen files:  bash scripts/install.sh $DST --update --overwrite <file> [--overwrite <file2> ...]   (a folder name covers its files)" >&2
    echo "To overwrite all of them (you have read the list):  --overwrite-all. To keep a local change, leave the file out and port the template's change by hand." >&2
    rm -f "$REFUSED" "$COPIED" "$COPIED.merged"; exit 3
  fi
  [ "$DRYRUN" = 1 ] && { echo "install: dry run: the update would overwrite no locally changed file. Nothing was changed."; rm -f "$REFUSED" "$COPIED" "$COPIED.merged"; exit 0; }
  do_update
else
  for d in .claude .githooks playbooks templates continuity tests scripts; do copy_tree "$d" 0; done
  # Data: an empty catalogue for this repo (the template's feeds are the lab's, not every repo's)
  mkdir -p "$DST/data/contracts"; copy_new data/contracts/_TEMPLATE.md
  [ -e "$DST/data/feeds.yaml" ] || printf '# Data feeds for this repo (see data/CATALOG.md and scripts/check_feeds.py)\nfeeds: []\n' > "$DST/data/feeds.yaml"
  [ -e "$DST/data/CATALOG.md" ] || { sed -n '1,4p' "$SRC/data/CATALOG.md"; printf '| Feed id | Source | What | Freshness | Contract | Consumers |\n|---|---|---|---|---|---|\n\n'; sed -n '/^## Rules for all data/,$p' "$SRC/data/CATALOG.md"; } > "$DST/data/CATALOG.md"
  copy_tree .github/ISSUE_TEMPLATE 0
  for f in .github/PULL_REQUEST_TEMPLATE.md .github/workflows/validate.yml .github/workflows/health.yml \
           .github/workflows/archive-session.yml .github/workflows/learn.yml .github/workflows/secret-scan.yml; do copy_new "$f"; done
  merge_index
  # Fresh per-repo state: templates only, never the template repo's own sessions, ledgers, retros or lessons
  mkdir -p "$DST/sessions/active" "$DST/sessions/logs" "$DST/learning/retros" "$DST/memory" "$DST/ops"
  copy_new sessions/_template.md; touch "$DST/sessions/logs/.gitkeep" "$DST/learning/retros/.gitkeep"
  [ -e "$DST/sessions/costs.csv" ] || head -n 1 "$SRC/sessions/costs.csv" > "$DST/sessions/costs.csv"
  copy_new learning/LOOP.md; copy_new learning/retro.schema.json
  [ -e "$DST/learning/RESOLVED.md" ] || head -n 4 "$SRC/learning/RESOLVED.md" > "$DST/learning/RESOLVED.md"
  [ -e "$DST/memory/MEMORY.md" ] || printf '# MEMORY.md: what the team has learned in this repo (durable only)\n\nOne line per learning, dated. Task status goes in sessions/. scripts/learn.py adds retro lessons below.\n' > "$DST/memory/MEMORY.md"
  if [ ! -e "$DST/DECISIONS.md" ] && [ ! -e "$DST/docs/DECISIONS.md" ]; then
    [ -e "$DST/memory/DECISIONS.md" ] || head -n 4 "$SRC/memory/DECISIONS.md" > "$DST/memory/DECISIONS.md"
  fi
  # Skill backlog: this repo's own (the template's candidates are the template's)
  sed -n '1,/^|---/p' "$SRC/.claude/skills/BACKLOG.md" > "$DST/.claude/skills/BACKLOG.md"; printf '\n## Done\n' >> "$DST/.claude/skills/BACKLOG.md"
  [ -e "$DST/ops/SCHEDULES.md" ] || sed -n '1,6p;/^## Rules/,$p' "$SRC/ops/SCHEDULES.md" > "$DST/ops/SCHEDULES.md"
  # Projects: the template, and only the named project's charter
  mkdir -p "$DST/projects"; copy_tree projects/_template 0
  if [ -n "$PROJECT" ]; then
    if [ -d "$SRC/projects/$PROJECT" ]; then copy_tree "projects/$PROJECT" 0
    else cp -Rn "$SRC/projects/_template" "$DST/projects/$PROJECT"; echo "New project folder projects/$PROJECT from the template."; fi
  fi
  if [ "$PUBLIC" = 1 ]; then
    [ -e "$DST/projects/REGISTRY.md" ] || printf '# Project registry\n\n| Project | Folder |\n|---|---|\n| %s | projects/%s |\n' "${PROJECT:-this repo}" "${PROJECT:-}" > "$DST/projects/REGISTRY.md"
    mkdir -p "$DST/integrations"; copy_new integrations/_template.md
    [ -e "$DST/integrations/REGISTRY.md" ] || printf '# Integrations\n\nPublic repo: key locations and project ids are kept in the private template, not here.\nAdd cards from integrations/_template.md (gotchas and health checks only).\n' > "$DST/integrations/REGISTRY.md"
    [ -e "$DST/.env.example" ] || grep -E '^[A-Z_]+=' "$SRC/.env.example" | sed 's/=.*/=/' > "$DST/.env.example"
  else
    copy_new projects/REGISTRY.md; copy_tree integrations 0; copy_new .env.example; copy_new .mcp.json.example
  fi
  for f in GEMINI.md .gitattributes requirements-agent-team.txt .gitleaks.toml; do copy_new "$f"; done
  merge_agents; make_adapter
  touch "$DST/.gitignore"
  while IFS= read -r line; do grep -qxF "$line" "$DST/.gitignore" || echo "$line" >> "$DST/.gitignore"; done < "$SRC/.gitignore"
  echo "$VER" > "$DST/.agent-team-version"
  [ -f "$DST/CLAUDE.md" ] && echo "NOTE: root CLAUDE.md exists. Both load: keep repo-specific rules there, shared rules in .claude/CLAUDE.md + AGENTS.md."
  echo "Installed agent-team $VER in $DST. Next: follow playbooks/operations/onboard-repo.md."
fi
if [ "$PUBLIC" = 1 ]; then   # scrub infrastructure details from the files we copied
  REFS="haeqzegdlwry""vaecanrn|nvnroghviev""razoplihe|tytrmjjucq""ijzcrbwjfm"
  while IFS= read -r f; do
    [ -f "$DST/$f" ] && grep -Eq "app_""config|$REFS" "$DST/$f" 2>/dev/null || continue
    sed -i -E -e "s/($REFS)/<project-ref>/g" -e "s/Supabase .app_""config./the private key store/g" -e "s/app_""config/the private key store/g" "$DST/$f"
  done < "$COPIED"
fi
# Manifest: the sha256 of every file this run copied, as it now stands (after any public scrub), so the next update can tell a file
# changed in this repo from one that is still as installed. AGENTS.md is in it only when it was copied whole (a merged one is not).
if [ -s "$COPIED" ]; then
  touch "$MANIFEST"
  { if [ -e "$COPIED.merged" ]; then sort -u "$COPIED" | grep -vx 'AGENTS.md' || true; else sort -u "$COPIED"; fi; } | while IFS= read -r f; do
    [ -f "$DST/$f" ] || continue
    awk -v p="$f" 'substr($0, 67) != p' "$MANIFEST" > "$MANIFEST.new" 2>/dev/null || true
    printf '%s  %s\n' "$(sha_of "$DST/$f")" "$f" >> "$MANIFEST.new"; mv "$MANIFEST.new" "$MANIFEST"
  done
fi
rm -f "$COPIED" "$COPIED.merged" "$REFUSED"
chmod +x "$DST"/.claude/hooks/*.sh "$DST"/scripts/*.sh "$DST"/.githooks/* 2>/dev/null || true
git -C "$DST" config core.hooksPath .githooks   # git hooks apply to every tool and LLM that commits
command -v jq >/dev/null || echo "WARNING: jq is not installed. The hooks need it."
python3 -c 'import yaml' 2>/dev/null || echo "NOTE: pip install -r requirements-agent-team.txt"
