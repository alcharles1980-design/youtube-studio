# Tools and costs for an all-in-Claude channel (9-11 Dec 2026)

## Proven here
| Job | Tool | Result | Cost |
|---|---|---|---|
| Animated explainer | Python + Pillow + FFmpeg | 11 s and 29 s 9:16 videos | $0 |
| Voice | Kokoro (kokoro-onnx, local CPU) | natural, two voices used | $0 |
| Transcribe a video | faster-whisper small, CPU | accurate | $0 |
| Realistic clips (open model) | Wan 2.2 TI2V-5B on HF A100 | 3 clips in 17m42s; pours good, physics weak | $0.74 |
| Realistic clips (closed model) | Seedance 2 Fast via Kie.ai, 480p 5 s | realistic ganache flood | $0.29 |
| Scripts and packaging | youtube-agent-skill (11 skills) | installed; hook scorer and title linter run | $0 |

## Price notes
- Cheaper than Replicate for the same models: Kie.ai, Atlas Cloud, Prodia (Wan 2.2 14B 720p ~$0.09 per 5 s), fal. Replicate is often ~2x.
- 60-second Seedance Reel: ~$8-12 at 720p, ~$6 mixing Seedance hero shots with Wan prep shots.
- ElevenLabs for a 10-15 min voiceover: fits the Creator plan (~$22/month, ~100k characters).
- Paid "AI video kits" seen (guipaulino.app $12, unrealmark skills, wantedengineer $47-97): nothing we can't do here.

## Other repos looked at
- bradautomates/claude-video: installed (Gemini engine) for watching videos; Gemini was overloaded when tried.
- ruvnet/ruflo: agent orchestration; not needed given the agent-team structure.
- Recipe Reel breakdown and the "Viral Video Recipes Template" Claude Doc: https://claude.ai/artifact/UsMaoqG79ELZcRt8reyyoW (recipe-studio's format, reusable for any viral short).
