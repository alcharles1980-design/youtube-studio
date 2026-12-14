# Launch: the one-time channel setup, and what must be true before the first upload

Albert, 13 Dec 2026 (system review). The channel does not exist yet; the pilot is ready. This is the checklist from
"no channel" to "first video public", in order. **Albert does every step in YouTube and Google himself** (accounts,
settings and uploads are his: ENGINE.md, the brakes); Claude prepares the text and files and ticks nothing here
without his word. YouTube facts and their sources: `channel/POLICY.md`, re-check of 13 Dec 2026.

## 1. Accounts and security
- [ ] The Google account that will own the channel is chosen; 2-step verification is on (the Partner Programme needs it later anyway); recovery phone and email set.
- [ ] The Kie.ai and Gemini keys that were pasted in chat are rotated and stored in Supabase `app_config` (`integrations/SECRETS.md`; `playbooks/operations/key-rotation.md`).
- [ ] Domain capitalunwrapped.com registered (optional for launch).
- [x] GitHub, youtube-studio repo > Settings > General > Pull Requests: **"Automatically delete head branches"** ticked by Albert, 13 Dec 2026 (checked through GitHub the same night: on).
- [x] The old merged branches deleted: Albert ran Actions > "Delete merged branches" on 13 Dec 2026, 22:45 ET (87 deleted; `main` and `v5-build` remain). The job stays for later use (`.github/workflows/delete-merged-branches.yml`; it runs only when pressed). `v5-build` (2 commits never merged) was compared with main on 13 Dec 2026: its one useful item, `pipeline/audio/anchor_punches.py`, was brought into main; Albert deleted the branch the same night (checked: `main` is the only branch).

## 2. The channel
- [ ] Channel created: name **Capital Unwrapped**, handle **@CapitalUnwrapped** (free on 12 Dec 2026; check again). When Albert says it exists, set `channel_created` to true in `ops/engine.json` (the board then stops saying nothing can be uploaded).
- [ ] Picture `channel/brand/kit/icon-800.png`, banner `channel/brand/kit/banner-2560x1440.png`, video watermark `channel/brand/kit/watermark-150.png` (the watermark is a subscribe button on every video).
- [ ] Description (draft for Albert to edit): *"Capital Unwrapped explains how money really works, through the stories of famous companies, the people behind them and the times it all went wrong. Every number is sourced and dated. Researched, written and directed by Capital Unwrapped; illustrated and narrated with AI tools. Educational only. Not investment advice."*
- [ ] Country and a contact email set.
  - Asked on 14 Dec 2026 for a real contact address for our SEC data requests (`data/sources.yaml`, `sec_user_agent`), Albert answered: "Will be posted on the account." Our reading: it is the channel account's contact email. When this box is ticked, put that address in `sec_user_agent`; until then the placeholder stays.

## 3. Feature access (without these the pilot cannot go up as planned)
- [ ] **Phone verification** (Studio > Settings > Channel > Feature eligibility > Intermediate): needed for videos over 15 minutes (the pilot is 16:44) and for custom thumbnails.
- [ ] **Advanced features** requested (same page): needed for the title-and-thumbnail A/B test and the pinned comment. YouTube grants them from channel history, or at once with ID or video verification where it offers that.

## 4. Channel-wide settings
- [ ] Audience: **"No, set this channel as not made for kids"** (Settings > Channel > Advanced settings). Drawn characters are one of YouTube's signs of a children's video, and a video YouTube marks "made for kids" loses comments, end screens, personalised ads and A/B tests.
- [ ] Upload defaults: category Education; video language English; comments "hold potentially inappropriate comments for review".
- [ ] Playlists made, one per pillar: **Company Stories**, **Founders and Investors**, **Money Disasters** (extras join the nearest one).
- [ ] Decision: automatic dubbing on or off (Settings > Upload defaults > Advanced). Off is the safe start; turn it on for one video and listen before trusting it (GROWTH.md section 7).

## 5. The first upload (the pilot, `content/2026-12-12-buffett-real-engine/`)
- [ ] Everything in its `UPLOAD.md`, including the "Upload-day extras" block: captions file, audience, the facts for YouTube's AI question, playlist, end screen, A/B pairs, pinned comment.
- [ ] After it is public: the audience line still says "not made for kids"; the captions track is there; the video id is written into its `status.md`; `scripts/scoreboard.py add ... 48h` two days later (GROWTH.md section 5).

### Two open decisions about the launch (Albert)
1. **When.** Searches for Warren Buffett rose 511% after his death on 1 Dec 2026 (CONTENT_GUIDE section 2), and that
   interest fades by the week. Recommendation: publish the pilot as soon as sections 1-4 are done, rather than waiting
   for a second video.
2. **What the pilot points to.** Its end card says the next video is "What happens to Berkshire Hathaway now Buffett is
   gone?" (topic 33), which is sixth in the launch order; NVIDIA is second. Until a second video is public the end
   screen can only offer Subscribe and "Best for viewer". Options: (a) make topic 33 the second video, so the promise
   is kept and the Buffett interest is used twice; (b) keep NVIDIA second and accept the mismatch on the pilot.
   Recommendation: (a). The launch order is Albert's (CONTENT_GUIDE section 6); nothing changes until he says.

## 6. Later, when the numbers arrive
- [ ] AdSense account linked and tax details filled in, ready for the application at 1,000 subscribers and 8,000 watch hours (4,000 if applying before 1 Feb 2027).
- [ ] Optional: a Google Cloud project, OAuth and YouTube's API audit, so uploads can be automated (`integrations/youtube.md`). Until the audit passes, API uploads stay private, so Albert uploads by hand. **(Changed 2 Nov 2026: API uploads from an unaudited project are no longer forced to private, and default to public when no privacy setting is sent: `channel/POLICY.md`, second read, point A. Albert still uploads by hand; any upload tool must set private itself and be run only by him.)**
- [ ] Albert checks the financial-promotion rules of his own country **before launching** (POLICY.md, "Money topics"; this line said "before the channel earns" until 14 Dec 2026: the stricter wording wins). We explain and never advise, which keeps most such rules away, but the check is his.
