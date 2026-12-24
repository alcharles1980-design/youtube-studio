# Shipping: how work reaches main (22 Dec 2026)

`bash scripts/ship.sh "<title>"` is still the only way (several reviewed branches: `bash scripts/ship_train.sh`, which calls it). The tests run on GitHub only, split over several jobs.

## Faster (23 Dec 2026; Albert: 2 to 6 hours a ship is "totally unacceptable")
**Push.** The pre-push hook runs quick guards only, on a clean copy: secrets, shell and python syntax, the MEMORY guard, append-only files, the two-round rule, and the board and rules pages when the push touches their sources. No test suite. `AGENT_TEAM_PREPUSH_FULL=1 git push` runs the old full run.

**Tests.** GitHub's check on the pull request (the branch merged with main) is the gate. A ship needs no cloud suite, also not after a merge of main. `python3 pipeline/cloud_checks.py suite` is the fallback (GitHub down or stalled, or a builder wanting the suite before a pull request exists).

**Merge main with one command:** `bash scripts/merge_main.sh` (`--offline` when GitHub cannot be reached: it says which main it merges). The merge is built in a scratch worktree, so your folder is not touched while it works: every line file the branch changed (`ops/fix_rounds.csv`, `ops/review_debt.csv`, `sessions/costs.csv`, `evals/gate_log.csv`, `evals/INBOX.md`, `memory/ARCHIVE.md`, `memory/DECISIONS.md`, `.gitleaksignore`) is written as main's lines, then the branch's; every generated page is main's copy (the one list is `GENERATED` in `scripts/merge_main.py`); MEMORY.md loses archived or doubled lines. The built commit is checked, then one fast-forward moves the branch. The generators then run in your folder and their pages are a second commit; killed in between, run it again. A conflict in anything else, or an old line rewritten by the branch in a line file main also changed, changes nothing: merge by hand with git, then `bash scripts/merge_main.sh --verify`. A retro that covered the work still covers it (`learning/carried/`). GitHub ignores `merge=union`, so merge here, never on github.com.

