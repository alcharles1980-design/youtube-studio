# Production cloud plan: one video, topic to first version

> Copied whole into the repo on 23 Dec 2026 from the planning agent's file (ours, not Albert's). The decision it serves is in `memory/DECISIONS.md` (23 Dec 2026 21:39 ET). Two additions, ours: a dated line under H4, and this correction: under H9, he answered at 21:30 and 23:21 ET that the body should not wait for him; the tools do not do this yet (change ops/topic-yes), so until then the body waits for the recorded opening approval. Sentences in the copied plan about what a tool will refuse or never do describe proposals, not built behaviour.

Written 23 Dec 2026, 21:50 ET by a read-only planning agent; saved by the main chat. No repo edit, no paid job. Code read at main f46769f8 (origin/main e3b88639 adds only a memory check).
**[M]** measured, source named · **[E]** estimate · **[U]** unknown.
Rules applied: cloud first, no local fallback; $3 a run, $7.50 a video, $40 a month; one heavy job on the local box (2 CPUs, 7.8 GB).

MAIN CHAT NOTE (23 Dec 21:39 ET, Albert): "make sure that we literally move everything possible over and speed things up ... Go ahead and implement and set things up, test them, make them work. If they don't work, fix them and get them working. You have continuous autonomy". So the "after the pilot" items below are NOT held for the pilot: they are built now, in the dependency order of section 6, each with its parity run.

## 1. Facts this plan rests on

| Fact | Value | Source |
|---|---|---|
| Full SpaceX cloud render | 54.7 min, $0.0342 | [M] 10 cost rows in `ys-stage6/sessions/costs.csv` |
| Film jobs (4 x cpu-upgrade, 4 chunks at once) | 7.87, 8.02, 8.72, 13.92 min; 16.1, 16.4, 15.0 and 9.2 frames a second | [M] `_cloud/**/result.json` |
| Setup inside a film job | 23-31 s | [M] same |
| Longest paragraph (p45) | 2,057 frames (68.6 s); 743 s to film = 2.77 frames a second | [M] same |
| Slowest and fastest film process | 1.68 and 6.04 frames a second | [M] same |
| Film-job timeout, job 0 | 1,122 s; it ran 835 s (74%) | [M] `cloud_run.json` |
| Launch (bundle and upload, one job after another) | 108 s from run creation to the 4th launch | [M] `cloud_run.json` |
| Chunk download + decode check on the local box | 106-135 s a job, serial, 480 s in all; ended 4.6 min after the last job | [M] chunk stamp times |
| Tail job | 29.78 min; setup about 53 s | [M] cost row, `cloud_tail.json` |
| Tail steps | inputs + join 39 s; master (mux, decode, 3.5 GB upload) 200 s; upload copy 851 s (35.6 frames a second); phone copy 366 s; final_check 137 s; holds, pace, chapters 141 s | [M] `cloud_tail.json` steps |
| Tail log during the upload encode | no line for 851 s | [M] `tail.log` |
| Pictures check job | 1,064 s in the job; OCR 730 s on 2 threads; CLIP 81 s | [M] `result.json`; brief |
| Picture generation, a100-large | minutes a job = 1.76 + 0.064 x pictures (19 jobs, 470 pictures): 3.9 s a picture, 106 s fixed | [M] fit of cost rows |
| SpaceX spend in this ledger | voice $1.02 (153 job-min), pictures $3.09 (74.5), film $0.074, tail $0.015, depth $0.001; total $4.20 | [M] parsed, 165 rows |
| Most jobs seen at once | 16 CPU (23 Dec), 8 GPU (19 Dec) | [M, approximate] all ledgers |
| One film process | cloud 4.78 frames a second; this box 7-8 | [M] `docs/PIPELINE.md`; today's hook film |
| Local disk | 8.1 GB free; floor 6 GB | [M] `df`, `diskcheck` |

