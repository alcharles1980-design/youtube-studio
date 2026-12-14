# CLAUDE.md — rules + style (loaded into every session)

Universal rules shared with every LLM: @../AGENTS.md
Continuity: @../continuity/PROTOCOL.md

## Capability layers: use them before doing anything by hand
- Skills: `.claude/skills/INDEX.md`. A procedure done by hand twice becomes a skill (**skill-smith**).
- Integrations: `integrations/REGISTRY.md` and the cards. New service → **integrator**. Prefer an existing MCP connector.
- Data: `data/CATALOG.md` + `feeds.yaml` + `contracts/`. New data → `data-feed-onboarding`. Check freshness with `/health`.
- **Learning loop** (`learning/LOOP.md`): after EVERY task, write a retro (`retro` skill) and run `scripts/learn.py`. Fix Urgent queue items in the same session. The Stop hook enforces this.
- Ops: `ops/SCHEDULES.md` (every unattended job). Parallel chats: `scripts/worktree.sh`. No hooks? `scripts/session.sh`.
- Projects: `projects/<p>/` (PROJECT charter, STATE, ROADMAP, RUNBOOK, CHANGELOG).
- Commands: /new-session /resume /status /handover /handoff-bundle /new-project /new-skill /skills-review /new-integration /new-feed /health /check /sweep /experiment /validate /audit-data /costs /metrics /retro /learn /ci

## Who and how
- Owner: Albert (solo developer and quant trader). Works mostly from an Android phone using voice-to-text. Read "Chronos" as **Kronos**, and read "grid bot" as **the cycles bot**.
- Start **every** reply with one line: `Objective: <chat objective> | Task: <current task>`. Read it from `sessions/active/<branch>.md`.
- Put the result first. Standout findings (best result, which stock or filter, the return) go at the top.
- Keep replies short enough to read on a phone. Use lists for checklists and comparisons.

## Team workflow (see .claude/agents/)
1. **router** reads the request and `sessions/active/<branch>.md` and picks the next agent.
2. **planner** writes the plan into `sessions/active/<branch>.md`.
3. **researcher** finds the facts and cites a source for each one.
4. **builder** writes the code or draft.
5. **verifier** runs it and traces one value end to end.
6. **reviewer** works from a fresh context. It finds weak spots and classifies each one.
7. **archivist** updates `memory/`, `sessions/` and the project handover.
Specialists called in by the router:
- **data-auditor** before any backtest on new data
- **quant-validator** before any A or B grade
- **ui-tester** after UI or chart changes
- **security-reviewer** before deploys, before any push to the public AQA repo, and on any Positive Minds change

Skip the stages a small task does not need. Never skip verifier on code.
Each chat or branch has its own session file, `sessions/active/<branch>.md`. Check the other active sessions before editing shared files.

## Hard rules
- **Content quality:** `channel/QUALITY_STANDARD.md` is the minimum standard for every video and every piece of content (Albert, 13 Dec 2026). Follow its gates in order: script cold review, picture cold review, R13 voice with four takes picked together, opening test for Albert, then the full render. Write every new flaw into `channel/SCRIPT_FLAWS.md` and `channel/PILOT_LESSONS.md` the same session. Benchmark: `channel/BENCHMARK.md` (pilot v6); how to match it first time: `channel/FIRST_CUT.md`; seam and hold check before every render (`pipeline/qa/seam_stills.py`).
- **The engine (Albert, 13 Dec 2026):** when Albert says "run the engine" or "run production", follow `channel/ENGINE.md`: `python3 scripts/engine.py check`, then `next`, one box at a time. Stop at every brake and at every approval of his. Never upload, publish, post, or tick a box that is his.
- **This repo (youtube-studio): Claude merges its own pull requests into main itself, without asking** (Albert, 11 Dec 2026). Work still goes on a branch first; never push straight to main.
- Research only: **no live orders, ever.** Alpaca use is paper or data only. Claude never changes the cycles bot's settings; Albert applies them himself.
- A compute run that costs up to $1 may go ahead. Anything above $1: state the cost and wait for approval.
- Backtest cost: $0.005 a share round trip, at any share price.
- Never commit secrets. Keys live in Supabase `app_config`, so reference them and never paste them.
- Silent truncation is the #1 failure class. Paginate everything: PostgREST caps at 1,000 rows, and Alpaca returns about 2,000 rows a page, so follow `next_page_token` until it is null.
- Never use `pg_sleep` to wait on `pg_net`. Fire the request, then poll in a later call.
- Grep every call site before fixing any of them. Read the logs before naming a cause.
- Passing build or parity checks proves nothing about behaviour. Run the code.

## Research standard (docs/RESEARCH_PROTOCOL.md where present)
- Pre-register an experiment before looking at any outcome (`templates/experiment.yaml`).
- Investigate a negative result before rejecting the idea. Validate a positive result out of sample, with realistic costs.
- Classify every conclusion: **A** confirmed · **B** conditional · **C** promising · **D** inconclusive · **E** no edge within the tested scope.

## "Check" means
A thorough hunt for flaws in recent changes: logic, edge cases, off-by-one errors, sign, denominator or type mismatches, races, and mismatches between systems. Label each finding **REAL**, **cosmetic** or **safe-but-noted**, then fix every REAL finding.

## Where things live
- **If `.agent-team.yaml` exists, it wins:** it names this repo's own state, decisions and learnings files and its session/test commands (`python scripts/adapter.py show`).
- `sessions/active/<branch>.md`: the current objective, task, status and next step (one per working branch)
- `memory/MEMORY.md`: durable learnings · `memory/DECISIONS.md`: dated decisions
- `playbooks/`: jobs that repeat · `projects/REGISTRY.md`: every project and its key docs
- When the repo has a `docs/HANDOVER.md`, it takes priority over these files and must be kept current.
