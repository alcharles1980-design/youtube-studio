# YouTube Studio: current state (updated 2026-12-13, 18:30 ET)

## What is true now
- Repo created from agent-team-template v5.2 (2026-12-11); setup merged. Work runs on feature branches merged into main.
- **Niche: markets, companies, finance and investing explained** (Albert, 12 Dec 2026). Evidence: `research/2026-12-12_niche-crosscheck.md`.
- No channel exists yet; nothing has been uploaded. The brand and voice are locked and the upload-ready kit exists.
- Proven in chat on 9-11 Dec 2026 (outputs not in git; scripts saved in `pipeline/render/`):
  - 10-second interest-rate Short and a 29-second structured-products explainer, drawn with Python + FFmpeg, free Kokoro voice. Cost $0.
  - AI clips: Wan 2.2 5B on a Hugging Face A100 = 3 clips for $0.74 (good prep shots, weak physics). Seedance 2 Fast via Kie.ai = a realistic ganache flood for $0.29 at 480p.
  - youtube-agent-skill installed in the repo (11 skills); its hook scorer and title linter ran correctly. Folder: `content/_archive/2026-12-11-interest-rates-short/` (a test, archived).
- Keys: Kie.ai and Gemini keys exist only in the chat workspace (`~/.config/...`); they were pasted in chat and should be rotated and moved to Supabase `app_config`.

## Decided on 11-12 Dec 2026
- Niche: markets, companies, finance and investing explained. Mix (13 Dec 2026, replaces 12 Dec ~40/40/20): three pillars first (company stories, founders and investors, money disasters), markets explained and economy news as small extras (channel/CONTENT_GUIDE.md).
- Format: long videos 12-16 min, 2-3 a week; Shorts cut from them. Structure: channel/STRUCTURE.md; per category: channel/blueprints/.
- Name: **Capital Unwrapped** (@CapitalUnwrapped, capitalunwrapped.com). Albert is claiming the channel, domain and social handles (pending his confirmation).
- Look decided and locked (12 Dec): newsprint colours, Anton caps, The Analyst D1 with 15 numbered faces, thumbnail layout 6 (highlighter bar), label logo, ink CU icon, red-band banner, tagline "How money really works" (channel/STYLE.md).
- Voice (12-13 Dec): Chatterbox "voice D" shaped on our Kokoro Fenrir clip (pipeline/voice/), R13 settings since 13 Dec; Kokoro Fenrir 0.9 = free fallback. ElevenLabs priced and not chosen.
- Brand kit built: channel/brand/kit/ (icon-800, banner-2560x1440, watermark-150, 3 logos, 4 sample thumbnails); thumbnails are one command.
- Skill: **.claude/skills/capital-unwrapped-brand** (identity table, scripts for thumbnails / faces / kit / voice, how to resume, how to reuse the pattern). Package for claude.ai: `bash scripts/package_skill.sh capital-unwrapped-brand` -> dist/ (not committed).

## Quality standard (13 Dec 2026, Albert: the minimum for every video and every piece of content)
- **The one-page process map: channel/PRODUCTION_PROCESS.md** (phases 0-7, idea to published and back). Packaging: channel/PACKAGING.md.
- **channel/QUALITY_STANDARD.md** first, then RULES.md (R1-R13), SCRIPT_FLAWS.md (every flaw found so far),
  CHECKLIST.md and the video's status.md. Gates in order; cold reviews of the script and of the pictures are mandatory.
- **Benchmark: the Buffett pilot v6** (channel/BENCHMARK.md; Albert 13 Dec 2026: "really good... make this the benchmark").
  channel/FIRST_CUT.md = how to match it on a first cut; channel/PILOT_LESSONS.md = all 49 mistakes from v1 to v6 and their guards.
- Checks: before render `pipeline/qa/seam_stills.py` (gate 7b); after render `final_check.py` (runs inside the render) and
  `qa_report.py`. `gemini_review.py` is optional and on trial (it failed its v5 test). New versions: `render_video.py --chunks`.

## Pilot video: content/2026-12-12-buffett-real-engine/ (status.md is the live checklist)
- **v6 is final and is the benchmark** (13 Dec 2026, 16:44; draft 7; QA report 0 CRITICAL / 0 HIGH; files on HF
  `Greattests/youtube-studio-media`, media.json). Albert approved it ("really good"). Not uploaded: the channel isn't
  created yet.

## Next step
A new request from Albert takes priority over this list.
- Pilot: upload package ready (13 Dec 2026): title A "How Warren Buffett Turned Insurance Into $176 Billion", title B "The Real Engine Behind Warren Buffett's Fortune", thumbnails A and B with Buffett's name, package_check 0 FAIL. Upload waits on the channel being created.
- Before video 2: work through ROADMAP "Before video 2" (pilot-only scene kinds; Shorts blocked until a 9:16 tool exists;
  Shorts on hold by Albert). Then the next topic from content/topics/, following FIRST_CUT.md and QUALITY_STANDARD.md from step 1.
- Next topic (13 Dec): launch order in channel/CONTENT_GUIDE.md section 6 (after the pilot: NVIDIA, #11). Start with the yt-video-research skill; make thumbnails A and B.

## Key docs
- Brand skill: .claude/skills/capital-unwrapped-brand/SKILL.md (start here for anything visual or audio)
- Character sheet: https://claude.ai/artifact/Mb9686tg2esPYAdgE9cL8M ; design options with picks: https://claude.ai/artifact/3xXX3sYsouAYKY4waFFpw8
- Niche study, top 100 channels, thumbnails, niche cross-check, content structure: https://claude.ai/artifact/AAjTiBRz7xBHWovSEMACUU
- Video blueprints per category: https://claude.ai/artifact/BANREX79E34ZSUUeqami4U (repo copy: channel/blueprints/)
- Content mix and research gate: channel/CONTENT_GUIDE.md; research skill .claude/skills/yt-video-research

## Open questions for Albert
- Build ROADMAP "Before video 2" items 1, 3 and 5 (pilot-only scene kinds take their text from the spec; a `--hook-only` opening-test render; a hook_page stub) before starting video 2? Recommended: yes, so video 2's first cut has no Buffett text on screen and gate 9 is one command.
- Claim @CapitalUnwrapped (create the channel) and register capitalunwrapped.com; choose the Google account that owns it.
- Start the YouTube API audit now (needed for public uploads via the API).
