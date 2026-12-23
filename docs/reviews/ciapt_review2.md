Area: ship-checks

# Review 2 of ops/ci-apt (fresh context): the fixes for review 1 (wall-clock limit and one retry per apt-get, shard setup limit 300 s)

Verdict: FAIL
Reviewed commit: 616e7932ca1cd33cfaa3ddda0484bbf93bf54601
REAL findings: 2

Standout: the new `env: REPO_CI_SETUP_LIMIT: 300` on the shard step makes `pipeline/cloud_checks.py` refuse every cloud check for this commit. `ci_plan()` line 89 accepts the sharded step only when its env is exactly `{'SHARD'}`. `tests/test_cloud_checks.py` now FAILS (exit 1, IndexError at line 113: no job was launched). It passed at 4475aea4, and it passes again at HEAD once that one env line is removed. CI runs this test, so the PR would go red. Second: with a 300 s outer limit, the install retry (and mostly the update retry) can never run on GitHub. The inner limits add up to 900 s.

## Findings

| id | label | finding |
|---|---|---|
| B1 | REAL | **The cloud checks are refused at HEAD, and test_cloud_checks.py fails.** `ci_plan(HEAD)` raises `NoVerdict: REFUSED: .github/workflows/validate.yml splits the repo check in a way this does not know (job shard: env SHARD, SHARDS and the matrix 1..SHARDS are expected)`. The cause is the condition `set(s.get('env') or {}) != {'SHARD'}` (pipeline/cloud_checks.py:89). `ci_plan(4475aea4)` gives the sharded plan. `python3 tests/test_cloud_checks.py`: rc 1 at HEAD and rc 0 at 4475aea4. In a scratch worktree of HEAD with only the `REPO_CI_SETUP_LIMIT` line deleted it is rc 0, so this line is the whole cause. `handoff_check.py --before-push` does not run the tests, so the branch looked ready. Fix: teach `ci_plan` to accept `REPO_CI_SETUP_LIMIT` (an int) on the sharded step, and decide whether `run_shard`/the suite forward it (see B3). Or set the limit somewhere ci_plan already reproduces. Add a test case for it. |
| B2 | REAL | **On GitHub the inner limits cannot work inside the 300 s outer limit, and the yaml comment says they do.** The inner worst case is 150+150 (update) + 300+300 (install) = 900 s, plus pip. The outer limit is `REPO_CI_SETUP_LIMIT=300`. Install try 1 can only time out at 300 s or more after setup started, and by then repo_ci's outer `timeout 300` has already fired. So the install retry is dead code on GitHub, and install's own 300 s limit never fires there either. The update retry gets whatever is left of 300 s after 150 s, for update + install + pip together. So on GitHub a stalled install still ends as "setup ran past 300 s" with no retry, which is not what the comment says ("each apt-get has a wall-clock limit and one retry"). Normal setup is 24-35 s. Fix: make the inner budgets fit, e.g. update 45 s and install 100 s each (2x45 + 2x100 = 290 s, plus pip), and leave the outer 300 as the backstop. Or raise the outer limit to about 480 s: the job's 20 min minus 9.5 min of tests minus 2 min allows up to 510 s. Extend test_ci_timeouts.py to check that the sum of the inner limits is at most the outer limit. |
| B3 | safe-but-noted | **Cloud (HF job) and the 300 s limit.** The cloud does not get 300 s today. `run_shard` passes only SHARD/SHARDS in env, and the suite runs `bash scripts/repo_ci.sh` with `run.env`. Neither sets `REPO_CI_SETUP_LIMIT`, so repo_ci falls back to 900 s. That is right for the cloud: the bare `ubuntu:26.04` container has no runner preinstalls and setup was measured up to ~257 s, so 300 s would leave about 14% margin there. Too tight. If B1 is fixed by forwarding the step env, do NOT forward 300 to the cloud. Keep 900 or set a cloud value. Under 900 on the cloud the inner retries are reachable (900 s inner + pip), so the dpkg case in B5 can happen there. |
| B4 | safe-but-noted | **When repo_ci's outer timeout fires, the inner `timeout` + sudo + apt-get are left running as orphans.** GNU `timeout` (without --foreground) calls setpgid, so each inner `timeout 150/300` puts itself in its own process group, and the outer `timeout`'s group kill does not reach it. Simulated with stub apt-get and real sudo 1.9.15 (no real apt), outer 3 s, inner 100 s: after the outer rc 124, `timeout 100 sudo apt-get -q update`, sudo, the stub and its child were all still running. Because of B2 this is the usual path on GitHub. Effect today: the step fails anyway and the runner kills orphans at cleanup. But a leftover apt-get keeps the dpkg/apt locks for anything after it in the same job (on the cloud a later CI `apt-get install` step would get "Could not get lock"). Fix: `timeout --foreground 150 sudo apt-get ...`. Verified in the same sim: with --foreground the outer kill leaves no inner timeout or sudo running, and an inner timeout still kills apt-get through sudo and the retry runs. Add `-k 10` if wanted. |
| B5 | safe-but-noted | **The retry after a kill in the middle of dpkg.** apt's locks are fcntl locks and are freed when the process dies. In the sim, sudo relayed SIGTERM to the command and its child died, so no stale lock was seen. But if the install is killed while dpkg is unpacking, the retry fails at once with "dpkg was interrupted, you must manually run 'sudo dpkg --configure -a'". The retry only helps a stall in the download phase, which is the likely case. Cheap hardening: put `sudo dpkg --configure -a;` before the second install. This could not be tested here (no real apt run, by instruction). |
| B6 | safe-but-noted | **test_machinery_deps cannot see the two copies of the package list drift apart.** It accepts a program name found anywhere in ci_setup. Mutation in a scratch worktree: dropping `ffmpeg` from the first install only still passes, yet the first try would succeed without ffmpeg and the retry (which has it) would never run. Dropping it from both copies fails correctly. Fix: a loop (`for i in 1 2; do timeout ... && break; done` with a final check) so the list is written once, or a test that both attempts are the same. |
| B7 | safe-but-noted | **A rc of 124 from an inner timeout is reported as the outer limit.** If both update tries time out, the line exits 124 (sim case C), and repo_ci prints "setup ran past ${REPO_CI_SETUP_LIMIT} s", even though under the 900 s default it ran 300 s. That sends whoever reads the log the wrong way. Fix: map the inner failure to another code (e.g. `|| exit 3`) or have repo_ci measure the elapsed time. |

