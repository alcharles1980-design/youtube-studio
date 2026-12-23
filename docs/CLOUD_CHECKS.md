# Heavy checks on Hugging Face (cloud checks)

Albert, 22 Dec 2026: cloud first. The workspace (2 cores) restarts often and kills long local jobs. `pipeline/cloud_checks.py` runs a check of one **pushed** commit on a Hugging Face CPU job.

## Commands
```
python3 pipeline/cloud_checks.py suite                          the full repo check (python3 tests/check_repo.py)
python3 pipeline/cloud_checks.py tests tests/a.py tests/b.py    some test files
python3 pipeline/cloud_checks.py pictures content/<folder>      media fetch, pictures pack, note / OCR / legibility checks
  --commit REF (default HEAD)   --wait S (default 480)   --again   --timeout S   --flavor F (default cpu-upgrade)
```
Exit codes: **0** passed · **1** the check failed · **2** no verdict (refused, or the job broke) · **3** still running: run the same command again. It never launches a second job for the same check.

## What happens
- The job (`pipeline/cloudjobs/run_check.py`, sent with the launch) clones the public repo at the commit, installs `ffmpeg jq tesseract-ocr wamerican`, `requirements-tests.txt`, `requirements-render.txt` and Playwright 1.66.1, then runs the check.
- Image: `mcr.microsoft.com/playwright/python:v1.66.1-noble` (Ubuntu 24.04, as CI). The versions installed are recorded in `result.json`.
- It writes `result.json`, `log.txt` (and `pack/` for pictures) to the private dataset `Greattests/youtube-studio-media`, `checks/<commit>/<check>/`. Fetched to `WORK/cloud_checks/`.

## Picture checks (when the picture-checks work is on main)
- `ocr_check.py`, `note_match.py` and `legibility.py` run when the checked commit has them; until then the result lists them under NOT RUN. Legibility needs the built page, so it runs inside the pictures pack and shows in `map.md`.
- CLIP ViT-B/32 ONNX (MIT; Albert, 22 Dec 2026: "Yes - can we build it into cloud?"), revision `6b7c5237`, is fetched while the job is set up; the checks then run with `HF_HUB_OFFLINE=1`. A commit whose `note_match.py` pins another revision gets no download and no verdict.
- A `map.md` line that says FAIL or "could not run" fails the run.

## Money and safety
- Records, launch-once, adopt after a crash, ESTIMATE and ACTUAL rows, the money guard and the off switch (`ops/engine.json` `paid_jobs`, `YS_PAID_JOBS=off`) are `pipeline/paidjob.py`'s. `paidjob.py status | reconcile | abandon TAG` work on these runs.
- cpu-upgrade is $0.03 an hour. Every job has a timeout (suite and pictures 1 h, tests 15 min); a worst case above $0.50 is refused.
- The token is a job secret. It is removed from the environment before repo code runs; only the media fetch and the upload get it. Repo code runs as root in the job and could still dig it out, so check only commits of our own branches (only commits on an `origin/` branch are accepted).

## Limits
- A commit must be pushed first. Uncommitted work is not checked.
- A dead or broken job is not retried by itself: read the message, then `--again`.
- A pictures run is booked to the video, so it counts against the video budget; other checks are booked to `repo-checks`.
- The ESTIMATE and ACTUAL rows change `sessions/costs.csv` (tracked): commit them.
- Python in the job is the image's (3.12, as CI), not the workspace's 3.13. Python packages are not version-pinned beyond the requirements files.
- `scripts/ship.sh` does not use this yet.
