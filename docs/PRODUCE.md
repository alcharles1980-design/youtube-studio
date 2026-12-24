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
- It fails closed on money. A paid stage whose record cannot be read is refused, `--retry` too (look: `python3 pipeline/paidjob.py status`, then delete the file it names). A stage that gives no end in 3 hours (`YS_STAGE_LIMIT_S`) is stopped on this machine and said; its paid job runs on under its own timeout and is adopted, not paid twice. A voice round launched under other names is not paid again without `--retry body_voice`.
- One driver a video (a second one exits 4). `_exec`, `_voice` and `_heavy` are the insides of `run`: `_exec` runs only as the process `run` started, and both ask the engine's brakes themselves.
- A failed or stale stage is not sent again by itself: read the log `status` names, fix the cause, then `run ... --retry <stage>`.
- It never ticks a box, never passes `--again` or `--approval`, and stops before upload and publish. When a video is started on his topic message the showrunner records it once (`scripts/approve.py topic-message`, ops/topic-yes). At the topic box, and at the opening approval once the opening's checks and fresh review are done, the showrunner runs `scripts/approve.py record-topic content/<folder> --box topic|opening`; the driver prints `RECORD OR ASK`, goes on after the tick, and the body voice waits for it, as its launcher does (Albert, 23 Dec 2026 23:21 ET).

## Times
The clock is `docs/STAGE_TIMES.md`; the driver writes a row for every stage it runs and a "ready" row when one waits for an agent. The wait for a slot on this machine is inside a stage's minutes and is written in its note.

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
