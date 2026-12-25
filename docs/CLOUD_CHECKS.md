# Heavy checks on Hugging Face (cloud checks)

Albert, 22 Dec 2026: cloud first. The workspace (2 cores) restarts often and kills long local jobs. `pipeline/cloud_checks.py` runs a check of one **pushed** commit on a Hugging Face CPU job.

## Commands
```
python3 pipeline/cloud_checks.py suite                          the steps CI runs, split into jobs side by side as CI splits them (--shards 1 = one job)
python3 pipeline/cloud_checks.py tests tests/a.py tests/b.py    some test files
python3 pipeline/cloud_checks.py pictures content/<folder>      media fetch, pictures pack, note / OCR / legibility checks
  --commit REF (default HEAD)   --wait S (default 480)   --again   --timeout S   --flavor F (default cpu-upgrade)
```
Exit codes: **0** passed · **1** the check failed · **2** no verdict (refused, or the job broke) · **3** still running: run the same command again. It never launches a second job for the same check.

A cloud failure is fixed in the cloud until it works (Albert, 22 Dec 2026). Read the message and `log.txt`, fix the cause, push, run again (`--again` for the same commit).

`tests` mode refuses a file that defines `test_` functions with no `__main__` runner: run as a script it would pass having run nothing.

## `suite` and `tests` copy CI's machine; what a PASS covers
- The commands are read at launch from the commit's own `.github/workflows/validate.yml` (every `run:` step, in order) and `.agent-team.yaml` `ci_setup`, so a new apt or pip install in CI reaches the job by itself. The secret scan is gitleaks 8.24.3 over the commits the branch adds to `origin/main`. CI's sharded test step runs here sharded too (next section); with `--shards 1` it is one whole run. The job that gathers CI's artifacts may only judge (the job-results loop, `ci_shards.py verify`); anything more in it is refused. CI's cache of apt's `.deb` files (`actions/cache` on `~/.cache/ys-apt`, and the step that names the runner image for its key) is skipped: the job has no GitHub cache and installs as usual.
- Anything in the workflow the job does not reproduce (a new action such as `setup-node`, another runner, a new kind of step) is refused before launch, and `tests/test_cloud_checks.py` turns red on the pull request that adds it.
- Image `ubuntu:26.04` (CI's `ubuntu-latest` on 22 Dec 2026), its apt python (3.14), node 24.24.0 (pinned, checksummed), a venv for the pip installs, a non-root user `runner` with sudo, `CI=true`. No Playwright, tesseract or word list, as in CI: tests that skip themselves in CI skip here too.
- What the runner image has preinstalled cannot be derived (`RUNNER_APT` and the node pin in `run_check.py`). When GitHub moves `ubuntu-latest`, update them; the run log's "Runner Image" group names the image.
- Differences that remain: the kernel (Hugging Face's host, recorded in `result.json`), the runner image's other preinstalled programs and fonts, and the tree: CI tests a pull request's merge with main, this tests the branch head.
- Time per test file is saved in `result.json` `durations`.
- One job is slower than GitHub: 60 min in the job against 29 (23 Dec 2026). A step other than the repo check is cut at 25 min.
- The job's machine is 2 to 3 times slower per step than GitHub's (23 Dec 2026, same commit: the lints 133 s against 50 s; `test_pre_albert.py` 451 s against 163 s). So a test file may take 1800 s here (`CHECK_REPO_TEST_LIMIT`, set by `run_check.py`); CI's limit stays 600 s.

## The suite in shards
- One shard logic, CI's. Job 1 runs CI's other steps (adapter check, skill lint, hooks self-test, secret scan). Then one job per CI shard (`SHARDS` in validate.yml, today 7, so 8 jobs): each runs CI's own step at the commit, `CHECK_REPO_SHARD="$SHARD/$SHARDS" ... bash scripts/repo_ci.sh`, so job i+1 runs the files of CI's `shard (i)` (`scripts/ci_shards.py`). `--shards N` (N >= 4) splits the tests into N-1 instead. A commit whose workflow has no sharded step needs `--shards 1`.
- PASS only if every job passed AND every `tests/test_*.py` of the commit ran in exactly one job, judged by `ci_shards.verify` from what each `check_repo.py` says it ran. A missing shard or file is NO VERDICT, never a pass. The merged result is `suite/result.json`.
- One record, ESTIMATE row and ACTUAL row per job. The worst case of all jobs together must be under $0.50, checked before the first launch (8 jobs x 45 min: $0.18).
- The longest single test file sets the floor (about 9 min plus setup); more shards do not go below it.
- Python packages are whatever the requirements files resolve to that day.

## What happens
- The job (`pipeline/cloudjobs/run_check.py`, sent with the launch) sets up the machine above (pictures: below), clones the public repo at the commit and runs the check.
- "Pushed" is asked of origin itself (`git ls-remote`), so a clone that tracks only `main` still finds a pushed branch.
- It writes `result.json`, `log.txt` (and `pack/` for pictures) to the private dataset `Greattests/youtube-studio-media`, `checks/<commit>/<check>/`. Fetched to `WORK/cloud_checks/`.

## Picture checks (when the picture-checks work is on main)
- `pictures` is not a CI step: image `mcr.microsoft.com/playwright/python:v1.66.1-noble`, `ffmpeg jq tesseract-ocr wamerican`, `requirements-tests.txt`, `requirements-render.txt`, Playwright 1.66.1.
- `ocr_check.py`, `note_match.py` and `legibility.py` run when the checked commit has them; until then the result lists them under NOT RUN. Legibility needs the built page, so it runs inside the pictures pack and shows in `map.md`.
- CLIP ViT-B/32 ONNX (MIT; Albert, 22 Dec 2026: "Yes - can we build it into cloud?"), revision `6b7c5237`, is fetched while the job is set up; the checks then run with `HF_HUB_OFFLINE=1`. A commit whose `note_match.py` pins another revision gets no download and no verdict.
- A `map.md` line that says FAIL, "could not run" or `X: skipped` (a check that crashed) fails the run.

## Money and safety
- Records, launch-once, adopt after a crash, ESTIMATE and ACTUAL rows, the money guard and the off switch (`ops/engine.json` `paid_jobs`, `YS_PAID_JOBS=off`) are `pipeline/paidjob.py`'s. `paidjob.py status | reconcile | abandon TAG` work on these runs.
- cpu-upgrade is $0.03 an hour (the price is read from Hugging Face at launch; a built-in table is used if that list cannot be read). Every job has a timeout (a shard 45 min, a one-job suite 1.5 h, pictures 1 h, tests 20 min); a worst case above $0.50 is refused.
- The token is a job secret. It is removed from the environment before repo code runs; only the media fetch and the upload get it. Repo code runs as root in the job and could still dig it out, so check only commits of our own branches (only commits on an `origin/` branch are accepted).

## Limits
- A launch takes no heavy lock (Q12): nothing heavy runs on this machine, so a check can start while a render holds it. `tests/test_heavy_lock.py` `NO_LOCK_LAUNCHERS` names it, and stops excusing it if `cloud_checks.py` ever starts a browser, ffmpeg or tesseract.
- A commit must be pushed first. Uncommitted work is not checked.
- A dead or broken job is not retried by itself: read the message, then `--again`.
- A pictures run is booked to the video, so it counts against the video budget; other checks are booked to `repo-checks`, which has its own line: $20 a UTC month (`ops/engine.json` `test_month_budget_usd`; Albert, 24 Dec 2026), not the video budget. The $3 run limit and the $40 month budget hold for them too, and their spend counts toward the $40.
  - The line belongs to the kind of job, not to the name: only this launcher's jobs (kind `check`) may book under `repo-checks`. Any other launcher, or `pipeline/spend_guard.py` on the command line, given that name is refused ("repo-checks is the test line: only repo test runs book against it"); no approval lifts that refusal. What is on the line: the ledger rows that name `repo-checks` (as a whole word, in `what` or the branch) in the month, rows marked `tooling:` left out, plus open jobs and other work copies' finished jobs booked under the name.
  - A month, for this line and for the $40 month budget, is the UTC month of the clock that stamps every ledger row and run record (`paidjob.now_utc`), in every paid-job guard (`paidjob.guard`, `spend_guard.check`, `cloud_render.guard`). It was the US Eastern day's month until 24 Dec 2026: for the last hours of an Eastern month finished runs were then in no total. The Eastern day now only dates an approval. The board's and the project report's month figure (`scripts/engine.py`, `scripts/pm.py`, `scripts/status_now.py`) still use the Eastern day: they are pages, not guards, and can differ from the guard's figure for those hours.
  - Known edges that are left, each at most one job's cost (a check job is capped at $0.50): a job still open across a month edge whose ESTIMATE row is in this ledger is counted at its worst case less that estimate, though the estimate row is last month's; a job of another work copy launched before the edge and finished after it is judged by the month it was launched in; a job closed in this work copy whose rows are no longer in this ledger counts $0; the adder (`pipeline/qa/spend.py`) rounds its total to 2 places.
  - The guard refuses, with a named line, when it cannot read what it judges by: a limit in `ops/engine.json` (run limit, video budget, test line, month budget) that is not a finite number above 0 and at most $1,000 (the ceiling: no limit of ours is near it); a settings file that cannot be read; a ledger (`sessions/costs.csv`) that is missing, empty, without its header line or not text; a ledger row without its 8 cells, a project or a UTC stamp, or with an amount that is not a finite number at or above 0 (the refusal gives the row number; down to minus half a cent passes as rounding dust). The ledger is a tracked file: mend it from git, never delete it.
  - The same holds for everything else a paid launch is judged by (24 Dec 2026, the siblings of the limit and ledger refusals): the tooling cap (`scripts/tooling_spend.py`: `tooling_budget_usd` through the same reader of a limit, its sum through the same reader of the ledger; a key that is missing refuses, it is no longer read as $10); a run record (`pipeline/paidjob.py` `record_problem`: no `created`, or a `worst`, `est` or `actual_usd` that is not a finite amount at or above 0, or no `tag`, `kind`, `video`, `key`, `state` or `items`: the refusal names the record file; `paidjob.py status` and `reconcile` leave such a file out with a loud "DAMAGED RECORD" line and go on with the rest); the figures a caller hands to `spend_guard.check` (`spent=`) and every worst case and estimate (finite, at or above 0; the two budgets by the rule for a limit); the cloud render's own reads (`cloud_timeout_s`, `cloud_jobs_max`, `cloud_workers_per_job`: whole numbers from 1 to 14400; a hub price that is not above 0 falls back to the table's). A finished job of another work copy whose record carries no amount is counted at its worst case. The engine's brakes (`scripts/engine.py`): a `wip_limit`, run limit, video budget or month budget it cannot read is a STOP brake (`bad-setting`), and a month's or a video's spend that does not read as an amount is a STOP brake (`bad-ledger`). Not changed, and stated: the board, `pm.py`, `status_now.py`, `state.py` and `metrics.py` read the settings and the ledger as they come (pages, not guards: a missing ledger shows $0.00 there); the pictures launcher's own `max_run_usd` (`pipeline/imagery/imagery_targets.json`) is compared as it comes, before the same launch goes through `paidjob.guard`; the full list is in the change's hand-off (`limit_readers.md`).
  - A recorded approval lifts this line as it lifts any budget: a row of `memory/APPROVALS.md` for the video `repo-checks`, answered yes, dated today or yesterday (US Eastern), naming a spend at or above the launch's worst case and holding up under `approve.py`'s check. No launcher passes one for a repo test run today (`cloud_checks.py` has no `--approval`), so in practice a run past the line waits for the next UTC month or for Albert to raise `test_month_budget_usd`; the refusal says so.
- The ESTIMATE and ACTUAL rows change `sessions/costs.csv` (tracked): run `python3 scripts/engine.py board --write` (the board shows the month's spend) and commit both, or the next repo check fails on a stale board.
- Python in the job is the image's (suite and tests 3.14 as CI, pictures 3.12), not the workspace's 3.13. Python packages are not version-pinned beyond the requirements files.
- `scripts/ship.sh` does not use this yet.
