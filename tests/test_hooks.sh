#!/usr/bin/env bash
# Self-test for the guardrails. Runs locally and in CI. Exit 1 on any failure.
cd "$(dirname "$0")/.."
# Never inherit a caller's git location (a hook run from a linked worktree exports an absolute GIT_DIR): every "git"
# below must act on the scratch folders this script makes, never on the real repository (14 Dec 2026).
unset $(git rev-parse --local-env-vars 2>/dev/null)
export CLAUDE_PROJECT_DIR=$(mktemp -d)   # sandbox: guardrail tests must not write to the real ledger
H=.claude/hooks/pre-tool-use.sh
FAIL=0
# Copy the working folder WITHOUT its git-ignored files (19 Dec 2026: a full `cp -R .` copied WORK/ (5.9 GB of renders and chunk
# caches) into /tmp and filled the disk, so the self-commit test failed with "No space left on device"). Tracked files plus untracked
# files that are not ignored: exactly what `git add -A` could see in the copy.
copy_tree() { mkdir -p "$1"; git ls-files -z -co --exclude-standard | tar --null --ignore-failed-read -T - -cf - 2>/dev/null | tar -xf - -C "$1"; }
FAKEPK="PK""ABCDEFGHIJKLMNOPQRST"      # built at run time: no whole key-shaped string is left in this tracked file (G20 scan)
expect() { # expect <exit> <decision|-> <json> <label>
  OUT=$(echo "$3" | bash $H 2>/dev/null); CODE=$?
  DEC=$(echo "$OUT" | jq -r '.hookSpecificOutput.permissionDecision // "-"' 2>/dev/null || echo -)
  if [ "$CODE" = "$1" ] && [ "${DEC:--}" = "$2" ]; then echo "ok   $4"; else echo "FAIL $4 (exit=$CODE decision=$DEC)"; FAIL=1; fi
}
B='{"tool_name":"Bash","tool_input":{"command":"'
W='{"tool_name":"Write","tool_input":{'
expect 2 - "${B}curl -X POST https://api.alpaca.markets/v2/orders\"}}" "blocks live Alpaca"
expect 0 - "${B}curl https://paper-api.alpaca.markets/v2/orders\"}}"   "allows paper Alpaca"
expect 0 - "${B}curl https://data.alpaca.markets/v2/stocks/bars\"}}"   "allows Alpaca data"
expect 2 - "${B}git push --force origin x\"}}"                         "blocks force push"
expect 2 - "${B}git push origin main\"}}"                              "blocks push to main"
expect 0 ask "${B}git config agentteam.allowMainPush true\"}}"           "asks before the main-push block is switched off"
expect 0 - "${B}git push origin feature-x\"}}"                         "allows branch push"
expect 0 ask "${B}hf jobs run --flavor a100 python x.py\"}}"           "asks on paid compute"
expect 0 ask "${B}npx wrangler deploy\"}}"                             "asks on deploy"
expect 0 ask "${B}psql -c 'drop table prices'\"}}"                     "asks on destructive SQL"
expect 2 - "${W}\"file_path\":\"a.py\",\"content\":\"K=${FAKEPK}\"}}" "blocks key in file"
expect 2 - "${W}\"file_path\":\"a.sql\",\"content\":\"select pg_sleep(5)\"}}"      "blocks pg_sleep in SQL"
expect 0 - "${W}\"file_path\":\"MEMORY.md\",\"content\":\"never use pg_sleep\"}}"  "allows pg_sleep in notes"
expect 2 - "${W}\"file_path\":\".env\",\"content\":\"x\"}}"                         "blocks .env write"

# Post hook: syntax check and the truncation warning
TMP=$(mktemp -d); echo 'def f(:' > "$TMP/bad.py"
echo "{\"tool_name\":\"Write\",\"tool_input\":{\"file_path\":\"$TMP/bad.py\"}}" | bash .claude/hooks/post-tool-use.sh 2>/dev/null
[ $? = 2 ] && echo "ok   catches Python syntax error" || { echo "FAIL syntax check"; FAIL=1; }
echo '{"tool_name":"Bash","tool_input":{"command":"q"},"tool_response":{"stdout":"fetched 1000 rows"}}' | bash .claude/hooks/post-tool-use.sh 2>/dev/null
[ $? = 2 ] && echo "ok   flags 1000-row cap" || { echo "FAIL truncation flag"; FAIL=1; }

for f in .claude/hooks/*.sh scripts/*.sh; do bash -n "$f" || { echo "FAIL syntax $f"; FAIL=1; }; done
jq empty .claude/settings.json || FAIL=1
# Every agent and skill has name + description front matter
for f in .claude/agents/*.md .claude/skills/*/SKILL.md; do
  head -5 "$f" | grep -q '^name:' && head -5 "$f" | grep -q '^description:' || { echo "FAIL frontmatter $f"; FAIL=1; }
done
# --- Continuity, skills, integrations, data ---
# Every state.json has the schema's required keys
REQ=$(jq -r '.required[]' continuity/state.schema.json)
for s in sessions/active/*.state.json; do
  [ -e "$s" ] || continue
  for k in $REQ; do jq -e "has(\"$k\")" "$s" >/dev/null || { echo "FAIL $s missing $k"; FAIL=1; }; done
done && echo "ok   state.json files match schema keys"
# The handoff bundle builds (into a temp file: nothing in the repo root is created or removed) and has the key sections and its closing line
BUNDLE=$(mktemp); python3 scripts/state.py bundle --out "$BUNDLE" >/dev/null 2>&1
grep -q "TAKE-OVER" "$BUNDLE" && grep -q "STATE NOW" "$BUNDLE" && grep -q "OPEN ASKS" "$BUNDLE" && grep -q "DECISIONS" "$BUNDLE" && tail -n 1 "$BUNDLE" | grep -q '^END OF BUNDLE' \
  && echo "ok   handoff bundle builds (TAKE-OVER, STATE NOW, OPEN ASKS, DECISIONS, END OF BUNDLE)" || { echo "FAIL handoff bundle"; FAIL=1; }
rm -f "$BUNDLE"
# Every skill in a folder is listed in INDEX.md
for d in .claude/skills/*/; do n=$(basename "$d"); grep -q "| $n |" .claude/skills/INDEX.md || { echo "FAIL skill $n not in INDEX.md"; FAIL=1; }; done
echo "ok   skills indexed"
# Integration registry links resolve
for l in $(grep -o '([a-z-]*\.md)' integrations/REGISTRY.md | tr -d '()' | sort -u); do [ -f "integrations/$l" ] || { echo "FAIL missing integrations/$l"; FAIL=1; }; done
echo "ok   integration cards exist"
# feeds.yaml parses and every feed has the required fields
if python3 -c 'import yaml' 2>/dev/null; then
  python3 - <<'PY' && echo "ok   feeds.yaml valid" || { echo "FAIL feeds.yaml"; exit 1; }
import yaml,sys
f=yaml.safe_load(open("data/feeds.yaml"))["feeds"]
need={"id","source","what","kind","max_age_hours"}
bad=[x.get("id") for x in f if not need<=set(x)]
ids=[x["id"] for x in f]
sys.exit(1 if bad or len(ids)!=len(set(ids)) else 0)
PY
  [ $? = 0 ] || FAIL=1
  python3 scripts/check_feeds.py --dry-run >/dev/null && echo "ok   check_feeds dry run" || { echo "FAIL check_feeds"; FAIL=1; }
else echo "skip feeds.yaml (pip install pyyaml)"; fi
# Project template is complete
for f in PROJECT STATE ROADMAP RUNBOOK CHANGELOG; do [ -f "projects/_template/$f.md" ] || { echo "FAIL template $f"; FAIL=1; }; done
echo "ok   project template complete"

