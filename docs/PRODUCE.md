# The driver and the stage clock (added 23 Dec 2026; production cloud plan, "The driver")

## Run it
```
python3 scripts/produce.py plan   content/<folder>     # done / ready now / waiting, and for what; starts nothing
python3 scripts/produce.py run    content/<folder>     # starts what is ready and keeps going
python3 scripts/produce.py status content/<folder>     # plus what runs, with its last log line
```
- On a `video/<slug>` branch. Do not start `run` itself through `slot.sh`.
- **After a worker restart, run the same `run` command again.** Nothing restarts it by itself. It adopts what still runs, marks cut-off stages "interrupted" and takes them up again.
- `READY FOR AGENT: <stage>` means start that specialist now: `python3 scripts/engine.py brief <agent> content/<folder>` (starts its clock); `step_done.sh --agent <name>` stops it.
- A failed or stale stage is not sent again by itself: read the log `status` names, fix the cause, then `run ... --retry <stage>`.
- It never ticks a box, never passes `--again` or `--approval`, and stops before upload and publish. The opening approval is a box like any other: once the opening's checks and fresh review are done it prints `RECORD OR ASK`. Whether his topic message already covers that box is the engine's pages' rule (the note under the box in status.md, channel/ENGINE.md; Albert, 23 Dec 2026 23:21 ET): the showrunner records it with `scripts/approve.py record` and the driver goes on; the body voice waits for the tick, as its launcher does.

## Times
```
python3 scripts/stagetime.py open                 # started and never ended
python3 scripts/stagetime.py report [folder]      # stage, minutes, rounds, idle gap, job minutes, dollars, topic to first version
python3 scripts/stagetime.py pull                 # on another machine or a fresh clone, before a report
```
The log is `ys_stage_times.csv` in the common git folder (untracked). Every end of a stage sends a copy to the Hugging Face dataset `Greattests/youtube-studio-media`, `stage_times/<machine>.csv`; the first line of `report` says whether the last copy got there.

What the numbers are not:
- A section row runs from the moment the status boxes before it are all closed until its own are closed, so it includes waiting. It is noticed at `step_done.sh` or by the driver, not at the second it happens.
- A video already under way when first seen says so; its total is not given.
- Agent minutes exist only where `brief` started the clock. Without it that time shows as idle.
- The wait for a slot on this machine is inside a stage's minutes and is written in its note.

## Needs a command line (the driver waits for an agent here)
| Step | Owner |
|---|---|
| Hook voice as joined passages: make `hook_joined_lines.json`, launch before the opening is approved, fetch, pick, assemble | voice |
| `body_joined_lines.json` from `lines.json` | voice |
| Copy the assembled body audio and timings into `voice/`, then listen-back | voice |
| A full take pick in halves (`PICK_OFFSET`); the merged 12-job round (`ops/voice-speed`) | voice |
| Render split into its local part and its cloud wait, so it does not hold a slot through the wait | render |
| A pictures check that failed to run (exit 2) can only be paid again by hand (`cloud_checks.py ... --again`) | cloud checks |

A new pictures redraw after the pictures are on Hugging Face: delete the picture and its entry in `visuals/media_manifest.json`, or the fetch puts it back.

## The stall monitor
`run` writes a step file through `scripts/step_beat.py` when that script is in the tree (branch `ops/stall-monitor`); without it, no beat is written.
