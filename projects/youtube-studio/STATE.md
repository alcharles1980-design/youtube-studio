# YouTube Studio: current state (updated 2026-12-11)

## What is true now
- Repo created from agent-team-template v5.2 (2026-12-11). Setup branch `agent-team-setup`.
- **Niche: not chosen** (Albert, 2026-12-11: "decide later"; build a niche-neutral pipeline first). Research so far: `research/2026-12-11_niche-research.md`.
- No channel exists yet; nothing has been uploaded.
- Proven in chat on 9-11 Dec 2026 (outputs not in git; scripts saved in `pipeline/render/`):
  - 10-second interest-rate Short and a 29-second structured-products explainer, drawn with Python + FFmpeg, free Kokoro voice. Cost $0.
  - AI clips: Wan 2.2 5B on a Hugging Face A100 = 3 clips for $0.74 (good prep shots, weak physics). Seedance 2 Fast via Kie.ai = a realistic ganache flood for $0.29 at 480p.
  - youtube-agent-skill installed in the repo (11 skills); its hook scorer and title linter ran correctly. Pilot folder: `content/2026-12-11-interest-rates-short/`.
- Keys: Kie.ai and Gemini keys exist only in the chat workspace (`~/.config/...`); they were pasted in chat and should be rotated and moved to Supabase `app_config`.

## Open questions for Albert
- Niche (finance explainers, trading strategy tests, engineering explainers, or other).
- Channel name and Google account to own it.
- ElevenLabs voice yes/no (about $6-22 a month) or the free Kokoro voice.
- Start the YouTube API audit now (needed for public uploads via the API).