# --- v4: git hooks for every tool, parallel worktrees, ops, provenance ---
G=$(mktemp -d); git -C "$G" init -q; git -C "$G" config user.email t@t; git -C "$G" config user.name t
cp -R .githooks continuity "$G"/; git -C "$G" config core.hooksPath .githooks
echo "KEY=\"${FAKEPK}\"" > "$G/a.py"; git -C "$G" add a.py
(cd "$G" && git commit -qm x >/dev/null 2>&1) && { echo "FAIL pre-commit let a key through"; FAIL=1; } || echo "ok   git pre-commit blocks keys (any tool)"
echo 'x = 1' > "$G/a.py"; git -C "$G" add a.py
(cd "$G" && git commit -qm x >/dev/null 2>&1) && echo "ok   git pre-commit allows clean commit" || { echo "FAIL pre-commit blocked clean commit"; FAIL=1; }
touch "$G/.env"; git -C "$G" add -f .env
(cd "$G" && git commit -qm y >/dev/null 2>&1) && { echo "FAIL pre-commit allowed .env"; FAIL=1; } || echo "ok   git pre-commit blocks .env"
git -C "$G" reset -q
printf '#!/usr/bin/env bash\necho "${X:+ it'"'"'s here}"\n' > "$G/trap.sh"; git -C "$G" add trap.sh
(cd "$G" && git commit -qm trap >/dev/null 2>&1) && { echo "FAIL pre-commit missed the \${:+} apostrophe trap"; FAIL=1; } || echo "ok   git pre-commit catches the \${:+} apostrophe trap (seen twice)"
git -C "$G" reset -q; rm -f "$G/trap.sh"
echo "KEY=" > "$G/.env.example"; git -C "$G" add .env.example
(cd "$G" && git commit -qm ex >/dev/null 2>&1) && echo "ok   git pre-commit allows .env.example" || { echo "FAIL pre-commit blocked .env.example"; FAIL=1; }
# the push hook refuses a ref that is not a commit (it cannot scan it), so the hook tests feed it a real one
psha() { git -C "$1" add -A >/dev/null 2>&1; git -C "$1" -c core.hooksPath=/dev/null -c user.name=t -c user.email=t@t commit -q --allow-empty -m p >/dev/null 2>&1; git -C "$1" rev-parse HEAD; }
# The template must be able to commit ITSELF with its own hooks (dogfood): no false positives on its own files
D=$(mktemp -d); copy_tree "$D/self"; rm -rf "$D/self/.git"; git -C "$D/self" init -q
# the media guard (PILOT_LESSONS 170) refuses a first commit of images already tracked in the real repo: leave those out of this copy
find "$D/self/content" "$D/self/WORK" -type f -regextype posix-extended -iregex '.*/(visuals|voice)/.*\.(jpg|jpeg|png|webp|gif|mp4|mov|webm|wav|mp3|m4a)' -delete 2>/dev/null
find "$D/self" -type f -size +5M -not -path '*/.git/*' -delete 2>/dev/null
git -C "$D/self" config core.hooksPath .githooks; git -C "$D/self" add -A
(cd "$D/self" && git -c user.name=t -c user.email=t@t commit -qm "self" -m "Agent: scriptwriter" >/dev/null 2>/tmp/self_err) \
  && echo "ok   the template commits itself through its own hooks" || { echo "FAIL self-commit: $(cat /tmp/self_err)"; FAIL=1; }
rm -rf "$D" /tmp/self_err
OUT=$(echo "refs/heads/main $(psha "$G") refs/heads/main 0000000000000000000000000000000000000000" | (cd "$G" && bash .githooks/pre-push 2>&1)) && { echo "FAIL pre-push allowed main"; FAIL=1; } || echo "ok   git pre-push blocks main"
git -C "$G" config agentteam.allowMainPush true
echo "refs/heads/main $(psha "$G") refs/heads/main 0000000000000000000000000000000000000000" | (cd "$G" && bash .githooks/pre-push >/dev/null 2>&1) && echo "ok   pre-push main opt-out works" || { echo "FAIL opt-out"; FAIL=1; }
# Worktree flow
mkdir -p "$G/sessions/active" "$G/scripts"; cp sessions/_template.md "$G/sessions/"; cp scripts/worktree.sh "$G/scripts/"
WT_OUT=$(cd "$G" && bash scripts/worktree.sh new feat-x "Test objective" 2>&1)
WT_DIR="$(dirname "$G")/$(basename "$G")-feat-x"
grep -q "Test objective" "$WT_DIR/sessions/active/feat-x.md" 2>/dev/null && echo "ok   worktree.sh creates an isolated chat folder" || { echo "FAIL worktree: $WT_OUT"; FAIL=1; }
git -C "$G" worktree remove --force "$WT_DIR" 2>/dev/null; rm -rf "$G"
# Ops, metrics, manifest
python3 scripts/metrics.py --days 1 >/dev/null && echo "ok   metrics.py runs" || { echo "FAIL metrics"; FAIL=1; }
M=$(mktemp); echo "a,b" > "$M"; python3 scripts/manifest.py "$M" --feeds alpaca_bars_1min >/dev/null && jq -e '.feeds[0]=="alpaca_bars_1min"' "$M.manifest.json" >/dev/null \
  && echo "ok   manifest.py writes provenance" || { echo "FAIL manifest"; FAIL=1; }; rm -f "$M" "$M.manifest.json"
# Consistency: every command named in CLAUDE.md exists; every project folder is registered; context budget
for c in $(grep -oE '(^| )/[a-z-]+' .claude/CLAUDE.md | tr -d ' ' | grep -E '^/(new-|resume|status|handover|handoff|skills|health|check|sweep|experiment|validate|audit|costs|metrics)' | sort -u); do
  [ -f ".claude/commands${c}.md" ] || { echo "FAIL command $c listed but missing"; FAIL=1; }
done; echo "ok   all listed commands exist"
for d in projects/*/; do n=$(basename "$d"); [ "$n" = _template ] && continue
  [ -f "$d/PROJECT.md" ] && grep -q "projects/$n" projects/REGISTRY.md || { echo "FAIL project $n not chartered/registered"; FAIL=1; }
done; echo "ok   every project chartered + registered"
L=$(cat AGENTS.md .claude/CLAUDE.md | wc -l); [ "$L" -lt 200 ] && echo "ok   context budget ($L lines < 200)" || { echo "FAIL context budget $L"; FAIL=1; }
[ "$(wc -l < memory/MEMORY.md)" -lt 150 ] || echo "warn MEMORY.md over 150 lines: learn.py queues a condense task"
for f in .githooks/*; do case "$f" in *.txt|*/__pycache__) continue;; *.py) python3 -c "import ast,sys; ast.parse(open(sys.argv[1]).read())" "$f" || { echo "FAIL syntax $f"; FAIL=1; }; continue;; esac; bash -n "$f" || { echo "FAIL syntax $f"; FAIL=1; }; done