**Every merge is checked** (`.githooks/verify_merges.sh`, run by the pre-push hook, by ship.sh and by GitHub; the tool that judges is main's copy once main has one): everything outside the line, generated and record pages must be what git itself makes of the two parents (a hand-settled conflict aside), so a merge carries no edit of its own and `-s ours` is refused; each line one side of a merge added to a line file must be in the merge or back at the pushed tip, a line a side removed on purpose stays removed (an `evals/INBOX.md` row is the same row under another number), and no conflict marks are left. It reads commits only. To repair a refused merge without rewriting history, put git's own result back in one commit and make the edit in the next. Order stays with the append-only check. Until the tool is on main, only branches that carry it are checked. Every fetch, push and gh call of the two ship scripts has a time limit, and so does the id-claims sync inside a ship (`SHIP_IDS_SECONDS`, 300 s).

**What the merge check does not do.** The tool that judges is read out of git, but the script that runs it (`.githooks/verify_merges.sh`) is the folder's own copy, on GitHub the branch's: a branch that commits another one passes the hook, ship.sh's call and GitHub's step, and only ship.sh's list of changed checks shows it. `--verify` judges each two-parent merge against its own two parents, not against origin's main. `.gitleaksignore` switches secret findings off, so it is treated apart: a merge may not hold a line of it that neither side has, both sides changing it needs a new review (and a builder's lease), and it is on the list of changed checks. `memory/CORRECTIONS.md`, `memory/APPROVALS.md` and `ops/asks.yaml` are never settled by the tool (a line-by-line union would misfile an entry or break the file): it stops and they are merged by hand.

**Two rules and why (24 Dec 2026).** `ops/asks.yaml` changed after a PASS needs a new review: it holds the owner's answers, and only his recorded words tick his box. A hand merge may not add a `.gitleaksignore` line that neither side has: each line switches a secret finding off, so it is added in a commit of its own, which the review sees.

**A tool that fails refuses (24 Dec 2026).** When git, grep or another tool a hook calls fails, the commit or push is refused; run it again. `tests/test_fault_*.py` fail every call, one at a time, on fixtures that must be refused and on ones that pass. The only calls that may fail are the clean-up of old work copies.

**No second review for a clean merge** (Albert, 23 Dec 2026 20:28 ET: "Yes, skip it (Recommended)"). The recorded PASS still covers the branch after main is merged in while no file other than record and generated pages changed on both sides; `scripts/agents.py` checks it. `memory/DECISIONS.md` and `ops/fix_rounds.csv` count as clean only when they hold main's lines followed by the branch's reviewed lines. GitHub's tests must still pass on the result.

**Trains** (Albert, same card: "Yes, ship in batches (Recommended)"). `bash scripts/ship_train.sh <branch> <branch> ...` or `--ready` (every reviewed branch not yet on main): one `train/` branch, one run of the tests, one merge. A branch that cannot join is named and left. A red train is split in halves until the breaking branch is alone; the others ship. Rhythm: the main chat runs it every 20 minutes while branches are ready, or at once when three are. Nothing schedules it.

**Three tiers of review.** Everything is review first unless a list below names it.

| Tier | What | Allowed | Never (examples) |
|---|---|---|---|
| No review (Albert, 23 Dec 2026 about 21:10 ET, question card: records- and docs-only changes ship with no review: "Yes (Recommended)") | every changed file is a record or a plain doc | `sessions/**`, `memory/*.md`, `ops/*.csv`, `learning/**` (.md .jsonl .txt), `evals/` logs (.md .csv .jsonl), `docs/reviews/*.md`, `content/BOARD.md`, `projects/*/STATE.md`; a .md or .txt page under `docs/` that nothing names in AGENTS.md, `.claude/`, `channel/`, `continuity/`, `pipeline/`, `scripts/`, `.github/`, `.githooks/` or `.agent-team.yaml` | `memory/APPROVALS.md`, `memory/CORRECTIONS.md` and `ops/asks.yaml` (a page that can carry his words or his approval, also when changed after a PASS), `learning/LOOP.md`, `evals/golden/`, `AGENTS.md`, `.claude/**`, `channel/**`, `content/_template/**`, this page, `docs/CLOUD_CHECKS.md`, `docs/AGENTS_PARALLEL.md`, `docs/redesign/`, any code or config. `memory/DECISIONS.md` and `ops/*.csv` count only when lines were added at the end |
| Review after (Albert, 23 Dec 2026 20:28 ET: "Yes, review after (Recommended)") | `ship.sh "<title>" --review-after "<what you checked>"`, at most 60 changed lines outside records and plain docs | a plain doc, or an edit of a file named in `ops/review_after_allow.yaml` (main's copy; today `scripts/pm.py`, `scripts/metrics.py`, `tests/test_pm.py`, `tests/test_pm_kept_branches.py`) that main already has, not holding code that can send or spend. Widening it means adding a name, which is itself reviewed first | every other file; any new program, a new test included |
| Review first | everything else | a recorded fresh review | |

**The review owed.** The debt goes into `ops/review_debt.csv` in the same ship. A second review-after ship is refused while one is owed. An added row ships only when it is a well-formed debt row or a payment that `review_after.py paid` recorded on this machine. `python3 scripts/review_after.py paid <report> <commit>` records a PASS; it is refused for a builder (the same rule as `agents.py reviewed`), and a row written by hand closes nothing. A branch that only pays ships with no review and owes nothing new. A debt older than 24 hours stops every ship (the payment itself still goes). `review_after.py status` (also `open --json`), `state.py show` and `session.sh start` show count and age. Findings are fixed forward.

**Failure modes and what catches each.**

| What goes wrong | Caught by |
|---|---|
| The same code file changed on main and on the branch | `agents.py` review check, merged here or not |
| A test switched off by an added line, or a new test that spends | no test ships before its review |
| The fast lane never reviewed | the 24 hour stop, the counts in `state.py show` |
| A merge cut off half way | the branch moves in one step: it holds no merge or a whole one; a re-run finishes the generated pages |
| A hand merge that drops a row | `merge_main.py --verify` in the push hook |
| A key in a merge commit, an orphan branch, a deleted file | the pre-push scan of everything pushed; it refuses whenever it cannot read |
| A train red | split in halves; a stop that is not the branches' code (main red, id push, review owed) blames none |
| Merged, then main red | the train says MERGED |
| `git fetch origin main` fails | the ship, `--resume` and the preflight stop: nothing is judged against an old main |
| GitHub cannot be read | never read as "no pull request" or "auto-merge off": the run stops and says so |
| A head marked to skip GitHub's run (`merge_main.sh` marks its commits) | the ship adds an empty commit that starts the run; `--resume` of such a head says to ship again |
| An old "merged" record and new commits | `--resume` stops: the record speaks only for the commit it names |

**The old push hook, guard by guard.**

| Old guard | Now |
|---|---|
| Auto-merge armed refusal (start and end) | kept |
| Block on main, with its opt-out | kept |
| Clean copy of the pushed commit | kept |
| Fast repo test (`check_repo.py --fast`) | moved: GitHub `shard (1..7)` run every file and `ship.sh` waits for that exact commit |
| Its lints | syntax, MEMORY, append-only, two-round rule, board and rules pages stay in the hook; the rest run in ship preflight and the shards |
| Its secret scan of the tree | replaced by the scan of everything pushed, before it goes out; the shards still scan the tree |
| Hook self-tests | moved: GitHub job `hooks` on every pull request |
| Ship's tested commit skips the checks | kept for the checks, never for the secret scan |

A branch with no pull request gets no test run; it cannot reach main through `ship.sh` without the `test` check.

**Known and left as it is.**
- Identity: `agents.py` identity is a convention (a builder that sets the chat's id can record a review; the files under `.git/agents/` can be written by hand).
- Reviews: the line limit counts lines, not their length. The review-after list is by name; the words for spending and sending are only a second check on the listed files. A new instruction page changed after a PASS needs a new review only if its name is listed: `AGENTS.override.md` and `.agents/` (Codex) are not. `--no-review-check` returns before the debt log is read, so a typed payment can ride on that logged override. A file in `docs/redesign/` added after the PASS needs a PASS recorded at the commit that holds it. A decision line or plain doc needs no review alone, but added after a PASS it forces a new one. A symlink counts as a record or plain doc. A debt row dated in the future is never overdue. 
- Trains: a flaky test on a one-branch try names a healthy branch as the breaking one; read the log first.
- `merge_main.sh`: the merge commit is made with `git commit-tree`, so no commit hook or lease check runs on it (its own check and the push checks do). An edit to a generated or record page made while the generators run (seconds) goes into the generated commit. A row added on both sides with identical text counts once. Two inbox rows that took the same number on two branches are both kept, with that number twice. CR line endings in a line file are refused. In a train, a later member's lines follow earlier members'. A merge made on GitHub itself is not checked, and one pushed with `--no-verify` is checked only by ship.sh and GitHub's step. A clash in meaning between two clean code changes is the review check's job. A kill inside git's own fast-forward is git's to recover.
- Review after: a listed file replaced by a symlink is allowed, and the word check reads the link's text, not its target. The 24 hour stop lives in the branch's own `scripts/ship.sh`, so a branch cut before this change is not stopped by an old debt until it merges main.
- The push hook file is replaced in place by git (removed, created, written), so for that moment a push from a work copy sharing this hooks folder finds no hook or an empty one and goes out unscanned. GitHub's scan reads it afterwards.
- Network calls with no limit of their own: `scripts/ci_status.sh` (run by hand, not by a ship) and `scripts/ids.py` when run by hand.
- `ops/review_after_allow.yaml`: `scripts/pm.py check` is part of `handoff_check.py`, so an edit of pm.py or its tests shipped before review can weaken that gate until the review; ship.sh names `scripts/pm.py` and `tests/test_append_only.py` among the checks that judge a branch when it changes them.
- Secret scan: it reads added lines only, not commit messages, tag messages or the name of an empty file; a key split over two lines and a UTF-16 file pass. A non-empty file renamed, unchanged, to a key-shaped name passes, as does a key in a binary with a NUL byte through the merge-commit step. The weekly full-history scan cannot read a merge of three or more commits (the push hook and the step on each pull request refuse one). A binary with key-shaped bytes is refused, with no exception list. A branch already on origin is refused after merging main if main ever holds a key-shaped line. A key found early in a very big staged diff reads as "the scan could not run" (still refused). `validate.yml`'s gitleaks action reads no merge commits (the step after it does).
- Follow-up for `ops/check-results-by-log`: `pipeline/cloudjobs/run_check.py`'s own gitleaks range needs `--remerge-diff` (the cloud suite runs `scripts/scan_merges.sh` too).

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
- Up to date off: ships from this clone go one at a time. A run tests the branch merged with main as main was when the run started (a finished green run
  of the same commit is accepted however old it is), and the review check is asked once, before the wait: a push to main from another clone, or a merge
  clicked on github.com, during the wait is not judged again. main's own run after the merge is the net. On, every move of main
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
