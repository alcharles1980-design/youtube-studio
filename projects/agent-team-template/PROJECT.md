# agent-team-template: charter (this repo)

- **Repo:** alcharles1980-design/agent-team-template (a GitHub **template** repository, private) · **Status:** active, being perfected
- **Purpose:** the base structure every project repo inherits: agents, hooks, skills, continuity, integrations, data catalogue, ops, and the learning loop that improves skills after every task.

## Objectives
1. A structure any agent, chat or LLM can pick up cold (continuity).
2. Guardrails enforced for every tool (Claude Code hooks + git hooks + CI).
3. A learning loop: a retro after EVERY task → skills, memory and rules updated automatically, with every change tested.
4. One source of truth: improvements here sync to every project repo, and general lessons from projects flow back (upstream).

## Phases
1. **Perfect the template here** (now): self-tests green, docs complete.
2. **Pilot** against one existing repo (`install.sh <repo> --project <name>` on a branch + PR). Measure retro coverage, corrections and skill updates for 2 weeks.
3. **Roll out** to the remaining repos via `sync-to-projects.yml`.

## Definition of done for phase 1
- `bash tests/test_hooks.sh` all green in CI · `python scripts/skill_lint.py` 0 errors
- README explains install, daily use (phone and Claude Code), and the learning loop
- The pilot repo is chosen and the onboarding playbook is reviewed
