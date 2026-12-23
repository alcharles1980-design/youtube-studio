# Cloud render path (switched on 22 Dec 2026)

The stage-by-stage production pipeline is `pipeline/PIPELINE.md`. This page covers only where the full render's body is filmed.

## What runs where
- `render_video.py VIDEO WORK --chunks` (the full render) films its missing body chunks on Hugging Face CPU Jobs: `ops/engine.json` `"default_path": "cloud"`.
- The join, sound, copies and checks run on the chat machine, as before. So do the hook, the stills, the opening test and drafts.
- Albert, 22 Dec 2026 20:48 ET: "Focus immediately on cloud rendering and doing everything that's possible on cloud".

## When the cloud fails: fix it and run the cloud again
Albert, 22 Dec 2026 21:22 ET: "if something fails on the cloud, any aspect, that we fix the issue and make the cloud work and not fall back to working locally here ... we continue fixing the cloud until it works."

1. The render stops. It names the paragraphs not filmed and prints the command that retries in the cloud. Nothing is filmed locally.
2. Find the cause in the lines above that message, or with `python3 pipeline/render/cloud_render.py status --work WORK`.
3. Fix the cause (code goes through the normal branch and tests).
4. Run the printed command. Cached chunks are kept and an open run is continued, so a job is never launched twice.
- A chunk that failed twice for the same reason is refused until the cause is fixed and `WORK/cloud_failures.json` is deleted.
- A job stuck in an unknown state is closed only by `cloud_render.py abandon --run TAG --work WORK`.
- `--path local` exists for a person to choose. No failure message suggests it.

## Guards (unchanged)
- Off switch: `"paid_jobs"` in `ops/engine.json` must be `"on"`; `YS_PAID_JOBS=off` also stops it. With it off the render refuses before anything is filmed (`status`, `wait`, `fetch`, `abandon` still work).
- Money guard on the estimate, ESTIMATE row before the launch, ACTUAL row after, one run record per work folder, every returned chunk checked (frame count, playwright version).
- `python3 pipeline/render/cloud_render.py plan VIDEO WORK` shows jobs, estimate and worst case and launches nothing.

## Evidence for the switch-on (22 Dec 2026, ET)
| Check | When | Result | Cost |
|---|---|---|---|
| Smoke (fixture page) | 20:55 | OK | $0.0003 |
| Parity: SpaceX paragraph 10, 30 frames | 21:18 | PASS: every frame bit-identical, files byte-identical (sha256 `2bfc70e1b06beeee...`) | $0.0005 actual ($0.0011 estimate) |

Not yet shown: a whole video filmed in the cloud. The filming speed behind the estimate (4 frames a second a job) is still assumed, and it sets the job timeouts.
