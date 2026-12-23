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

Not yet shown: a whole video filmed in the cloud.

## How a cloud film job works (22 Dec 2026)
- Before filming, the job installs ffmpeg at the pinned apt version (7:6.1.1-3ubuntu5, derived from `render_env.json`) and checks ffmpeg, x264 and playwright. A mismatch stops the job at once; nothing is filmed.
- Each chunk is uploaded to `cloud/<run>/out_<k>/` as it finishes (commits at least 45 s apart, retried with backoff). The fetch takes whatever is there, so a late crash loses only unfinished chunks. The job's second attempt skips chunks already uploaded.
- Each job films `ops/engine.json` `cloud_workers_per_job` chunks at once (now 4), capped by the job's own CPU quota (cgroup `cpu.max`), not by the 64 CPUs the machine shows.
- A video's run is refused past its budget: `video_budget_usd` ($7.50), or a higher figure in a ticked box of its `status.md` ("on this video, up to $X") that is also in `memory/APPROVALS.md`. Tooling runs count against the tooling cap instead.

## Measured filming speed (cpu-upgrade, 8 vCPU, $0.03 an hour)
8 SpaceX chunks, 2,295 frames, one job, one run per setting (job 6b2b36231ba84414f28bc559, $0.0107):

| Chunks at once | Wall s | Frames/s | Peak memory GB |
|---|---|---|---|
| 1 | 479.7 | 4.78 | 1.7 |
| 2 | 277.5 | 8.27 | 2.6 |
| 3 | 183.9 | 12.48 | 3.7 |
| 4 | 118.8 | 19.31 | 4.7 |
| 6 | 142.4 | 16.11 | 6.3 |

Every setting gave byte-identical chunk files. With only 8 chunks, 3 and 6 at once divide unevenly, so those two rows read low. These are single runs on a shared machine.

### Local and cloud frames are not always identical (measured 22 Dec 2026)
- Cloud output is repeatable: one chunk gave the same file at 1 and at 6 chunks at once, across separate jobs.
- Local output is repeatable: two local films of SpaceX chunk 10 gave the same file.
- Local and cloud differ on chunk 10 from frame 137 to 180: at frame 137, 305 pixels, at most 10 of 255 levels, in one moving picture; worst frame 52 dB PSNR. Not visible.
- So the earlier 30-frame parity pass does not prove that whole chunks match. `cloud_render.py parity` on such a stretch reports FAIL. The cause is not yet found (the encoder builds match; the two machines differ).
