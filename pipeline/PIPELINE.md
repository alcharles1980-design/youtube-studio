# Production pipeline: topic → uploaded video

Every stage runs inside Claude. Costs are per video; anything above $3 a run (Albert, 19 Dec 2026; it was $1) needs Albert's OK first.
**The order of work is `channel/PRODUCTION_PROCESS.md` and the gates are `channel/QUALITY_STANDARD.md`: where a row below
differs, they win. This page lists the tool and the cost of each stage.** Running the stages continuously: `channel/ENGINE.md`.

| # | Stage | Tool (proven = used in a pilot) | Output in `content/<video>/` | Cost |
|---|---|---|---|---|
| 1 | Idea | /yt-viral + NexLev (outliers in the niche), /yt-plan | `brief.md` | free tier |
| 2 | Research | **`yt-video-research` skill** (`pipeline/research/prevideo.py`: topic demand, winning titles, thumbnails, structure; README there), then researcher agent and web search for the facts; every number sourced | `content/<slug>/research/`, `brief.md`, script Sources | free |
| 3 | Script | /yt-script (21 hook formulas, hook scored by `hookscore.py`) for hook ideas; the outline first (gate 1b), then the script by RULES R10 and the pillar blueprint; `pipeline/qa/ai_tells.py`; fresh-agent cold review and fact review (gates 2-4) | `outline.md`, `script.md`, `audits/` | free |
| 4 | Voice | **Chatterbox voice D** at the R13 settings: four takes a line, `pipeline/voice/pick_takes.py` picks them as one performance, hook gaps by meaning; Kokoro Fenrir = free fallback; then `pipeline/qa/listen_check.py` (numbers checked); hook punches + `pipeline/audio/sfx.py` (no sound effects for now) | `voice/*.json` in git; audio on HF | ~$1.40 a video (four one-take jobs); a few changed lines ~$0.12 |
| 5 | Visuals: animated | Backgrounds: Cloudflare FLUX.2 klein 4B (`pipeline/cf_image.py`); scenes: `pipeline/render/engine/` (spec.py per video, `render_video.py`) | `visuals/` in git; renders on HF | ~$0.10 a video |
| 6 | Visuals: realistic clips (optional) | Kie.ai Seedance 2 Fast (proven, `pipeline/kie_client.py`); Wan 2.2 on HF Jobs (proven, `pipeline/hf_wan_*.py`) | `clips/` | ~$0.06/s Seedance 480p; ~$0.20 a clip Wan |
| 7 | Edit + captions | FFmpeg concat (`-c copy`), audio mux; the captions file for YouTube: `pipeline/publish/publish_prep.py` (burnt-in captions: not built yet, needed for Shorts; ROADMAP) | `upload-1080p.mp4` and the master (Hugging Face `videos/<folder>/`, listed in `media.json`) | $0 |
| 8 | Packaging | /yt-package (title + thumbnail as a pair), thumbnail drawn in code | `metadata.json`, `thumbnail.png` | $0 |
| 9 | SEO + chapters | /yt-seo, /yt-chapters | `metadata.json` | $0 |
| 10 | Review | reviewer agent from a fresh context, at each gate: script and facts (gate 4), pictures and phone legibility (gate 7), safety and policy (`channel/POLICY.md`, gate 11b: `pipeline/qa/safety_check.py`, then `pipeline/qa/compliance_review_prompt.md`) | `content/<folder>/audits/` | $0 |
| 11 | Upload | YouTube Data API (planned; private until the API audit passes: no longer true since 2 Nov 2026, `channel/POLICY.md` second read, point A; Albert uploads by hand) | video id in `status.md` | free (quota 100 uploads/day) |
| 12 | Learn | `scripts/scoreboard.py` at 48 hours, 7 and 28 days; /yt-retention and /yt-audit on Studio data after 7 and 28 days; the rules in `channel/GROWTH.md`; retro | `business/scoreboard.csv`, `audits/`, `learning/retros/` | $0 |

**A scene film's page (30 Dec 2026):** the builder is shared, `pipeline/render/scene/` (commands: last entry of `pipeline/render/engine/README.md`).

