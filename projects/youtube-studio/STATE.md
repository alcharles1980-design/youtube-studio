# YouTube Studio: current state (updated 2026-12-12)

## What is true now
- Repo created from agent-team-template v5.2 (2026-12-11). Setup branch `agent-team-setup`.
- **Niche: markets, companies, finance and investing explained** (Albert, 12 Dec 2026). Evidence: `research/2026-12-12_niche-crosscheck.md`.
- No channel exists yet; nothing has been uploaded.
- Proven in chat on 9-11 Dec 2026 (outputs not in git; scripts saved in `pipeline/render/`):
  - 10-second interest-rate Short and a 29-second structured-products explainer, drawn with Python + FFmpeg, free Kokoro voice. Cost $0.
  - AI clips: Wan 2.2 5B on a Hugging Face A100 = 3 clips for $0.74 (good prep shots, weak physics). Seedance 2 Fast via Kie.ai = a realistic ganache flood for $0.29 at 480p.
  - youtube-agent-skill installed in the repo (11 skills); its hook scorer and title linter ran correctly. Pilot folder: `content/2026-12-11-interest-rates-short/`.
- Keys: Kie.ai and Gemini keys exist only in the chat workspace (`~/.config/...`); they were pasted in chat and should be rotated and moved to Supabase `app_config`.

## Decided on 11-12 Dec 2026
- Niche: markets, companies, finance and investing explained; mix ~40% companies and famous investors, ~40% markets and investing explained, ~20% economy news.
- Format: long videos 12-16 min, 2-3 a week; Shorts cut from them. Structure: channel/STRUCTURE.md; per category: channel/blueprints/.
- Name: **Capital Unwrapped** (@CapitalUnwrapped, capitalunwrapped.com). Albert is claiming the channel, domain and social handles (pending his confirmation).
- Look: direction C "Paper Edition" chosen as the base (12 Dec); open picks on the canvas row 2: character, thumbnail lettering, logo and icon (channel/STYLE.md).
- Next: Albert picks one of each, then the kit (logo files, banner, character sheet, thumbnail template), voice test, first 30 topics, pilot video.

## Key docs
- Niche study, top 100 channels, thumbnails, niche cross-check, content structure: https://claude.ai/artifact/AAjTiBRz7xBHWovSEMACUU
- Video blueprints per category: https://claude.ai/artifact/BANREX79E34ZSUUeqami4U (repo copy: channel/blueprints/)
- Content mix: ~40% companies and famous investors, ~40% markets and investing explained, ~20% economy news

## Open questions for Albert
- Claim @CapitalUnwrapped (create the channel) and register capitalunwrapped.com; choose the Google account that owns it.
- ElevenLabs voice yes/no (about $6-22 a month) or the free Kokoro voice.
- Start the YouTube API audit now (needed for public uploads via the API).
