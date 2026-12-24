# Stalls: what hangs, how it is found, how to unstick it (added 23 Dec 2026)

Albert, 23 Dec 2026 20:31 ET: "you also never preemptively considered situations where things get hanging or stuck, and we need a way to keep checking and testing and keep an eye on such situations."

## The one command
```
python3 scripts/stall.py check            # look; prints each stalled item and the command to unstick it
python3 scripts/stall.py check --fix      # also do the safe fixes (below)
python3 scripts/stall.py check --all      # also list what is running and fine
```
Exit 0 = nothing stalled, 1 = something is, 2 = nothing found stalled but a source (or the limits file, or git) could not be read, printed as UNKNOWN. `--json` prints the items as a JSON list. Every source has a 180 s deadline, so a silent service shows as UNKNOWN instead of hanging the check. Limits and where each number comes from: `ops/stall_limits.yaml`.

**When to run it:** at every wake-up, before saying anything about the state of long work, and whenever something seems slow. A scheduled session: `python3 scripts/stall.py check --fix`, then act on what is left.

## What is checked
| Kind | Stalled when | `--fix` does |
|---|---|---|
| GitHub job (main and open pull requests) | running past its limit (static 2 min, hooks 12, shard 15), or queued 10 min | nothing: prints the cancel + rerun command, or for a queued one the Hugging Face suite |
| GitHub run failed in setup only | at once (the tests never started) | re-runs the failed jobs, first attempt only; never a cancelled run |
| Open pull request | conflicts with main (GitHub runs no check), or no run for its head after 10 min (a head marked `[skip ci]` has none on purpose) | nothing |
| Local ship, git push, pre-push, cloud_checks, render | older than its limit (push and pre-push: 5 min, with the fast-hook push command), or (ship, push, pre-push) its log file silent 15 min; a render or cloud_checks client is not judged by silence (it can be quiet for 30 min: its job's timeout counts); two copies of the same one in a folder | nothing: a live process is never killed |
| CPU | the 5- and 15-minute load averages both over 2 x the CPU count (about 10 minutes saturated); lists the busiest processes | nothing |
| Ship queue | holder dead; alive with no phase change for 45 min or a silent log | frees a dead holder's turn, except a cut-off ship with an open pull request (kept 90 min for `ship.sh --resume`) |
| Agent leases | no heartbeat for 30 min, or the machine restarted | nothing: resume the agent or close it |
| Agents silent together | every open agent (two or more) silent for 15 min AND a reboot or a new Claude worker process; one quiet agent is only shown with its age (a worker restart stops them all and changes nothing else that can be seen) | nothing: names them; resume each by its id |
| Shared local queue (`slot.sh`) | a slot held past the holder's limit (15 min unless `SLOT_TIMEOUT`), or its slot.sh gone with the lock still held | nothing |
| Paid Hugging Face jobs | past timeout; ended but not booked; finished but not collected 15 min; a running job with no record (4 h) | nothing: prints `paidjob.py reconcile` / the collect command |
| Heavy lock, paid-job lock | holder dead, or held past 90 / 20 min | frees the heavy lock of a dead holder |
| Free disk and scratch | warns under 10 GB free on /tmp; stalled under 7 GB (pre-push and heavy jobs refuse under 6) | nothing: lists the largest old unused folders (below) |
| Step files | no beat for the step's own limit, or its process gone | nothing |

**Nothing is deleted.** Under 10 GB free, `check` lists the largest folders directly in /tmp that no process stands in, holds a file of, or names by full path, and where nothing changed (content or arrival: mtime and ctime) for 6 hours, with size and reason. A folder with media says "holds media: never auto-delete" (delete only when the same bytes are on the Hugging Face dataset). A folder with `WORK/`, a checkout linked outside it (also a bare clone) or a hand-made name says so. Only a plain temp-named folder gets an `rm -rf` command printed, for a person to run after looking. A later change may delete inside one scratch root that tools register themselves; that is not built.

`stall.py --fix` never kills a process, never launches or cancels a paid job, never merges, deletes only a dead holder's lock record, and writes no tracked file (contract C9): booking a paid job's cost is `python3 pipeline/paidjob.py reconcile`, run by hand, because it writes `sessions/costs.csv`.

Outside text (branch names, job titles, file names, process command lines, step files) is printed with control characters removed and reaches a command only quoted or after a format check. A step file's own unstick text is shown as a suggestion, not as the command.

## Long steps: say you are alive
Any long command can be watched without changing its code:
```
python3 scripts/step_beat.py run upload --limit 600 -- python3 some_long_thing.py
```
Any output is a beat. Silence past the kind's limit stops the command (only the one this wrapper started, with its children), quotes its last line and exits 124:

| `--kind` | silent for | at most | run again |
|---|---|---|---|
| default | 10 min | - | no |
| push | 5 min | 5 min | once |
| tests | 10 min | 60 min | no |
| setup | 3 min | 8 min | once |
| fetch | 5 min | 30 min | once |
| paid (the client of a paid job; the job itself is untouched) | the job's own timeout: pass `--limit` (else 4 h) | - | no |

The limits live in `ops/stall_limits.yaml`. Nothing is wrapped automatically yet: a step is watched when it is started this way. From a shell script: `step_beat.py start NAME --limit S --unstick "CMD" [--log FILE]`, then `beat NAME`, then `done NAME`. The files are `WORK/steps/<name>.json` in each worktree (untracked).

## On GitHub, with no chat open
`.github/workflows/stall-check.yml` runs `check --github --fix --new-within 20` every 5 minutes (REST only). It goes red, so GitHub notifies the owner, for a stall that began in the last 20 minutes or when GitHub as a whole cannot be read after retries (one unreadable pull request is only printed); older ones are only printed. It starts working once it is on main. GitHub can start scheduled runs late and switches schedules off after 60 days without activity. It sees nothing on a machine: processes, locks, leases and paid jobs need the local command.

## Why some things are only reported
- A hung GitHub job is not cancelled from here: its own `timeout-minutes` ends it, and the next pass re-runs it if it never got past setup.
- A stale agent lease blocks nobody's commit, and only the main chat knows whether the agent is coming back: the report gives the resume and the release command.

## Between wake-ups: the local loop
Any local `check` starts `python3 scripts/stall.py watch` in its own session when none is running (`watch --start` does only that). Every 5 minutes it runs a report-only check (never `--fix`) and writes, beside `.git` (untracked): `stall_latest.txt` (the last full report) and `stall_watch.log` (the STALLED and UNKNOWN lines, with times). The main chat reads it with `cat "$(git rev-parse --git-common-dir)/stall_latest.txt"`; a first line older than 10 minutes means no loop is running. It does not run in CI or in a clone under /tmp; `STALL_WATCH=0` stops it starting. To stop it: `kill` the pid in `stall_watch.lock` beside it.

`step_beat.py run` merges the command's stderr into its stdout.

## Not covered
- **The local loop dies with a restart** and starts again only at the next local `check`. A local `tests/check_repo.py`, `repo_ci.sh` or ffmpeg outside a push or the shared queue is not judged. A setup step hung inside a GitHub shard is flagged at the shard limit (15 min), not sooner.
- Once the film and tail clients print a progress line every 30 s: set `quiet_ok: []` with 3 minutes of silence for them, and the `paid` kind to 180 s.
- No mirror of local beats to GitHub yet, so a dead workspace is noticed only through its pull requests and CI, or at the next wake-up.
- Silent Hugging Face job logs (only the job's age and state are read), and `git push` / ship / CI setup are not yet started through the wrapper.
- A step inside a running process that loops while still printing (only its age limit catches it).
- A CI setup that was merely slow, with the job then timing out in the tests: that is not "setup only", so it is not re-run.
- Follow-up: have the wait loops of `pipeline/cloud_checks.py` and `scripts/ship.sh` write step files (other branches were editing them on 23 Dec 2026).
