# Playbook: something broke (bot, DB, worker)

1. Read the logs before naming a cause (Supabase logs, Worker logs, Alpaca account activity).
2. If the DB connection pool is saturated, stop querying entirely. Escalate with Supabase dashboard → Restart project.
3. Find every instance of the failing pattern (grep), not just the first.
4. Fix it on a branch. **verifier** reproduces the failure, then confirms the fix.
5. **archivist** adds the root cause to `memory/MEMORY.md` so it does not repeat.
Never touch the cycles bot's live settings. Propose them, and Albert applies them.
