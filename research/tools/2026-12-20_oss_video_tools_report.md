# Open-source video repos as a parts bin for Capital Unwrapped (20 Dec 2026)

Read-only evaluation. Six repos were cloned with `git clone --depth 1` into /tmp/oss_eval/<name>, outside the repo. Nothing was installed and none of their code was run. The only network calls were the clones and two `npm view` lookups for package sizes. Nothing was written to youtube-studio. /tmp/oss_eval was deleted at the end.

## Standout finds
1. **HyperFrames uses the same design as our engine.** Both have a page that is a pure function of time, a headless Chromium that seeks it frame by frame, and FFmpeg. So HyperFrames gives us a library of recipes and a faster capture method, not a new ability. It can run our existing page unchanged: an `hf-seek` listener that calls our `render(e.detail.time)` is enough. Recommendation: **sit beside our engine, lend recipes. Don't replace it.**
2. **Two items in the brief are already built.**
   - The Whisper listen-back is `pipeline/qa/listen_check.py`: faster-whisper, plus a `--close` pass with medium.en for dates and names.
   - The FFmpeg final checks are `pipeline/qa/final_check.py`: LUFS, true peak, black frames, frozen frames, held picture, dead air and format.
   - Neither openai/whisper nor ffmpeg-skill adds much. From ffmpeg-skill, take only its per-platform spec table (Shorts, Reels).
3. **Shorts are blocked by our own rule.** QUALITY_STANDARD section 3 says no 9:16 tool exists yet: "do not improvise one inside a video's folder". The test Short must therefore be the first piece of a real Shorts tool in pipeline/. **claude-shorts is the wrong base:**
   - it crops talking-head footage using mediapipe face tracking;
   - it needs Remotion, PyTorch and a 1.5 GB faster-whisper large-v3 model;
   - it has had no commit since 10 Apr 2026.
   Our videos are graphics, so a Short should be a 1080x1920 re-layout rendered by our own engine. Worth taking from it: the Short-scoring rubric and the boundary-snapping logic (cut on a word, finish the sentence, add a silence tail).
4. **Security finds.** None is malicious, but each needs a guard:
   - **HyperFrames telemetry is on by default.** It sends to PostHog (us.i.posthog.com). Turn it off with `HYPERFRAMES_NO_TELEMETRY=1` / `DO_NOT_TRACK=1`.
   - **The HyperFrames core skill tells the agent to fire an `events` usage beacon** ("linked to your account if signed in").
   - **`hyperframes usage` reads ~/.claude/.credentials.json** (and the Codex and Grok equivalents). It sends the OAuth token only to api.anthropic.com/api/oauth/usage, and it asks for consent first. Never run it, and never pass `--allow`.
   - **The media-use skill pushes HeyGen sign-in and paid models**, and tells the agent "Don't volunteer prices". Reject it.
   - **The CLI fetches extra components:** chrome-headless-shell into ~/.cache/puppeteer, and a Parakeet speech model from Hugging Face if you run `models install`.
   - **explainer-video** uses edge-tts, which goes through Microsoft Edge's voice service by an unofficial route. Its README carries sponsor affiliate links (renoise.ai, openspeaker.ai with a referral code). Its folder names name the channels it imitates: coldfusion-empire, magnates-corkboard, sunnyv2-rise-fall.
   - **motion-graphics-skills**: both zips in downloads/ are empty (0 files).
5. **Disk is the real constraint.** Only 4.2 GB is free on /. The render preflight needs 6 GB. Free space before the proof test.

## Repo by repo
| Repo | Last commit | Licence | Weight |
|---|---|---|---|
| heygen-com/hyperframes | 20 Dec 2026 (1bdf01f) | Apache-2.0; NOTICE needed. GSAP 3.14.2 is the non-OSI "GSAP Standard License"; the registry blocks load it from jsDelivr; vendor it and read the terms. MPL / CC-BY parts are only in the studio and Parakeet (not needed). | Node ≥22.19 (we have 22.23.5), puppeteer-core plus its own chrome-headless-shell, FFmpeg; CPU is fine. WebGPU/3D falls back to SwiftShader (slow). npm package 28 MB unpacked. |
| charlie947/motion-graphics-skills | 11 Oct 2026 | MIT | Prompts only: 15 SKILL.md files, no code |
| iart-ai/motion-skills | 8 Dec 2026 | MIT | Mostly prose; `iart-local` is a Remotion 4.0.523 app that spawns claude/codex |
| doorlessai/explainer-video | 20 Dec 2026 | MIT, single author | Node, playwright-core, three 0.170, edge-tts |
| AgriciDaniel/claude-shorts | 10 Apr 2026 | MIT; Remotion has its own licence (free for an individual) | Node, Remotion, Python, PyTorch, mediapipe, OpenCV |
| kajisho5/ffmpeg-skill | 19 Dec 2026 | MIT | Python standard library plus FFmpeg; 120 MB clone (demos and site) |

