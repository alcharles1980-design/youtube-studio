# YouTube Studio: current state (updated 2026-12-12, 03:15 ET)

## What is true now
- Repo created from agent-team-template v5.2 (2026-12-11). Setup branch `agent-team-setup`.
- **Niche: markets, companies, finance and investing explained** (Albert, 12 Dec 2026). Evidence: `research/2026-12-12_niche-crosscheck.md`.
- No channel exists yet; nothing has been uploaded. The brand and voice are locked and the upload-ready kit exists.
- Proven in chat on 9-11 Dec 2026 (outputs not in git; scripts saved in `pipeline/render/`):
  - 10-second interest-rate Short and a 29-second structured-products explainer, drawn with Python + FFmpeg, free Kokoro voice. Cost $0.
  - AI clips: Wan 2.2 5B on a Hugging Face A100 = 3 clips for $0.74 (good prep shots, weak physics). Seedance 2 Fast via Kie.ai = a realistic ganache flood for $0.29 at 480p.
  - youtube-agent-skill installed in the repo (11 skills); its hook scorer and title linter ran correctly. Pilot folder: `content/2026-12-11-interest-rates-short/`.
- Keys: Kie.ai and Gemini keys exist only in the chat workspace (`~/.config/...`); they were pasted in chat and should be rotated and moved to Supabase `app_config`.

## Decided on 11-12 Dec 2026
- Niche: markets, companies, finance and investing explained; mix ~40% companies and famous investors, ~40% markets and investing explained, ~20% economy news.
- Format: long videos 12-16 min, 2-3 a week; Shorts cut from them. Structure: channel/STRUCTURE.md; per category: channel/blueprints/.
- Name: **Capital Unwrapped** (@CapitalUnwrapped, capitalunwrapped.com). Albert is claiming the channel, domain and social handles (pending his confirmation).
- Look decided and locked (12 Dec): newsprint colours, Anton caps, The Analyst D1 with 15 numbered faces, thumbnail layout 6 (highlighter bar), label logo, ink CU icon, red-band banner, tagline "How money really works" (channel/STYLE.md).
- Voice locked (12 Dec): Kokoro am_fenrir at speed 0.9, free (research/voice-test/). ElevenLabs priced (~$3-4 a long video; Pro $99/month at 2-3 a week) and not chosen.
- Brand kit built: channel/brand/kit/ (icon-800, banner-2560x1440, watermark-150, 3 logos, 4 sample thumbnails); thumbnails are one command.
- Skill: **.claude/skills/capital-unwrapped-brand** (identity table, scripts for thumbnails / faces / kit / voice, how to resume, how to reuse the pattern). Package for claude.ai: `bash scripts/package_skill.sh capital-unwrapped-brand` -> dist/ (not committed).

## Next step
- Video rules R1-R9 are mandatory: channel/RULES.md (12 Dec, from the Gemini notes in research/video-notes/).
- First 30 topics drafted (content/topics/, Sheet https://claude.ai/artifact/J7hp7KWpfvjZtykmwSeoce). Albert to review and pick the first video.
- Then: pull key points from each topic's top proof video (YouTube blocks yt-dlp here with a bot check; use NexLev transcripts after 17 Dec or a Gemini key from Supabase), then the pilot video end to end.

## Key docs
- Brand skill: .claude/skills/capital-unwrapped-brand/SKILL.md (start here for anything visual or audio)
- Character sheet: https://claude.ai/artifact/Mb9686tg2esPYAdgE9cL8M ; design options with picks: https://claude.ai/artifact/3xXX3sYsouAYKY4waFFpw8
- Niche study, top 100 channels, thumbnails, niche cross-check, content structure: https://claude.ai/artifact/AAjTiBRz7xBHWovSEMACUU
- Video blueprints per category: https://claude.ai/artifact/BANREX79E34ZSUUeqami4U (repo copy: channel/blueprints/)
- Content mix: ~40% companies and famous investors, ~40% markets and investing explained, ~20% economy news

## Open questions for Albert
- Claim @CapitalUnwrapped (create the channel) and register capitalunwrapped.com; choose the Google account that owns it.
- Start the YouTube API audit now (needed for public uploads via the API).
