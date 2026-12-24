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

## The prebuilt image (`suite` and `tests`)
Setting a job up (apt, node, pip) took a median 109 s on every call. The jobs run an image that has it all, `ghcr.io/alcharles1980-design/youtube-studio-ci`, by digest.
- **One source.** `ci/Dockerfile` holds no package list: `pipeline/ci_image.py` builds it from CI's own install commands (`validate.yml`), `ci_setup` and the requirements files, plus `RUNNER_APT` and node from `run_check.py`. The hash of all that is stored in the image.
- **`ci/image.lock`** (digest and input hash) is read from **origin's main, asked of origin itself**, so a branch cannot choose the image that judges it, and a work copy that has not fetched does not use an old lock. There is no option to point elsewhere.
- **Any doubt means the old way:** other inputs, no lock, the digest gone, a private package, the registry down or slow (cut at 30 s): the job starts from plain `ubuntu:26.04`, installs, and says why. Nothing fails because an image is missing. The job checks the image's hash again before skipping anything. The image is not part of a run's key, so a change in the registry never buys a second job.
- A job that died on the image: `--again` installs as usual. A check that fails only there: `--again --no-image`.
- **Publishing:** `.github/workflows/ci-image.yml`, on a push to main that touches an input (or by hand, on main only), with the run's own token. A push leaves an image of the same inputs alone; a start by hand builds it again (new apt and pip versions).
- **Limit:** only main's workflow is meant to publish, and a fork's change request cannot. A branch of this repo that added its own workflow with `packages: write` could push to the package; jobs are not affected (they run the locked digest), but look at what `ci_image.py lock` pins.
- **Adding a tool** is one line where CI already gets it, never in `ci/Dockerfile`: a Python tool in `requirements-tests.txt`; an apt package in the `P="..."` line of `ci_setup` (`.agent-team.yaml`); anything else as a command in `ci_setup`. The input hash changes by itself, so until the new image exists every job installs as usual (the tool is there either way); after the merge the workflow builds it, then `ci_image.py lock`.
- **After a change of the inputs** has merged and the workflow is green: `python3 pipeline/ci_image.py lock`, then ship `ci/image.lock`. Until then nothing goes red: each job says the image is behind and installs as before, and `tests/test_ci_image.py` prints a WARN (a damaged lock still fails it). An install step that uses a repo file other than a requirements file, or installs the repo itself, turns the image off until `ci_image.py` covers it.
- **Difference from GitHub:** Python and apt versions are those of the day the image was built (GitHub and the install path resolve them each run). Follow-up, not built: a weekly "same result in the image as outside it" run.
- GitHub's own test jobs do NOT use the image: measured 23 Dec 2026, four jobs each way, first test after a median 38 s in the container against 33 s with the cached apt install.
- `pictures` has its own image and is unchanged.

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
- A pictures run is booked to the video, so it counts against the video budget; other checks are booked to `repo-checks`.
- The ESTIMATE and ACTUAL rows change `sessions/costs.csv` (tracked): run `python3 scripts/engine.py board --write` (the board shows the month's spend) and commit both, or the next repo check fails on a stale board.
- Python in the job is the image's (suite and tests 3.14 as CI, pictures 3.12), not the workspace's 3.13. Python packages are not version-pinned beyond the requirements files.
- `scripts/ship.sh` does not use this yet.