**hyperframes**
- *What it is:* an HTML-to-MP4 framework: GSAP timelines, `class="clip"` with `data-start`, a seek per frame through Chrome's BeginFrame on Linux, workers running in parallel. Comes with a CLI and 213 registry blocks.
- *Take:*
  - the chart, number and map blocks as recipes: data-chart, mk-line-graph, mk-progress-stat, bar-chart-race, heatmap, us-map / world-map, flowchart, and the lt-* lower thirds;
  - the readability and layout ideas: the contrast audit, the layout and overlap audit, the 80% title-safe rule;
  - BeginFrame capture, as an idea to speed up our `shoot.py`, which takes one JPEG screenshot per frame.
- *Reject:* Studio, Pro, media-use, the HeyGen models, the `usage` / `auth` / `events` / `preview` / `open` / `skills` commands, `npx skills add`, apple-money-count and other brand-styled blocks, and reverse-any-video.
- *Risks:* the telemetry, the beacon and the credential reader in finding 4. The `prepare` script only runs lefthook if a .git folder exists. No pre/postinstall scripts were found in cli, engine, core or producer.

**motion-graphics-skills (charlie947)**
- *What it is:* prompt recipes. Every one ends with `npx skills add heygen-com/hyperframes` and `npx hyperframes render`.
- *Take:* the animated-chart four-state structure (start, change, hold, return) and the "values never rounded" and "re-inspect captured frames" steps. Light value.
- *Reject:* apple-launch-film and vox-explainer, which imitate named brands and channels, and the brand-intake flow.
- *Risks:* none in code; validate-skills.sh only lints markdown.

**motion-skills (iart-ai)**
- *What it is:* 10 skills synced daily from other iart-ai repos.
- *Take:* the `chart-animation` look rules: subject at about 80% of the frame, about six words a beat, no dashboard look, motion carried across cuts. They suit our rule R1 (15 picture changes a minute) and the readability goal. Also `lower-thirds` and `animated-infographic` as recipes.
- *Reject:* `iart-local` and `remotion-video`, and the ElevenLabs path in `talking-head-b-roll`.
- *Risks:* `transcribe.mjs` posts audio to api.elevenlabs.io when a key is set. `iart-local` spawns agents and `npx remotion browser ensure`.

**explainer-video (doorlessai)**
- *What it is:* 133 styles (Three.js, Canvas), each a `demo/index.html` driven by `stage.seekTo(t)`. Three.js loads from /node_modules through an importmap; there are no CDN calls.
- *The five styles to study* (folder names in brackets):
  - Editorial Finance & Compounding (wealth-compounding)
  - Market Conquest Map Timelapse (empire-territory-timelapse)
  - Investigative Evidence Board (magnates-corkboard)
  - Dark Tech Empire Documentary (coldfusion-empire)
  - Creator Rise & Fall (sunnyv2-rise-fall)
  - 3D Ponzi Liquidity Collapse (ponzi-pyramid-collapse)
- *Take:* the techniques only, e.g. one deposit traced through time, territory spreading on a map, a pin-and-string evidence board. Rebuild them in Canvas 2D or SVG inside our page_tmpl. There is no GPU here.
- *Reject:* the templates as they are, edge-tts and tts_align.py, the MCP server, repo-ingest (it clones repos and calls the GitHub API), the captions, the audio mix, and every "inspired by <channel>" look.
- *Risks:* the sponsor and referral links; the repo exists to clone named creators' styles, which is the same risk YouTube's inauthentic-content rules target.

**claude-shorts**
- *What it is:* faster-whisper transcription, then LLM scoring of segments, boundary snapping, face-tracked reframing, Remotion captions and export.
- *Take:* `references/scoring-rubric.md` (hook 30%, standalone sense 25%, ...) and `snap_boundaries.py` as reading material.
- *Reject:* setup.sh and install.sh. setup.sh pip-installs PyTorch (CUDA when it finds an NVIDIA GPU) into ~/.shorts-skill. install.sh copies the skill into ~/.claude/skills/shorts.
- *GPU:* it suggests an NVIDIA card, mainly for large-v3 transcription. We have 2 CPUs and no GPU, so on CPU it would be slow. We don't need it, because our sentence timings are known exactly.

