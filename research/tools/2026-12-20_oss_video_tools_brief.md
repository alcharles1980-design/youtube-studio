TASK: Evaluate a set of open-source video repos and take only their useful parts into youtube-studio for Capital Unwrapped. Treat them as a parts bin, not a new pipeline. Our own voice, scripts, research step, review process and Paper Edition look stay in charge.

FIRST, BEFORE ANYTHING ELSE
- Tell me what youtube-studio currently renders scenes with (Remotion, our own HTML/Canvas, FFmpeg only, etc.). Switching render engines is a bigger decision than adding a tool, so I decide that, not you.

REPOS IN SCOPE (in priority order)

1. HyperFrames (github.com/heygen-com/hyperframes), the main candidate for animated scenes
   - What it is: agent-written HTML/CSS/JS rendered to MP4 by a headless browser + FFmpeg, one exact frame at a time, so no dropped frames. Backed by HeyGen, Apache-2.0. Includes a motion-graphics skill (kinetic type, stat count-ups, lower thirds) and a Remotion-to-HyperFrames converter.
   - Take: the open-source framework and skills as our scene engine for infographics, charts, number count-ups and text on screen. This serves our rules: faster animation, and something readable on screen at all times.
   - Don't take: the $25/month Pro plan or its paid video/voice/music models. We have our own.

2. Motion-graphics skill packs, used as recipes on top of the scene engine
   - charlie947/motion-graphics-skills (every frame is code, no AE or video generator)
   - iart-ai/motion-skills (~50 skills incl. kinetic typography, data-driven charts, explainers). Ignore its paid iart.ai service/MCP.
   - Take: chart, timeline, map and number-animation recipes, fully restyled into Paper Edition with The Analyst.

3. doorlessai/explainer-video (132 Three.js/WebGL/Canvas templates, each imitating a named YouTube channel's style; MIT; single-person account; promotes a sponsor)
   - Study first: Editorial Finance & Compounding, Market Conquest Map Timelapse, Investigative Evidence Board, Dark Tech Empire Documentary / Creator Rise & Fall, 3D Ponzi Liquidity Collapse.
   - Take: scene techniques only, restyled so nothing resembles the original creator's channel.
   - Don't take: its edge-tts voice (worse than our Fenrir/Chatterbox, and it uses Microsoft Edge's voice service through an unofficial route with unclear commercial terms); its pipeline, prompts, captions or audio chain; any template used as-is or any "inspired by <channel>" look. Thousands of people have the same templates, and as-is use matches the templated/mass-produced pattern YouTube's inauthentic-content rules target.

4. Claude Shorts (github.com/AgriciDaniel/claude-shorts), our Shorts funnel
   - Takes clips from a long video, adds animated captions (Remotion) and exports for Shorts/TikTok/Reels.
   - Take: the workflow for cutting 3-5 vertical Shorts from every long video, each pointing to the full video. Use our own caption styling.
   - Note: it recommends an NVIDIA GPU. Check cost/speed on our setup.

5. Helpers
   - Whisper (openai/whisper): add an automatic check that transcribes each finished render and compares it with the script, to catch mispronounced years, wrong numbers and dropped words before release.
   - FFmpeg skill (kajisho5/ffmpeg-skill, local, no API keys): use for final quality checks (loudness, length, resolution, platform exports) only where our pipeline doesn't already do these.

SKIP (and why)
- MotionClone: a research model that copies motion from a reference video into AI-generated video. It needs a heavy GPU and copies other people's footage, which goes against our originality goal.
- yt-dlp: research use only (pulling transcripts, studying a competitor's structure). Downloading from YouTube breaks its terms. Never reuse downloaded footage in our videos.
- Three.js skills: only if we decide we need 3D scenes. explainer-video already covers that.
- Ghost Editor (a markdown editor) and "Awesome Skills" (a list of links): not relevant.

HOW TO DO IT
1. Clone each repo into an isolated scratch folder OUTSIDE youtube-studio. Don't run `npx skills add` or any install script into our repo or globally until you've read the code (package.json, setup/install scripts, anything that runs on install or calls the network). Report anything suspicious.
2. Keep every compute run within the $3 limit. Local rendering should cost nothing. Ask me before anything above that.
3. Proof test: render ONE moment from the NVIDIA video three ways (a HyperFrames scene, a restyled motion-graphics recipe, a restyled explainer-video technique) all in Paper Edition, plus one test Short cut from the NVIDIA video. Send me the clips to compare with the current cut.
4. Only after I approve: add the chosen pieces to youtube-studio as reusable scene components or skills. Keep the licence notices in a THIRD_PARTY file (MIT and Apache-2.0 both require this).
5. Follow all existing repo rules: improvements are additive only and never overwrite, independent review, up to 7 review rounds, and update the handoff docs, skills and agent checklists so any new chat or AI can continue.

REPORT BACK
- Standout finds up front: which repos/parts are worth adopting and why
- What youtube-studio currently renders with, and whether HyperFrames should replace or sit beside it
- What you took, what you rejected, and any risks found in the code
- The test clips and test Short, with your recommendation