Prices, read live from the hardware list (https://huggingface.co/api/jobs/hardware) at 21:40 ET: cpu-upgrade (8 vCPU) $0.03 an hour; cpu-xl (16) $1.00; cpu-performance (32) $1.90; t4-small $0.40; l4x1 $0.80; a10g-large $1.50; l40sx1 $1.80; a100-large $2.50. Per vCPU, cpu-xl and cpu-performance cost about 16 times cpu-upgrade.

Account rules:
- The account pays by the minute for the Starting and Running states only (https://huggingface.co/docs/hub/jobs-pricing, stored copy 19 Dec).
- No limit on jobs at once is documented. A maintainer answered "not at the moment, no" on 8 Dec 2026 (https://github.com/huggingface/hub-docs/issues/3123, stored copy 18 Dec).
- A free user gets 1,000 API calls and 5,000 file calls per 5 minutes; commit limits are not published (https://huggingface.co/docs/hub/rate-limits, stored copy 21 Dec).
- Jobs can mount a storage bucket read-write, and models or datasets read-only (https://huggingface.co/docs/huggingface_hub/guides/jobs, https://huggingface.co/docs/hub/en/storage-buckets-access).

## 2. Every step, research to first version

| # | Step | Runs today | Minutes | Bound by | Proposal |
|---|---|---|---|---|---|
| 1 | Demand scan, rival titles (`prevideo.py`) | local, network | 3-5 [E] | network | leave: no CPU work |
| 2 | Research report, claims ledger, brief, outline, outline read | agents | 82, start to outline [M git log] | agent | scout, source-researcher and `facts.py` at once |
| 3 | `facts.py` (company filings) | local | seconds | network | leave |
| 4 | Script draft | agent | [U] not logged | agent | leave |
| 5 | `ai_tells`, `contract_check`, `fact_diff` | local | seconds | - | leave |
| 6 | Cold review, fact review, viewer test | agents | medians 5.5 / 7 / 3 [M speed audit]; 8 rounds on SpaceX | agent | P15: all three at once on one frozen draft |
| 7 | Hook lines | local | seconds | - | leave |
| 8 | Hook voice | HF GPU t4-small | about 8 a job [M trial] | compute | leave; start beside the hook page |
| 9 | Hook page | agent | [U] | agent | leave |
| 10 | Opening test (hook film, copies, `opening_check`) | local | hook film 2.6 [M]; rest [U] | compute | local until P7; keep `hook_v.mp4` on the hub by its key |
| 11 | Opening review, `pre_albert`, deliver | agent + local | review median 4 [M] | agent | leave |
| 12 | Picture plan, 3-4 art-directors | agents | 30 [M] | agent | leave (already parallel) |
| 13 | Picture generation + depth maps | HF GPU a100-large | 74.5 job-min, $3.09 on SpaceX [M] | compute | P12: 6 jobs at once, check and redraw in the job |
| 14 | Depth maps for archive pictures | HF CPU | 0.8-1.3 [M] | compute | leave |
| 15 | OCR, note match, near-copy, scene embeddings | HF CPU, one job | 17.7 [M] | compute | P11: own job when pictures land |
| 16 | Page build (resizes, depth layers) | local | 538 s cold, 9 s warm [M] | compute | P10: cloud prep job + shared cache |
| 17 | Pack films: stills, hook every 0.5 s, probe, seams, pace | local 25 [M]; the cloud job did not film | compute | P11: second job, 4 film processes |
| 18 | Pictures review; fact review of screens | agents | median 23, max 44 [M]; 8 rounds | agent | leave; both at once |
| 19 | Body lines, `contract_check` | local | seconds | - | leave |
| 20 | Voice round | HF GPU, 12 x t4-small | about 10 wall [M for 2 of 12 jobs, E for all] | compute | P13: merge; keep t4-small |
| 21 | Collect, assemble | local | collect 10 s [M]; assemble [U] | - | leave |
| 22 | Listen-back (Whisper on CPU) | local | [U] | compute | P14: cpu-upgrade job after collect |
| 23 | Retakes | HF GPU | as 20, fewer lines | compute | leave |
| 24 | Gates + warm page build | local | 2.0 [M] | - | leave |
| 25 | Hook film | local | 2.6 [M] | compute | P4 |
| 26 | Bundles + launch | local | 1.8 [M] | network | P5 |
| 27 | Body film | HF CPU, 4 jobs | 7.9-13.9 a job [M] | compute | P3 now; P7 |
| 28 | Chunk download + decode check | local | 480 s serial [M] | compute | P6 |
| 29 | Tail: join, master, copies, checks | HF CPU, 1 job | 29.8 [M] | compute | P1, then P8 |
| 30 | QA report, review pack, `pre_albert`, deliver | local | about 8-10 [E] | mixed | leave; review pack and pace into the tail later |
| 31 | Captions, chapters, thumbnails, description, safety, compliance | agents + local | not on this path | agent | P16: during voice and render |

## 3. Proposals

| # | Change | Saves on the critical path | Extra $ a video | Effort | Risk | Test that proves parity |
|---|---|---|---|---|---|---|
| P1 | Tail order: phone copy, then final_check, holds, pace, then the upload copy; fetch first-version files as they land | 14.2 min to first version (883 s in the job, was 1,734) [M] | 0 | S-M | low: same commands | frame counts, `final_check.json`, pace lines and exit code equal today's tail (key d1ecda71) |
| P2 | A progress line every 30 s from film and tail jobs; a status line a minute from the waiting client | 0; stops false stall alarms | 0 | S | none | no gap over 60 s in a job log |
| P3 | Film-job timeout from the slowest measured rate (1.7 frames a second), floor 30 min (`cloud_timeout_s` is in settings but unread) | 0; avoids a stuck render | 0 (worst case about $0.12-0.24) | S | none | unit test: 2,057 frames gives at least 2 x 743 s |
| P4 | Launch the cloud film first, film the hook here during the wait; later the hook as a cloud chunk | 2.6 min [M] | 0 | S, later M | low | `hook_v.mp4` sha256 unchanged |
| P5 | Upload the job bundles side by side | about 1.2 min [E] | 0 | S | low | same tar sha256s |
| P6 | Check each chunk inside its film job; no chunk comes to the local box; chunks kept on the hub by key | 4.6 min today [M]; needed for P7 | 0 | M | medium: "already filmed" is then read from the hub | 58 sha256s equal the local route; with local chunks deleted, the plan films 0 for $0 |
| P7 | Split paragraphs over 450 frames into pieces; 8 jobs | about 8 min more [E] (film 13.9 to 5-6) | 0 | M | medium: every chunk key changes once | p45 whole against 5 pieces: screenshots equal frame by frame, SSIM 0.99+, each piece byte-equal local against cloud, final_check and pace unchanged |
| P8 | Tail as three jobs at once: master + final_check + holds; upload copy; phone copy + pace | about 5 min more [E] (first version about 9.8 min; upload copy 16.7, was 29.8) | +0.003 | M | medium: three records, three masters | the three master sha256s equal; 30,285 frames each; same verdict |
| P8b | Upload copy in 4 segments, joined without re-encoding | 0 for the first version; upload copy about 7 min sooner [E] | +0.005 | M-L | medium: bitrate control and the denoiser restart at 3 joins | VMAF within 0.5 of the one-pass copy, 15 frames each side of each join looked at, under 400 MB |
| P9 | Launch the tail with the film; it waits in the cloud for the chunks | 0.5-1 min [E]; no stall if the worker restarts | +0.005 | M (after P6) | medium | kill the local client mid-run: the tail still finishes, one job by label |
| P10 | Merge the shared picture cache; then a cloud prep job builds the page with 8 workers | 9 min per cold build [M] | +0.001 | S, then M | medium: layer bytes depend on the CPU, so always build in the cloud | `page.html` and picture sha256s equal a second cloud build; chunk keys stable |
| P11 | Checks job when pictures land: 8 OCR workers, cache by picture, CLIP beside OCR; pack films in a second job | 10-12 min a pack run [E], 3-4 runs a video | 0 | S-M (mostly built on ops/cloud-pictures) | low | the same 14 OCR flags [M]; note-match list and `map.md` lines equal a local pack |
| P12 | 6 picture jobs at once from a locked plan (`--jobs 6 --timeout 700`: worst case $2.94); then a pre-screen in the job with up to 2 new seeds | 2-4 min on generation [E]; about one pictures round, 50-70 min [E] | +0.15-0.30 | no code, then M | the pre-screen is not the gate | on the 425 SpaceX pictures: at least 12 of the pack's 14 flags caught, under 10% of clean pictures rejected |
| P13 | Merge the 12-job voice round (Albert chose it, 23 Dec) | 28 to about 10 min a round [M trial] | +0.30 | built | accepted | first full 12-job round timed |
| P14 | Listen-back as a cpu-upgrade job after collect | [U]; frees the local box | +0.003 | S-M | flags move a little between CPUs | 0 NUMBER? in both; flag lists compared; the cloud report is the record |
| P15 | Reviewers at once on one frozen draft | 8-10 min a script round [M medians] | 0 | no code | none | - |
| P16 | Package and compliance lane during voice and render | 0 here; 1-2 h before upload [E] | 0 | no code | none | - |
| P17 | Driver: starts each compute stage when its inputs exist, adopts after a restart, times every stage | 0.5-2 h of idle gaps [E] | 0 | M-L | medium: a second actor that launches paid jobs | kill it 3 times mid-run: no job launched twice, same outputs |
| P18 | One prebuilt image by digest for CPU jobs; a voice image with the model inside | 0.4-0.9 min a CPU job, about 1.2 a voice job [E] | 0 | M | image drift | job versions equal; weekly one-chunk byte check |

## 4. The points looked at hard

**Tail's two encodes.**
- The upload encode ran at 35.6 frames a second on all 8 vCPUs [M]. Running both encodes in the same job would not shorten them [E]; the work has to go to separate jobs (P8).
- A bigger CPU flavour: both encodes side by side on cpu-xl is about 18.5 min at $1.00 an hour, about $0.31 [E]. Three cpu-upgrade jobs finish in 16.7 min for about $0.017 [E].
- GPU encode: not now.
  - NVIDIA's own test puts the T4's encoder level with x264 in high-quality mode (https://developer.nvidia.com/blog/turing-h264-video-encoding-speed-and-quality/). That is a vendor test on camera footage, not flat drawings with text.
  - A search snippet of NVIDIA's docs says the A100 has no encoder; the page could not be opened. Only T4, L4, A10G and L40S flavours could do it.
  - Whether a job's container exposes the encoder is [U].
  - The denoise filter would still run on the CPU.
  - The upload copy must stay under 400 MB, and the pace limits were measured on x264 phone copies.
  - A 3-minute probe (about $0.02) closes the unknowns.

**Film fan-out, 4 to 8-12 jobs.** The fixed costs, all [M]: launch 1.8 min, setup 0.4-0.5 min, the longest paragraph 12.4 min, the local check 8 min serial.
- 8 jobs alone: about 3 min saved [E].
- P6 alone: 4.6 min.
- P6 + P7 + P5 with 8 jobs: 19.6 down to about 6 min [E].
- 12 jobs: about 1.5 min more for +$0.001 [E]; needs `cloud_jobs_max` 12 and the probe in section 9.
- A cloud job is cheap per minute but slow per process, so it wins only by running many at once.

**Pictures pack and OCR.**
- Split the pack by what each part needs: picture-only checks start when pictures land; page-based films run in a second job.
- OCR is about 3.4 CPU-seconds a picture [M]; 8 workers bring 730 s to about 190 s [E]. With the cache a fix round reads only new pictures.
- The resize is plain image scaling (0.44 s a picture [M]), and DINOv2 and CLIP take about 0.1 s a picture on a CPU. None needs a GPU for the gate.

**Hook and opening test.** One cloud process films slower than this box, so the opening test stays local until P7 exists. P4 takes the hook off the render's path now.

**Reviews in parallel, packaging during render.** No code. Reviews stay with agents.

**The driver.** A light local loop (`scripts/produce.py`, new) over a stage list.
- Each stage names its inputs by content, its launcher and its output check.
- It launches only through `paidjob`, so the money guard and launch-once hold, and it never passes one of Albert's boxes.
- It writes a beat for the stall monitor and a `stagetime` row for every stage, so ETAs come from measurements.
- It does no agent work: it marks a stage "ready for an agent".

## 5. New critical path

**Render to first version (SpaceX size, 16.2 min of film)**

| | Today [M] | With P1-P5 [E] | With P6-P9 [E] |
|---|---|---|---|
| Gates + warm build | 2.0 | 2.0 | 2.0 |
| Hook film | 2.6 | inside the wait | a cloud chunk |
| Launch | 1.8 | 0.6 | 0.5 |
| Film until every chunk is checked | 17.8 | 17.8 | about 6 |
| Tail until phone copy + all checks | 30.5 | 15.6 | 9.8 |
| Fetch | in the tail | 0.3 | 0.3 |
| **Total** | **54.7** | **about 37** | **about 18** |
| Upload copy ready | with the tail | about 14 min later | about 7 min later (P8), same time (P8b) |

**Whole video, hours, his two approvals answered at once**

| Stage | Pilot best | Pilot realistic | After, realistic |
|---|---|---|---|
| Research to outline | 1.2 | 1.5 | 1.5 |
| Script to acceptance (about 30 min a round [E]) | 1.5 (2 rounds) | 2.5 (4 rounds) | 2.2 |
| Opening to send | 0.75 | 1.5 | 1.3 |
| Pictures: plan 0.5, generation 0.1, then about 65 min a round [E]; voice runs beside | 2.6 (2 rounds) | 4.9 (4 rounds) | 3.4 (3 rounds) |
| Render | 0.6 | 0.6 | 0.3 |
| QA, review pack, deliver | 0.15 | 0.25 | 0.2 |
| Idle gaps between stages | 0.5 | 1-2.5 | 0.3 |
| **Total** | **about 7** | **12-14** | **9-10** |

- Best case after all changes is about 6 h [E].
- The earlier figure given to Albert (10 h best, 12-16 realistic) holds for the realistic case; its best case was cautious.
- Every stage is [E] except research (82 min [M]) and the render parts above. The pilot should replace them with `stagetime` rows.
- SpaceX needed 8 script rounds and 8 picture rounds. If the pilot does too, add about 2 h and 4 h.
- Compute is about 1.4 h of the realistic pilot path. Moving it saves 0.6-1 h directly, and more through fewer picture rounds (P12) and no gaps (P17).

**Cost a video after the changes [E]:** CPU about $0.10, voice about $0.85, pictures $2.0-3.0; total $3-4 against $7.50.

## 6. Build order (dependency order; all are built now, see the main chat note at the top)

**First wave**
1. Hazards H1-H4 (section 8) and P3.
2. P2, before the stall monitor's limits apply to cloud jobs.
3. Merge what is built and reviewed: voice round (P13), cloud pictures (P11), picture cache (P10).
4. P1, P4 and P5; P1 first.
5. No code: P15, P16, 6 picture jobs from a locked plan, `stagetime` start and stop on every stage.
6. The probes in section 9.

**Second wave, in this order.** Each is render or money code with its own parity run: P6, P7, P8, P9, the P10 prep job, the P12 pre-screen, P14, P17, P18, P8b, then the encoder probe. P6 comes first because without it P7 saves about 1.5 min instead of 8.

## 7. What must not move, and why

- Fresh-agent reviews (cold, fact, viewer, pictures, opening, compliance): they are the quality gates, and a hosted open model is not a fresh Claude agent.
- Albert's five approvals, upload and publish.
- The money guard, launch-once records and cost rows: they stay with the launcher. No job launches another job.
- Git, status boxes and records: the showrunner, locally.
- Text gates (`contract_check`, `plan_gate`, `plan_holds`, `ai_tells`): seconds, and they need the repo.
- The film settings in `shoot.py` (2 threads, no mb-tree, named partitions, the browser flag): they give byte-equal chunks. No GPU filming.
- The voice engine, its weights and t4-small: another GPU can change the audio and the picks.
- Take scoring on the voice job's CPU: moving it to the GPU saves about 1.5 min a job but changes picks again (10 of 63 differed between two CPUs [M]).
- x264 on CPU for the upload and phone copies; final_check on the master; pace on the phone copy.
- The master stays in the cloud until published.
- Research fetching stays local: it is network work.
- No cpu-xl or cpu-performance, and no GPU for CPU work.

## 8. Hazards found while reading

- **H1 Disk.** 8.1 GB free against a 6 GB floor [M]; a full render in a fresh folder needs about 4.3 GB. Old work folders hold 12 GB (`ys-spacex-pub/WORK`) and 4.4 GB (`ys-stage6/WORK`). Free at least 10 GB first, by the usual delete rules. (Main chat, 21:55 ET: 11 GB free after removing two finished scratch folders in /tmp.)
- **H2 Film timeout.** The estimate assumes 4.8 frames a second for the longest paragraph; it ran at 2.77. At the 1.68 seen on another chunk the job would time out, fail twice and block the chunk. P3.
- **H3 Silent jobs.** The stall monitor branch treats a paid job's client as stalled after 15 min without output; the tail's client prints nothing for 30. The film job prints only when a chunk ends, so p45 gave minutes of silence. P2 first.
- **H4 Dataset space.** Each cut adds about 7.2 GB (master 3.55, chunks 3.2, copies 0.49 [M]). The free private limit was 100 GB and the dataset 10.4 GB on 22 Dec (earlier research); its size now is [U]. Deleting media is Albert's: ask once for a standing yes to delete scratch chunks and bundles after delivery.
  - (23 Dec 2026 22:49 ET) Albert answered "Yes..." to the standing delete of scratch chunks and job bundles. Scope (ours, narrow; `memory/DECISIONS.md`): a job bundle when its results are collected AND the cut it belongs to has been delivered to him; a cut's scratch chunks once a newer cut has been delivered or the video is published; nothing else. Kept: the latest delivered cut's chunks, masters, upload and phone copies, voice, pictures, anything media.json or a plan names, anything unclear. The deleting is to be done by a dry-run-first tool that records each deletion (path, bytes, sha256); it is not built: until it exists, delete nothing under this yes. Dataset at 22:16 ET: 3,425 files, 29.42 GB.
- **H5** A 12-job voice round has never run; 8 GPU jobs at once is the most seen.
- **H6** Stage 6 found the narration files missing from `media.json`.
- **H7** `cloud_tail.place` lists all of `cloud/` and `cas/` on every tail, so it slows with every cut kept.
- **H8** 12 film jobs committing every 45 s is about 16 commits a minute, against an unpublished limit. Test with 8 first; a mounted bucket would avoid commits.
- **H9** The body cannot start until he approves the opening. (Main chat: Albert's 21:30 ET words of 23 Dec make his topic message the go-ahead through to the first version, so the body does not wait.)
  - (Dated line, 24 Dec 2026 ET) NOT IN FORCE until ops/topic-yes lands: the bracketed sentence above about his 21:30 words does not apply yet; until then the body waits for the recorded opening approval.

## 9. Unknowns and the probes that close them

| Unknown | Probe | Cost |
|---|---|---|
| Jobs allowed at once | 12 cpu-basic jobs for 60 s; count RUNNING | under $0.01 |
| Full 12-job voice round time | time the first full round | 0 extra |
| Listen-back and assemble minutes | `stagetime` in the pilot | 0 |
| Pack film time in a job | first run of the merged cloud pictures job | about $0.01 |
| Picture speed on a10g-large and L40S | 30 pictures on each, tooling budget | under $0.30 |
| Encoder in a GPU job | one t4-small job: list encoders, encode 60 s | about $0.02 |
| Dataset size now | one `repo_info` call | 0 |

## 10. Sources

- Repo files at f46769f8: `pipeline/render/engine/render_tail.py`, `render_video.py`, `shoot.py`, `chunks.py`; `pipeline/render/cloud_render.py`, `cloud_tail.py`; `pipeline/cloudjobs/`; `pipeline/imagery/`; `pipeline/qa/`; `docs/PIPELINE.md`; `docs/CLOUD_CHECKS.md`.
- Unmerged branches read: ops/voice-speed (`docs/VOICE_SPEED.md`), ops/picture-cache (`docs/MEDIA_CACHE.md`), ops/cloud-pictures, ops/stall-monitor.
- Run files: `/home/claude/ys-stage6/WORK/spacex-v4-cloud/` and `/home/claude/ys-pics5/WORK/cloud_checks/`.
- Earlier audits: `/home/claude/cloud_stages_research.md`, `speed_audit.md`, `process_audit.md`.
- Critical files: pipeline/render/engine/render_tail.py, pipeline/render/cloud_tail.py, pipeline/render/cloud_render.py, pipeline/render/engine/render_video.py, pipeline/imagery/gpu_job.py.
