# MEMORY.md — what the team has learned (durable only)

One line per learning, dated, newest at the bottom. Leave out task status; that goes in sessions/.

## Gotchas
- 2026-08 · PostgREST silently caps at 1,000 rows. `&limit=` does not raise it. Paginate with Range headers; for RPCs, limit inside the function.
- 2026-08 · Alpaca returns about 2,000 rows a page whatever `limit` says. Always follow `next_page_token` until it is null.
- 2026-08 · Options trades API: `start=` is required, with no `end`/`feed`. The `c` field is a string, so guard it with Array.isArray.
- 2026-08 · `pg_sleep` while waiting on `pg_net` took the DB offline. Fire, then poll in a later call.

## Mistakes not to repeat
- Fixing two of three call sites. Grep all of them first.
- Asserting a cause before reading the logs.
- Treating passing build or parity checks as proof that a feature works.

## Learnings
<!-- archivist appends here -->

## Learnings (auto)
- 2026-12-10 · xargs breaks on apostrophes (e.g. "chat's"); trim with sed instead _(main, claude-opus-5-5)_
- 2026-12-10 · A time-based 'retro since N minutes' gate is bypassed by committing; gate on a content fingerprint instead _(main, claude-opus-5-5)_
- 2026-12-10 · Supabase RLS with no policies returns 0 rows to anon, so health checks need a server-side read key _(main, claude-opus-5-5)_
- 2026-12-10 · GitHub Actions: a step's own env is not visible to its if: condition; set it at job level _(main, claude-opus-5-5)_
- 2026-12-10 · Guardrail scanners must exclude their own rule files and test fixtures, or the repo cannot commit itself _(main, claude-opus-5-5)_
- 2026-12-10 · .env.example must be allowed by secrets-file rules; only real .env files are secret _(main, claude-opus-5-5)_
- 2026-12-10 · Check each repo's real visibility (list_repos) before choosing install flags; positive-minds-cms and recipe-studio are public _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · In Claude cloud sessions the GitHub API is authenticated by the session proxy for attached repos: use curl, not gh (its GH_TOKEN is invalid); no PAT needed _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · Shallow clones don't track other branches: fetch with 'origin BR:BR' and widen remote.origin.fetch before switching _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · Workflows that write to other repos must be manual-only until the pilot passes, and skip quietly when their token is missing _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · bash -n a.sh b.sh only checks the FIRST file (the rest are arguments): loop over files _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · Inside a double-quoted ${var:+word}, an apostrophe breaks parsing: avoid quotes there _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · Nested heredocs with the same end marker cut the outer one short: use distinct markers or a patch file _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · Mature repos already have their own handover/decisions/learning: map them (adapter) rather than adding copies _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · Tests that read gitignored build outputs fail in a fresh clone: render first in CI or skip clearly _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · Installs must not carry the template's own state (skill backlog, decisions, feeds) into a new repo _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · gitleaks-action on pull_request events needs pull-requests: read, or it fails with 'Resource not accessible by integration' _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · Opt-in workflows must skip quietly when their secret is missing (seen twice: sync and claude-review) _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · gitleaks-action on push/PR scans only that push's commits (1 commit here), not history: schedule a full-history scan _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · git core.hooksPath is per-clone config, not committed: switch it on at session start or fresh clones run without guardrails _(v5.2-adapter, claude-opus-5-5)_

## Corrections from Albert (auto)
- 2026-12-10 · too much information every response; answer the simple question asked _(v5.2-adapter, claude-opus-5-5)_