# --- v5.1: the learning loop, end to end, in a sandbox copy (never touches the real memory or skills) ---
S=$(mktemp -d); copy_tree "$S/kit"; rm -rf "$S/kit/.git" "$S/kit/learning/retros"/*.jsonl "$S/kit/learning/processed.txt" "$S/kit/sessions/ledger"
# the sandbox must not read the live repo's own lessons (a repeated V13 in the real gate_log is an urgent item of the real repo, not of this test): keep only the log's header
head -n 1 "$S/kit/evals/gate_log.csv" > "$S/kit/evals/gate_log.new" && mv "$S/kit/evals/gate_log.new" "$S/kit/evals/gate_log.csv"
SK="$S/kit"
( cd "$SK" && git init -q -b lt && git add -A && git -c user.name=t -c user.email=t@t commit -qm base --no-verify ) >/dev/null 2>&1
sx() { ( cd "$SK" && "$@" ); }
stop_rc() { echo '{"stop_hook_active":false}' | CLAUDE_PROJECT_DIR="$SK" bash "$SK/.claude/hooks/stop.sh" 2>/tmp/lt_err; echo $?; }
CLAUDE_PROJECT_DIR="$SK" bash "$SK/.claude/hooks/session-start.sh" >/dev/null 2>&1
# the Stop hook also needs the generated state current and an objective on the session file (scripts/state.py): set both in the sandbox, commit, and start the session again
sx python3 scripts/state.py objective "Sandbox objective" --task "sandbox task" >/dev/null 2>&1; sx python3 scripts/state.py write >/dev/null 2>&1
sx git add -A; sx git -c user.name=t -c user.email=t@t commit -qm state --no-verify >/dev/null 2>&1
CLAUDE_PROJECT_DIR="$SK" bash "$SK/.claude/hooks/session-start.sh" >/dev/null 2>&1
[ "$(stop_rc)" = 0 ] && echo "ok   no work this session → no retro demanded" || { echo "FAIL stop on a question-only session"; FAIL=1; }
echo "x" > "$SK/newfile.py"
[ "$(stop_rc)" = 2 ] && grep -q "RETRO" /tmp/lt_err && echo "ok   Stop hook demands a retro after work" || { echo "FAIL stop retro gate"; FAIL=1; }
sx git add -A; sx git -c user.name=t -c user.email=t@t commit -qm work --no-verify
[ "$(stop_rc)" = 2 ] && echo "ok   committing does NOT bypass the retro" || { echo "FAIL commit bypassed retro"; FAIL=1; }
sx python3 scripts/retro.py --task t1 --outcome partial --model test --skill check:fail:"missed call site":"grep all sites first" \
    --gotcha "Alpaca options trades need start=" --procedure "rebuild adv lists:6" --correction "P26: use the four lists not five" --correction-from "test fixture, not Albert" >/dev/null || { echo "FAIL retro.py"; FAIL=1; }
sx python3 scripts/retro.py --task t1b --outcome partial --model test --procedure "rebuild adv lists:6" --correction "P26: use the four lists not five" --correction-from "test fixture, not Albert" >/dev/null
sx python3 scripts/learn.py >/dev/null
grep -q '| rebuild adv lists | 1×' "$SK/.claude/skills/BACKLOG.md" && echo "ok   re-recording in the same task counts once" || { echo "FAIL per-task counting"; FAIL=1; }
grep -q 'repeated correction' "$SK/learning/QUEUE.md" && { echo "FAIL same-task correction marked repeated"; FAIL=1; } || echo "ok   same-task correction is not a 'repeat'"
# Simulate a second, different task (other branch, next day) repeating the procedure and correction
sx python3 scripts/retro.py --json '{"task":"t2","outcome":"success","model":"test","branch":"other","utc":"2030-01-02T00:00:00+00:00","procedures":[{"name":"rebuild adv lists"}],"corrections":["use the four lists not five"],"correction_flaws":{"use the four lists not five":"P26"},"correction_sources":{"use the four lists not five":"test fixture, not Albert"},"gotchas":["Alpaca options trades need start=","Timeouts"],"scope":"general"}' >/dev/null
sx python3 scripts/learn.py >/dev/null
grep -q '| rebuild adv lists | 2×' "$SK/.claude/skills/BACKLOG.md" && grep -q 'promote `rebuild adv lists`' "$SK/learning/QUEUE.md" \
  && echo "ok   repeated procedure across tasks → BACKLOG 2× → promote" || { echo "FAIL procedure counting"; FAIL=1; }
[ "$(grep -c 'Alpaca options trades need start=' "$SK/memory/MEMORY.md")" = 1 ] && echo "ok   gotchas → MEMORY (de-duplicated)" || { echo "FAIL gotcha de-dup"; FAIL=1; }
grep -q '· Timeouts ' "$SK/memory/MEMORY.md" && echo "ok   short lessons are not swallowed as duplicates" || { echo "FAIL short lesson dropped"; FAIL=1; }
grep -q '^- \[ \].*\*\*fail\*\*.*missed call site' "$SK/.claude/skills/check/LEARNINGS.md" && echo "ok   skill feedback → skills/check/LEARNINGS.md" || { echo "FAIL skill lesson routing"; FAIL=1; }
grep -q 'Alpaca options' "$SK/learning/UPSTREAM.md" 2>/dev/null && echo "ok   scope general → UPSTREAM.md" || { echo "FAIL upstream"; FAIL=1; }
sx python3 scripts/learn.py | grep -q '0 new retro' && echo "ok   learn.py is idempotent" || { echo "FAIL idempotence"; FAIL=1; }
sx python3 scripts/learn.py --check-urgent >/dev/null; [ $? = 3 ] && grep -q 'repeated correction' "$SK/learning/QUEUE.md" \
  && echo "ok   failed skill + repeated correction → urgent" || { echo "FAIL urgent detection"; FAIL=1; }
sx python3 scripts/retro.py --task t3 --outcome success --model test >/dev/null      # retro now matches the work
[ "$(stop_rc)" = 2 ] && grep -q "urgent" /tmp/lt_err && echo "ok   Stop hook then requires urgent fixes" || { echo "FAIL stop urgent gate"; FAIL=1; }
# skill-smith applies the fix and records the resolved correction
sed -i 's/^- \[ \]\(.*\)$/- [x]\1 applied in v1.0.1/' "$SK/.claude/skills/check/LEARNINGS.md"
echo "- P26 :: AGENTS.md vocabulary :: 2031-01-01" >> "$SK/learning/RESOLVED.md"      # a flaw id (a NEW correction cannot be filed as resolved); dated after the simulated second task
[ "$(stop_rc)" = 0 ] && echo "ok   resolved items clear the queue; Stop passes" || { echo "FAIL stop after resolution: $(cat /tmp/lt_err)"; FAIL=1; }
echo '{"tool_name":"Skill","tool_input":{"skill":"pattern-scan"}}' | CLAUDE_PROJECT_DIR="$SK" bash "$SK/.claude/hooks/post-tool-use.sh"
grep -q 'skill_used,"pattern-scan"' "$SK"/sessions/ledger/*.csv && echo "ok   skill usage is logged" || { echo "FAIL skill usage log"; FAIL=1; }
for t in "No, that's wrong" "I said to use the four lists" "You forgot the weekly bars"; do
  echo "{\"prompt\":\"$t\"}" | CLAUDE_PROJECT_DIR="$SK" bash "$SK/.claude/hooks/user-prompt-submit.sh" | grep -q correction || { echo "FAIL missed correction: $t"; FAIL=1; }
done
for t in "Run it again." "no problem, continue" "Looks good"; do
  echo "{\"prompt\":\"$t\"}" | CLAUDE_PROJECT_DIR="$SK" bash "$SK/.claude/hooks/user-prompt-submit.sh" | grep -q correction && { echo "FAIL false correction: $t"; FAIL=1; }
done; echo "ok   correction detector (3 true, 3 false cases)"
python3 scripts/skill_lint.py >/dev/null && echo "ok   skill_lint passes" || { echo "FAIL skill_lint"; FAIL=1; }

# --- v5.1 guardrail fixes ---
P=.claude/hooks/pre-tool-use.sh
expect 2 - "${W}\"file_path\":\"bot.py\",\"content\":\"URL='https://api.alpaca.markets/v2/orders'\"}}" "blocks live endpoint written into code"
expect 0 - "${W}\"file_path\":\"notes.md\",\"content\":\"never call api.alpaca.markets\"}}"          "allows live endpoint mentioned in docs"
expect 0 - "${B}git push origin feature-main\"}}"                                                     "allows a branch named feature-main"
expect 2 - "${B}git push -u origin main\"}}"                                                          "blocks push -u origin main"
expect 2 - "${B}git push origin HEAD:main\"}}"                                                        "blocks push HEAD:main"
expect 2 - "${B}git push --force-with-lease origin x\"}}"                                             "blocks force-with-lease"
python3 -c "import sys; sys.path.insert(0,'scripts'); import check_feeds as c; v,_=c.expand('s={DAYS_AGO_7}'); assert v.startswith('s=20')" \
  && echo "ok   feed URLs get a dynamic start date" || { echo "FAIL feed date placeholder"; FAIL=1; }

if [ -d projects/agent-team-template ]; then   # installer tests need the full template (they run install.sh from here)
# --- Installer: fresh state, --project, --public, --update preserves repo learning ---
I=$(mktemp -d); git -C "$I" init -q
bash scripts/install.sh "$I" --project cycles-bot >/dev/null 2>&1
[ -f "$I/projects/cycles-bot/PROJECT.md" ] && [ ! -d "$I/projects/alpha-quant-analytics" ] && [ -f "$I/learning/LOOP.md" ] \
  && [ -z "$(ls "$I/learning/retros"/*.jsonl 2>/dev/null)" ] && [ -z "$(ls "$I/sessions/active"/*.md 2>/dev/null)" ] \
  && ! grep -q 'agent-team-template |' "$I/memory/DECISIONS.md" \
  && echo "ok   install: own charter only, fresh sessions/retros/decisions" || { echo "FAIL install fresh state"; FAIL=1; }
mkdir -p "$I/.claude/skills/my-skill"; printf -- '---\nname: my-skill\ndescription: x\n---\n' > "$I/.claude/skills/my-skill/SKILL.md"
echo "| my-skill | repo-made | cycles-bot | 1.0 | 2026-12-09 |" >> "$I/.claude/skills/INDEX.md"
printf '# check\n## Lessons\n- [ ] 2026-12-09 · repo lesson\n' > "$I/.claude/skills/check/LEARNINGS.md"
bash scripts/install.sh "$I" --update >/dev/null 2>&1
grep -q 'repo lesson' "$I/.claude/skills/check/LEARNINGS.md" && grep -q '| my-skill |' "$I/.claude/skills/INDEX.md" && grep -q '| retro |' "$I/.claude/skills/INDEX.md" \
  && echo "ok   --update keeps the repo's skill lessons and its own skills in INDEX" || { echo "FAIL update clobbered repo learning"; FAIL=1; }
J=$(mktemp -d); git -C "$J" init -q; bash scripts/install.sh "$J" --project alpha-quant-analytics --public >/dev/null 2>&1
LEAK="haeqzegdlwry""vaecanrn|app_""config"
echo "# AQA's own doc mentions app_""config" > "$J/OWN.md"; bash scripts/install.sh "$J" --update --public >/dev/null 2>&1
[ ! -f "$J/integrations/SECRETS.md" ] && ! grep -rEq "$LEAK" --exclude-dir=.git --exclude=OWN.md "$J" && grep -q "app_""config" "$J/OWN.md" \
  && echo "ok   --public scrubs key locations + project ids (and leaves the repo's own files alone)" || { echo "FAIL --public leaks infra details"; FAIL=1; }
# --- v5.2: adapter for repos that already have their own system (e.g. recipe-studio) ---
K=$(mktemp -d); git -C "$K" init -q
printf '# AGENTS.md - start here\nTheir own rules.\n' > "$K/AGENTS.md"; printf 'Decided things\n' > "$K/DECISIONS.md"
bash scripts/install.sh "$K" --project recipe-studio --public >/dev/null 2>&1
grep -q 'Their own rules' "$K/AGENTS.md" && [ "$(grep -c 'agent-team:begin' "$K/AGENTS.md")" = 1 ] \
  && echo "ok   existing AGENTS.md kept, agent-team block added once" || { echo "FAIL AGENTS.md merge"; FAIL=1; }
grep -q '^decisions_file: DECISIONS.md' "$K/.agent-team.yaml" && [ ! -e "$K/memory/DECISIONS.md" ] \
  && ! grep -q '| candidate |' "$K/.claude/skills/BACKLOG.md" \
  && echo "ok   install detects the repo's own DECISIONS.md (no second copy) and starts an empty skill backlog" || { echo "FAIL auto-detect / backlog"; FAIL=1; }
bash scripts/install.sh "$K" --update --public >/dev/null 2>&1
grep -q 'Their own rules' "$K/AGENTS.md" && [ "$(grep -c 'agent-team:begin' "$K/AGENTS.md")" = 1 ] \
  && echo "ok   --update refreshes the block without duplicating it" || { echo "FAIL AGENTS.md block on update"; FAIL=1; }
grep -q '^project: "recipe-studio"' "$K/.agent-team.yaml" && grep -q '^public: true' "$K/.agent-team.yaml" \
  && echo "ok   .agent-team.yaml created with project + public" || { echo "FAIL adapter file"; FAIL=1; }
grep -q 'feeds: \[\]' "$K/data/feeds.yaml" && ! grep -q alpaca "$K/data/CATALOG.md" "$K/memory/MEMORY.md" && [ ! -e "$K/data/contracts/alpaca_bars.md" ] \
  && echo "ok   non-lab repo gets an empty data catalogue and a clean MEMORY" || { echo "FAIL lab data leaked into repo"; FAIL=1; }
cat > "$K/.agent-team.yaml" <<'YML'
project: recipe-studio
public: true
state_file: HANDOVER.md
decisions_file: DECISIONS.md
session_start: echo REPO-START-RAN
session_end: "true"
test: echo REPO-TESTS-RAN
YML
echo "## 0 Now" > "$K/HANDOVER.md"
( cd "$K" && python3 scripts/adapter.py check >/dev/null && [ "$(python3 scripts/adapter.py get decisions_file)" = DECISIONS.md ] ) \
  && echo "ok   adapter check + get" || { echo "FAIL adapter.py"; FAIL=1; }
CLAUDE_PROJECT_DIR="$K" bash "$K/.claude/hooks/session-start.sh" 2>/dev/null | grep -q REPO-START-RAN \
  && CLAUDE_PROJECT_DIR="$K" bash "$K/.claude/hooks/session-start.sh" 2>/dev/null | grep -q '## 0 Now' \
  && echo "ok   session start runs the repo's own start command and shows its state file" || { echo "FAIL session-start adapter"; FAIL=1; }
bash "$K/scripts/repo_ci.sh" 2>/dev/null | grep -q REPO-TESTS-RAN && echo "ok   repo_ci runs the repo's own tests" || { echo "FAIL repo_ci"; FAIL=1; }
( cd "$K" && bash scripts/handoff.sh recipe-studio >/dev/null 2>&1 ) && grep -q 'Decided things' "$K/HANDOFF_BUNDLE.md" && grep -q '## 0 Now' "$K/HANDOFF_BUNDLE.md" \
  && echo "ok   handoff bundle uses the repo's own state + decisions files" || { echo "FAIL handoff adapter"; FAIL=1; }
rm -rf "$K"
else
  echo "skip installer + adapter-install tests (they run only in the template repo; this repo was installed from it)"
fi
# --- direct-push setting saved in the repo + guardrails switched on every session ---
M=$(mktemp -d); git -C "$M" init -q; cp -R .githooks scripts .claude "$M"/
echo "refs/heads/main $(psha "$M") refs/heads/main 0000000000000000000000000000000000000000" | (cd "$M" && bash .githooks/pre-push >/dev/null 2>&1) && { echo "FAIL main push allowed without the setting"; FAIL=1; }
printf 'allow_main_push: true\ntest: "true"\n' > "$M/.agent-team.yaml"      # a test line is required now: repo_ci.sh fails closed without one (G18)
echo "refs/heads/main $(psha "$M") refs/heads/main 0000000000000000000000000000000000000000" | (cd "$M" && bash .githooks/pre-push >/dev/null 2>&1) \
  && echo "ok   allow_main_push in .agent-team.yaml lets the pre-push hook allow main" || { echo "FAIL allow_main_push"; FAIL=1; }
git -C "$M" config --unset core.hooksPath 2>/dev/null
CLAUDE_PROJECT_DIR="$M" bash "$M/.claude/hooks/session-start.sh" >/dev/null 2>&1
[ "$(git -C "$M" config --get core.hooksPath)" = ".githooks" ] && echo "ok   session start switches the git hooks on in a fresh clone" || { echo "FAIL hooksPath not set"; FAIL=1; }
rm -rf "$M"
rm -rf "$S" "$I" "$J" /tmp/lt_err

# --- Setup review, 14 Dec 2026 (machinery + security fixes). Every key below is built at run time: no key-shaped literal in a tracked file. ---
rep() { printf '%s' "$2" | head -c "$1"; }
fill() { head -c "$1" < /dev/zero | tr '\0' "${2:-a}"; }
K_GOOGLE="AI""za$(fill 35 b)"; K_XAI="xa""i-$(fill 40 c)"; K_ANT="sk""-ant-$(fill 40 d)"; K_GEN="api""_key = '$(fill 28 e)'"; K_YA="ya""29.$(fill 40 f)"
# pre-commit: the families the old regex missed (a Google / YouTube key was committed AND pushed on 14 Dec)
N=$(mktemp -d); git -C "$N" init -q; git -C "$N" config user.email t@t; git -C "$N" config user.name t
cp -R .githooks continuity "$N"/; git -C "$N" config core.hooksPath .githooks
for kv in "google/YouTube AIza:$K_GOOGLE" "xAI:$K_XAI" "Anthropic sk-ant:$K_ANT" "generic api_key assignment:$K_GEN" "Google OAuth ya29:$K_YA"; do
  printf 'k = "%s"\n' "${kv#*:}" > "$N/k.py"; [ "${kv%%:*}" = "generic api_key assignment" ] && printf '%s\n' "${kv#*:}" > "$N/k.py"
  git -C "$N" add k.py
  (cd "$N" && git commit -qm k >/dev/null 2>&1) && { echo "FAIL pre-commit let a ${kv%%:*} key through"; FAIL=1; } || echo "ok   pre-commit blocks a ${kv%%:*} key"
  git -C "$N" reset -q
done
echo 'api_key = os.environ["X"]  # short or env reads are fine' > "$N/k.py"; git -C "$N" add k.py
(cd "$N" && git commit -qm ok >/dev/null 2>&1) && echo "ok   pre-commit allows an env read" || { echo "FAIL pre-commit blocked an env read"; FAIL=1; }
mkdir -p "$N/secrets"; echo x > "$N/secrets/a.txt"; git -C "$N" add -f secrets/a.txt
(cd "$N" && git commit -qm sec >/dev/null 2>&1) && { echo "FAIL pre-commit allowed secrets/"; FAIL=1; } || echo "ok   pre-commit blocks secrets/"
git -C "$N" reset -q; rm -f "$N/.githooks/secret-patterns.txt"; echo 'y = 2' > "$N/y.py"; git -C "$N" add y.py
(cd "$N" && git commit -qm nopat >/dev/null 2>&1) && { echo "FAIL pre-commit passed with no pattern file (must fail closed)"; FAIL=1; } || echo "ok   pre-commit fails closed when secret-patterns.txt is missing"
rm -rf "$N"
# pre-tool-use: the same families in written files
expect 2 - "${W}\"file_path\":\"a.py\",\"content\":\"K='$K_GOOGLE'\"}}" "blocks a Google/YouTube key written to a file"
expect 2 - "${W}\"file_path\":\"a.py\",\"content\":\"$K_ANT\"}}"        "blocks an Anthropic key written to a file"
# pre-tool-use: the bypasses both reviews listed (review 06 finding 8, review 09 finding 2)
expect 2 - "${B}git push origin +feature\"}}"                          "blocks a + refspec force push"
expect 2 - "${B}git -C /x push origin main\"}}"                        "blocks git -C ... push origin main"
expect 2 - "${B}git push origin \\\"main\\\"\"}}"                      "blocks a quoted main"
expect 2 - "${B}git push origin --delete main\"}}"                     "blocks --delete main"
expect 2 - "${B}git push origin :main\"}}"                             "blocks :main"
expect 2 - "${B}git push --mirror\"}}"                                 "blocks --mirror"
expect 2 - "${B}git push --no-verify origin x\"}}"                     "blocks push --no-verify"
expect 0 ask "${B}git commit --no-verify -m x\"}}"                     "asks on commit --no-verify"
expect 2 - "${B}git config core.hooksPath /dev/null\"}}"               "blocks core.hooksPath changes"
expect 2 - "${B}git -c core.hooksPath=/dev/null commit -m x\"}}"       "blocks -c core.hooksPath"
expect 0 - "${B}git config core.hooksPath .githooks\"}}"               "allows core.hooksPath .githooks"
expect 2 - "${B}gh api -X PUT repos/o/r/pulls/3/merge -f merge_method=merge\"}}"        "blocks a typed API merge"
expect 2 - "${B}gh pr merge 3 --merge\"}}"                                              "blocks gh pr merge"
expect 2 - "${B}gh api -X PATCH repos/o/r/git/refs/heads/main -f sha=abc\"}}"           "blocks a PATCH of main's ref"
expect 2 - "${B}gh api -X PUT repos/o/r/contents/f.txt -f branch=main -f content=eA==\"}}" "blocks a contents PUT to main"
expect 2 - "${B}curl -X PUT https://api.github.com/repos/o/r/pulls/3/merge\"}}"         "blocks a curl merge"
expect 2 - "${B}gh api -X DELETE repos/o/r\"}}"                                         "blocks deleting the repository"
expect 0 - "${B}git push -u origin fix/machinery\"}}"                                   "still allows a branch push"
expect 0 - "${B}gh api repos/o/r/pulls -f title=x -f head=b -f base=main -f body=y\"}}"  "still allows opening a PR"
expect 0 - "${B}gh api repos/o/r/contents/README.md\"}}"                                "still allows reading a file through the API"
expect 0 - "${B}bash scripts/ship.sh \\\"title\\\"\"}}"                                  "allows scripts/ship.sh"
expect 0 - "${B}grep -rn no-verify docs/\"}}"                                           "allows grep for the word no-verify"
# the ledger is tracked by git: key-shaped text is masked before it is written (review 09 finding 9)
LC=$(mktemp -d); git -C "$LC" init -q
( export CLAUDE_PROJECT_DIR="$LC"; source .claude/hooks/lib.sh; ledger blocked "curl -H 'Authorization: Bearer $(fill 40 g)' https://x/$K_GOOGLE and $K_ANT"; ledger note "plain text stays" )
if ! grep -rqE "$(fill 12 g)|$(fill 12 b)|$(fill 12 d)" "$LC/sessions/ledger" && grep -q 'plain text stays' "$LC"/sessions/ledger/*.csv && grep -q 'masked' "$LC"/sessions/ledger/*.csv; then echo "ok   ledger masks key-shaped strings"; else echo "FAIL ledger wrote a key: $(cat "$LC"/sessions/ledger/*.csv)"; FAIL=1; fi
( export CLAUDE_PROJECT_DIR="$LC"; jq -n --arg c "curl -X POST https://www.googleapis.com/youtube/v3/videos -H 'x-goog-api-key: $K_GOOGLE'" '{tool_name:"Bash",tool_input:{command:$c}}' | python3 .claude/hooks/publish_guard.py 2>/dev/null )
[ $? = 2 ] || true
if ! grep -rqE "$(fill 12 b)" "$LC/sessions/ledger" 2>/dev/null; then echo "ok   publish_guard's ledger masks keys"; else echo "FAIL publish_guard ledger wrote a key"; FAIL=1; fi
rm -rf "$LC"
# pre-push runs the repo's own test, as .agent-team.yaml says (review 06 finding 2)
PP=$(mktemp -d); git -C "$PP" init -q; cp -R .githooks scripts "$PP"/
printf 'project: x\ntest: "echo REPO-TEST-RAN >> %s/ran; exit 7"\n' "$PP" > "$PP/.agent-team.yaml"
OUT=$(echo "refs/heads/feat $(psha "$PP") refs/heads/feat 0000000000000000000000000000000000000000" | (cd "$PP" && AGENT_TEAM_PREPUSH_FULL=1 bash .githooks/pre-push 2>&1)); RC=$?
[ $RC != 0 ] && grep -q REPO-TEST-RAN "$PP/ran" && echo "$OUT" | grep -q 'repo test' && echo "$OUT" | grep -q 'scripts/repo_ci.sh --test' \
  && echo "ok   pre-push blocks when the repo test fails, and says how to see the output" || { echo "FAIL pre-push did not run/enforce the repo test: $OUT"; FAIL=1; }
printf 'project: x\ntest: "true"\n' > "$PP/.agent-team.yaml"
echo "refs/heads/feat $(psha "$PP") refs/heads/feat 0000000000000000000000000000000000000000" | (cd "$PP" && AGENT_TEAM_PREPUSH_FULL=1 bash .githooks/pre-push >/dev/null 2>&1) && echo "ok   pre-push passes when the repo test passes" || { echo "FAIL pre-push blocked a passing repo test"; FAIL=1; }
echo "refs/heads/main $(psha "$PP") refs/heads/main 0000000000000000000000000000000000000000" | (cd "$PP" && AGENT_TEAM_PREPUSH_FULL=1 bash .githooks/pre-push >/dev/null 2>&1) && { echo "FAIL pre-push allowed main"; FAIL=1; } || echo "ok   pre-push still blocks main"
rm -rf "$PP"
# check_feeds --help prints help and runs nothing (review 06 finding 13); an unknown feed id is an error, not a silent pass
OUT=$(env -u APCA_KEY python3 scripts/check_feeds.py --help 2>&1); echo "$OUT" | head -1 | grep -q 'health check' && ! echo "$OUT" | grep -qE '^(OK|STALE|FAIL|SKIP) ' && echo "ok   check_feeds --help prints help only" || { echo "FAIL check_feeds --help"; FAIL=1; }
python3 scripts/check_feeds.py --only no_such_feed >/dev/null 2>&1; [ $? = 2 ] && echo "ok   check_feeds --only with an unknown id is an error" || { echo "FAIL check_feeds --only typo passes"; FAIL=1; }

# by default NO test suite runs at push time (23 Dec 2026): a red repo test does not stop the push, a syntax error and a doubled MEMORY line do
QK=$(mktemp -d); git -C "$QK" init -q -b main; git -C "$QK" config user.email t@t; git -C "$QK" config user.name t
cp -R .githooks scripts "$QK"/; rm -f "$QK/scripts/fix_rounds.py" "$QK/scripts/engine.py" "$QK/scripts/rules.py"; printf 'project: x\ntest: "exit 7"\n' > "$QK/.agent-team.yaml"
git -C "$QK" add -A; git -C "$QK" -c core.hooksPath=/dev/null commit -qm base; B0=$(git -C "$QK" rev-parse HEAD)
qk() { echo "refs/heads/feat $(git -C "$QK" rev-parse HEAD) refs/heads/feat $B0" | (cd "$QK" && bash .githooks/pre-push 2>&1); }
echo ok > "$QK/a.txt"; git -C "$QK" add -A; git -C "$QK" -c core.hooksPath=/dev/null commit -qm a; OUT=$(qk); [ $? = 0 ] && echo "ok   pre-push runs no test suite by default" || { echo "FAIL default pre-push ran the suite or failed: $OUT"; FAIL=1; }
printf 'def (:\n' > "$QK/bad.py"; git -C "$QK" add -A; git -C "$QK" -c core.hooksPath=/dev/null commit -qm b; OUT=$(qk); [ $? != 0 ] && echo "ok   pre-push blocks a syntax error" || { echo "FAIL syntax error pushed: $OUT"; FAIL=1; }
git -C "$QK" rm -q bad.py; mkdir -p "$QK/memory"; printf -- '- 2026-12-01 x\n- 2026-12-01 x\n' > "$QK/memory/MEMORY.md"; git -C "$QK" add -A; git -C "$QK" -c core.hooksPath=/dev/null commit -qm c; OUT=$(qk); [ $? != 0 ] && echo "$OUT" | grep -q 'static checks' && echo "ok   pre-push blocks a doubled MEMORY line" || { echo "FAIL doubled MEMORY line pushed: $OUT"; FAIL=1; }
git -C "$QK" rm -q memory/MEMORY.md; echo "key $(printf 'AI''za%s' "$(fill 35 c)")" > "$QK/k.txt"; git -C "$QK" add -A; git -C "$QK" -c core.hooksPath=/dev/null commit -qm d; OUT=$(qk); [ $? != 0 ] && echo "$OUT" | grep -q 'secret scan' && echo "ok   pre-push blocks a secret committed without pre-commit" || { echo "FAIL a secret was pushed: $OUT"; FAIL=1; }
rm -rf "$QK"
# pre-push tests a CLEAN COPY of the commit pushed, not this folder (post-mortem N2): a file deleted here but present in the commit must still fail
CP=$(mktemp -d); git -C "$CP" init -q -b main; git -C "$CP" config user.email t@t; git -C "$CP" config user.name t
cp -R .githooks scripts "$CP"/; printf 'project: x\ntest: "test ! -f bad.txt"\n' > "$CP/.agent-team.yaml"; echo oops > "$CP/bad.txt"
git -C "$CP" add -A; git -C "$CP" -c core.hooksPath=/dev/null commit -qm base; SHA=$(git -C "$CP" rev-parse HEAD)
rm "$CP/bad.txt"          # the working folder is "green"; the commit is red
OUT=$(echo "refs/heads/feat $SHA refs/heads/feat 0000000000000000000000000000000000000000" | (cd "$CP" && AGENT_TEAM_PREPUSH_FULL=1 bash .githooks/pre-push 2>&1)); RC=$?
[ $RC != 0 ] && echo "$OUT" | grep -q 'clean copy' && echo "ok   pre-push runs the repo test on a clean copy of the pushed commit (a red commit cannot hide behind this folder)" || { echo "FAIL pre-push tested the dirty folder, not the commit: rc=$RC $OUT"; FAIL=1; }
git -C "$CP" worktree list | grep -q clean && { echo "FAIL pre-push left its clean worktree behind"; FAIL=1; }
rm -rf "$CP"
# pre-commit rebuilds content/BOARD.md when a status page is in the commit (post-mortem N19)
BD=$(mktemp -d); git -C "$BD" init -q; git -C "$BD" config user.email t@t; git -C "$BD" config user.name t
cp -R .githooks continuity "$BD"/; git -C "$BD" config core.hooksPath .githooks; mkdir -p "$BD/scripts" "$BD/content/v1"
printf 'import pathlib,sys\nif sys.argv[1:3] == ["board", "--write"]: pathlib.Path("content/BOARD.md").write_text("board of " + str(len(list(pathlib.Path("content").glob("*/status.md")))) + "\\n")\n' > "$BD/scripts/engine.py"
echo "- [ ] a box" > "$BD/content/v1/status.md"; git -C "$BD" add -A
(cd "$BD" && git commit -qm "status" >/dev/null 2>&1); git -C "$BD" show --stat --format= HEAD | grep -q 'content/BOARD.md' && grep -q 'board of 1' "$BD/content/BOARD.md" \
  && echo "ok   pre-commit rebuilds and adds content/BOARD.md with a status page" || { echo "FAIL BOARD.md not rebuilt in the commit"; FAIL=1; }
