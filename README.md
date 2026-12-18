# youtube-studio: the Capital Unwrapped channel, made end to end by AI agents

## Quick start for a newcomer (added 17 Dec 2026; every task ends handoff-ready: `python3 scripts/handoff_check.py`)
- **Another Claude user (Claude Code):** `git clone` the repo, then `bash scripts/session.sh start` (it switches the git hooks on and prints where things stand). Do NOT run `scripts/install.sh` here: it installs the template into a different repo.
  Keys live where `integrations/SECRETS.md` says (never the values; ask Albert for access, never paste one): Hugging Face `HF_TOKEN`, Kie.ai and Cloudflare images in `~/.config/...`, Gemini; YouTube upload credentials are nowhere here on purpose. Big media (voice, renders) are in the private Hugging Face media dataset, not git: `projects/youtube-studio/RUNBOOK.md`.
  Then `python3 scripts/state.py show` (where we are, what waits on Albert), `python3 scripts/engine.py next` (the one step to do now), `python3 scripts/pm.py report` (the whole operation), `python3 scripts/rules.py stage <stage>` (the rules for your stage).
- **Another AI that can read the repo but has no Claude Code (GPT, Gemini, Cursor):** read `AGENTS.md`. No hook runs for you, so you run the commands yourself: `bash scripts/session.sh start`, `python3 scripts/state.py show`, `python3 scripts/engine.py next`, and at the end `bash scripts/session.sh end`.
- **An AI with no repo access (a phone chat):** `bash scripts/handoff.sh` builds `HANDOFF_BUNDLE.md` (it ends with "END OF BUNDLE (N words"); paste it with `continuity/BOOTSTRAP_PROMPT.md`. What comes back is intake: `continuity/INTAKE.md`.
- **How long things take (measured 17 Dec 2026):** `python3 tests/check_repo.py --fast` about 3 minutes; `python3 tests/check_repo.py` (everything) longer; `bash scripts/ship.sh "<title>"` about 15-30 minutes including GitHub's checks (`--preflight` runs every local step only, no push).
- **Ship rules:** work on a branch, never main; `bash scripts/ship.sh "<title>"` runs every check, pushes, opens the change request and merges when GitHub is green (`bash scripts/ship.sh --preflight` checks without pushing). Albert's approvals are his alone: `python3 scripts/approve.py raise|ask|record|close`. Final cuts for his review: `python3 scripts/deliver.py`.
- **Before you stop, every time:** `bash scripts/session.sh end` (ship.sh runs it too). It runs `python3 scripts/handoff_check.py`: state current, no unlisted STOP, no REAL project-manager finding, rules and lessons current, the session file has an objective, task and exact next step, nothing uncommitted, branch pushed, the handoff bundle builds, and these pages name every command.

A faceless YouTube channel on companies, the people behind them and money disasters, built to earn views, subscribers and
advertising income. Everything from topic research to the upload package is made in this repo and checked at fixed gates.
- **Any agent or person starts at `AGENTS.md`.** The process is `channel/PRODUCTION_PROCESS.md`; the bar is `channel/QUALITY_STANDARD.md`.
- **Cloud chats (added 14 Dec 2026, setup review):** the Claude Code hooks do not run there, so the commands are the enforcement: `python3 scripts/state.py show`, `python3 scripts/review.py launch`, `python3 scripts/approve.py record`, `bash scripts/ship.sh "<title>"`. Step 0 of AGENTS.md is `state.py show`; reading all of it takes about an hour, so read only what your stage needs.
- **Run production:** `channel/ENGINE.md` (`python3 scripts/engine.py board`, then `next`). The board: `content/BOARD.md`.
- **What every video must add, where its facts come from, and what each rule rests on:** `channel/VALUE.md`, `data/SOURCES.md` (`pipeline/facts/facts.py`), `channel/EVIDENCE.md`, `research/structure/README.md`.
- **Who handles each stage, and how the agents are trained (on trial):** `channel/TEAM.md`, `evals/README.md`. Facts: each video's `claims.yaml`; checks between stages: `pipeline/qa/contract_check.py`.
- **What to make, and why:** `channel/CONTENT_GUIDE.md`. **The numbers we aim for:** `channel/GROWTH.md`. **Safety:** `channel/POLICY.md`.
- **Where things stand:** `projects/youtube-studio/STATE.md`. **Check the repo:** `python3 tests/check_repo.py`.

