Area: ship-checks

Fresh-context review 2 of ops/ci-timeouts, /home/claude/ys-ci, fix 9cf82d75..bca154be (review 1: C1 session next step, C2 shard/hooks limit = ship's wait). Nothing in the repo was edited. Fail-first ran in scratch copies made with `git archive` (/tmp/r2old.*, /tmp/r2ship.*, /tmp/r2new.*).

## Findings
| id | label | finding | evidence | suggested fix |
|---|---|---|---|---|
| D1 | safe-but-noted | The new Next step `bash scripts/ship.sh "CI: every job has its own time limit; a hung setup fails on its own"` passes handoff_check (C1 is closed), but ship.sh will refuse it as written. The branch changes `.github/workflows/*` and `scripts/repo_ci.sh`, so ship needs `--checks-changed "<why>"`. The branch also has no retro yet, and no fresh review is recorded with `agents.py reviewed`. The refusal is loud and explains itself, so nothing harmful can happen. | `bash scripts/ship.sh --preflight-fast` -> rc 1: "PREFLIGHT FAIL: ... add --checks-changed", "no retro on this branch", "NOTE: agents: REFUSED: no fresh review is recorded". It wrote no files (git status was empty before and after). | After the retro and `agents.py reviewed`, make the next step `bash scripts/ship.sh "<title>" --checks-changed "job time limits + setup timeout; reviewed in citimeouts_review1/2"` |
| D2 | safe-but-noted | `timeout` has no `-k`. If the process timeout watches ignores SIGTERM, timeout keeps waiting after the limit. bash 5.2 execs the LAST command of an `&&` list, so for the real ci_setup timeout watches `pip install` directly, not a bash. A hang in `sudo apt-get` (not the last command) still ends: bash dies on TERM, timeout returns 124 and the root apt-get is left orphaned. The job's 20-min limit bounds every case. | Scratch: setup `trap '' TERM; sleep 20` with REPO_CI_SETUP_LIMIT=2 -> rc 1 after **20 s**, not 2. `bash -c 'true && sleep 3'`: the child's comm is `sleep` (exec'd). | `timeout -k 30 "${REPO_CI_SETUP_LIMIT:-900}" ...` |
| D3 | safe-but-noted | When the setup command itself exits 124, the script reports "setup ran past 900 s (apt or pip hung?)". It still fails closed (rc 1, no tests run). | Scratch: setup `exit 124` -> rc 1 plus the timeout message after 0 s | Optional: time the setup and say "exit 124" when it ended early |
| D4 | safe-but-noted | Full mode (no `--test`) now needs GNU `timeout`. It also runs setup in timeout's own background process group. A by-hand full run where sudo asks for a password would stop (SIGTTIN) until the limit, and a Mac without coreutils would give rc 127. Documented use: full mode = CI only (repo_ci.sh:3). The pre-push path `--test --fast` skips setup and is unchanged. tests/test_ci_timeouts.py runs full mode in a scratch dir, so it needs `timeout` on any machine that runs it. | `--test --fast` with a setup of `sleep 30` -> rc 0 at once, tests ran, setup never ran | None needed today. If by-hand full runs become a thing, `--foreground` (it trades off killing grandchildren) |
| D5 | safe-but-noted | 900 s is enough in both places. GitHub ci_setup takes 24-35 s (4 shard logs, runs 51381218358 and 51378975492: "repo_ci: setup" to "repo_ci: python3"), so the limit has 26x headroom. On the HF cloud job, `run_shard` runs validate.yml's step `bash scripts/repo_ci.sh`, so the cloud runs ci_setup under the same limit. For f8df6ff3 shards 1-7, step seconds minus the summed `dur` lines = 173-257 s (setup plus check_repo overhead, so an upper bound), which leaves at least 3.5x headroom; docs/CLOUD_CHECKS.md:26 says the cloud is 2-3x slower. On GitHub, a hung setup trips at about 16 min, before the 20-min job limit, so it gets its own message with about 4 min to spare. The step before it in every job (`sudo apt-get install -y jq && pip install ...`) has no limit of its own, only the job's. | GitHub job logs; /home/claude/ys-cloud/WORK/cloud_checks/checks/f8df6ff3.../suite-*of8/{result.json,log.txt}; pipeline/cloudjobs/run_check.py:135-139 | Optional: same `timeout` on the workflow's jq/pip step |
| D6 | cosmetic | docs/reviews/citimeouts_review1.md has `Verdict: FAIL` twice (head and tail). fix_rounds.py accepts it. | grep | none |

## Fixes verified (fail-first)
1. C2 / validate caps. The new tests/test_ci_timeouts.py was copied onto `git archive 9cf82d75`. Result rc 1: "job 'hooks' has timeout-minutes 30 (need 1-25)", the same for 'shard', and "repo_ci.sh: a hung setup did not fail on its own limit (rc 0 ... TESTS-RAN)". On HEAD: rc 0. validate.yml now has static 15, hooks 20, shard 20, test 10. All four are at or under the 25 cap, and 20 is 2.1x the slowest shard (9.5 min).
2. The ship.sh check. In a scratch HEAD copy with `SHIP_TIMEOUT:-1500` the test gives rc 1 ("1500 s is not above the validate job cap (25 min) plus 5 min"). With `timeout-minutes: true` it gives rc 1 (the bool is caught by `type(t) is not int`). The regex matches ship.sh:43 `TIMEOUT="${SHIP_TIMEOUT:-1800}"`, and the header line 25 does not match it.
3. The repo_ci.sh setup limit was checked in scratch dirs with a stub adapter and REPO_CI_SETUP_LIMIT=2:
   - `exit 7` -> rc 7 (propagates)
   - `false; echo after` -> rc 1 (`-e` inside the setup still holds)
   - `echo ok` -> rc 0, and the tests ran
   - `sleep 30` -> rc 1 with the message, and no tests ran
   - an invalid limit `abc` -> rc 125 (timeout's own error), which propagates
   `set -euo pipefail`: `timeout ... || rc=$?` cannot trip `-e`, `[ $rc = 0 ] || exit $rc` propagates, and pipefail has no pipe to act on.
4. C1. At 9cf82d75 the session file held `Next step: <the exact next command>`. At HEAD the md file and the state.json both carry the ship command. `python3 scripts/handoff_check.py --before-push` -> HANDOFF-READY, rc 0 (session ok).
5. ops/fix_rounds.csv. The two rows were appended at the end, and none of the 12 earlier lines changed. Each sha column equals the sha256 of its doc (cd071e64... review13; 6ae22663... review1). Both docs match /home/claude/quality_phase1_review13.md and /home/claude/citimeouts_review1.md byte for byte (cmp). The real/verdict values match the docs (review13 PASS 0; review1 FAIL 2, C1;C2). 39083fc6 (review13's commit) is on origin/main, and no other remote branch logs review13, so the row will not be duplicated. `python3 scripts/fix_rounds.py check --base origin/main` -> "fix rounds: ok".
6. Tests at HEAD, all rc 0: test_ci_timeouts (2 s), test_machinery_workflows, test_append_only, test_fix_rounds (45 s) and test_ship_fast.
7. Stale references: `git grep` finds no "5-8 min" and no 30-min shard claim outside the reviews. The cloud ci_plan (pipeline/cloud_checks.py:78) already allows `timeout-minutes` at job level.

Research grades: not applicable (CI code; no research conclusion).

Verdict: PASS
Reviewed commit: bca154be0c40af5e12c454178f48b808e4b48682
REAL findings: 0