echo "x" > "$BD/notes.txt"; git -C "$BD" add notes.txt; (cd "$BD" && git commit -qm "other" >/dev/null 2>&1)
git -C "$BD" show --stat --format= HEAD | grep -q 'BOARD.md' && { echo "FAIL BOARD.md added to a commit with no status page"; FAIL=1; } || echo "ok   pre-commit leaves the board alone without a status page"
rm -rf "$BD"
# the board is built from the STAGED status pages, not from unstaged edits (15 Dec 2026 review R10); a failing engine refuses the commit with its message
BS=$(mktemp -d); git -C "$BS" init -q; git -C "$BS" config user.email t@t; git -C "$BS" config user.name t
cp -R .githooks continuity "$BS"/; git -C "$BS" config core.hooksPath .githooks; mkdir -p "$BS/scripts" "$BS/content/v1"
printf 'import pathlib,sys\nif sys.argv[1:3] == ["board", "--write"]:\n    t = pathlib.Path("content/v1/status.md").read_text()\n    if "BROKEN" in t: sys.exit("engine says: cannot read status.md")\n    pathlib.Path("content/BOARD.md").write_text("board of " + t)\n' > "$BS/scripts/engine.py"
echo "STAGED-TEXT" > "$BS/content/v1/status.md"; git -C "$BS" add -A; (cd "$BS" && git commit -qm base >/dev/null 2>&1)
echo "STAGED-ONE" > "$BS/content/v1/status.md"; git -C "$BS" add content/v1/status.md; echo "UNSTAGED-EDIT" > "$BS/content/v1/status.md"
(cd "$BS" && git commit -qm two >/dev/null 2>&1)
git -C "$BS" show HEAD:content/BOARD.md | grep -q 'STAGED-ONE' && ! git -C "$BS" show HEAD:content/BOARD.md | grep -q UNSTAGED \
  && echo "ok   pre-commit builds the board from the STAGED status page, not the unstaged edit" || { echo "FAIL board built from the working tree: $(git -C "$BS" show HEAD:content/BOARD.md 2>&1)"; FAIL=1; }
