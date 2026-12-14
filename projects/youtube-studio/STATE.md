# YouTube Studio: current state (updated 2026-12-13, 22:15 ET)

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
  channel/FIRST_CUT.md = how to match it on a first cut; channel/PILOT_LESSONS.md = all 58 mistakes from v1 to v6 and the 13 Dec system review and their guards.
- Checks: before render `pipeline/qa/seam_stills.py` (gate 7b); after render `final_check.py` (runs inside the render) and
  `qa_report.py`. `gemini_review.py` is optional and on trial (it failed its v5 test). New versions: `render_video.py --chunks`.

## The production engine (13 Dec 2026, system review: Albert asked for one start-to-end system agents can run)
- **`channel/ENGINE.md`** (on trial until Albert confirms it): "run the engine" = `python3 scripts/engine.py check`, then
  `next`, one box at a time, stopping at every brake and every approval of Albert's. The live picture is
  **`content/BOARD.md`** (`engine.py board --write`). The engine reads each video's `status.md`; it keeps no state of
  its own. It asks Albert which topic starts next (process step 0b) unless `start_without_asking` is true in
  `ops/engine.json`. Reviews that fall due after an upload come first. Two agents at once: `next --free`.
- **Gate 11b, safety and policy** (new): `pipeline/qa/safety_check.py`, then a fresh-agent review with
  `pipeline/qa/compliance_review_prompt.md`; upload extras and `captions.srt` from `pipeline/publish/publish_prep.py`.
  Fact review of the final draft has its own prompt (`pipeline/qa/fact_review_prompt.md`).
- **After publishing**: `scripts/scoreboard.py` (48 hours, 7 days, 28 days) and the rules in `channel/GROWTH.md`. The
  Partner Programme bar becomes 1,000 subscribers + **8,000** watch hours for channels applying from 1 Feb 2027
  (`channel/POLICY.md`, re-check of 13 Dec 2026).
- **Launch**: `channel/LAUNCH.md` is Albert's one-time list (account, channel, phone verification, settings).
- **Guards**: `.claude/hooks/publish_guard.py` blocks tool calls that would upload, post or change a public account (a
  second line where hooks run; the rule is ENGINE.md section 5);
  CI now runs `tests/check_repo.py` (`.agent-team.yaml`). Settings and brakes: `ops/engine.json` (proposed values).
- Review report with every finding and source: `research/2026-12-13_system-review.md`.

## Pilot video: content/2026-12-12-buffett-real-engine/ (status.md is the live checklist)
- **v6 is final and is the benchmark** (13 Dec 2026, 16:44; draft 7; QA report 0 CRITICAL / 0 HIGH; files on HF
  `Greattests/youtube-studio-media`, media.json). Albert approved it ("really good"). Not uploaded: the channel isn't
  created yet.
- Gate 11b was run on it for the first time on 13 Dec 2026 (`audits/2026-12-13_compliance_review.md`): 0 FAIL in the
  safety check; the fresh review said "Fix first" on four package and document points. Three were fixed that day (a
  death tag removed, the description now says the pictures are AI-made, two source lines completed). **One is open and
  is Albert's: the wording of thumbnail A** ("BUFFETT'S SECRET / $176 BILLION" beside title B's "Fortune" reads as his
  own wealth; the $176 billion is Berkshire's float).

## Next step
A new request from Albert takes priority over this list. Otherwise: `python3 scripts/engine.py next`.
- **Albert, in this order:** (1) the wording of thumbnail A on the pilot (asked 13 Dec 2026); (2) `channel/LAUNCH.md`
  sections 1-4 (the channel, phone verification, settings); (3) which topic is video 2, and when the pilot goes out
  (LAUNCH.md section 5); (4) confirm or change what is on trial or proposed: the engine and its starting values
  (`ops/engine.json`), gate 11b, the 15-20 s end card, a cap on one title formula (13 of the 17 launch titles use
  "Explained Like You're 5": `channel/GROWTH.md` section 3).
- **Agents:** the engine says ASK: which topic starts next (the launch order says 11, NVIDIA; Albert may make 33,
  Berkshire after Buffett, the second video). On his word: `python3 scripts/engine.py start <#>` on the branch
  `video/<slug>`, then the research gate (yt-video-research skill). FIRST_CUT.md and QUALITY_STANDARD.md from step 1.
- Shorts stay on hold (Albert) and blocked until a 9:16 tool exists (ROADMAP "Before video 2", items 4 and 9).

## Key docs
- Brand skill: .claude/skills/capital-unwrapped-brand/SKILL.md (start here for anything visual or audio)
- Character sheet: https://claude.ai/artifact/Mb9686tg2esPYAdgE9cL8M ; design options with picks: https://claude.ai/artifact/3xXX3sYsouAYKY4waFFpw8
- Niche study, top 100 channels, thumbnails, niche cross-check, content structure: https://claude.ai/artifact/AAjTiBRz7xBHWovSEMACUU
- Video blueprints per category: https://claude.ai/artifact/BANREX79E34ZSUUeqami4U (repo copy: channel/blueprints/)
- Content mix and research gate: channel/CONTENT_GUIDE.md; research skill .claude/skills/yt-video-research

## Open questions for Albert
- The pilot's thumbnail A wording; the launch decisions; the title mix; the engine's starting values (see "Next step").
- Cadence: `channel/CHANNEL.md` says both "2-3 long videos a week" (Formats) and "start: 3 Shorts + 1 long video a week"
  (Cadence, TBD). With Shorts on hold, which one is the plan? Thirty videos is 10-15 weeks at 2-3 a week and 30 weeks
  at one a week (`channel/GROWTH.md` section 1: what thirty videos is worth).
- Switch on the daily engine pass and the monthly review (`ops/SCHEDULES.md`, both listed as OFF)?
- Automatic dubbing on or off (LAUNCH.md section 4).
- Claim @CapitalUnwrapped (create the channel) and register capitalunwrapped.com; choose the Google account that owns it.
- Start the YouTube API audit now (needed for public uploads via the API).
