# Shipping: how work reaches main (22 Dec 2026)

`bash scripts/ship.sh "<title>"` is still the only way. What changed: the tests run on GitHub only, split over several jobs.

## What a ship does
1. Takes the ship queue. Moves finished sessions that are already on main to `sessions/archive/` (one commit). Rebuilds the
   generated pages (lessons index, lesson cards, current rules, state) and commits only those. By hand: `bash scripts/ship.sh --prepare`.
   It commits nothing and stops if such a page was already changed or untracked (say another chat's session file: commit it or
   move it out), or if a generator fails (what was already rewritten stays; `git status`). `--preflight` only says what a ship would rebuild.
2. Preflight, a few minutes: disk, main not red, review, retro, state, handoff, lints, session end. No local test suite.
3. Pushes (the pre-push hook runs nothing again for that commit) and opens the pull request.
4. GitHub runs `validate-agent-team` on that exact commit.
5. Merge, only on green: by GitHub (auto-merge, once the settings below are in) or by the ship.
6. Frees the queue at once, then watches main's run (about a minute when it can reuse the change request's run, next section but one).

Cut off? `bash scripts/ship.sh --resume`.

## At a push, and before a review (25 Dec 2026)
Albert, 25 Dec 2026 14:29 ET: "I go with your recommendation" (`memory/DECISIONS.md`, same date).
- A push runs the static checks only (`.githooks/pre-push`: lints and the secret scan of the pushed commit). Whatever the hook cannot do refuses the push.
- No test runs because of a push for: a branch with no change request; a head commit marked `[skip ci]`; a change request that conflicts with main.
- Everything is still tested before a merge: GitHub's required check `test`.
- **Before asking for a review, bring main in:** `bash scripts/merge_main.sh` (30 Dec 2026).
- **Then the quick checks:** commit, push, `python3 scripts/ready_for_review.py` (`--checks-changed "why"` when the branch changes the checks). It runs
  `ship.sh --preflight-fast` on the pushed commit, without asking for the retro, and ends "READY FOR REVIEW <branch> <commit>": that line goes into
  the review request (30 Dec 2026). `after_pass.sh` notes a review made without it, and goes on.
- **Before asking for a review, run the cloud suite on the pushed commit:** `python3 pipeline/cloud_checks.py suite --commit <pushed sha>`. A hand-off carries its PASS line.

## Merging main into a branch (28 Dec 2026)
`bash scripts/merge_main.sh` (commit your work first). It fetches main, merges it, puts main's rows BEFORE the branch's in the logs
(cost, gate and review-round rows, decisions, archive, inbox, approvals), takes main's copy of generated pages both sides changed, and commits
with every hook on. A code conflict, a rewritten log row or a refusing hook (say a missing lease): the merge is undone and it says why.
It then rebuilds the generated pages (`ship.sh --prepare`) and, after a review, says whether a new look is needed (30 Dec 2026).
The merge changes the work, so the retro is written after it. A review is still judged as before:
if both sides added rows to `ops/fix_rounds.csv` or `memory/DECISIONS.md`, the branch needs a new one.

## Refused at once (28 Dec 2026)
- A head commit, or a title, carrying a skip mark (`[skip ci]`, `[ci skip]`, `[no ci]`, `[skip actions]`, `[actions skip]`, `skip-checks: true`):
  GitHub would start no run. A real ship, `--prepare` and `after_pass.sh` add one plain commit on top themselves (30 Dec 2026); `--preflight`
  and `--resume` write nothing, so they refuse and give the command (`git commit --allow-empty -m "run the checks"`). No older commit is changed.
- (30 Dec 2026, P123) A real ship with no review record for HEAD stops in its first lines, before the fetch and the ship queue.
- (30 Dec 2026, P122) `ops/fix_areas.yaml` only gaining a new area for files new on the branch is announced, not a `--checks-changed` stop.
- (30 Dec 2026) A missing or old review record, log rows out of order (main's first, new rows at the end) and a stale `content/BOARD.md` stop
  a real ship within seconds, each with its command, before the slow checks. Nothing is skipped: every check below still runs.
- `git fetch origin main` fails twice: nothing is judged against an old main.
- `--resume` with a "merged" record while this folder's commit is not in main: the record is of other work, nothing is called SHIPPED.
- A `Fixes:` trailer that is a bare id or names no saved finding is refused at commit time (`.githooks/commit-msg`): save the report first.

## A red main
- The next ship stops at its start and says so. It looks at main's last FINISHED run.
- The ship that repairs it: add `--fix-red-main "why, in words"` (written into the pull request).
- While GitHub holds the merge, the ship watches main and switches auto-merge off if it turns red. A run that was killed cannot; the next ship is then blocked.

## Main's run after a merge (30 Dec 2026)
Main's run leaves out the hook self-tests and the test shards ONLY when this very tree already passed them in the change request's run.
`static` (lints, secret scan) always runs, and `test` is still the job that says green.
- Why: measured 11-30 Dec, 170 of 171 merges had the same tree on main as on the branch head, and main's run never found anything the change request's
  run had not (its reds there: a test that hung, and 3 merges made on an already red run, all on 14 Dec, before `ship.sh` waited).
- The proof (`scripts/ci_reuse.py`, job `reuse`): a merge commit; main's tree equals the branch head's; the newest change-request run of
  `validate.yml` for that head, from this repo, is green; and it saved `tested-tree-<that tree>`, the tree its jobs checked out.
  Every change request holding that head has base main (another base runs another workflow, which could save any record).
- Main runs everything anyway when the merge changes a workflow or `ci_reuse.py`, and on the first merge of each UTC day (that renews the shared
  apt cache from main and runs the date- and history-dependent tests there).
- A `reuse` job that fails or hangs means "run in full"; it does not turn the run red.
- Anything else, or any doubt, runs everything. So does "Re-run all jobs" by hand: use it if main should be tested again.
- Not run again on main, between those full runs: what reads the date, the branch list or the history rather than the files. The next change request runs it.
- The cloud suite (`cloud_checks.py`) always runs everything.

## The sharded check
- `.github/workflows/validate.yml`: `static` (adapter, skill lint, secret scan), `hooks` (self-tests), `shard (1)` to `shard (7)`, then `test`.
- `scripts/ci_shards.py` splits the test files. `test_c9_clean_tree.py` and `test_cloud_states.py` each run alone.
- `test` is the one required check (keep that exact name). It is red if any job failed, or a `tests/test_*.py` ran in no shard or in two.
- A new test file needs nothing: it is picked up and planned.
- Rebalance: `python3 scripts/ci_shards.py refresh <downloaded job logs>`, then commit the durations file it writes under `tests/`
  (`tests/ci_durations.json`, first written 30 Dec 2026: the slowest shard goes from about 17 to about 13 minutes of test time).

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
