Area: ship-checks

# Review 3 of ops/ci-apt (fresh context): the fixes for review 2 (no workflow env; the setup line limits its own apt steps to 480 s)

Verdict: PASS
Reviewed commit: 481b71cc63464eaebbc6ebc5fad420ba0cd72f63
REAL findings: 0

Standout: B1 and B2 are fixed. `ci_plan(481b71cc)` returns the sharded plan again (7 shards), and `tests/test_cloud_checks.py` passes (rc 0). Every apt-get now has its own wall-clock limit (60+60+180+180 = 480 s; worst case 520 s with the four `-k 10` grace periods). That fits inside the 20 min shard job with the slowest shard's tests (9.5 min). The real setup line, run with stub apt-get, dpkg and pip, behaved correctly in all 7 scenarios. Real sudo 1.9.15 with `use_pty`, as a non-root NOPASSWD user, passes the TERM from `timeout --foreground` on to the command, both with and without a terminal. **The cloud suite on 481b71cc is not running and cannot be collected.** `ops/ci-apt` is not on origin (`git ls-remote --heads origin` lists main, ops/cloud-tail, ops/rules-kb, video/spacex-filings-story and wip/setup-review-backup). `cloud_checks.py suite --commit 481b71cc...` answers "is on no origin branch: push it first ... Nothing was launched." (rc 2). `paidjob.py status` shows no open job. So there is no cloud verdict yet. That evidence comes after the push (see G2).

## Findings