## Behaviour checked (setup line under `bash -euo pipefail -c`, limits scaled 150->2 s and 300->3 s, stub apt-get/pip on PATH, real sudo with an absolute path to the stub)
- All succeed: rc 0. Update try 1 hangs: killed by the inner timeout (TERM reached apt-get through sudo), retry runs, rc 0. Both update tries hang: rc 124, install and pip not run. Install try 1 hangs: retry, rc 0. Install try 1 fails with rc 100 (not a timeout): retry runs, rc 0 (retries on any failure, which is fine). **pip fails: rc 1, so the whole setup fails correctly.**
- The new test fails first: REPO_CI_SETUP_LIMIT 900 -> rc 1 ("900 s + 9.5 min + 2 min is over 20 min"). Quoted "300" or the line missing -> flagged as not a whole number. Good.
- test_machinery_deps still finds every program (each name now appears twice). The gap is in B6.

## Tests run at 616e7932
- `tests/test_ci_timeouts.py`: pass. `tests/test_machinery_deps.py`: pass. **`tests/test_cloud_checks.py`: FAIL, rc 1 (B1).** `python3 scripts/adapter.py check`: 4 keys, 0 problems. `python3 scripts/handoff_check.py --before-push`: HANDOFF-READY (A3 fixed).

## Review 1 findings
- A1 fixed (no `-o Acquire` overrides; the image's zz-retries apply).
- A2 is only partly fixed on GitHub (see B2).
- A3 fixed.
- A4 addressed (300 s plus a test), but it caused B1.

## Next steps
1. Fix B1: in `ci_plan`, allow `REPO_CI_SETUP_LIMIT` on the sharded step and do not forward 300 to the cloud. Add a case to test_cloud_checks.
2. Fix B2: inner budgets at most the outer limit (e.g. 45/100 s), with a test.
3. Optional: `timeout --foreground` (B4), `dpkg --configure -a` before the retry (B5), the list written once (B6).
4. Re-run the full test files above, then review 3.