The rest of this page describes the agent-team template this repo is built on.

---

# agent-team-template v5.2: a self-improving base structure for every repo

Any agent, chat or LLM (Claude Code, a claude.ai phone chat, GPT, Gemini, a human) can pick up any project cold, work in parallel without collisions, stay inside enforced guardrails, and **make the system better after every task**.

## The learning loop (new in v5)
```
task done → RETRO (required) → learn.py → QUEUE → skill-smith → tested skill v+1 → next task starts smarter
```
- **Capture:** a retro after every task. The Stop hook won't let Claude finish without one. Skill use and your corrections are logged automatically.
- **Digest:** `scripts/learn.py` routes lessons: gotchas → MEMORY, skill feedback → each skill's LEARNINGS.md, repeated procedures → new-skill candidates, repeated corrections → new rules.
- **Apply:** urgent items (a failed skill, a correction made twice) are fixed in the same session. The rest are applied nightly by `learn.yml`, which opens a PR.
- **Verify:** skill lint plus 78 test files (`ls tests/test_*.py | wc -l`) and the 74 shell self-tests of `tests/test_hooks.sh` in CI; `/metrics` shows retro coverage and whether corrections are falling.
- **Upstream:** general lessons from project repos flow back here, then out to every repo.
Full design: `learning/LOOP.md`.

## Structure
```
AGENTS.md · GEMINI.md              universal entry point for ANY LLM
.claude/  CLAUDE.md · settings.json
          hooks/ (8)               start · prompt (objective + correction detector) · pre/post-tool (guardrails, skill log)
                                   pre-compact · subagent-stop · stop (session → retro → urgent gate) · session-end (learn)
          agents/ (29 here: 16 channel specialists + 13 template; count with `ls .claude/agents/*.md | wc -l`)  router planner researcher builder verifier reviewer archivist data-auditor
                                   quant-validator security-reviewer ui-tester skill-smith integrator
          skills/ (23 here)        INDEX · BACKLOG · research writing design check handover retro skill-authoring
                                   integration-onboarding data-feed-onboarding agent-team-protocol
          commands/ (22 here)       /new-session /resume /status /handover /handoff-bundle /new-project /new-skill
                                   /skills-review /retro /learn /new-integration /new-feed /health /check /sweep
                                   /experiment /validate /audit-data /costs /metrics
learning/                          LOOP.md · retro.schema.json · retros/ · QUEUE (generated) · UPSTREAM · GUARDRAIL_IDEAS
.githooks/                         pre-commit · pre-push: enforced for every committer and tool
.github/                           validate · health · learn (nightly) · archive-session · claude-review · sync-to-projects
                                   PR template · issue templates
continuity/  projects/  integrations/  data/  ops/  sessions/  memory/  playbooks/  templates/
scripts/                           install · worktree · session · handoff · retro · learn · skill_lint · upstream
                                   check_feeds · metrics · manifest · package_skill
tests/test_*.py + test_hooks.sh    78 test files and 74 shell self-tests (guardrails, git hooks, continuity, installer, the learning loop end to end)
```

## Repos that already have their own system
`.agent-team.yaml` maps the template onto the repo's own handover, decisions, session commands and tests (`python scripts/adapter.py show`). Nothing is duplicated; the repo's own checks keep running, and CI runs its tests.

## Use it
```bash
# New repo: click "Use this template" on GitHub, or install into an existing repo:
bash scripts/install.sh ~/code/<repo> --project <name>       # then playbooks/operations/onboard-repo.md
bash scripts/install.sh ~/code/<repo> --update               # pull in template improvements (shared files only)
pip install -r requirements-agent-team.txt && bash tests/test_hooks.sh
```
- Daily, in Claude Code: `/new-session` → work → the hooks enforce the wrap-up and the retro.
- On your phone (claude.ai): the `agent-team-protocol` skill does the same steps by hand.

Status and plan: `projects/agent-team-template/PROJECT.md` · `sessions/active/main.md` · `CHANGELOG.md`
