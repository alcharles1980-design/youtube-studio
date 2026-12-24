# Stage timing: how long each stage really takes

`scripts/stagetime.py` keeps one row per stage, agent run and paid job. No one has to remember to write it.

**Timing is advisory. It can never block, fail or hold up a stage.** Anything that goes wrong with it is one warning line
starting `stagetime:` (or `engine: stage time not recorded`, `step_done: stage times not recorded`), and the work goes on.

## Who writes a row
| Where | What it records |
|---|---|
| `engine.py start` | the clock of "topic to first version" starts |
| `engine.py brief <agent>` on a `video/` branch | that agent's run starts |
| `step_done.sh --agent <name>` | that run ends; stage rows open and close from the boxes of `status.md`; paid jobs are copied in |

## Looking
- `python3 scripts/stagetime.py open`: started and never ended, oldest first.
- `python3 scripts/stagetime.py report [video]`: minutes, rounds, idle gap before each stage, job minutes, cost, topic to first version.
- `python3 scripts/stagetime.py estimate STAGE UNITS`: from measured runs only; otherwise "no measurements yet".

## Another machine or a fresh clone
The log is `ys_stage_times.csv` in the repo's common git folder (never tracked). After a change a copy goes by itself to the Hugging Face
dataset `Greattests/youtube-studio-media`, `stage_times/<machine>.csv`, at most once in 15 minutes (`YS_STAGETIME_PUSH_EVERY_S`): the hub
takes 128 commits an hour and production jobs need them. So the copy can be up to the last quarter hour behind; `push` closes the gap. `python3 scripts/stagetime.py pull` merges every machine's file.
`push` sends it now. If the copy on its own failed, the next change says so.

## Limits on waiting
| What | Given up after | Setting |
|---|---|---|
| the log held by another process | 5 s | `YS_STAGETIME_LOCK_WAIT` |
| one Hugging Face call (`push`, `pull`) | 90 s | `YS_STAGETIME_NET_S` |
| the whole call inside `step_done.sh` | 60 s | `YS_STAGETIME_HOOK_S` |

A damaged line in the log is skipped, said once, and moved to `ys_stage_times.csv.bad` at the next write. The other rows are kept.

## Not measured
Agent time exists only where `engine.py brief` started the clock and `step_done.sh --agent` ended it. Stage rows opened on the first look
at a video already under way say so, and give no "topic to first version".
