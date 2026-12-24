# Shipping: how work reaches main (22 Dec 2026)

`bash scripts/ship.sh "<title>"` is still the only way (several reviewed branches: `bash scripts/ship_train.sh`, which calls it). The tests run on GitHub only, split over several jobs.

## Faster (23 Dec 2026; Albert: 2 to 6 hours a ship is "totally unacceptable")
**Push.** The pre-push hook runs quick guards only, on a clean copy: secrets, shell and python syntax, the MEMORY guard, append-only files, the two-round rule, and the board and rules pages when the push touches their sources. No test suite. `AGENT_TEAM_PREPUSH_FULL=1 git push` runs the old full run.

**Tests.** GitHub's check on the pull request (the branch merged with main) is the gate. A ship needs no cloud suite, also not after a merge of main. `python3 pipeline/cloud_checks.py suite` is the fallback (GitHub down or stalled, or a builder wanting the suite before a pull request exists).

**Merge main with one command:** `bash scripts/merge_main.sh`. It puts the line files in order (main's lines, then the branch's), rebuilds the generated pages, runs learn.py and the MEMORY guard, and commits. Only real conflicts are left (`--continue` after resolving). GitHub ignores `merge=union`, so merge here, never on github.com. A retro that covered the work still covers it after such a merge (`learning/carried/`). This is a bridge until record files leave feature branches.

**No second review for a clean merge** (Albert, 23 Dec 2026 20:28 ET: "Yes, skip it (Recommended)"). The recorded PASS still covers the branch after main is merged in while no file other than record and generated pages changed on both sides; `scripts/agents.py` checks it. `memory/DECISIONS.md` and `ops/fix_rounds.csv` count as clean only when they hold main's lines followed by the branch's reviewed lines. GitHub's tests must still pass on the result.

**Trains** (Albert, same card: "Yes, ship in batches (Recommended)"). `bash scripts/ship_train.sh <branch> <branch> ...` or `--ready` (every reviewed branch not yet on main): one `train/` branch, one run of the tests, one merge. A branch that cannot join is named and left. A red train is split in halves until the breaking branch is alone; the others ship. Rhythm: the main chat runs it every 20 minutes while branches are ready, or at once when three are. Nothing schedules it.

**Review after** (Albert, same card: "Yes, review after (Recommended)"). `bash scripts/ship.sh "<title>" --review-after "<what you checked>"`. Allowed only for at most 60 changed lines outside record pages, none in money, render, voice, pictures, publish or upload code, approvals, rules or the checks themselves (the lists are in `scripts/review_after.py`), and no line removed from a test. The debt goes into `ops/review_debt.csv` in the same ship; a second review-after ship is refused until `python3 scripts/review_after.py paid <report> <commit>` records a PASS. Findings are fixed forward. `review_after.py status` shows what is owed.

**Stuck ships.** An unmergeable pull request stops the ship at once ("merge main"). A red job that failed only in its setup step (apt, pip) is re-run once.

## What a ship does
1. Takes the ship queue. Moves finished sessions that are already on main to `sessions/archive/` (one commit). Rebuilds the
   generated pages (lessons index, lesson cards, current rules, state) and commits only those. By hand: `bash scripts/ship.sh --prepare`.
   It commits nothing and stops if such a page was already changed or untracked (say another chat's session file: commit it or
   move it out), or if a generator fails (what was already rewritten stays; `git status`). `--preflight` only says what a ship would rebuild.
2. Preflight, a few minutes: disk, main not red, review, retro, state, handoff, lints, session end. No local test suite.
3. Pushes (the pre-push hook checks nothing again for that commit) and opens the pull request.
4. GitHub runs `validate-agent-team` on that exact commit.
5. Merge, only on green: by GitHub (auto-merge, once the settings below are in) or by the ship.
6. Frees the queue at once, then watches main's run.

Cut off? `bash scripts/ship.sh --resume`.

## A red main
- The next ship stops at its start and says so. It looks at main's last FINISHED run.
- The ship that repairs it: add `--fix-red-main "why, in words"` (written into the pull request).
- While GitHub holds the merge, the ship watches main and switches auto-merge off if it turns red. A run that was killed cannot; the next ship is then blocked.

## The sharded check
- `.github/workflows/validate.yml`: `static` (adapter, skill lint, secret scan), `hooks` (self-tests), `shard (1)` to `shard (7)`, then `test`.
- `scripts/ci_shards.py` splits the test files. `test_c9_clean_tree.py` and `test_cloud_states.py` each run alone.
- `test` is the one required check (keep that exact name). It is red if any job failed, or a `tests/test_*.py` ran in no shard or in two.
- A new test file needs nothing: it is picked up and planned.
- Rebalance: `python3 scripts/ci_shards.py refresh <downloaded job logs>`, then commit the durations file it writes under `tests/`.

## Repository settings (in force: Albert applied them by hand on 22 Dec 2026, 23:22-23:25 ET)
Verified with `gh api`: required check `test` (app 15368, GitHub Actions), strict off, auto-merge allowed. This workspace cannot write them.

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
- It never outlives the run. Every stop without a merge switches it off: red run, red main, timeout, a failed `--resume`, a signal.
  `--resume` switches it on again. This matters because `scripts/step_done.sh` pushes after every agent step.
- While it is on, or may be (the run was killed, or switching it off failed), `.githooks/pre-push` refuses every other push to the branch.
  Way out: `bash scripts/ship.sh --disarm` on that branch (or `--resume`). Switched it off on the PR page? Run `--disarm` too, to clear the record.
- While GitHub holds the merge the ship reads the pull request on every poll: a moved head or a cancelled check run stops it
  (and switches auto-merge off). The guard reads the record again just before the push goes out.
- `--disarm` cannot confirm (no gh login, network down, repository gone)? Open the PR page, check that auto-merge shows OFF, then
  `bash scripts/ship.sh --disarm --force-local-clear`. It clears the local block only and says so loudly. If auto-merge is in fact
  still on, the next push is merged unreviewed.
- If switching off fails, the branch also keeps its turn in the ship queue.
- The block is local to this clone and its worktrees. It does not see `git push --no-verify`, another clone, or an edit made on github.com.
- If GitHub refuses to switch it on (this workspace may block it), the ship waits and merges itself.