**ffmpeg-skill**
- *What it is:* 41 FFmpeg tools in Python's standard library, plus an MCP server.
- *Take:* the platform spec table in `scripts/check.py` (shorts, reels, tiktok) to add a `--platform shorts` check to final_check. Optionally its `--content` silence and black rules, which we already have.
- *Reject:* the rest, and `npx ffmpeg-skill setup`.
- *Risks:* nothing seen: no outbound HTTP in the scripts, and `install.js` only finds Python and FFmpeg.

## HyperFrames vs our engine
Our engine (`pipeline/render/engine`):
- `build.py` turns spec.py plus `sentences.json` into `page_tmpl.html`, which defines `render(t)` / `TOTAL`;
- `shoot.py` drives Playwright Chromium at 1920x1080 and 30 fps (one JPEG screenshot per frame, piped to libx264), with `--part` splits;
- `chunks.py` caches each paragraph;
- `render_video.py` joins the parts, adds the voice, and runs final_check.

HyperFrames has the same pipeline plus a GSAP clip format, BeginFrame capture and an editor. Replacing ours would throw away:
- the beat-from-sentence build;
- the chunk cache, which re-films about 3 paragraphs instead of about 80 minutes;
- every QA tool keyed to our page (seam stills, holds, pace, overlap);
- the Buffett v6 benchmark parity;

and would add Node, GSAP and telemetry. **Recommendation: sit beside it.** Use HyperFrames only as a sandbox to try a recipe quickly. Port each winner into `page_tmpl.html` as a new scene kind (additive, so the chunk cache still works). Later, test BeginFrame capture in `shoot.py` for speed. Switching engines is Albert's decision, and nothing found here argues for it.

## Proof test plan (not run)
**Moment:** NVIDIA hook, 0.0-10.3 s: "215.9 billion dollars... 31 times what it sold nine years before" (voice/hook_sentences.json). It is a number moment, and that video's open pace problem (10.0 changes a minute against 15) makes a faster version easy to judge. Compare all three against the same seconds of the current v2 cut. Everything is in Paper Edition: #F7F5F0, ink #121212, red #C8322A, yellow #FFD23F, Anton plus Inter, paper grain, The Analyst face. Use only the ledger numbers: $6.9bn to $215.9bn, 31x, fiscal 2017 to 2026.
- **A. HyperFrames scene.** In /tmp/hf_test:
  - `npm i --ignore-scripts hyperframes@0.10.57`, with `HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1` in the environment;
  - `npx hyperframes browser ensure` (or point it at the Chromium Playwright already has);
  - vendor gsap.min.js 3.14.2 and the fonts into assets/;
  - build one composition from the data-chart and mk-progress-stat patterns (a count-up from 6.9 to 215.9 and a 31x stamp);
  - `npx hyperframes render`.
  - *Footprint:* about 200-300 MB node_modules (an estimate; the CLI package alone is 28 MB) plus about 170 MB of chrome-headless-shell. Cost $0. 300 frames is a few minutes on 2 CPUs.
- **B. Restyled recipe.** iart chart-animation's "staircase fills the frame" idea: one step for each fiscal year, the big number counting with the line. Write it as a new scene kind in a *copy* of page_tmpl.html in /tmp and film it with our `shoot.py --range`. No install.
- **C. Restyled explainer-video technique.** wealth-compounding's "follow one deposit" idea: one 2017 dollar of sales becomes 31, drawn in Canvas 2D or SVG in our page and filmed by `shoot.py`. No three.js needed; if a 3D look is wanted, vendor three.module.js (MIT) only.
- **Test Short.** 0-25 s of the hook (the question included) re-laid at 1080x1920:
  - a scratch copy of `shoot.py` with a viewport argument (the original hardcodes 1920x1080);
  - the existing hook audio;
  - burned-in captions placed from `voice/hook_words.json`, which are exact timings, so no Whisper is needed;
  - `final_check.py --expect-size 1080x1920`, plus the ffmpeg-skill Shorts spec rules.
  - Before it goes to Albert, the rules need a new spoken first line and the Short's own gates. It also has to be built as a pipeline tool, not inside the video folder (QUALITY_STANDARD section 3), which needs Albert's go-ahead to lift his 13 Dec Shorts "hold".
- **Before starting:** free about 2 GB or more of disk (4.2 GB is free; the preflight needs 6 GB). The whole test runs locally at $0, inside the $3 limit.
