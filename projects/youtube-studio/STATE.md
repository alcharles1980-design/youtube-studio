# YouTube Studio: current state (updated 2026-12-14, early morning ET)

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

## The skeleton, what is ours, and the evidence behind every rule (Albert, 14 Dec 2026: "put this structure in place comprehensively so that it's followed every time")
The gap audit that led here: `research/2026-12-14_gap-audit.md` (an independent agent's 18 findings and what was done).
- **What every video must add: `channel/VALUE.md`.** A promise kept (three "After watching" lines in `brief.md`), our
  own data (pulled from a primary source and kept with a manifest), our own analysis (a `kind: own` sum), the mechanism,
  what to watch next. `contract_check.py` (VALUE, SOURCES lines) warns while the script is written and **stops a voice
  job or render** without them. Usefulness is tested by a fresh agent: `pipeline/qa/value_review_prompt.md`.
- **Where facts come from: `data/SOURCES.md`** (and `data/sources.yaml`): every kind of fact, its primary source, how
  the pull is kept, and whether it may be shown. **`python3 pipeline/facts/facts.py company <TICKER> --out content/<folder>`**
  pulls a company's yearly figures from its SEC filings (run on NVIDIA, Apple, Alphabet, Microsoft, Walmart, Coca-Cola, Berkshire; one tag per series,
  profit and equity always the shareholders' own; two fresh reviews caught two wrong versions before the merge); `series treasury:debt`, `series fred:<id>`; the BLS call
  works without a key for the last 10 years (a free key in `BLS_API_KEY` lifts the daily limit). A price a company's own filing states may be shown; a market-data service's
  prices have **no cleared source for showing** (Albert's decision).
- **Albert's decisions of 14 Dec 2026:** (1) on prices he wrote "Can we use only figures a company's own filing states are
  cleared?"; our reading: prices on screen are only those figures, and no licensed price source is bought for now. (2) "We can use results from our research lab, but we can also run our own research for the video and
  use that": results only, kept with `python3 pipeline/facts/facts.py keep ...` and written in the ledger as `kind: own`
  with `study`, `method`, `saved` (`data/SOURCES.md`, "Our own research": the five conditions there are ours, on trial; `templates/video_study.md`). (3) On the title mix: "we will edit those as we go along" (our reading: no cap
  rule; each planned title is looked at again when its video is made). (4) Our own YouTube research tools first
  (`pipeline/research/`: `prevideo.py`, `ytr.py`, `watch_notes.py`); the NexLev and vidIQ connectors only when he asks.
  Later the same day: video 2 is NVIDIA (topic 11); the handling rules for our own research are confirmed ("Confirmed we can
  use what I said plus our research lab for specific data and content"); no paid Gemini key; the SEC contact address "will
  be posted on the account" (the channel's email, once it exists).
- **What each rule rests on: `channel/EVIDENCE.md`.** 24 rules graded A-E (the letters borrowed, their meanings set on
  that page). Nothing is A (nothing is published); most structure rules are D. A rule stays in force; the grade says how hard to hold it when our results disagree.
- **How the skeleton for each type is found and tested: `research/structure/README.md`.** Codebook, two coders, a table
  (`videos.csv`), `pipeline/research/structure_study.py` (validate, agree, merge, add, compare, ours). Done: the ten hit
  videos of 12 Dec coded twice (13 of 17 fields reliable; `agreement.md`, `reliability.json`; `compare` skips the other four). **Waiting: the first full study, company
  stories, 18 videos (`sample_A.csv`): the free transcript allowance returns on 17 Dec; vidIQ could do it now for 90
  of 100 credits (Albert's call).**
  **Since 14 Dec 2026: with our own watch route** (`pipeline/research/watch_notes.py`; 34 parts, 20 a day free): the notes go to
  `research/structure/notes/A/`, then two coders, `agree --write`, `merge`, `compare A --write`.
- Every blueprint has a **version and an Evidence block**; every video records its **structure choices** and one
  planned change (`outline.md`, `metadata.json`); results are read by them (`structure_study.py ours`, `scoreboard.py report`).
- **Trust after publishing: `channel/POLICY.md`, third read:** corrections (log: `business/corrections.csv`), the
  upload-day check (`contract_check.py --stage upload`; `stale_after` in the ledger), complaints and legal letters,
  living people and accusing words, no company logos by default.
- **Blocked:** economy-news videos (no 48-hour lane). **Decisions waiting on Albert:** the list at the end of the gap audit.

## The team, the claims ledger and the training loop (13 Dec 2026; all ON TRIAL until Albert confirms each part)
From the agents-and-tools research (`research/2026-12-13_agents-and-tools.md`). Nothing here replaces a gate or a rule.
- **A specialist for every stage: `channel/TEAM.md`** (15 agent files in `.claude/agents/`): showrunner, scout,
  source-researcher, story-editor, scriptwriter, cold-reviewer, fact-checker, voice-producer, art-director,
  render-engineer, qc-inspector, packager, compliance-officer, analyst, coach. `python3 scripts/engine.py next` prints
  `agent:` with the one to use. The reviewers cannot edit (their tool lists have no Write or Edit; the repo check holds this).
- **The claims ledger: `claims.yaml` in each video's folder** (format and field guide in `content/_template/claims.yaml`;
  worked example for the pilot's hook). Rule on trial: nothing is said in a script that has no row in the ledger.
- **Contract checks between stages: `python3 pipeline/qa/contract_check.py content/<folder> --stage script | voice | render`**
  (numbers and quotes against the ledger, each row's value against its words, our own sums worked out again, amounts
  in words listed to be read, new names for the voice, lines against the script, pictures against paragraphs, numbers on screen, timings). Boxes for each are in the template's status.md.
- **Handoff note** per stage: `content/<folder>/handoff/` (template: `content/_template/handoff/_note.md`).
- **Training (`evals/README.md`):** a lesson becomes a test. `python3 scripts/evals.py run` (99 cases, also run by the repo
  check), `lessons --write` (`evals/LESSONS_INDEX.md`: of 58 lessons, 2 proven by a test, 29 name a tool, 27 words only), `log` (one
  row per finished section in `evals/gate_log.csv`, from video 2), `scorecard`. Levels: `evals/levels.yaml` (all L0, draft:
  none has made a video yet). A specialist's file changes only through the coach and the tests; skills keep the
  skill-smith route (`learning/LOOP.md`) too.
- **Review pack:** `python3 pipeline/qa/review_pack.py content/<folder> <phone copy>`: the opening, one clip from every
  chapter at its riskiest moment, the riskiest of the rest, the end card; about three minutes. An addition to Albert's
  full watch, not a replacement. Made for the pilot's v6 (list in its `audits/`; the film was sent to Albert in chat).
- **Voice engine pinned:** Chatterbox is archived by its maker. `job_full.py` installs 0.1.7 and loads the weights at a
  fixed revision; a one-line test job gave back the pilot's own take exactly. Not done (Albert's call): our own copy of
  the weights (3.2 GB); a blind test of a successor voice. `pipeline/voice/README.md`, "The pin".
- **Policy facts updated** (`channel/POLICY.md`, second read): API uploads are no longer forced to private (2 Nov 2026);
  the November 2026 wave against look-alike channels (second-hand); a real person never says words the source does not have.
- **First real test: video 2.** What to judge afterwards: ROADMAP, "After the agents-and-tools research", item 1.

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
  sections 1-4 (the channel, phone verification, settings); (3) which topic is video 2 (**answered 14 Dec 2026: "Lets do nvdia next", topic 11**), and when the pilot goes out
  (LAUNCH.md section 5); (4) confirm or change what is on trial or proposed: the engine and its starting values
  (`ops/engine.json`), gate 11b, the 15-20 s end card, a cap on one title formula (13 of the 17 launch titles use
  "Explained Like You're 5": `channel/GROWTH.md` section 3; **Albert, 14 Dec 2026: "we will edit those as we go along"; our reading: no cap rule,
  each title is looked at again when its video is made**).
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
