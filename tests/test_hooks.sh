#!/usr/bin/env bash
# Self-test for the guardrails. Runs locally and in CI. Exit 1 on any failure.
cd "$(dirname "$0")/.."
# Never inherit a caller's git location (a hook run from a linked worktree exports an absolute GIT_DIR): every "git"
# below must act on the scratch folders this script makes, never on the real repository (14 Dec 2026).
unset $(git rev-parse --local-env-vars 2>/dev/null)
export CLAUDE_PROJECT_DIR=$(mktemp -d)   # sandbox: guardrail tests must not write to the real ledger
H=.claude/hooks/pre-tool-use.sh
FAIL=0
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
expect 0 - "${B}git push origin feature-x\"}}"                         "allows branch push"
expect 0 ask "${B}hf jobs run --flavor a100 python x.py\"}}"           "asks on paid compute"
expect 0 ask "${B}npx wrangler deploy\"}}"                             "asks on deploy"
expect 0 ask "${B}psql -c 'drop table prices'\"}}"                     "asks on destructive SQL"
expect 2 - "${W}\"file_path\":\"a.py\",\"content\":\"K=PKABCDEFGHIJKLMNOPQRST\"}}" "blocks key in file"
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
# The handoff bundle builds and contains the key sections
bash scripts/handoff.sh quant-research-lab >/dev/null 2>&1 && grep -q "RULES" HANDOFF_BUNDLE.md && grep -q "Decisions" HANDOFF_BUNDLE.md \
  && echo "ok   handoff bundle builds" || { echo "FAIL handoff bundle"; FAIL=1; }
rm -f HANDOFF_BUNDLE.md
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
echo 'KEY="PKABCDEFGHIJKLMNOPQRST"' > "$G/a.py"; git -C "$G" add a.py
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
# The template must be able to commit ITSELF with its own hooks (dogfood): no false positives on its own files
D=$(mktemp -d); cp -R . "$D/self"; rm -rf "$D/self/.git"; git -C "$D/self" init -q
git -C "$D/self" config core.hooksPath .githooks; git -C "$D/self" add -A
(cd "$D/self" && git -c user.name=t -c user.email=t@t commit -qm self >/dev/null 2>/tmp/self_err) \
  && echo "ok   the template commits itself through its own hooks" || { echo "FAIL self-commit: $(cat /tmp/self_err)"; FAIL=1; }
rm -rf "$D" /tmp/self_err
OUT=$(echo "refs/heads/main 1 refs/heads/main 0" | (cd "$G" && bash .githooks/pre-push 2>&1)) && { echo "FAIL pre-push allowed main"; FAIL=1; } || echo "ok   git pre-push blocks main"
git -C "$G" config agentteam.allowMainPush true
echo "refs/heads/main 1 refs/heads/main 0" | (cd "$G" && bash .githooks/pre-push >/dev/null 2>&1) && echo "ok   pre-push main opt-out works" || { echo "FAIL opt-out"; FAIL=1; }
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
for f in .githooks/*; do bash -n "$f" || { echo "FAIL syntax $f"; FAIL=1; }; done

# --- v5.1: the learning loop, end to end, in a sandbox copy (never touches the real memory or skills) ---
S=$(mktemp -d); cp -R . "$S/kit"; rm -rf "$S/kit/.git" "$S/kit/learning/retros"/*.jsonl "$S/kit/learning/processed.txt" "$S/kit/sessions/ledger"
SK="$S/kit"
( cd "$SK" && git init -q -b lt && git add -A && git -c user.name=t -c user.email=t@t commit -qm base --no-verify ) >/dev/null 2>&1
sx() { ( cd "$SK" && "$@" ); }
stop_rc() { echo '{"stop_hook_active":false}' | CLAUDE_PROJECT_DIR="$SK" bash "$SK/.claude/hooks/stop.sh" 2>/tmp/lt_err; echo $?; }
CLAUDE_PROJECT_DIR="$SK" bash "$SK/.claude/hooks/session-start.sh" >/dev/null 2>&1
[ "$(stop_rc)" = 0 ] && echo "ok   no work this session → no retro demanded" || { echo "FAIL stop on a question-only session"; FAIL=1; }
echo "x" > "$SK/newfile.py"
[ "$(stop_rc)" = 2 ] && grep -q "RETRO" /tmp/lt_err && echo "ok   Stop hook demands a retro after work" || { echo "FAIL stop retro gate"; FAIL=1; }
sx git add -A; sx git -c user.name=t -c user.email=t@t commit -qm work --no-verify
[ "$(stop_rc)" = 2 ] && echo "ok   committing does NOT bypass the retro" || { echo "FAIL commit bypassed retro"; FAIL=1; }
sx python3 scripts/retro.py --task t1 --outcome partial --model test --skill check:fail:"missed call site":"grep all sites first" \
    --gotcha "Alpaca options trades need start=" --procedure "rebuild adv lists:6" --correction "use the four lists not five" >/dev/null || { echo "FAIL retro.py"; FAIL=1; }
sx python3 scripts/retro.py --task t1b --outcome partial --model test --procedure "rebuild adv lists:6" --correction "use the four lists not five" >/dev/null
sx python3 scripts/learn.py >/dev/null
grep -q '| rebuild adv lists | 1×' "$SK/.claude/skills/BACKLOG.md" && echo "ok   re-recording in the same task counts once" || { echo "FAIL per-task counting"; FAIL=1; }
grep -q 'repeated correction' "$SK/learning/QUEUE.md" && { echo "FAIL same-task correction marked repeated"; FAIL=1; } || echo "ok   same-task correction is not a 'repeat'"
# Simulate a second, different task (other branch, next day) repeating the procedure and correction
sx python3 scripts/retro.py --json '{"task":"t2","outcome":"success","model":"test","branch":"other","utc":"2030-01-02T00:00:00+00:00","procedures":[{"name":"rebuild adv lists"}],"corrections":["use the four lists not five"],"gotchas":["Alpaca options trades need start=","Timeouts"],"scope":"general"}' >/dev/null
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
echo "- use the four lists not five :: AGENTS.md vocabulary :: 2026-12-09" >> "$SK/learning/RESOLVED.md"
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
echo "refs/heads/main 1 refs/heads/main 0" | (cd "$M" && bash .githooks/pre-push >/dev/null 2>&1) && { echo "FAIL main push allowed without the setting"; FAIL=1; }
echo "allow_main_push: true" > "$M/.agent-team.yaml"
echo "refs/heads/main 1 refs/heads/main 0" | (cd "$M" && bash .githooks/pre-push >/dev/null 2>&1) \
  && echo "ok   allow_main_push in .agent-team.yaml lets the pre-push hook allow main" || { echo "FAIL allow_main_push"; FAIL=1; }
git -C "$M" config --unset core.hooksPath 2>/dev/null
CLAUDE_PROJECT_DIR="$M" bash "$M/.claude/hooks/session-start.sh" >/dev/null 2>&1
[ "$(git -C "$M" config --get core.hooksPath)" = ".githooks" ] && echo "ok   session start switches the git hooks on in a fresh clone" || { echo "FAIL hooksPath not set"; FAIL=1; }
rm -rf "$M"
rm -rf "$S" "$I" "$J" /tmp/lt_err

rm -rf "$TMP"; rm -f sessions/logs/*.log
[ $FAIL = 0 ] && echo "ALL PASSED" || { echo "SOME FAILED"; exit 1; }
