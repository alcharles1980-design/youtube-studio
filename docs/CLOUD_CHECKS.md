# Heavy checks on Hugging Face (cloud checks)

Albert, 22 Dec 2026: cloud first. The workspace (2 cores) restarts often and kills long local jobs. `pipeline/cloud_checks.py` runs a check of one **pushed** commit on a Hugging Face CPU job.

## Commands
```
python3 pipeline/cloud_checks.py suite                          the steps CI runs, split into jobs side by side as CI splits them (--shards 1 = one job)
python3 pipeline/cloud_checks.py tests tests/a.py tests/b.py    some test files
python3 pipeline/cloud_checks.py pictures content/<folder>      media fetch, pictures pack, note / OCR / legibility checks
  --commit REF (default HEAD)   --wait S (default 480)   --again   --timeout S   --flavor F (default cpu-upgrade)
```
Exit codes: **0** passed · **1** the check failed · **2** no verdict (refused, or the job broke) · **3** still running: run the same command again. It never launches a second job for the same check. Once a call with `--again` has asked for its job, leave `--again` off: with it, a run that has ended is launched and paid again. A call that stops before it asks for a job says "No new run was started by this call"; a later `--again` launch that never started a job is named beside the earlier run's result. (Refusals that say "Nothing was launched" or ask for `--again` in their own words, such as the money guard's or two runs of one second, do not carry the first line.) An `--again` call launches nothing for a run that is still out; when that run has ended by the time the call reads it, the verdict printed is that run's and a NOTE under it says so ("this --again call started no new run for ..."). In a suite, an `--again` call that fails part of the way says which shards got a new run, and a suite verdict whose shards come from different launches says which: there is no way to run only the others, `--again` runs every shard.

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
- `suite` and `tests`: the job prints its result in its own log and saves nothing to the dataset (next section). `pictures` writes `result.json`, `log.txt` and `pack/` to the private dataset `Greattests/youtube-studio-media`, `checks/<commit>/<check>/`, in one commit. Either way they end up in `WORK/cloud_checks/checks/<commit>/<check>/`.

## The result comes back through the job's log (24 Dec 2026)
**Why.** Hugging Face allows 128 commits an hour on the media dataset, and every check job used to save its result as one (a suite = 8). On 24 Dec, in the three hours to 00:35 ET, the dataset took 207 check-result, 54 film and tail, and 18 voice commits. From 00:17 ET, 28 check jobs ran all their tests and then died at the save (429 Too Many Requests): paid for, no verdict, one error e-mail each. Production uploads share the same 128.

**How.** The launch puts a random `nonce` in the job's spec and in its label `ys_nonce`. The job prints `YS-RESULT-BEGIN <tag> <nonce> <sha256> <lines>`, the result (gzip JSON as base64, each line starting with the nonce) and `YS-RESULT-END <tag> <nonce>`. `collect` takes only a block with this run's tag AND nonce, the right line count and checksum.
- A job with the label is read from its log only; one without (pictures) from the dataset only.
- A run still open when your work copy takes a change of `run_check.py` (this one is such a change): the new program computes another run key, so the same command is REFUSED ("run ... is still open"). Read it first with the old program: `git checkout <commit before the merge>`, run the same command, check out your branch again. Or give it up with `python3 pipeline/paidjob.py abandon TAG` and pay for a new run. Collect open runs BEFORE you merge.
- Time limits (`YS_HUB_LIMIT`, 90 s): each hub call `cloud_checks.py` makes for the job list, the launch and the log; around `paidjob`'s steps it takes 90 s to 6 min (take-over 1x, resolve and the stage poll 2x, the whole launch 4x). A limit inside another never outlasts it. Each git call of `cloud_checks.py` 120 s. Each dataset download (pictures) is one file at a time, 90 s a file, always asked of the hub (never answered from a copy already here); the command switches the xet download off (a precaution: the limits were tried on plain HTTP). The pictures pack has one limit for all its files together (10 min) and prints one line saying how many it fetches. The longest default wait plus the largest pack (480 s + 600 s = 18 min) end before the stall monitor's 20 min for this command. That is not the worst case of a whole call: a pictures call makes 11 other hub calls, so at about 11 s each the call passes the 20 min, and a hub that crawls at every call, each just inside its limit, can keep one call for about 41 minutes (more with older open runs or while waiting for another chat's lock). The stall monitor then reports that call, which is its job; it stops nothing, and `scripts/ship.sh` does not call this command. A pack that needs longer gives no verdict and the run stays open, and each new call fetches it from the start: set `YS_HUB_LIMIT` above 90 (the total is 6.7 times it: 180 gives 20 min; a call that long is past the stall monitor's limit). A file that does not come is no verdict; every call fetches the whole pack again. `YS_HUB_LIMIT` must be a whole number of seconds, 1 to 99999. `paidjob.py reconcile | abandon` have no limit.
- **A job is taken as gone only after two HTTP 404 answers for it at least 15 min apart, with no read of the job showing it in between (the job list does not count: a job it still lists while its own read says 404 would never be given up)** (`paidjob.py` `GONE_AFTER_S`; for every launcher's run records, `reconcile` and `abandon` too; `cloud_render`'s own jobs are not run records and are as before). Until then the run stays open, nothing is booked and nothing is launched for it. No other odd answer (an error, a timeout, other labels, an empty answer) ever closes a run. The same 15 min hold for a `result.json` or a pack file the dataset says it does not have, and for a finished run whose job the hub no longer knows: until then the message says to run the same command again.
- **This changes the shared money code for every launcher.** `paidjob.py`'s `refresh` and `abandon` no longer use `inspect_stage`: a job that vanished keeps its record open for 15 min (before: closed and booked at the first 404). Meanwhile `pipeline/imagery/gpu_images.py` says the job "is RUNNING: run the same command again", and `start` answers that it is already out. A first-seen time later than now (a clock set back) is taken as now.
- The same check launched twice (`--again`): the run that stands is the one launched last, by the time in its run tag, not the one this clone recorded last. A launch that never made a job (the hub refused it, or it was abandoned) is not a run. An older run that ended and was never read is closed when a newer one stands. Two runs tagged with the same second give no verdict (both jobs are named; wait for them to end, then `--again`). The rule assumes that the clocks of the machines that launch agree to within the time between their launches of the same check (at the least the run time of the earlier job, since `--again` waits for it to end); a clock further off than that can make the older run look newer, and nothing here detects it.
- Exit code of a suite or tests job: 0 when it gave a verdict, also a FAIL (Hugging Face shows COMPLETED and sends no e-mail); 1 when it could not (setup failed).
- The result also has to name this run's commit, check and key, and a PASS counts only when the job ended COMPLETED. Not covered: repo code runs inside the job and could dig the nonce out; check only commits of our own branches.
- A missing, cut or damaged block is NO VERDICT: run the same command again. Reading a log costs nothing and launches nothing, and the run stays open. Add `--again` only if the job itself broke or it stays unreadable.
- Logs were still readable for jobs 30 days old and gone at 49 days (checked 24 Dec 2026).