**After the voice of a scene film (29 Dec 2026):** `bash scripts/after_voice.sh content/<folder>` (free gates, then the cloud listen and pictures jobs side by side, one table; it never films).

**Between the stages (on trial since 13 Dec 2026; `channel/TEAM.md`):** the claims ledger `claims.yaml` (stage 2, before
any script), `pipeline/qa/contract_check.py --stage script | voice | render` before a script review, a voice job or a
render ($0, seconds), a handoff note per stage, and after a render the review pack `pipeline/qa/review_pack.py` (the
riskiest moments in about three minutes; about 30 s to make). Who is first to handle each stage: `channel/TEAM.md`.

**What is ours, and where facts come from (Albert, 14 Dec 2026):** stage 2 also pulls our own data
(`python3 pipeline/facts/facts.py company <TICKER> --out content/<folder>`: free, seconds; `data/SOURCES.md` says what
may be shown) and codes the rivals studied (`pipeline/research/structure_study.py`); stage 3 ends with the viewer test
(`pipeline/qa/value_review_prompt.md`); upload day runs `contract_check.py --stage upload`. The standard: `channel/VALUE.md`.

## Render rules (from the pilots)
- One encoded file per scene (libx264, crf 18, `-preset veryfast`, yuv420p, 30 fps), written to a temp name and renamed on success.
- Join with the concat demuxer and `-c copy`; add sound with `-map 0:v -map 1:a -c:v copy -c:a aac -af apad -shortest`.
- Time each scene to its narration line: generate the voice per line first, then size the scenes (`durs.json`).
- Before any full render, draw the busiest frame of each scene at full size and look at it, and run the seam and hold
  check (`pipeline/qa/seam_stills.py WORK`, gate 7b).
- After every render (gates 10b-10d): `pipeline/qa/final_check.py` (runs inside the render; the file itself: held or frozen
  pictures, a hold that runs into a chapter, black, dead air, loudness, sync), `pipeline/qa/gemini_review.py` (optional and on trial:
  it failed its v5 test, QUALITY_STANDARD gate 10c) and `pipeline/qa/qa_report.py` (one report, one severity scale, one fix list).
  A new version re-films only changed paragraphs: `render_video.py --chunks` (engine README).

## Where big files go
- Never in git (see `.gitignore`). Finished videos, narration and renders: private Hugging Face dataset `Greattests/youtube-studio-media`, folder `videos/<video folder>/` (created 12 Dec 2026), listed in each video's `media.json`.

## Code
- `pipeline/render/engine/`: the channel renderer (README there). `pipeline/render/*.py` and `buffett_hook/` are older pilot code, kept for reference only.
- `pipeline/tts/`: (old, 9-11 Dec tests only; the channel voice is pipeline/voice/) Kokoro (model `kokoro-v1.0.onnx` + `voices-v1.0.bin` from the kokoro-onnx GitHub releases; voices am_michael, af_heart; speed 1.08-1.1; 24 kHz).
- `pipeline/kie_client.py`: Kie.ai create / wait / credit (key from `~/.config/kie/kie.env`).
- **Every paid Hugging Face job** (pictures, depth, voice, video clips) is launched through `pipeline/paidjob.py`: one run record per job (`<git common dir>/ys_paid_runs/`), launched once, adopted after a crash, money guard and ESTIMATE row before the launch, ACTUAL row after. Off switch: `ops/engine.json` `"paid_jobs"` (only `"on"` launches) or `YS_PAID_JOBS=off`. `python3 pipeline/paidjob.py status | balance | reconcile | abandon TAG`. The account's own balance is read before every launch: less than the estimate is refused, under $10 is said.
- `pipeline/hf_wan_job.py`, `hf_wan_launch.py`: Wan 2.2 TI2V-5B on an A100 Hugging Face Job (~$2.50/h; 3 clips ~$0.74).
- `pipeline/yt-templates/voice.md`: the youtube-agent-skill's blank voice template.
- The pilot scripts still have workspace paths (`/home/claude/...`); make them take arguments when they become a skill.

- **Pre-film (19 Dec 2026; off since 23 Dec 2026):** the final render films its missing chunks on Hugging Face (`docs/PIPELINE.md`), so do not pre-film here; `prefilm.py start` refuses unless a person asks for it (`--path local`).
