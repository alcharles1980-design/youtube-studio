Area: push fast, what is no longer checked
REAL findings: 0
Reviewed: b6e0341deab547f2fbc664bac8bebd14520ad115

Every check the hook ran on main (b997f931), and where it runs now:
- Hook, unchanged: block on pushes to main; auto-merge refusal (read twice); every lint in check_repo.py; secret scan of the tip of each pushed ref.
- 192 fast test files (205 less the 13 in slow_tests.txt, which the hook never ran): GitHub `shard (1..7)`. Its log at b6e0341d: "205 test files ran in exactly one of 7 shards".
- tests/test_hooks.sh (before: only when hooks, scripts, settings or workflows changed): GitHub `hooks`, on every run. Log: ALL PASSED.
- Nowhere at a push: the 6 GB free-disk refusal, which only protected the local test run.
- Local state: the old hook ran in a clean worktree, so it never saw media, WORK or untracked files. No test file reads a machine-only path or a real token, and no "skipped" line appears in GitHub's logs. Nothing was local-only.
- Gate: `pull_request` has no path or branch filter; `test` has `needs: [static, hooks, shard]` and `if: always()`. I ran its result loop: success 0; failure, skipped, cancelled and empty all 1. Branch protection (gh api) requires `test` from app 15368.
- Paths to main: ship.sh skipped the tests at its push before and still does; it waits for GitHub. archive-session writes nothing. ids.py pushes a data branch with --no-verify, as before. Pushes to main still run validate and main-guard.

| id | label | file:line | what happens | proof |
|---|---|---|---|---|
| A1 | safe-but-noted | memory/DECISIONS.md:176; .githooks/pre-push ("the test files run on GitHub"); docs/PARALLEL_PREFLIGHT.md:18 | The known trade is wider than stated. A branch WITH an open change request also gets no test run when its head commit says [skip ci] or it conflicts with main. The old hook tested those pushes. Nothing can merge untested: `test` stays missing, so the merge is held. | gh api, 25 Dec: 17 of 21 open change requests have no workflow run at their head; all 17 heads carry a skip mark and 16 also conflict with main (175 is the one that does not). |
| A2 | safe-but-noted | .githooks/pre-push, repo_test_on | The new hook runs the PUSHED commit's repo_ci.sh with --static. Pushing a commit or tag from before this change, from a folder that has the new hook, is refused. Fails closed and loud; a normal work copy uses its own hook, so it is not hit. Way out: push from that branch's own work copy, or merge main into it. | Scratch clone: `git push origin b997f931:refs/heads/oldbranch` gives "repo_ci: unknown option --static", push refused. |
| A3 | safe-but-noted (same on main) | tests/check_repo.py:83-88 | The hook's secret scan reads the tip tree only. A key added and then removed in an earlier pushed commit goes out to the public repo. On a branch with no run, only the pre-commit hook and the weekly full scan look. | Scratch clone: key in HEAD~1, clean tip: pushed. main's check_repo.py reads the tip only too. Tip key refused through an annotated tag, and through a new second ref whose first ref was ship-skipped. |
| A4 | cosmetic | tests/check_repo.py:411 | With --no-tests the last lines still print "tests run (205): ..." though none ran. A refused push now shows this. | Seen in the refused tag push. Old line, newly on the hook's path. |
| A5 | cosmetic | docs/PARALLEL_PREFLIGHT.md:8; ops/stall_limits.yaml:40,44-46; docs/STALLS.md:29; scripts/ids.py:190; learning/PROBLEMS.md P6 | Stale: they say the hook still runs the suite or refuses under 6 GB; stall_limits still offers a push with another branch's hook. None makes a reader skip a needed step. | Lines read. |
| A6 | cosmetic | integrations/SECRETS.md:49 | The edited row still says ship.sh "has just run the full check"; it runs lints and preflight, no suite. | scripts/ship.sh:556-563. |

For Albert to decide: a branch with no change request gets no test run at all, and neither does an open one marked [skip ci] or in conflict with main (17 of 21 today). Mistakes there show up later, at the ship, not at the push. Nothing reaches main untested through the normal route; an admin bypass was possible before and still is.

Verdict: PASS
