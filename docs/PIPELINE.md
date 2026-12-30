# Cloud render path (switched on 22 Dec 2026)

The stage-by-stage production pipeline is `pipeline/PIPELINE.md`. This page covers where a full render runs: the body film and the tail.

## What runs where
- A full render (`render_video.py VIDEO WORK`, with or without `--chunks`; not `--draft`, `--stills` or `--opening`) films its missing body chunks on Hugging Face CPU Jobs: `ops/engine.json` `"default_path": "cloud"` (a missing key is cloud too).
- `prefilm.py` (filming the cache here ahead of the render) runs only when a person adds `--path local`.
- The join, sound, upload and phone copies and the finished-file checks (`final_check`, number holds, pace) run on ONE more cloud job (`pipeline/render/cloud_tail.py`), from the PUSHED commit: commit and push `pipeline/` first, or the render refuses before it films. The hook, the stills, the opening test and drafts run on the chat machine.
- First look: once the phone copy and the checks are done, `WORK/first_look/` gets `phone-720p.mp4` and `final_check.md` / `.json` and the render prints `FIRST LOOK ready: ..., checks PASS/FAIL/NOT RUN`, while the upload copy is still being made. It is a look only: not a delivery (no record, `pre_albert.py` refuses it).
- Back on this machine: `upload-1080p.mp4`, `phone-720p.mp4`, `final_check.json` / `.md`, `chapters.json`, their `.inputs.json` records. The master stays in the dataset (`tail/<key>/`); **keep it until the video is published**. To fetch it: `python3 pipeline/render/cloud_tail.py master WORK`.
- The tail job reads the chunks where the film jobs left them; it uploads only files the dataset does not hold (by sha256) and lists them. The same inputs never pay twice: a finished result is fetched again. A failed tail stops the render with the cloud retry command; after two failed jobs of the same inputs add `YS_TAIL_AGAIN=1`.
- Albert, 22 Dec 2026 20:48 ET: "Focus immediately on cloud rendering and doing everything that's possible on cloud".

## When the cloud fails: fix it and run the cloud again
Albert, 22 Dec 2026 21:22 ET: "if something fails on the cloud, any aspect, that we fix the issue and make the cloud work and not fall back to working locally here ... we continue fixing the cloud until it works."

1. The render stops. For the film step it names the paragraphs not filmed and prints the command that retries in the cloud. Nothing is filmed locally.
2. Find the cause in the lines above that message, or with `python3 pipeline/render/cloud_render.py status --work WORK`.
3. Fix the cause (code goes through the normal branch and tests).
4. Run the printed command. Cached chunks are kept and an open run is continued, so a job is never launched twice.
- A chunk that failed twice for the same reason is refused until the cause is fixed and `WORK/cloud_failures.json` is deleted.
- A job stuck in an unknown state is closed only by `cloud_render.py abandon --run TAG --work WORK`.
- `--path local` exists for a person to choose. No failure message suggests it.

## Guards (unchanged)
- Off switch: `"paid_jobs"` in `ops/engine.json` must be `"on"`; `YS_PAID_JOBS=off` also stops it. With it off the render refuses before anything is filmed (`status`, `wait`, `fetch`, `abandon` still work).
- Money guard on the estimate, ESTIMATE row before the launch, ACTUAL row after, one run record per work folder, every returned chunk checked (playwright, ffmpeg and x264 versions, frame count, decoded from end to end).
- `python3 pipeline/render/cloud_render.py plan VIDEO WORK` shows jobs, estimate and worst case and launches nothing.

## Evidence for the switch-on (22 Dec 2026, ET)
| Check | When | Result | Cost |
|---|---|---|---|
| Smoke (fixture page) | 20:55 | OK | $0.0003 |
| Parity: SpaceX paragraph 10, 30 frames | 21:18 | PASS: every frame bit-identical, files byte-identical (sha256 `2bfc70e1b06beeee...`) | $0.0005 actual ($0.0011 estimate) |

Not yet shown: a whole video filmed in the cloud.

