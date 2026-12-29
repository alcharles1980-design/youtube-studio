# Launch: the one-time channel setup, and what must be true before the first upload

Albert, 13 Dec 2026 (system review). The channel does not exist yet; the pilot is ready. This is the checklist from
"no channel" to "first video public", in order. **Albert does every step in YouTube and Google himself** (accounts,
settings and uploads are his: ENGINE.md, the brakes); Claude prepares the text and files and ticks nothing here
without his word. YouTube facts and their sources: `channel/POLICY.md`, re-check of 13 Dec 2026.

## 1. Accounts and security
- [ ] The Google account that will own the channel is chosen; 2-step verification is on (the Partner Programme needs it later anyway); recovery phone and email set.

- [ ] (ours, proposed 15 Dec 2026, awaiting Albert; blocks nothing: ask `trademark-search`) A trade mark search for the name "Capital Unwrapped" is done or knowingly skipped by Albert (`channel/RIGHTS.md` row 10); nothing has searched it yet
- [ ] (ours, proposed 15 Dec 2026, awaiting Albert; blocks nothing: ask `second-owner`) A second owner or recovery route for the channel is decided (his own second account, and where a re-launch would start from: the masters and `ops/FALLBACKS.md`)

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
  (Dated line, 15 Dec 2026 ET (setup review): this check is needed before the first upload, not "later"; it is ask `financial-promotion-check` in `ops/asks.yaml`.)

## 7. First upload: what was missing (ours, proposed 15 Dec 2026, from review 08; every line is a proposal, awaiting Albert, and blocks nothing)
Order, so YouTube's waiting time starts first: (1) account, 2-step, recovery; (2) create the channel and claim @CapitalUnwrapped; (3) phone-verify and request Advanced features the same day; (4) picture, banner, watermark, description; (5) settings in section 4; (6) the financial-promotion check; (7) thumbnail A's wording and the mascot's face on thumbnail B; (8) the day and time (ask `upload-days`), the device, and which pair goes live first.
(Dated correction, 15 Dec 2026 ET (final fixes): the id `upload-days` in step (8) above is a typo for `cadence` in `ops/asks.yaml`. The line above is the old text, kept.)
- **No fallback was written if Advanced features are not granted.** Then there is no A/B test and no pinned comment. Proposal (ask `pair1-fallback`): publish with pair 1 anyway (title A with the thumbnail that does not repeat its words), write "no A/B test" in `status.md`, and start the test later on a video that is already public only if YouTube offers it (`channel/POLICY.md` records that A/B testing has conditions; read them again before relying on it).
- **The upload step paired title A with thumbnail A.** Our own title lint calls that pair a duplicate. Proposed: pair 1 from `metadata.json` `ab_test` (`channel/PRODUCTION_PROCESS.md`, correction under step 19).
- **How the 388 MB upload file reaches Albert is untried.** The pages say "sent into the conversation" (`channel/ENGINE.md`) and "on Hugging Face" (the pilot's UPLOAD.md). Proposal (ask `upload-device`): Albert names the device he will upload from; Claude puts the file where that device can reach it and writes the steps for it, with the desktop-only ones marked (the A/B test is desktop only: `channel/PACKAGING.md`). Until he names it, the route is untested.
- **Connect the new channel to the read-only analytics tools** on launch day, so the numbers need no typing (`projects/youtube-studio/ROADMAP.md`). Albert's yes needed.
- **What triggers the 48-hour, 7-day and 28-day checks:** nothing does while `ops/SCHEDULES.md` has them off; `scripts/scoreboard.py add` only logs numbers and sets no reminder. Proposal (ask `upload-reminders`): when the video id is logged, three one-off reminders are set (48 hours, 7 days, 28 days), each telling the analyst agent to ask Albert for the numbers.
- **Upload-day re-read:** the pilot's ledger has no re-check dates, so on upload day the "two things to watch" figures are read again by hand against their sources, and the result is written in `status.md`.
- **After upload (same day):** audience still "not made for kids"; captions track live; playlist; end screen from 16:35 in the pilot; the video id in `status.md`; `channel_created: true` in `ops/engine.json`; the contact email into `data/sources.yaml` (Albert, 14 Dec 2026: "Will be posted on the account." Our reading: the channel account's contact email).

## 8. The short list for the first upload (29 Dec 2026; ours, proposed, awaiting Albert; it replaces no line above)
The open questions were sorted again, for the SpaceX video as the first upload (ask `launch-first-video`). The pilot's and NVIDIA's own questions, and four about our workspace, moved to "later" in `ops/asks.yaml`; none was answered for him.

**Only Albert can do or answer these (9):**
1. Watch SpaceX v6: accept it, or say what changes; the two younger paintings of Musk; the rights notes, RIGHTS rows 17 and 18 (ask `spacex-v5-pictures`).
2. Yes to its title, both thumbnails and description.
3. SpaceX first? (ask `launch-first-video`)
4. Create the channel, verify it by phone, ask for Advanced features the same day (ask `create-channel`). Without the phone step a video over 15 minutes and our own thumbnail cannot go up. Without Advanced features the chapters and the source links in the description do not work (re-read 29 Dec 2026, POLICY).
5. Replace the two keys that were pasted in chat (ask `rotate-two-keys`).
6. Which country's rules on promoting financial products apply to him, and does he publish as himself or as a company (ask `financial-promotion-check`)?
7. The day and time, the publishing rhythm after it, and phone or computer (asks `cadence`, `upload-device`). The title and thumbnail test can only be started on a computer.
8. The contact email of the channel, which also goes in our requests to the SEC (ask `sec-email`).
9. The voice. We looked: the engine and the voice files may be used commercially, but nobody says where the voice am_fenrir came from, and a Google voice has the same name. Keep it, described only as a synthetic, AI-made voice, or move to a voice whose origin is written down: one of three donated voices (samples of 29 Dec 2026, `research/2026-12-29_voice_choice.md`) or his own recording? Two cautions on a donated voice: the maker's Acceptable Use Policy that its terms name could not be found, and a donor may withdraw (then no new video may use the voice). With a real person's voice as the reference, the statement "we did not clone or imitate any real person's voice" would be false and must not be used; the wording to use instead is in that file. (asks `voice-ai-disclosure`, `voice-switch-if-unclear`; `research/2026-12-29_launch_lookups.md`)

**One yes covers these safe settings (ask `launch-safe-settings`):**
- Not made for kids; Education; English; doubtful comments held for review; three playlists; automatic dubbing off.
- A second Google account of his as a second owner.
- The name: web, YouTube, app stores and the US register show no exact match (29 Dec 2026). He opens the register of his own country once, with the link in `research/2026-12-29_launch_lookups.md` B2, before he claims it.
- YouTube's AI question is answered Yes whenever a video has realistic AI pictures or painted real people.
- The voice is described only as "a synthetic, AI-made voice"; we never say it copies no real person. (Its origin stays unclear after the look-up: point 9 above.)
- The connected YouTube tools ask every time before they upload, change, publish or reply.
- No YouTube sign-in key is kept where an agent can read it.
- The channel's chats are opened on this project alone.
- On launch day the channel is connected to the read-only analytics tools; three reminders ask for the numbers (48 hours, 7 days, 28 days).
- Without YouTube's title and thumbnail test we publish with pair 1 and start the test later.
- After the first video, the next topics follow the launch order without a question each time.