git -C "$BS" checkout -q -- content/v1/status.md; echo "BROKEN" > "$BS/content/v1/status.md"; git -C "$BS" add content/v1/status.md
OUT=$(cd "$BS" && git commit -qm three 2>&1); [ $? != 0 ] && echo "$OUT" | grep -q 'cannot read status.md' && echo "ok   pre-commit refuses the commit with the engine's own message when the board cannot be built" || { echo "FAIL a failing engine did not refuse the commit: $OUT"; FAIL=1; }
rm -rf "$BS"
# pre-commit scans a commit that only RENAMES (and edits) a file, and scans before any early exit (15 Dec 2026 review R1)
RN=$(mktemp -d); git -C "$RN" init -q; git -C "$RN" config user.email t@t; git -C "$RN" config user.name t; cp -R .githooks "$RN"/; git -C "$RN" config core.hooksPath .githooks
printf 'one\ntwo\nthree\nfour\nfive\n' > "$RN/old.md"; git -C "$RN" add -A; (cd "$RN" && git commit -qm base >/dev/null 2>&1)
git -C "$RN" mv old.md new.md; printf 'one\ntwo\nthree\nfour\nfive\nkey %s\n' "$(printf 'AI''za%s' "$(fill 35 c)")" >> "$RN/new.md"; git -C "$RN" add -A
(cd "$RN" && git commit -qm rename >/dev/null 2>&1) && { echo "FAIL pre-commit let a renamed file with a key through"; FAIL=1; } || echo "ok   pre-commit scans renamed files too"
# a broken pattern in the shared list fails closed in the commit (grep exits 2; that used to read as "no match")
git -C "$RN" reset -q --hard; echo 'AIza[0-9' >> "$RN/.githooks/secret-patterns.txt"; echo "plain words" > "$RN/n.md"; git -C "$RN" add n.md
(cd "$RN" && git commit -qm bad >/dev/null 2>&1) && { echo "FAIL a broken secret pattern let a commit through (must fail closed)"; FAIL=1; } || echo "ok   pre-commit fails closed on a broken pattern in the list"
rm -rf "$RN"
# commit-msg: our rule says so, and never blocks a merge or a revert
CR=$(mktemp -d); git -C "$CR" init -q -b main; git -C "$CR" config user.email t@t; git -C "$CR" config user.name t; cp -R .githooks "$CR"/; git -C "$CR" config core.hooksPath .githooks
mkdir -p "$CR/content/v1" "$CR/.claude/agents"; touch "$CR/.claude/agents/scriptwriter.md"; echo a > "$CR/content/v1/script.md"; git -C "$CR" add -A; (cd "$CR" && git commit -qm "base" -m "Agent: scriptwriter" >/dev/null 2>&1)
OUT=$(cd "$CR" && echo b > content/v1/script.md && git add -A && git commit -qm "edit" 2>&1); echo "$OUT" | grep -q 'our rule, 14 Dec 2026' && echo "ok   commit-msg says the Agent trailer is our rule (14 Dec 2026), not Albert's" || { echo "FAIL commit-msg message does not say whose rule it is: $OUT"; FAIL=1; }
git -C "$CR" commit -qm "edit" -m "Agent: scriptwriter" >/dev/null 2>&1; git -C "$CR" -c core.hooksPath=/dev/null switch -q -c side HEAD~1; echo c > "$CR/content/v1/script.md"; git -C "$CR" add -A; git -C "$CR" -c core.hooksPath=/dev/null commit -qm side
git -C "$CR" switch -q main; (cd "$CR" && git merge --no-ff --no-edit side >/dev/null 2>&1); git -C "$CR" status --porcelain | grep -q '^UU' && { git -C "$CR" checkout -q --theirs content/v1/script.md; git -C "$CR" add -A; (cd "$CR" && git commit -qm "Merge side" >/dev/null 2>&1) && echo "ok   commit-msg does not block a merge commit (conflict resolved)" || { echo "FAIL commit-msg blocked a merge commit"; FAIL=1; }; } || echo "ok   commit-msg does not block a merge commit"
(cd "$CR" && git revert --no-edit HEAD >/dev/null 2>&1; true); echo d > "$CR/content/v1/script.md"; git -C "$CR" add -A
printf 'Revert "edit"\n\nThis reverts commit abc.\n' > "$CR/.git/rmsg"; (cd "$CR" && git commit -q -F .git/rmsg >/dev/null 2>&1) && echo "ok   commit-msg does not block a message that starts Revert" || { echo "FAIL commit-msg blocked a revert"; FAIL=1; }
rm -rf "$CR"
# pre-push removes its clean work copy when it is interrupted, and the repo test it runs is --fast
IP=$(mktemp -d); git -C "$IP" init -q -b main; git -C "$IP" config user.email t@t; git -C "$IP" config user.name t
cp -R .githooks scripts "$IP"/; # G21 (15 Dec 2026): the old case ran "sleep 30 --fast", which failed at once, so nothing was ever interrupted and the case passed with the trap removed.
# "sleep 30 #" swallows the --fast the hook appends, so the test step really runs until it is interrupted; and a second case makes the test step FAIL.
# Both assert that the work copy is gone from `git worktree list` AND from the temp folder (the hook gets its own TMPDIR to look in).
printf 'project: x\ntest: "sleep 30 #"\n' > "$IP/.agent-team.yaml"; git -C "$IP" add -A; git -C "$IP" -c core.hooksPath=/dev/null commit -qm base; ISHA=$(git -C "$IP" rev-parse HEAD)
TT=$(mktemp -d)
( cd "$IP" && echo "refs/heads/feat $ISHA refs/heads/feat 0000000000000000000000000000000000000000" | TMPDIR="$TT" AGENT_TEAM_PREPUSH_FULL=1 timeout -s INT 6 bash .githooks/pre-push >/dev/null 2>&1 ); IRC=$?
sleep 1; [ "$IRC" != 0 ] && [ "$(git -C "$IP" worktree list | wc -l)" = 1 ] && [ -z "$(find "$TT" -name clean 2>/dev/null)" ] && echo "ok   pre-push removes its clean work copy (worktree list and temp folder) when interrupted (trap)" || { echo "FAIL an interrupted pre-push left a work copy (rc $IRC): $(git -C "$IP" worktree list) $(find "$TT" -name clean)"; FAIL=1; }
TT2=$(mktemp -d); printf 'project: x\ntest: "false #"\n' > "$IP/.agent-team.yaml"; git -C "$IP" add -A; git -C "$IP" -c core.hooksPath=/dev/null commit -qm failing; FSHA=$(git -C "$IP" rev-parse HEAD)
( cd "$IP" && echo "refs/heads/feat $FSHA refs/heads/feat 0000000000000000000000000000000000000000" | TMPDIR="$TT2" AGENT_TEAM_PREPUSH_FULL=1 bash .githooks/pre-push >/dev/null 2>&1 ); FRC=$?
[ "$FRC" != 0 ] && [ "$(git -C "$IP" worktree list | wc -l)" = 1 ] && [ -z "$(find "$TT2" -name clean 2>/dev/null)" ] && echo "ok   pre-push removes its clean work copy when the repo test step fails" || { echo "FAIL a failing pre-push left a work copy (rc $FRC): $(git -C "$IP" worktree list) $(find "$TT2" -name clean)"; FAIL=1; }
rm -rf "$TT" "$TT2"
printf 'project: x\ntest: "echo ARGS:$0 >> %s/args; true"\n' "$IP" > "$IP/.agent-team.yaml"
printf 'project: x\ntest: "echo FASTARGS >> %s/args; true"\n' "$IP" > "$IP/.agent-team.yaml"; git -C "$IP" add -A; git -C "$IP" -c core.hooksPath=/dev/null commit -qm two; ISHA=$(git -C "$IP" rev-parse HEAD)
OUT=$( cd "$IP" && echo "refs/heads/feat $ISHA refs/heads/feat 0000000000000000000000000000000000000000" | AGENT_TEAM_PREPUSH_TESTED="$ISHA" bash .githooks/pre-push 2>&1 ); echo "$OUT" | grep -q 'SKIPPED for' && [ ! -f "$IP/args" ] && echo "ok   AGENT_TEAM_PREPUSH_TESTED skips the repo test for that exact commit and prints a loud line" || { echo "FAIL prepush tested-switch: $OUT"; FAIL=1; }
OUT=$( cd "$IP" && echo "refs/heads/feat $ISHA refs/heads/feat 0000000000000000000000000000000000000000" | AGENT_TEAM_PREPUSH_TESTED="0000" AGENT_TEAM_PREPUSH_FULL=1 bash .githooks/pre-push 2>&1 ); [ -f "$IP/args" ] && echo "ok   a different commit id in the switch skips nothing" || { echo "FAIL the switch skipped the test for another commit"; FAIL=1; }
echo "refs/heads/main $(psha "$IP") refs/heads/main 0000000000000000000000000000000000000000" | (cd "$IP" && git config agentteam.allowMainPush true && bash .githooks/pre-push 2>&1) | grep -q '!!!' && echo "ok   the main-push opt-out prints a loud line" || { echo "FAIL opt-out is silent"; FAIL=1; }
rm -rf "$IP"
# commit-msg: owned content files need an Agent trailer (post-mortem N8)
CM=$(mktemp -d); git -C "$CM" init -q; git -C "$CM" config user.email t@t; git -C "$CM" config user.name t
cp -R .githooks "$CM"/; git -C "$CM" config core.hooksPath .githooks; mkdir -p "$CM/content/v1/visuals" "$CM/.claude/agents"; touch "$CM/.claude/agents/scriptwriter.md" "$CM/.claude/agents/showrunner.md"
echo s > "$CM/content/v1/script.md"; git -C "$CM" add -A
(cd "$CM" && git commit -qm "edit script" >/dev/null 2>&1) && { echo "FAIL commit-msg let script.md through with no Agent trailer"; FAIL=1; } || echo "ok   commit-msg refuses script.md with no Agent trailer"
(cd "$CM" && git commit -qm "edit script" -m "Agent: showrunner" >/dev/null 2>&1) && { echo "FAIL commit-msg accepted Agent: showrunner"; FAIL=1; } || echo "ok   commit-msg refuses Agent: showrunner"
(cd "$CM" && git commit -qm "edit script" -m "Agent: orchestrator" >/dev/null 2>&1) && { echo "FAIL commit-msg accepted Agent: orchestrator"; FAIL=1; } || echo "ok   commit-msg refuses Agent: orchestrator"
(cd "$CM" && git commit -qm "edit script" -m "Agent: nobody" >/dev/null 2>&1) && { echo "FAIL commit-msg accepted an unknown agent"; FAIL=1; } || echo "ok   commit-msg refuses a name that is not a specialist"
(cd "$CM" && git commit -qm "edit script" -m "Agent: scriptwriter" >/dev/null 2>&1) && echo "ok   commit-msg accepts Agent: scriptwriter" || { echo "FAIL commit-msg refused a valid trailer"; FAIL=1; }
echo y > "$CM/content/v1/visuals/spec.py"; echo c > "$CM/content/v1/claims.yaml"; git -C "$CM" add -A
(cd "$CM" && git commit -qm "spec" >/dev/null 2>&1) && { echo "FAIL commit-msg let spec.py / claims.yaml through"; FAIL=1; } || echo "ok   commit-msg also covers visuals/*.py and claims.yaml"
git -C "$CM" reset -q; echo z > "$CM/other.txt"; git -C "$CM" add other.txt
(cd "$CM" && git commit -qm "other file" >/dev/null 2>&1) && echo "ok   commit-msg leaves other commits alone" || { echo "FAIL commit-msg blocked an ordinary commit"; FAIL=1; }
rm -rf "$CM"