## The tail in the cloud: measured (23 Dec 2026)
SpaceX v4 (1009.5 s), same 58 chunks, cloud against the local run of 22 Dec: job 18.4 min, $0.0092 (the local tail took about 69 min by file times). Master byte-identical; `final_check.md` / `.json` and chapters identical; holds PASS and exit 1 (pace) in both; 30,285 frames in all three films. Pace: 712 visible changes, longest stretch 6.8 s, the same four SLOW lines as a local phone copy made with the same encode settings; two of the 16 per-minute counts differ by 1 (the two machines' x264 copies are not byte-identical), so a stretch right at the 5 s limit could read differently.

## How a cloud film job works (22 Dec 2026)
- Before filming, the job installs ffmpeg at the pinned apt version (7:6.1.1-3ubuntu5, derived from `render_env.json`) and checks ffmpeg, x264 and playwright. A mismatch stops the job at once; nothing is filmed. apt is tried 3 times; if it still fails the reason noted is `apt`, not `env`.
- Each chunk is uploaded to `cloud/<run>/out_<k>/` as it finishes (commits at least 45 s apart, retried with backoff). The fetch takes whatever is there, so a late crash loses only unfinished chunks. The job's second attempt skips chunks already uploaded.
- Each job films `ops/engine.json` `cloud_workers_per_job` chunks at once (now 4), capped by the job's own CPU quota (cgroup `cpu.max`), not by the 64 CPUs the machine shows.
- A video's run is refused past its budget: `video_budget_usd` ($7.50), or a higher figure in a ticked box of its `status.md` ("on this video, up to $X") that carries his words and date, is also in `memory/APPROVALS.md`, passes `approve.py`'s row check and is not older than the video. Tooling runs count against the tooling cap instead.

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

### Local and cloud chunks are byte-identical (fixed 23 Dec 2026)
Two causes made a chunk filmed here (Intel, AVX-512) differ from the same chunk filmed in the job (AMD EPYC), with the same browser binary, ffmpeg and x264 builds:
1. **x264 mb-tree.** The same 181 input JPEGs gave different video from frame 137 on. With `mbtree=0` the two files were byte-identical. Now pinned in `shoot.py`, with CRF 19 instead of 20 so quality is not lower (SpaceX chunk 10: PSNR 40.83 dB against 40.64 before, SSIM .960 against .956).
2. **LCD text smoothing.** 9 cross-fade frames of chunk 12 had different screenshot pixels (not visible to the eye). With `--disable-lcd-text` they were identical; 13 other raster and font flag sets did not help. Why the two machines differ there is not known.

Measured after both fixes: SpaceX chunks 0, 4, 10, 11, 12, 16, 20 and 27 (2,378 frames, about 8% of the body) are byte-identical, local against cloud. The other chunks and other videos are not yet shown.
- `cloud_render.py parity` now compares the whole paragraph (it used to take the first 30 frames, which passed while later frames differed).
- Chunk files are larger: on those 8 chunks about 118 KB a frame, so roughly 3.5 GB for a SpaceX body against about 2.6 GB before.
- `shoot.py` is part of every chunk key and hook key, so the next render of any video films them again.

## Film jobs: timeout, progress, order (23 Dec 2026)
- A job's timeout is the largest of: `cloud_timeout_s` in `ops/engine.json` (30 min), 1.5 x the estimate + 5 min, and its chunks at 1.7 frames a second (the slowest film process seen) with a quarter on top. It is printed at launch and in the job's ESTIMATE row, with the worst case.
- Each job prints a `progress` line at least every 30 s (stage, chunks, frames per chunk); the waiting client prints a `cloud film` status line at every poll, at most a minute apart.
- The bundles go up in one commit (side by side). The jobs are launched first; the hook is filmed here while they run.
- Jobs at once: 12 cpu-basic probe jobs all ran together (23 Dec 2026, 22:45 ET; scheduling 2 to 3 s each; $0.005). `cloud_jobs_max` is still 8.
- **Eight jobs a film (29 Dec 2026; `cloud_render.py` `JOBS_DEFAULT`, `YS_CLOUD_JOBS` overrides; it was 4).** SpaceX v6 (58 chunks, 4 jobs, [M]): jobs 7.6 to 9.3 min, then about 2.8 min of downloads and decode checks, 13 min from launch to the last chunk. [E], from its per-chunk times: 8 jobs end at about 7.9 min (the longest chunk bounds it from about 6 jobs), about 9 min to the last chunk, because a finished job is now fetched while the others film. Cost $0.017 to about $0.018; worst case $0.12 to $0.24. A limit that refuses the worst case gets 4, 2 or 1 jobs instead. With more than 4 jobs each commits chunks less often (the hub limits commits an hour).
- **Worst cost of a hung job:** price x timeout x 2 attempts. At the 30 min floor on cpu-upgrade ($0.0005 a minute) that is $0.03 a job, $0.12 for 4 jobs, $0.24 for 8. 60,000 frames (twice the longest cut) split over 4 to 8 jobs would be about $0.19 in all; as ONE chunk in one job it is $0.74. All are under the $3 run limit (checked on the estimate) and the $7.50 video cap (checked on the worst case before launch). The ESTIMATE row names the worst case in its text only: its `est_usd` column holds the expected cost, not the worst. The client stops waiting about 80 minutes after the launch (2 x (30 + 5) + 10) and says how to look and abandon.
- A wait of more than 50 s on the hub or on this machine's heavy lock prints a `still waiting` line.
- A run still open from an older page is waited for and fetched (its jobs are paid once, its chunks stay cached); then only the chunks the current page lacks are launched, under the same money guards. A half-launched one (a job never began launching) is rebuilt from the page as it is now: frame numbers by chunk key, chunk list, bundle and jobspec; chunks that left the page are not launched; a saved timeout shorter than today's rule is raised.
- If the hook film fails here after the launch, the error says the cloud jobs are out; the same command adopts them.
