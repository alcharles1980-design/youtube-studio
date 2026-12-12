# Playbook: weekly maintenance (about 15 minutes, can run as a scheduled task)

1. `/health`: fix or flag every STALE or FAIL feed and integration.
2. `/skills-review`: promote backlog candidates, re-verify stale skills, retire unused ones.
3. `/status`: archive sessions untouched for more than 7 days (move them to `sessions/logs/`).
4. Read the last week of `sessions/ledger/*.csv`: which agents ran most, and where Stop-hook wrap-ups were forced. Fix the cause.
5. Check `memory/MEMORY.md` for repeated gotchas. Each one should become a hook rule or a skill step.
6. Projects: update every `projects/*/STATE.md` headline and the ROADMAP status.
7. `bash tests/test_hooks.sh` and `bash scripts/install.sh <repo> --update` for any repo behind.
