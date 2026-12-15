# fix_D: builder D (machinery + security), work copy /tmp/wt/D, branch fix/machinery (nothing committed)

## Closed (review id -> change -> test)
- 06#1 / 09#2 merges on red -> scripts/ship.sh (new) -> tests/test_machinery_ship.py (stub gh via GH env: green, red, missing run, push-only run, late green with merge-after-last-poll order, timeout, main red after merge, --no-merge, dirty/main/test fail/state.py/session/no-retro refusals). Merge pinned to the head sha, merge_method=merge. Compared with report 11 spec 6.2: has refusals for main/dirty/red/missing/timeout, clean-copy repo check (via pre-push), session end, retro, state.py; NOT done: "video branch carrying tool files" (K10), "new STOP vs main", ledger row, "main is red" issue workflow.
- 06#2 pre-push -> .githooks/pre-push runs scripts/repo_ci.sh --test on a clean detached worktree of each pushed commit (N2); guardrail self-tests only when hooks/scripts/settings/workflows changed -> test_hooks.sh cases (clean-copy case: red commit, green folder).
- 06#4 / test_spoken_text unrun -> check_repo runs every tests/test_*.py (timeout 600 each, names + 3 slowest printed) + tests/test_machinery_deps.py (imports vs requirements-tests.txt, programs vs ci_setup). requirements-tests.txt now has -r requirements-agent-team.txt; ci_setup adds jq. Verified in a clean venv.
- 06#9 cut-off dates in check_repo -> handoff rule is content-based (tests/legacy_handoffs.txt lists handoffs 01-11); scripts use clock.py (skill_lint, worktree.sh; upstream.sh uses TZ=America/New_York).
- 06#5 / 09 AIza -> .githooks/secret-patterns.txt (one list: AIza, ya29., sk-ant-, xai-, sb_secret_, xox, gsk_, gh*_, generic api_key='24+'); used by pre-commit (fails closed if missing), pre-tool-use.sh, lib.sh ledger mask, publish_guard mask, package_skill.sh, check_repo KEY, .gitleaks.toml (2 rules). .gitignore: .env.*, *.pem, *.key, secrets/. HANDOFF_BUNDLE.md: never committed (pre-commit blocks it too).
- 06#8 / 09#2 bypasses -> pre-tool-use.sh: +refspec, git -C, quoted main, --delete/-d/--mirror, push --no-verify (block), commit --no-verify (ask), core.hooksPath != .githooks, typed merges (gh pr merge, API merge), main's ref, contents PUT, protection/secrets/hooks, repo PATCH/DELETE, push while on main. 30+ test_hooks.sh cases. Unclosable by pattern (script building strings) said in the hook header, publish_guard header, SECRETS.md.
- 09#3 archive-session injection -> branch via env; learn.yml allowed tools narrowed, branch name collision fixed (date+time, Albert's date); health.yml env + push trigger on its own files; validate.yml concurrency (never cancels main); claude-review warns -> tests/test_machinery_workflows.py.
- 06#7 feed-health never ran: the yaml is valid and on main (cron '40 13 * * 1-5'); learning-loop schedule runs happen at 22:55/23:11/03:46 UTC not 07:17 = GitHub scheduler, not the yaml. Added a push trigger on health's own files so one merge proves it. Albert/GitHub: run both once by workflow_dispatch; confirm secrets APCA_KEY, APCA_SECRET, POLYGON_API_KEY, FINNHUB_KEY, SUPABASE_URL, SUPABASE_READ_KEY exist; Actions "allow create PRs".
- 06#15 / 09#9 ledger -> mask before write (lib.sh, publish_guard.py) -> test_hooks.sh.
- SECRETS.md rewritten: restore table (HF recorded; Cloudflare, Kie.ai, Gemini NO recorded path), Albert decides items, no-upload-credential statement.
- 06#13 check_feeds --help (+ unknown option, --only typo no longer silently passes).
- 06#17 worktree slug collision, 06#19 ci_status.sh message.
- Late additions: team-design 3 (tests/engine_stops.py + check_repo; test_machinery_engine_stops.py), team-design 6 (install.sh --update refuses locally changed files, manifest, --overwrite, --overwrite-all, --dry-run; tests/test_machinery_install.py with fake template), N19 (pre-commit rebuilds BOARD.md), N20 (ship refuses no retro), N6 (ship runs session.sh end), N8 (.githooks/commit-msg Agent trailer).

## Not closed
- check_repo in my copy FAILS on purpose until builder A lands the legacy-exception record: the pilot's STOP is not waiting on Albert (engine_stops.py).
- 09#1/#7 settings.json (not mine), 09#4 HF job token/pins (not my files), 09#5 pin actions to SHAs (needs network; list: actions/checkout@v6, gitleaks/gitleaks-action@v2, anthropics/claude-code-action@v1), 09#6 untrusted-data banner (agent files), upstream.sh overwriting learning/from-projects/<repo>.md in the template (not guarded), K10, red-main issue workflow, 06#10 untested render tools, 06#18 size limit.
- Hooks-do-not-fire (06#3): my files make no enforcement claim; .claude/CLAUDE.md and continuity/PROTOCOL.md still say the Stop/PreCompact hooks enforce (not mine).

## For another builder
- A (engine): `engine.py check --json` -> {"brakes":[{"level","code","folder"|null,"message","waiting_on_albert":bool,"legacy_exception":bool}]}; `next --json` already has waiting_on_albert [[folder,text]]. Until then the text fallback applies. Also engine.py:44 date.today -> clock.
- session.sh (A): uses -mmin (mtime) checks; ship.sh calls `bash scripts/session.sh end`.
- handoff.sh: use `.githooks/secret-patterns.txt` (its own regex lacks AIza etc.).
- .claude/CLAUDE.md / AGENTS.md: say hooks are best-effort; ship.sh is the way to main; add `Agent:` trailer rule; mention scripts/ship.sh.
- pre_albert.py `date(2026,12,15)` cut-off: replace with a content rule.

## Albert decides
- Proposed .claude/settings.json (I did not edit it): ask on `Bash(gh api:*)`, `Bash(gh pr merge:*)`, `Bash(git config:*)`; deny `Bash(git push --no-verify:*)`, `Bash(git push --mirror:*)`, `Bash(git push --delete:*)`; narrow `Bash(python:*)`, `Bash(python3:*)`, `Bash(node:*)` to `python3 scripts/*`, `python3 pipeline/*`, `python3 tests/*`, `pytest`; deny exact vidIQ/YouTube write tools by name. Why: the hooks are text patterns and did not fire on 14 Dec, so the permission prompt is what is left.
- Required checks / branch protection need GitHub Pro (API: upgrade for a private repo); until then ship.sh is a convention, not a lock.
- HF fine-grained token; rotate chat-pasted Kie/Gemini keys; ledger tracking; Cloudflare/Kie/Gemini restore paths (SECRETS.md).
- Pre-push now takes about 1-2.5 min under load (check_repo ~55 s + self-tests when hooks change): accept or trim.

## How to run
bash tests/test_hooks.sh; python3 tests/check_repo.py; python3 tests/test_machinery_{ship,deps,workflows,engine_stops,install}.py; python3 scripts/skill_lint.py; python3 scripts/adapter.py check. Old-code failure shown in /tmp/old_D (hooks: 28 FAIL lines; deps, workflows fail; ship.sh absent).
Dogfood: /tmp/setup_review/dog_D -> dog_D_bare.git (branch fix/dogfood pushed through hooks; main push, AIza commit blocked; the first push was blocked by the engine STOP check, then a scratch copy skipped it).
