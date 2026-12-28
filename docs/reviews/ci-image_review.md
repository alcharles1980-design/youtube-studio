Area: cloud checks (prebuilt image, network time limits)
REAL findings: 2 (R1 is in this change; R2 is on main already and also blocks this commit)
Reviewed: 5b7de1f1 (change = d7b141bc...5b7de1f1)

| id | label | what | proof |
|---|---|---|---|
| R1 | REAL | `sessions/costs.csv`: the merge 8f8c487f put this branch's 72 rows in the MIDDLE of main's rows (hunk `@@ -472,6 +472,78 @@`), so the append-only check is red for good on this commit. It passes on d7b141bc. No row is lost. Fix: main's file first, then the 72 rows (and the 14 uncommitted gate rows) at the end, new commit. Tried in a scratch clone with the 72 rows: green. The builder's pass list does not name this test. | `python3 tests/test_append_only.py`: exit 1, "different ORDER (or a new line was put in the middle)". Cloud gate, suite-9of10, run repochecks-check-20261228T130858-3c1b1a: YS-RED, the only failing file of that shard |
| R2 | REAL, not caused by this change | `tests/test_hooks.sh` is red on ANY commit since midnight US Eastern today, main included: 19 rows of `evals/INBOX.md` were due 2026-12-27 and are now overdue, and the test's sandbox copies the live INBOX, so "Stop passes after resolution" fails. d7b141bc was green on GitHub yesterday. A new commit of this branch stays red until the rows are closed or the sandbox stops reading the live INBOX (it already does that for `gate_log.csv`). | `bash tests/test_hooks.sh` on d7b141bc and on 5b7de1f1: the same single FAIL "stop after resolution ... 19 urgent". `evals.inbox_state()`: 19 overdue, all due 2026-12-27. Cloud gate, suite-1of10, run repochecks-check-20261228T130837-b50d54: YS-RED |
| N1 | safe-but-noted | The input hash does not cover `scripts/repo_ci.sh`, and on the image that script's setup part is skipped (`--test`). A commit that adds an install there would run without it: possible false red, permanent for that commit, or an unseen broken setup (GitHub still runs it before merge). Today the script installs nothing of its own. | added `pip install` to repo_ci.sh in a scratch clone: `ci_image.py inputs` still 73036e8f... |
| N2 | safe-but-noted | The job's clock starts when python starts, after BOOT. BOOT can now use up to about 10 min, and only 3 min are kept for the upload. A job that needed 2 or 3 BOOT tries AND then used all its time could be stopped before its result is uploaded (UNPROVEN, not a wrong pass). BOOT took 10 to 13 s in the 4 jobs read. When all tries fail it exits 1 before any test: BROKEN, as intended. | code: `BOOT` 3 x (130 + 70) s; `main()` t0 + timeout - 180 |
| N3 | safe-but-noted | A child that starts its own session survives the kill at the limit. If a killed apt left a dpkg behind, the next try could fail on the lock: no verdict, never a wrong one. Same-group children and a `sudo` child are gone. | `Run.sh('setsid sleep 6.2 & sleep 41.2', limit=1)`: the first sleep is left |
| N4 | safe-but-noted | ci-image.yml: `actions/checkout@v6` is a tag, not a commit id, and `pip install pyyaml huggingface_hub` is unpinned, in a job with `packages: write`. Same habit as the repo's other workflows (none pins by commit id). The base image is pinned by digest; node by sha256. | read, plus grep of `uses:` lines |
| N5 | safe-but-noted | The image freezes unpinned pip and apt versions, so image and GitHub can differ over time. Documented in CLOUD_CHECKS.md, no check for it yet. | read |
| N6 | cosmetic | Past the job's deadline the log still says "no answer in 400 s" for tries cut after 1 s. | `net()` with a passed deadline: 3 tries, 6 s |
| N7 | cosmetic | No test holds the `break` in BOOT's retry loop (the gap CR169 lists). | removed it: test_cloud_harden, test_cloud_exact, test_cloud_checks stay green |

What held, by running it:
- Verdicts, the real run_check.main() on a small repo with the real repo_ci.sh (installs and upload stood in): install path green, red, and setup failure = no verdict; image path green, red, killed = no verdict; image of other inputs and plain Ubuntu both install and say so.
- Lock and registry: ci/image.lock matches the inputs of this commit; the registry gives that digest without a login; its label and its inputs.sha256 match. Its build history shows the Dockerfile steps and the runner package list, and no secret. With no lock on main, `choose` says so and the job installs.
- Merge: d7b141bc is an ancestor, so the diff is the whole difference. Caps, paid-job lock, key and red rules are unchanged; the image is never in the key; choosing it happens outside the lock.
- Workflow: push to main or by hand only, refuses other refs, no pull_request trigger, only the run's own token.
- Time limits against the live gate, 4 jobs read step by step: clone 8 to 12 s (limit 120), apt 15 to 23 s (400), node 5 to 7 s (180), the CI install steps 3 to 6 s each where timed (600). No second try of a real network step in the 14 jobs' logs.
- Planted faults: 8 of 9 caught (the miss is N7).
- Test files, one by one, exit 0: test_ci_image, test_cloud_{netretry,exact,told,job,gate,checks,engine,bounds,fast,harden,outcome,regressions,proof}, test_ci_timeouts, test_machinery_{workflows,deps}, test_heavy_wiring, test_stall, test_test_budget, test_page_commands.
- Cloud gate for 5b7de1f1: 14 jobs ended, 12 without a red (all 4 repeat jobs among them), 2 red (R1, R2).

Not reached:
- The merged job program has never run ON the image; I could not run it here (no Docker daemon). First use after the merge should be the cheap call in CR169, before a gate.
- The media fetch limit (900 s) and the other pictures steps: not run or timed. The largest manifest is 271 MB.
- A real apt killed in the middle of dpkg (N3), the workflow itself, test_cloud_states.py, the full suite here.

Verdict: FAIL
