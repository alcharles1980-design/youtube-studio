

## General lessons for the template
- gotcha: xargs breaks on apostrophes (e.g. "chat's"); trim with sed instead
- gotcha: A time-based 'retro since N minutes' gate is bypassed by committing; gate on a content fingerprint instead
- gotcha: Supabase RLS with no policies returns 0 rows to anon, so health checks need a server-side read key
- gotcha: GitHub Actions: a step's own env is not visible to its if: condition; set it at job level
- gotcha: Guardrail scanners must exclude their own rule files and test fixtures, or the repo cannot commit itself
- gotcha: .env.example must be allowed by secrets-file rules; only real .env files are secret
- skill check: review missed self-commit false positives → add a dogfood test: the repo commits itself through its own hooks
- gotcha: In Claude cloud sessions the GitHub API is authenticated by the session proxy for attached repos: use curl, not gh (its GH_TOKEN is invalid); no PAT needed
- gotcha: Shallow clones don't track other branches: fetch with 'origin BR:BR' and widen remote.origin.fetch before switching
- gotcha: Workflows that write to other repos must be manual-only until the pilot passes, and skip quietly when their token is missing
- gotcha: bash -n a.sh b.sh only checks the FIRST file (the rest are arguments): loop over files
- gotcha: Inside a double-quoted ${var:+word}, an apostrophe breaks parsing: avoid quotes there
- gotcha: Nested heredocs with the same end marker cut the outer one short: use distinct markers or a patch file
- gotcha: Mature repos already have their own handover/decisions/learning: map them (adapter) rather than adding copies
- gotcha: Tests that read gitignored build outputs fail in a fresh clone: render first in CI or skip clearly
- skill check: multi-file bash -n gave a false all-clear → check each file in a loop
- gotcha: Installs must not carry the template's own state (skill backlog, decisions, feeds) into a new repo
- gotcha: gitleaks-action on pull_request events needs pull-requests: read, or it fails with 'Resource not accessible by integration'
- gotcha: Opt-in workflows must skip quietly when their secret is missing (seen twice: sync and claude-review)
- gotcha: gitleaks-action on push/PR scans only that push's commits (1 commit here), not history: schedule a full-history scan
- gotcha: git core.hooksPath is per-clone config, not committed: switch it on at session start or fresh clones run without guardrails