## Picture checks (when the picture-checks work is on main)
- `pictures` is not a CI step: image `mcr.microsoft.com/playwright/python:v1.66.1-noble`, `ffmpeg jq tesseract-ocr wamerican`, `requirements-tests.txt`, `requirements-render.txt`, Playwright 1.66.1.
- `ocr_check.py`, `note_match.py` and `legibility.py` run when the checked commit has them; until then the result lists them under NOT RUN. Legibility needs the built page, so it runs inside the pictures pack and shows in `map.md`.
- CLIP ViT-B/32 ONNX (MIT; Albert, 22 Dec 2026: "Yes - can we build it into cloud?"), revision `6b7c5237`, is fetched while the job is set up; the checks then run with `HF_HUB_OFFLINE=1`. A commit whose `note_match.py` pins another revision gets no download and no verdict.
- A `map.md` line that says FAIL, "could not run" or `X: skipped` (a check that crashed) fails the run.

## Money and safety
- Records, launch-once, adopt after a crash, ESTIMATE and ACTUAL rows, the money guard and the off switch (`ops/engine.json` `paid_jobs`, `YS_PAID_JOBS=off`) are `pipeline/paidjob.py`'s. `paidjob.py status | reconcile | abandon TAG` work on these runs.
- cpu-upgrade is $0.03 an hour (the price is read from Hugging Face at launch; a built-in table is used if that list cannot be read). Every job has a timeout (a shard 45 min, a one-job suite 1.5 h, pictures 1 h, tests 20 min); a worst case above $0.50 is refused.
- `suite` and `tests` jobs are given no token. A `pictures` job gets it as a job secret: it is removed from the environment the checks get, only the media fetch and the upload are handed it, and repo code (root there) could still dig it out. So check only commits of our own branches (only commits on an `origin/` branch are accepted).

## Limits
- A launch takes no heavy lock (Q12): nothing heavy runs on this machine, so a check can start while a render holds it. `tests/test_heavy_lock.py` `NO_LOCK_LAUNCHERS` names it, and stops excusing it if `cloud_checks.py` ever starts a browser, ffmpeg or tesseract.
- A commit must be pushed first. Uncommitted work is not checked.
- A dead or broken job is not retried by itself: read the message, then `--again`.
- Use the default 8 jobs. `--shards 4` leaves all but two test files in ONE job, which does not fit its 45 minutes (24 Dec 2026).
- A pictures run is booked to the video, so it counts against the video budget; other checks are booked to `repo-checks`.
- The ESTIMATE and ACTUAL rows change `sessions/costs.csv` (tracked): run `python3 scripts/engine.py board --write` (the board shows the month's spend) and commit both, or the next repo check fails on a stale board.
- Python in the job is the image's (suite and tests 3.14 as CI, pictures 3.12), not the workspace's 3.13. Python packages are not version-pinned beyond the requirements files.
- `scripts/ship.sh` does not use this yet.

## Not covered
- A time limit that ends while Python is running a destructor (`__del__`) is swallowed there, and that limit is gone for the rest of the call. It is as before the change of 24 Dec.
- In a fresh clone (no records here), a job list that wrongly answers empty while a job runs cannot be told from "no job": a second job is launched.
- The same holds for a launch that was abandoned before its job was ever listed (its record holds no job id): if that job exists after all and the list answers empty, the plain command launches a new one.
- An `--again` suite that is killed outright (no chance to print) after some shards were launched says nothing itself; the next plain call says that its verdict mixes launches and names the shards. Another `--again` runs, and pays for, every shard again.
- A job launched before 24 Dec 2026 carries no label of the call that started it: a suite verdict made only of such jobs has no "not from one launch" note.
- After 404s 15 min apart a run is closed and booked at its worst case. If the hub shows the job again later, its result is still read and the record put right; an `--again` given in between has paid for a second job.
- `pictures`: a result file on the dataset that names this run is read whatever stage the hub gives the job (as before 24 Dec).
- A time limit that ends inside an inner limit and is caught there, between the two, is gone: the work goes on unlimited. No code has that shape (each of the five places that catch a cut and go on sits inside no other limit); keep it so.
