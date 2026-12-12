# Production pipeline: topic → uploaded video

Every stage runs inside Claude. Costs are per video; anything above $1 a run needs Albert's OK first.

| # | Stage | Tool (proven = used in a pilot) | Output in `content/<video>/` | Cost |
|---|---|---|---|---|
| 1 | Idea | /yt-viral + NexLev (outliers in the niche), /yt-plan | `brief.md` | free tier |
| 2 | Research | researcher agent, web search; every number sourced | `brief.md` sources | free |
| 3 | Script | /yt-script (21 hook formulas, hook scored by `hookscore.py`) | `script.md` | free |
| 4 | Voice | Kokoro (proven, free, `pipeline/tts/`); ElevenLabs later | `voice/` (not in git) | $0 / ~$0.30 per 10 min on ElevenLabs Creator |
| 5 | Visuals: animated | Python + Pillow/cairo + FFmpeg, one file per scene (proven, `pipeline/render/`) | `render/` (not in git) | $0 |
| 6 | Visuals: realistic clips (optional) | Kie.ai Seedance 2 Fast (proven, `pipeline/kie_client.py`); Wan 2.2 on HF Jobs (proven, `pipeline/hf_wan_*.py`) | `clips/` | ~$0.06/s Seedance 480p; ~$0.20 a clip Wan |
| 7 | Edit + captions | FFmpeg concat (`-c copy`), audio mux, burnt-in captions from the script timings | `final.mp4` (Hugging Face storage) | $0 |
| 8 | Packaging | /yt-package (title + thumbnail as a pair), thumbnail drawn in code | `metadata.json`, `thumbnail.png` | $0 |
| 9 | SEO + chapters | /yt-seo, /yt-chapters | `metadata.json` | $0 |
| 10 | Review | reviewer agent from a fresh context: facts, policy (`channel/POLICY.md`), phone legibility | `review.md` | $0 |
| 11 | Upload | YouTube Data API (planned; private until the API audit passes) | video id in `status.md` | free (quota 100 uploads/day) |
| 12 | Learn | /yt-retention and /yt-audit on Studio data after 7 and 28 days; retro | `results.md`, `learning/retros/` | $0 |

## Render rules (from the pilots)
- One encoded file per scene (libx264, crf 18, `-preset veryfast`, yuv420p, 30 fps), written to a temp name and renamed on success.
- Join with the concat demuxer and `-c copy`; add sound with `-map 0:v -map 1:a -c:v copy -c:a aac -af apad -shortest`.
- Time each scene to its narration line: generate the voice per line first, then size the scenes (`durs.json`).
- Before any full render, draw the busiest frame of each scene at full size and look at it.

## Where big files go
- Never in git (see `.gitignore`). Finished videos and clips: Hugging Face dataset `Greattests/youtube-studio-media` (to create, private) or delivered in chat.

## Code
- `pipeline/render/*.py`: the two pilot renderers (interest-rate Short, structured-products explainer). Next step: a shared
  `scenes.py` library (title card, counter, bar chart, comparison, caption box) so a new video is a script, not code.
- `pipeline/tts/`: Kokoro (model `kokoro-v1.0.onnx` + `voices-v1.0.bin` from the kokoro-onnx GitHub releases; voices am_michael, af_heart; speed 1.08-1.1; 24 kHz).
- `pipeline/kie_client.py`: Kie.ai create / wait / credit (key from `~/.config/kie/kie.env`).
- `pipeline/hf_wan_job.py`, `hf_wan_launch.py`: Wan 2.2 TI2V-5B on an A100 Hugging Face Job (~$2.50/h; 3 clips ~$0.74).
- `pipeline/yt-templates/voice.md`: the youtube-agent-skill's blank voice template.
- The pilot scripts still have workspace paths (`/home/claude/...`); make them take arguments when they become a skill.
