# YouTube Studio: runbook (how to operate it)

## Set up a fresh workspace
```bash
apt-get install -y ffmpeg fonts-inter        # if missing
pip install --break-system-packages pillow numpy kokoro-onnx soundfile faster-whisper huggingface_hub librosa num2words playwright
python -m playwright install --with-deps chromium   # render engine and thumbnails film pages in Chromium
# Kokoro model files (not in git): kokoro-v1.0.onnx and voices-v1.0.bin from the kokoro-onnx GitHub releases
bash scripts/sync_voice.sh                   # puts channel/voice.md where the yt-* skills look
# Keys: the Hugging Face key comes back by the recorded route in "Get a video's media" below; never ask Albert for it. Kie key into ~/.config/kie/kie.env (mode 600);
# Cloudflare image key into ~/.config/cu/imagegen.env (see integrations/SECRETS.md). Never paste a key into a chat.
# Gemini 'watch' tool (MIT): git clone https://github.com/bradautomates/claude-video /home/claude/tools/claude-video
#   (runner: pipeline/research/watch_notes.py; Gemini key in ~/.config/watch, never in git; free allowance 20 requests a day)
pip install --break-system-packages -r pipeline/research/requirements.txt   # research gate tools (yt-dlp, trendspy)
python3 tests/check_repo.py                  # repo health check: run it before merging pipeline or doc changes
```

## Get a video's media (Hugging Face; added 17 Dec 2026, cold-start review)
Renders, voice and pictures are not in git. They are in the PRIVATE dataset `Greattests/youtube-studio-media`, folder `videos/<folder>/`; the folder's `media.json` lists every file with its size and sha256.
- **Access needs the Hugging Face key. Never ask Albert for it** (corrected 31 Dec 2026: this line said to ask him). Two steps, for this key alone:
  1. Through the Supabase connector (AQA's project), run `select ops.key_handoff_mint('read', array['hf_token']);`. It returns a code that works once, for about 10 minutes.
  2. In the `quant-research-lab` repo, run `python tools/resources.py restore --code <that code>`. It writes `~/.cache/huggingface/token` and prints no key.
  Each use sends a message to Albert's phone, so do it once per workspace. Never print, commit or repeat the key or the code. No connector or no lab repo: work from git alone and say so; the download fails with 401/403.
- With the `hf` command (check: `which hf`; install: `pip install --break-system-packages huggingface_hub`):
  `hf download Greattests/youtube-studio-media --repo-type dataset --include "videos/<folder>/*" --local-dir ~/ytmedia`
  (a single file: `--include "videos/<folder>/final/upload-1080p.mp4"`). The files land under `~/ytmedia/videos/<folder>/`, outside the repo (media must never be committed: `*.mp4` and `*.wav` are git-ignored, but keep it out of the work copy anyway). Copy only what a tool needs into `content/<folder>/` (see its `media.json`).
- Without the CLI (python):
  `python3 -c "import os; from huggingface_hub import snapshot_download; snapshot_download('Greattests/youtube-studio-media', repo_type='dataset', allow_patterns=['videos/<folder>/*'], local_dir=os.path.expanduser('~/ytmedia'))"`
- Check a copy against `media.json` (sha256 per file) before using it.

## Make a video
The one-page map: `channel/PRODUCTION_PROCESS.md` (phases 0-7, who does what, the tool, done when).
Start with the `yt-video-research` skill (gate 1; topics and launch order in `channel/CONTENT_GUIDE.md`), then follow
`channel/QUALITY_STANDARD.md` section 2 (gates in order) and `channel/FIRST_CUT.md`; the video's `status.md` is the checklist.
The bar is `channel/BENCHMARK.md` (pilot v6 for numbers, SpaceX v6 for story and quotes).

## Scheduled jobs (cron, Actions, Workers)
| Job | Schedule (ET) | Where | What it writes | If it fails |
|---|---|---|---|---|
| structure study (nightly) | 03:10 (08:10 UTC) | Claude scheduled task, runs in the work copy /home/claude/youtube-studio-structure-study-A (branch structure-study-A) | `research/structure/notes/A` there (not merged) | the task's own message; whether it is still wanted is an open ask |
| learning-loop (nightly) | ~02:17 (07:17 UTC) | GitHub Actions `learn.yml` | `learning/QUEUE.md`, report | GitHub failure email |
| (all others) | `ops/SCHEDULES.md` is the register: a job not listed there does not officially exist | | | |

## Copy videos to other storage
`python3 scripts/export_video.py library OUT` (or `video <folder> OUT`): the Master Library layout, with MANIFEST.csv to
check the copy (content/README.md). `python3 scripts/export_video.py index` refreshes content/INDEX.md.

## Deploy (publishing)
Upload only after Albert approves the finished video and thumbnail. Public uploads through the API need the YouTube API audit.

## Common failures and fixes
| Symptom | Cause | Fix |
|---|---|---|
| Kie job fails at once | not enough credit | check `/api/v1/chat/credit`; top up or use 480p |
| faster-whisper error on mp4 | container not read | `ffmpeg -i in.mp4 -ar 16000 -ac 1 a.wav`, transcribe the wav |
| NexLev "limit reached" | 5 niche searches per 24 h | wait, or use outlier tools that are not limited |
| Gemini 503 / 429 | model overloaded, or the 20-a-day free quota used (3.7 Flash shares 3.8's) | retry later or another Flash model; fall back to whisper + frame grabs |
| YouTube "confirm you're not a bot" | cloud IP blocked from video pages | the research tools read list pages only (pipeline/research/README.md) |
| seam_stills.py "need WORK/hook_v.mp4 or hook_durs" | pages not built | run `render_video.py VIDEO WORK --stills` first |

## Where we are, and handing off
- **Start every session with `python3 scripts/state.py show`** (at most 60 lines, generated from the engine and git). `python3 scripts/state.py write` regenerates the session file, its state.json, the Now block of STATE.md and content/BOARD.md; `python3 scripts/state.py check` passes only when they are current in content (never by file time).
- **AI without repo access:** `bash scripts/handoff.sh youtube-studio` builds HANDOFF_BUNDLE.md (about 13,000 words; `--full` for everything). It is never committed: rebuild it every time and check the commit in its header. The last line must read "END OF BUNDLE (N words ...)". Work that comes back goes through `continuity/INTAKE.md`.