| id | label | finding |
|---|---|---|
| G1 | safe-but-noted | **`-k` does apply with `--foreground`, but its KILL reaches only sudo.** Simulated with real sudo 1.9.15 as a NOPASSWD user and a stub that ignores TERM, using `timeout --foreground -k 2 2 sudo stub`: rc 137 after 4 s, and the stub kept running as an orphan with parent 1 (it got no HUP). A normal TERM is passed on: a stub that honours TERM gets it, rc 124 after 3 s, with or without a terminal and under `setsid` (the cloud's `start_new_session`). apt-get honours TERM while downloading, which is the likely place for a stall. So the orphan case needs an apt-get or dpkg that ignores TERM. In that case the retry would meet a held lock and fail. Setup still fails within its limit, never hangs, so this is not a defect. |
| G2 | safe-but-noted | **Two things are not yet proved on the real image.** (a) Ubuntu 26.04 (GitHub's ubuntu-latest and the cloud's `ubuntu:26.04`) may ship uutils (Rust) coreutils. I could not test here that its `timeout` takes `--foreground -k 10 N` with the same exit codes. (b) The cloud's apt install timing. On the cloud, setup plus check_repo overhead was 173-257 s per shard for f8df6ff3 (step seconds minus summed `durations`; `/home/claude/ys-cloud/WORK/cloud_checks/checks/f8df6ff3.../suite-*/result.json`). The ffmpeg + tesseract install alone in the bare container may therefore come close to the 180 s first-try limit. If it goes over, the retry follows `dpkg --configure -a` with the .debs already downloaded, so it should still pass, only more slowly. Evidence that settles both: the GitHub PR run and the cloud suite on 481b71cc after the push. In the log, look for `DPKG`/a second `install` line and for any `timeout:` usage error. |
| G3 | safe-but-noted | **B7 is left as it was, and it is now the usual hang path.** Every apt hang on GitHub now ends at the inner limits with rc 124. repo_ci.sh then prints "setup ran past 900 s (apt or pip hung?)" after 120-520 s. The verdict (FAIL, no tests run) is right, and the text does name apt, but the seconds are wrong. Optional fix: `|| exit 3` after the apt group, or measure the elapsed time in repo_ci.sh. |
| G4 | cosmetic | The yaml comment ("at most 480 s in all") and test_ci_timeouts.py both count only the main limits. The real worst case is 520 s with the four 10 s grace periods, plus `dpkg --configure -a`, plus pip. The 2 min margin in the test covers this: 8.67 + 9.5 = 18.2 min, and pip and the jq step make it about 19 min, under 20. |
| G5 | safe-but-noted | **test_ci_timeouts.py takes 33 s, and almost all of that is an orphan.** The stub apt-get runs `sleep 30` without `exec`. timeout's TERM kills the stub's bash, but the `sleep` keeps the stdout pipe open, so `subprocess.run(... capture_output)` waits the full 30 s. That adds about 30 s to one shard. If the sleep were ever made longer than the 60 s `timeout=`, the test would crash rather than report. Fix: `exec sleep 30` (my scenario stubs did this and the case ran in 2-3 s). |
| G6 | safe-but-noted (not caused by this branch) | test_machinery_deps catches ffmpeg, jq and tesseract-ocr when each is removed from `P` (mutation in a scratch worktree: rc 1 with a clear message for each). Removing **wamerican** passes (rc 0). The test maps programs to packages, and wamerican is a data file (`/usr/share/dict/words`) that no program mapping covers. The same gap exists on main. B6 is fixed: the package list is now written once (`$P`), so the two tries cannot drift apart. |
| G7 | safe-but-noted (not caused by this branch) | The step before repo_ci in each job (`sudo apt-get install -y jq && pip install ...`) still has no limit of its own. On GitHub, jq is preinstalled, so it does no network apt work. The 900 s outer limit in repo_ci.sh now binds only on pip (apt is bounded at 520 s or less). A slow but passing apt plus pip (for example 500 + 300 s) followed by the 9.5 min shard would still run into the 20 min job cap. That needs two rare slow phases at once. |

## Review 2 findings
- **B1 fixed.** validate.yml is byte-identical to main's (`git diff origin/main..HEAD -- .github` is empty). `ci_plan` gives the sharded plan (`cmd ... bash scripts/repo_ci.sh`, shards 7). test_cloud_checks.py passes. test_ci_timeouts.py now fails if the shard step's env is anything other than `{SHARD}`.
- **B2 fixed.** The inner limits add up to 480 s and fit the job. The test checks the sum and that every apt-get has a limit (4 limits for 4 apt-get calls).
- **B3 fine.** The cloud still gets repo_ci's 900 s default. The inner limits (at most 520 s) fit inside it.
- **B4 fixed.** The outer `timeout 3` around the real line with real sudo left nothing running: rc 124, the stub got TERM, and no inner timeout, sudo or stub was left.
- **B5 fixed.** `sudo dpkg --configure -a` runs before the retry install. With nothing pending it is a no-op: `dpkg --audit` is empty, `dpkg --no-act --configure -a` takes 0.06 s with rc 0 (also through `sudo -n` as a non-root user). If it fails, the retry still runs (scenario below).
- **B6 fixed** (list written once, see G6). **B7 left** (see G3): correctly left, since the verdict is right.

## Behaviour checked (the real ci_setup line with limits scaled to 2 s and `-k 1`, under `bash -euo pipefail -c`, with stubs for sudo, apt-get, dpkg and pip)
- All succeed: rc 0. First update hangs: rc 0 after 2 s, update try 2, then install, then pip. Both updates hang: rc 124, and install and pip do not run.
- First install hangs: rc 0. `DPKG --configure -a` runs, then install try 2, then PIP. The same with dpkg returning rc 2: retry still runs, rc 0. Both installs hang: rc 124, pip does not run. pip fails: rc 1.
- The install command line is identical in both tries (`install -y -q ffmpeg jq tesseract-ocr wamerican`).

## Tests run at 481b71cc
- `tests/test_ci_timeouts.py`: pass (33 s, see G5). `tests/test_machinery_deps.py`: pass. `tests/test_cloud_checks.py`: pass (84 s; "ok: cloud checks ..."). `tests/test_machinery_workflows.py`: pass ("workflow checks: all good"; the note about unpinned actions predates this branch).
- `python3 scripts/adapter.py check`: 4 keys, 0 problems. `python3 scripts/handoff_check.py --before-push`: HANDOFF-READY.
- Cloud suite: **not available.** The commit is not on origin, nothing was launched, and no job is open (`paidjob.py status`).
- The repo was left clean. The scratch worktree for the mutation test was removed with `git worktree remove`.

## Next steps
1. Ship (push). Then collect the GitHub PR run and `python3 pipeline/cloud_checks.py suite --commit 481b71cc63464eaebbc6ebc5fad420ba0cd72f63` for G2.
2. Optional: `exec sleep 30` in the test stub (G5), and an exit code of its own for an inner apt timeout (G3).