# Holds PILOT_LESSONS 170 (20 Dec 2026): the media guard in pre-commit refuses images, video and audio in media folders and any file over 5 MB.
MG=$(mktemp -d); git -C "$MG" init -q; git -C "$MG" config user.email t@t; git -C "$MG" config user.name t
cp -R .githooks continuity "$MG"/; git -C "$MG" config core.hooksPath .githooks; mkdir -p "$MG/content/v1/visuals" "$MG/content/v1/voice" "$MG/WORK/x" "$MG/channel/brand"
echo base > "$MG/README.md"; git -C "$MG" add -A; git -C "$MG" commit -qm base >/dev/null 2>&1
printf 'png' > "$MG/content/v1/visuals/a.png"; git -C "$MG" add -f content/v1/visuals/a.png
MOUT=$(cd "$MG" && git commit -qm img 2>&1) && { echo "FAIL pre-commit let a png in visuals/ through"; FAIL=1; } || { echo "$MOUT" | grep -q 'Greattests/youtube-studio-media' && echo "$MOUT" | grep -q 'media_manifest.json' && echo "$MOUT" | grep -q 'scripts/deliver.py' && echo "ok   pre-commit refuses a png in visuals/ and says where it goes (Hugging Face, manifest)" || { echo "FAIL media guard message incomplete: $MOUT"; FAIL=1; }; }
git -C "$MG" reset -q; printf 'wav' > "$MG/content/v1/voice/a.WAV"; git -C "$MG" add -f content/v1/voice/a.WAV
(cd "$MG" && git commit -qm wav >/dev/null 2>&1) && { echo "FAIL pre-commit let a wav in voice/ through"; FAIL=1; } || echo "ok   pre-commit refuses audio in voice/ (any case)"
git -C "$MG" reset -q; printf 'mp4' > "$MG/WORK/x/a.mp4"; git -C "$MG" add -f WORK/x/a.mp4
(cd "$MG" && git commit -qm mp4 >/dev/null 2>&1) && { echo "FAIL pre-commit let an mp4 in WORK through"; FAIL=1; } || echo "ok   pre-commit refuses video in WORK/"
git -C "$MG" reset -q; head -c 5300000 /dev/zero > "$MG/big.bin"; git -C "$MG" add big.bin
(cd "$MG" && git commit -qm big >/dev/null 2>&1) && { echo "FAIL pre-commit let a 5.3 MB file through"; FAIL=1; } || echo "ok   pre-commit refuses any file over 5 MB"
git -C "$MG" reset -q; rm -f "$MG/big.bin"; printf 'logo' > "$MG/channel/brand/logo.png"; git -C "$MG" add channel/brand/logo.png
(cd "$MG" && git commit -qm logo >/dev/null 2>&1) && echo "ok   pre-commit allows a small image off the media folders" || { echo "FAIL pre-commit blocked an ordinary small image"; FAIL=1; }
printf 'x' > "$MG/content/v1/visuals/brand.png"; echo 'content/v1/visuals/brand.png' >> "$MG/.githooks/media_allow.txt"; git -C "$MG" add -f content/v1/visuals/brand.png .githooks/media_allow.txt
(cd "$MG" && git commit -qm allow >/dev/null 2>&1) && echo "ok   pre-commit allows a path listed in .githooks/media_allow.txt" || { echo "FAIL pre-commit blocked an allowlisted asset"; FAIL=1; }
printf 'x2' > "$MG/content/v1/visuals/brand.png"; : > "$MG/.githooks/media_allow.txt"; git -C "$MG" add -f content/v1/visuals/brand.png; git -C "$MG" reset -q .githooks/media_allow.txt; git -C "$MG" checkout -q -- .githooks/media_allow.txt 2>/dev/null
git -C "$MG" show HEAD:.githooks/media_allow.txt > "$MG/.githooks/media_allow.txt"; sed -i '/brand.png/d' "$MG/.githooks/media_allow.txt"
(cd "$MG" && git commit -qm change >/dev/null 2>&1) && { echo "FAIL pre-commit let a CHANGED tracked image through"; FAIL=1; } || echo "ok   pre-commit refuses a changed image (an unchanged tracked one passes)"
rm -rf "$MG"

rm -rf "$TMP"; rm -f sessions/logs/*.log
[ $FAIL = 0 ] && echo "ALL PASSED" || { echo "SOME FAILED"; exit 1; }
