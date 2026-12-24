Area: ship-checks
Verdict: FAIL
Reviewed commit: 320b1343fbb7157d67bd69c6213fb7845923f2a7
REAL findings: 1

| id | label | where | finding |
|---|---|---|---|
| P1 | **REAL** | `.agent-team.yaml` ci_setup, the download install line | The second `apt-get install` try is skipped when `sudo dpkg --configure -a` returns non-zero. On main that subshell was the left side of `... && pip`, where bash ignores `set -e`; now it is a statement of its own, so `set -e` is active inside it. Reproduced with stubs (first install exits 100, `dpkg --configure -a` exits 1): origin/main runs the second install, rc 0; HEAD stops after `dpkg --configure -a`, rc 1. A real `dpkg --configure -a` does return 1 after an install cut between unpacking a package and its dependency (checked with two toy packages in a scratch dpkg root), which is what the 180 s limit can leave behind. The slow-mirror retry this change is meant to protect is therefore weaker than main's, cold and fallback paths, GitHub and cloud. Fix: `(sudo dpkg --configure -a \|\| true; timeout ... install ...)`, as the warm fallback already does, plus a test where the first install and `--configure` both fail. No current test covers it. |
| P2 | safe-but-noted | `validate.yml` 22 min; `tests/test_ci_timeouts.py` SLOWEST_SHARD_TESTS_MIN = 9.5 | The figure is out of date by this change's own evidence: attempt 1, shard 1 ran its tests for 10 min 25 s (01:11:29 to 01:21:54). 10 + 10.4 + 2 = 22.4, over 22. The real worst case still about fits (roughly 1.6 min left for checkout, pip and the `-k 10` graces). Raise the figure and the limit to 23-24 (cap 25, ship.sh waits 30), and correct "slowest shard seen 9.5 min". |
| P3 | safe-but-noted | ci_setup warm path | Nothing checks that the cached files are the expected packages or versions. `dpkg -i` does not verify the archive signature and `dpkg -s` checks installed names only. Trust rests on GitHub's cache scoping (section 2). A sha256 list inside the same cache would catch corruption, not tampering. |
| P4 | safe-but-noted | cache key | A bad cache entry is never replaced: an exact-key hit is not saved again. Until the image or `.agent-team.yaml` changes, each run tries the bad files (at most 120 s) and then downloads. Remedy: delete the cache or raise `apt-v1`. |
| P5 | safe-but-noted | ci_setup | Both `sudo dpkg --configure -a` calls have no limit of their own (one is new) and the 600 s arithmetic does not count them. The outer 900 s limit still bounds setup. |
| P6 | cosmetic | `pipeline/cloud_checks.py` | The comment says "ONLY in exactly this form", but for the cache step only the action name and `path` are compared; the key and other `with` fields are not. Harmless: the step is skipped. |
| P7 | cosmetic | `scripts/repo_ci.sh` | Elapsed time uses the wall clock, so a clock step could pick the wrong message; a limit written `15m` now breaks the arithmetic. No caller found uses that form. The exit is still a failure. |

## 1. Trigger, diff, arithmetic
- The temporary push trigger is gone: push is `[main]`. The validate.yml diff against main is the image-id step, the cache step, comments and 20 -> 22 min.
- Limits: 120 + 2x60 + 2x180 = 600 s; 10 + 9.5 + 2 = 21.5 <= 22 passes as written (but see P2). ship.sh's 30 min wait is still above.

## 2. Cache poisoning (the repo is public and allows forks, by the API)
- **A fork's pull request cannot write a cache that main restores.** GitHub's docs: a cache made by a pull_request run belongs to `refs/pull/.../merge`, can be restored only by re-runs of that pull request, and not by the base branch or other pull requests. Source: https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching ("Restrictions for accessing a cache").
- A pull request can put bad .debs in its own scope, but it already runs its own code there with sudo.
- No workflow here uses pull_request_target, workflow_run or issue_comment, and validate.yml is the only one using actions/cache.
- Main's cache is written by runs in main's scope, so code already merged to main is trusted. Anyone who can open a pull request can read the cache; it holds only Ubuntu packages.

## 3. Warm path failures
- Partial cache: `dpkg -i` fails on a missing dependency, or `dpkg -s` fails on a missing package -> download.
- Corrupted .deb: real dpkg installs the good files and returns 1 -> download (`apt-get install -f`).
- Image version change: new key -> cold run. Order: all files go to one `dpkg -i`, which configures dependencies first (seen with the toy packages; 96 real files in 7 warm shards).
- Not tested: a real `dpkg -i` cut at 120 s. The fallback then meets P1 if its first install also fails.

## 4. Cloud job
- ci_plan skips the two steps and keeps ci_setup. It refuses another cache path, a changed id line and, by code reading, unsharded steps that write GITHUB_OUTPUT/ENV/PATH. run_check.py does not set GITHUB_ACTIONS itself, so the job downloads. test_cloud_checks passes.

## 5. repo_ci.sh
- `|| rc=$?` is safe under `set -euo pipefail`. Tested: outer limit -> "ran past"; inner 124 and 137 -> the inner-limit message; other codes kept.

## Evidence claimed: confirmed from the job logs of run 51479909884 (be38ea91, push event)
- Attempt 1: 7 of 7 shards "Cache not found", 78.1 MB of packages each (plus 6.9 MB of package lists), 96 files kept, setup 25-41 s, one shard saved the cache.
- Attempt 2: 7 of 7 "Cache hit", "nothing downloaded" by apt (pip still runs), setup 16-21 s. Both attempts green.
- The saving is about 10-20 s a shard on a healthy mirror; the value is not depending on a slow one. The run shows no slow mirror and no broken cache.
- After be38ea91: the trigger removal, the merge of main (tests/check_repo.py, tests/test_memory_union.py) and session state. ci_setup is unchanged.

## Commands run on HEAD
- test_ci_timeouts, test_cloud_checks, test_machinery_deps, test_machinery_workflows, test_ci_shards, test_repo_ci_closed: all rc 0. adapter check: 0 problems. handoff_check --before-push: HANDOFF-READY.
- Cloud suite: no result. Exit 2, HEAD is on no origin branch yet (asked twice). Nothing launched.
- Could not check: the repo's cache list and its Actions workflow-permission settings (the proxy refuses those API paths).

Fix P1 with a test, then re-review. P2 is worth doing in the same commit.
