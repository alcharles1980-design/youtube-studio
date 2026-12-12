# agent-team changelog

## 5.2.0 · 2026-12-10: the adapter (found by the recipe-studio pilot)
- `.agent-team.yaml` + `scripts/adapter.py`: maps the continuity layers onto a repo's OWN files and checks (state_file, decisions_file, learnings_file, session_start/end, ci_setup, test), so mature repos are joined, not duplicated
- Installer: keeps a repo's own AGENTS.md and inserts/refreshes a marked agent-team block (before, it was silently skipped, so none of our rules loaded); creates `.agent-team.yaml`; non-lab repos get an empty data catalogue and a clean MEMORY (no Alpaca feeds or quant gotchas)
- Hooks/scripts use the adapter: session start runs the repo's own start command and shows its state file; the Stop message names the repo's files; `session.sh end` runs its end check; the handoff bundle includes them
- CI runs the repo's own tests (`scripts/repo_ci.sh`: ci_setup then test) and checks the adapter
- Fix: a stop.sh quoting bug (an apostrophe inside `${…:+…}`), caught by the suite
- `allow_main_push` in `.agent-team.yaml`: a repo whose workflow pushes straight to main keeps doing so (saved in the repo, not one computer)
- Session start switches the git hooks on in every clone (they are a per-computer setting, so fresh clones had none)
- Weekly full-history secret scan; CI permission fixes; installer tests run only in the template
- Tests: 62 → 74

## 5.1.0 · 2026-12-09: full review (14 real fixes)
- Stop gate now uses a content fingerprint (`scripts/fingerprint.sh`): committing no longer skips the retro, question-only sessions aren't asked for one, and one retro covers the current work (no 30-minute re-asks)
- learn.py: `learning/RESOLVED.md` clears fixed corrections and gotchas (before, an urgent item could never clear); exact-match de-dup (short lessons were swallowed); repeats counted once per task (re-recording inflated counts); memory-budget queue item
- Guardrails: live endpoint written into code is blocked (hook + pre-commit); `feature-main` branches are no longer falsely blocked; `HEAD:main` and `--force-with-lease` are caught; pre-commit is safe with spaces in filenames
- Correction detector: no false hits on "run it again" or "no problem"
- Installer: fresh per-repo state (it used to copy the template's own session file); `--update` keeps the repo's skill lessons and its own INDEX rows; never deletes the repo's files; `--public` scrubs key locations and project ids from the files it copies
- Health: Supabase checks use a server-side read key (RLS blocks anon on claude_reference); bar checks get a dynamic start date (they failed on weekends)
- Continuity: AGENTS.md reading order adds the charter + root CLAUDE.md; the handoff bundle includes repo rules and the learning queue; other LLMs return a retro JSON; the protocol has a 6th (learning) layer and a retro checklist item
- learn.yml: allowed tools for the action, plus the PR-permission setup note; worktree.sh is safe with any objective text; MEMORY shown up to its 150-line budget
- Tests: 47 → 60

## 5.0.0 · 2026-12-09: the learning loop
- A retro after EVERY task (`scripts/retro.py`, `retro` skill, /retro), enforced by the Stop hook, `session.sh end` and the protocol skill
- `scripts/learn.py`: routes gotchas → MEMORY, skill feedback → `skills/<s>/LEARNINGS.md`, procedures → BACKLOG counts, corrections → MEMORY + rules, ideas → GUARDRAIL_IDEAS; builds `learning/QUEUE.md` (urgent / batched); idempotent
- Urgent items (a failed skill, a repeated correction) must be fixed in the same session (Stop hook gate 3/3)
- Automatic signals: Skill usage logged; Albert's corrections detected on every prompt
- Nightly `learn.yml`: digest + skill-smith applies the queue and opens a PR (or an issue without an API key)
- `skill_lint.py` in CI; `/learn`; metrics show retro coverage, corrections and skill problems
- Upstream: `scripts/upstream.sh` sends general lessons from projects back to the template
- Installer: `--project <name>` copies only that charter (safe for public repos); never copies template retros
- Fixes: xargs broke on apostrophes; gotchas de-duplicated within a batch; workflow env scoping

## 4.0.0 · 2026-12-09
- Parallel safety: git worktrees (`scripts/worktree.sh`), per-branch ledgers, union-merge for shared logs, sessions archived on merge
- Enforcement for every tool and LLM: `.githooks` pre-commit (secrets, big files, syntax, state schema) and pre-push (main block, self-tests); gitleaks in CI
- Works without hooks: `scripts/session.sh`, plus the `agent-team-protocol` skill for claude.ai chats and other LLMs
- Ops: `ops/SCHEDULES.md`, a scheduled feed-health workflow that alerts through a GitHub issue
- Cost log (`sessions/costs.csv`), `scripts/metrics.py`, /costs, /metrics
- Provenance manifests (`scripts/manifest.py`)
- PR and issue templates; kit VERSION, with installed repos stamped
- Playbooks: backup and restore, key rotation, onboarding a repo; project charters for every project
- Rules: untrusted-content (prompt injection) policy and context budget; tests grown to 30+

## 3.0.0
Skill factory, continuity for any LLM, project structure, integrations registry, data catalogue and contracts.

## 2.0.0
Per-branch sessions, 4 specialist agents, approval prompts, ledger, CI, sync to projects.

## 1.0.0
First scaffold from the "team of AI agents" diagram.
