# Stalls: what hangs, how it is found, how to unstick it (added 23 Dec 2026)

Albert, 23 Dec 2026 20:31 ET: "you also never preemptively considered situations where things get hanging or stuck, and we need a way to keep checking and testing and keep an eye on such situations."

## The one command
```
python3 scripts/stall.py check            # look; prints each stalled item and the command to unstick it
python3 scripts/stall.py check --fix      # also do the safe fixes (below)
python3 scripts/stall.py check --all      # also list what is running and fine
```
Exit 0 = nothing stalled, 1 = something is, 2 = nothing found stalled but a source could not be read. `--json` for tools. Limits and where each number comes from: `ops/stall_limits.yaml`.

**When to run it:** at every wake-up, before saying anything about the state of long work, and whenever something seems slow. A scheduled session: `python3 scripts/stall.py check --fix`, then act on what is left.

## What is checked
| Kind | Stalled when | `--fix` does |
|---|---|---|
| GitHub job (main and open pull requests) | running past its limit (static 2 min, hooks 12, shard 15), or queued 10 min | nothing: prints the cancel + rerun command, or for a queued one the Hugging Face suite |
| GitHub run failed in setup only | at once (the tests never started) | re-runs the failed jobs, first attempt only |
| Open pull request | conflicts with main (GitHub runs no check), or no run for its head after 10 min | nothing |
| Local ship, git push, pre-push, cloud_checks, render | older than its limit (push and pre-push: 5 min, with the fast-hook push command), or (ship, push, pre-push) its log file silent 15 min; a render or cloud_checks client is not judged by silence (it can be quiet for 30 min: its job's timeout counts); two copies of the same one in a folder | nothing: a live process is never killed |
| CPU | the 5- and 15-minute load averages both over 2 x the CPU count (about 10 minutes saturated); lists the busiest processes | nothing |
| Ship queue | holder dead; alive with no phase change for 45 min or a silent log | frees a dead holder's turn, except a cut-off ship with an open pull request (kept 90 min for `ship.sh --resume`) |
| Agent leases | no heartbeat for 30 min, or the machine restarted | nothing: resume the agent or close it |
| Agents silent together | two or more open agents with no heartbeat for 15 min (a worker restart stops them all and changes nothing else that can be seen) | nothing: names them; resume each by its id |
| Shared local queue (`slot.sh`) | a slot held past the holder's limit (15 min unless `SLOT_TIMEOUT`), or its slot.sh gone with the lock still held | nothing |
| Paid Hugging Face jobs | past timeout; ended but not booked; finished but not collected 15 min; a running job with no record (4 h) | books the cost of a COMPLETED, ERROR or CANCELED job (`paidjob.refresh`) |
| Heavy lock, paid-job lock | holder dead, or held past 90 / 20 min | frees the heavy lock of a dead holder |
| Free disk and scratch | warns under 10 GB free on /tmp; stalled under 7 GB (pre-push and heavy jobs refuse under 6) | when stalled: deletes old unused scratch folders (below) |
| Step files | no beat for the step's own limit, or its process gone | nothing |

**Scratch folders `--fix` may delete** (only under 7 GB free). All of these must hold: a folder directly in /tmp; its whole name matches `scratch_patterns` in `ops/stall_limits.yaml` (`mktemp` and python temp names, and the repo's test fixtures); nothing in it changed for 6 hours; no live process stands in it, holds or maps a file in it, or names it (checked again at the moment of deleting; if any process cannot be inspected, nothing is deleted); no `WORK/` folder inside; no git checkout linked to a repo outside the folder. Hand-named folders (a reviewer's `/tmp/rv2`), clones of the real repo and worktrees are only listed, with their size.

`stall.py --fix` never kills a process, never launches or cancels a paid job, never merges.

Booking a cost writes a row into `sessions/costs.csv` of the worktree that launched the job (as `paidjob.py reconcile` does), so that worktree then has an uncommitted change. Do not run `--fix` while a ship is running there.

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
`.github/workflows/stall-check.yml` runs `check --github --fix --new-within 20` every 5 minutes (REST only). It goes red, so GitHub notifies the owner, for a stall that began in the last 20 minutes; older ones are only printed. It starts working once it is on main. GitHub can start scheduled runs late and switches schedules off after 60 days without activity. It sees nothing on a machine: processes, locks, leases and paid jobs need the local command.

## Why some things are only reported
- A hung GitHub job is not cancelled from here: its own `timeout-minutes` ends it, and the next pass re-runs it if it never got past setup.
- A stale agent lease blocks nobody's commit, and only the main chat knows whether the agent is coming back: the report gives the resume and the release command.

## Not covered
- Once the film and tail clients print a progress line every 30 s: set `quiet_ok: []` with 3 minutes of silence for them, and the `paid` kind to 180 s.
- No mirror of local beats to GitHub yet, so a dead workspace is noticed only through its pull requests and CI, or at the next wake-up.
- Silent Hugging Face job logs (only the job's age and state are read), and `git push` / ship / CI setup are not yet started through the wrapper.
- A step inside a running process that loops while still printing (only its age limit catches it).
- A CI setup that was merely slow, with the job then timing out in the tests: that is not "setup only", so it is not re-run.
- Follow-up: have the wait loops of `pipeline/cloud_checks.py` and `scripts/ship.sh` write step files (other branches were editing them on 23 Dec 2026).
