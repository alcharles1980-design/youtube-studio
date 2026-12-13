# YouTube Studio: runbook (how to operate it)

## Set up a fresh workspace
```bash
apt-get install -y ffmpeg fonts-inter        # if missing
pip install --break-system-packages pillow numpy kokoro-onnx soundfile faster-whisper huggingface_hub librosa num2words playwright
python -m playwright install --with-deps chromium   # render engine and thumbnails film pages in Chromium
# Kokoro model files (not in git): kokoro-v1.0.onnx and voices-v1.0.bin from the kokoro-onnx GitHub releases
bash scripts/sync_voice.sh                   # puts channel/voice.md where the yt-* skills look
# Keys: restore HF and others with quant-research-lab tools/resources.py; Kie key into ~/.config/kie/kie.env (mode 600);
# Cloudflare image key into ~/.config/cu/imagegen.env (see integrations/SECRETS.md). Never paste a key into a chat.
# Gemini 'watch' tool (research/video-notes/watchrun.py): /home/claude/tools/claude-video, see research/video-notes/README if present.
```

## Make a video
Follow `channel/QUALITY_STANDARD.md` section 2 (gates in order); the video's `status.md` is the checklist.

## Scheduled jobs (cron, Actions, Workers)
| Job | Schedule (ET) | Where | What it writes | If it fails |
|---|---|---|---|---|
| (none yet; scheduled publishing comes with the upload skill) | | | | |

## Deploy (publishing)
Upload only after Albert approves the finished video and thumbnail. Public uploads through the API need the YouTube API audit.

## Common failures and fixes
| Symptom | Cause | Fix |
|---|---|---|
| Kie job fails at once | not enough credit | check `/api/v1/chat/credit`; top up or use 480p |
| faster-whisper error on mp4 | container not read | `ffmpeg -i in.mp4 -ar 16000 -ac 1 a.wav`, transcribe the wav |
| NexLev "limit reached" | 5 niche searches per 24 h | wait, or use outlier tools that are not limited |
| Gemini 503 | model overloaded | retry later; fall back to whisper + frame grabs |

## Handing off to an AI without repo access
`bash scripts/handoff.sh youtube-studio` builds HANDOFF_BUNDLE.md. It is never committed: rebuild it every time, and check its header commit matches `git log -1`.
