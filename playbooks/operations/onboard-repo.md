# Playbook: bring an existing repo onto agent-team

1. `bash scripts/install.sh <repo> --project <name>` — add `--public` for public repos (AQA, positive-minds-cms, recipe-studio). This also enables the git hooks and stamps `.agent-team-version`.
2. Merge rules: keep repo-specific rules in the root `CLAUDE.md`, and delete anything that duplicates AGENTS.md or `.claude/CLAUDE.md`.
3. `/new-project <name>` → fill PROJECT.md from the existing README or docs/HANDOVER.md, then write STATE.md as it stands today.
4. List its integrations, feeds and scheduled jobs in `integrations/`, `data/feeds.yaml` and `ops/SCHEDULES.md`.
5. If the repo's workflow pushes straight to main: set `allow_main_push: true` in `.agent-team.yaml` (saved in the repo, so every session and computer behaves the same).
6. Add GitHub Actions secrets for `health.yml`. Optional: `ANTHROPIC_API_KEY` for PR review.
7. Run `bash tests/test_hooks.sh` and `/health`. Commit on the branch `agent-team-setup` and open a PR.
8. Add the repo to the `sync-to-projects.yml` matrix in agent-team.
