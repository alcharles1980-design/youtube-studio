# Shipping: how work reaches main (22 Dec 2026)

`bash scripts/ship.sh "<title>"` is still the only way. What changed: the tests run on GitHub only, split over several jobs.

## What a ship does
1. Takes the ship queue. Moves finished sessions that are already on main to `sessions/archive/` (one commit).
2. Preflight, a few minutes: disk, main not red, review, retro, state, handoff, lints, session end. No local test suite.
3. Pushes (the pre-push hook runs nothing again for that commit) and opens the pull request.
4. GitHub runs `validate-agent-team` on that exact commit.
5. Merge, only on green: by GitHub (auto-merge, once the settings below are in) or by the ship.
6. Frees the queue at once, then watches main's run.

Cut off? `bash scripts/ship.sh --resume`.

## A red main
- The next ship stops at its start and says so. It looks at main's last FINISHED run.
- The ship that repairs it: add `--fix-red-main "why, in words"` (written into the pull request).
- With auto-merge, GitHub merges on green even if main turned red in those minutes. The next ship is then blocked.

## The sharded check
- `.github/workflows/validate.yml`: `static` (adapter, skill lint, secret scan), `hooks` (self-tests), `shard (1)` to `shard (7)`, then `test`.
- `scripts/ci_shards.py` splits the test files. `test_c9_clean_tree.py` and `test_cloud_states.py` each run alone.
- `test` is the one required check (keep that exact name). It is red if any job failed, or a `tests/test_*.py` ran in no shard or in two.
- A new test file needs nothing: it is picked up and planned.
- Rebalance: `python3 scripts/ci_shards.py refresh <downloaded job logs>`, then commit the durations file it writes under `tests/`.

## Repository settings (chosen 22 Dec 2026; Albert applies them by hand)
This workspace cannot write repository settings. Albert's choice, to be applied the night of 22 Dec 2026:

| Setting | Value |
|---|---|
| Settings > General > Pull Requests > **Allow auto-merge** | ON |
| Settings > Branches > classic branch protection rule for `main` | |
| **Require status checks to pass before merging** | ON, one check: `test` |
| **Require branches to be up to date before merging** (strict) | OFF |
| Required approvals | none |
| **Do not allow bypassing the above settings** (admin enforcement) | OFF |
| **Allow force pushes** (force push) | OFF |
| **Allow deletions** (deletion of main) | OFF |

On the phone: github.com with "Desktop site" switched on in the browser menu.

Check that they are in force (read-only):
`gh api repos/alcharles1980-design/youtube-studio --jq .allow_auto_merge` (true) and
`gh api repos/alcharles1980-design/youtube-studio/branches/main --jq .protection.required_status_checks.contexts` (["test"]).

## Why these choices
- Up to date off: ships already go one at a time, so each run tests the branch merged with the newest main. On, every move of main
  would force a merge and a full new run, and auto-merge does not update a branch by itself.
- Bypass allowed: a way out if GitHub or the check breaks. The cost: the protection does not bind an admin's token (Albert's, and any
  session using it). `main-guard` (`merge-commit-only`) still goes red on a direct push.
- Until this sharded workflow is on main, `test` is the old single job of the same name, so the rule holds before and after.
- No job pushes to main: `archive-session` only reports; the next ship moves finished sessions.

## Auto-merge: what to know
- A ship uses it only when auto-merge is allowed AND main requires `test` (otherwise it would merge before the tests).
- It stays on if a ship is cut off, so GitHub still merges. **Do not push to that branch by hand then**: GitHub would merge the new
  commit on green, without a review. A new ship switches it off before pushing; a red run switches it off.
- If GitHub refuses to switch it on (this workspace may block it), the ship waits and merges itself, as before.
