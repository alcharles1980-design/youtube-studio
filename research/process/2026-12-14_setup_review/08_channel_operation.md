# 08. Channel operation: is everything needed to publish, grow and earn present, and is the machine built to ship?

Reviewer 08 of 11 (the operator of a faceless YouTube channel business) · read-only · 14 Dec 2026
Repo `/home/claude/youtube-studio`, branch `process/setup-review`, commit `16f6db0`. The branch moved twice while I
worked, to `5aeb541` (CI set-up lines in `.agent-team.yaml` and `requirements-tests.txt`, and a new `scripts/clock.py`);
nothing below depends on them. The disk also changed under me: see G9.
Every finding carries its evidence. Where a line is my judgement and not a fact from the repo, it says "(judgement)".

## Verdict

**The making side is real. The shipping side is still paper.** One 16:44 video is finished, approved by Albert, fully
packaged and safe on Hugging Face (I listed the store: the upload file, the master, both thumbnails and the voice are
there), made for about $2.40. A second video went from a topic to its first opening test in under five hours.
But there is no channel, no upload, no number has ever gone through the scoreboard, and **no date exists anywhere**: 35
topics, 35 blank publish dates, cadence "TBD". In three days the repo gained 316 commits, 28 agents, an 89-box checklist
and about 56,000 words on the pages AGENTS.md names as reading, and published nothing.

**The bottleneck is not the gates and not the renderer. It is the queue to Albert.** His open asks (about 30) sit in at
least twelve places with no order. The oldest one that blocks a finished video (one thumbnail wording, asked 13 Dec
21:30) went unanswered through a day on which he gave at least ten other recorded answers. And the machine stops while
it waits: on 14 Dec no commit was made on any branch for 11 h 16 min, with room for a second video, because starting a
topic needs his word each time. At HEAD the engine has also stopped itself: a format rule added at 22:29 marks the
pilot's opening approval as invalid, so `engine.py next` answers WAIT for everything.

None of this needs a lower standard. It needs **one page for Albert, one launch sitting, a handful of things decided
once, work in parallel up to the opening, a disk that is watched, and a calendar.**

### The numbers that matter most
| | |
|---|---|
| Pilot, first script commit to final v6 | 37 h (12 Dec 04:28 to 13 Dec 17:31 ET), 6 versions, 7 script drafts |
| Pilot, time since v6 was finished | 29 h at the time of this review (waiting on one thumbnail wording and the channel) |
| Video 2, start to first opening test sent to Albert | 4 h 57 min (02:41 to 07:38 ET, 14 Dec) |
| Video 2, waiting for his answer on opening test v1 | 12 h 25 min (07:38 to 20:03 ET); no commit on any branch 08:50 to 20:04 |
| Video 2, his next two answers | 7 and 8 minutes after each file was made |
| Fresh-agent reviews on video 2 in one day | 28 (7 scorecards, 9 fact reviews, 4 viewer tests, 4 picture reviews, 3 outline reads, 1 sweep) |
| Albert's notes on video 2 so far | 5 on the first 25 seconds across three opening tests, plus 1 on the process (the target for a whole video is 4 or fewer: ROADMAP.md:70) |
| Albert's touches per video in the template | 9 boxes of his, plus numbers at 48 h, 7 d, 28 d and the A/B result: about 13, not "five" |
| Free disk in this workspace | 2.0 GB (98% used) at 22:55 ET; 15 GB (81%) at 23:15, after two old render folders were removed by someone else during the review; a render's work folder is 8 to 9 GB |
| Published videos / channel / dated plan | 0 / none / none |

---

## 1. The path from idea to money

"Run for real" means it ran on a real video in this repo. Nothing has ever run against YouTube.

| Step | Status | Evidence | What is missing |
|---|---|---|---|
| Topic research | **exists and was run for real** | video 2: `content/2026-12-14-nvidia-jensen-huang/research/`, status.md:14-17; pilot's was written after the fact (pilot status.md:12) | search trends could not be refreshed for video 2 (HTTP 429, status.md:14); rival coding waived (status.md:20) |
| Script | **run for real** | pilot draft 7; video 2 draft 5d: 87, facts PASS, viewer test PASS (status.md:42-48) | the 85 mark took 7 scored rounds on video 2 (`audits/`), 3 rounds and an accepted 80 on the pilot |
| Voice | **run for real** | pilot v5/v6 ($1.97, `sessions/costs.csv`); video 2 hook voiced; body takes made on a superseded draft | body voice to redo (status.md:60-85 all open again) |
| Pictures | **run for real** | pilot: 63 backgrounds in git; video 2: 4 review rounds (16, 13, 5, 9 REAL: `evals/gate_log.csv`) | done before the opening was approved, so partly stale (PRODUCTION_PROCESS.md:57-58; fixed for next time by Phase 2b) |
| Render | **run for real** (pilot v1 to v6); video 2: opening only | `audits/2026-12-13_final_check_v6.md`; ~80 min for a full render on 2 CPUs (PILOT_LESSONS.md:73) | no free-space check; the disk was down to 2.0 GB free at 22:55 ET (G9) |
| Package: title A/B, two thumbnails, description, tags, chapters, pinned comment | **run for real** (pilot) | pilot `metadata.json`, `UPLOAD.md`, `packaging.md`, `thumbnail/` (0.59 MB and 1.27 MB, under YouTube's 2 MB) | gate 11b still open on thumbnail A (pilot status.md:75-76); typo in the description (S5) |
| Captions file | **run for real** | pilot `captions.srt`, 271 captions from the voice timings (UPLOAD.md:71) | never uploaded |
| End screen | **exists, never run** | UPLOAD.md:75 (start at 16:35) | pilot's end card holds 8.8 s against the new 15-20 s aim (waived); it promises a video that is sixth in the launch order (LAUNCH.md:40-44) |
| Info cards | **missing** | no mention found (`grep -i "info card"` over `channel/`, the template, `projects/`) | low value with one video; note it and move on |
| Altered-content disclosure | **exists, never run** | UPLOAD.md:5-7 and :73 (answer "No", with the facts; the description says how it is made) | none |
| Upload sheet; who uploads | **exists, never run**; Albert, by hand | UPLOAD.md; `scripts/export_video.py` makes `02 Publish/` and a PDF; PROJECT.md:28 | the 388 MB file's route to his device is untried ("sent into the conversation", ENGINE.md:109, or "on Hugging Face", UPLOAD.md:3); which steps need desktop Studio; which pair goes live first (G2) |
| Scheduling | **missing** | pilot `metadata.json`:55-56 (`"privacy": "private"`, `"publish_at": null`); no publish day or time on any page | G5 |
| Shorts | **missing** (on hold by Albert; blocked on a 9:16 tool) | QUALITY_STANDARD.md:103-105; ROADMAP.md:11-12 | known; not a blocker for the first ten long videos |
| Community or social posts | **missing** (deferred on purpose) | ROADMAP.md:45 "decide after 5 videos"; the export already makes chapter stills "for community posts and socials" (export_video.py:180) | fine for now |
| Analytics at 48 h, 7 d, 28 d | **exists, never run** | `scripts/scoreboard.py`; `business/scoreboard.csv` holds a header only. I ran it on made-up numbers in a scratch copy: it logs, refuses numbers that cannot be right, and prints LOW CLICKS / LOW HOLD / BREAKOUT from three videos | numbers are typed from Albert's screenshots (GROWTH.md:76-81); nothing triggers the check (schedules OFF: ops/SCHEDULES.md:10-11) |
| Reading retention | **exists, never run** | `yt-retention` skill; analyst agent | the retention-map script is "to write" (ROADMAP.md:80-81); no column for viewers at 0:30 (G10) |
| Feeding results back into topics, titles, rules | **exists, never run** | GROWTH.md:83-108 (five rules, monthly review); `structure_study.py ours` | untested until three videos are public |
| Monetisation requirements, with a dated plan | requirements **exist**; dated plan **missing** | GROWTH.md:10-31; POLICY.md:44-52; TRACKER.md:9 | no cadence, no target month, no line on applying before or after 1 Feb 2027 other than "plan on 8,000 hours" (POLICY.md:52) |
| Cost per video | **run for real**, with faults | pilot about $2.40 (pilot status.md:108); `sessions/costs.csv` | the per-video brake sees $0.20 of video 2's $1.46 (G10); Albert's minutes and the agents' compute are not counted |
| Storage and backup of masters and project files | **run for real for the pilot** | Hugging Face listing (read-only, this review): 10 files, 2.72 GB, incl. `final/upload-1080p.mp4` 388.3 MB, `final/master-1080p.mp4` 2,122 MB, `brand/voice/fenrir_ref.wav`; git remote holds `de03d40` (`git ls-remote`) | one durable copy only, history squashed (media.json note); video 2 has nothing stored (S1, S2) |
| Content calendar with dates | **missing** | `content/topics/2026-12-12_first-30-topics.csv`: a "Publish date" column, blank on all 35 rows; CHANNEL.md:14 "Cadence: TBD" | G5 |

---

## 2. Throughput

### What the history says (`git log --date=iso`, `evals/gate_log.csv`, each video's `audits/`)
| | Pilot (Buffett) | Video 2 (NVIDIA) so far |
|---|---|---|
| Calendar days | 2 (12-13 Dec); 37 h from first script commit `707e006` to v6 `0d60e3d` | 1 (14 Dec); 20 h from `2902b0a` to `16f6db0` |
| Hours with commits | most of both days | 8 h 42 min in two blocks (02:41-08:49 and 20:05-22:39 ET) |
| Hours with no commit on any branch | not measured | 11 h 16 min (08:49-20:05), waiting for his answer on opening test v1 |
| Versions | 6 full renders (v1 12 Dec 12:34, v3 "final" 19:35, v4 13 Dec 00:43, v5 05:59, v6 17:31) | 4 opening tests; no full render |
| Script drafts | 7 | 11 (1a, 1, 2, 3, 4, 4b, 4c, 5, 5b, 5c, 5d) |
| Scored script reviews | 3 rounds; stopped at 80; accepted for the pilot only | 7: 80, 83, 83, then 86, 86, 86, 87 |
| Other fresh reviews saved | flow review, two sound audits, fact review of draft 7 (FAIL on three word claims, accepted), compliance review | 9 fact reviews, 4 viewer tests, 4 picture reviews, 3 outline reads, 1 whole-video sweep (38 REAL the scored rounds had missed) |
| Rounds per stage (gate log) | not logged (the log starts with video 2) | scout 1, source-researcher 1, story-editor 4, scriptwriter 6, cold-reviewer 4, fact-checker 6, art-director 4, render-engineer 3; first-pass yes on 2 of 8 |
| Albert's notes | 8 on v5, none on v6 ("really good") | 6 rows in the gate log: 5 on the opening, 1 on the process |
| Work made stale | 3 "final" versions replaced as the standard rose | body pictures (4 rounds) and body voice (4 jobs, about $1.20) made before the opening was approved |
| Published | no | no |

Repo as a whole: first commit 11 Dec 22:29 ET; 316 commits in three days, 102 of them merges. On 14 Dec, 62 commits
touched a video folder and 40 touched the process (`channel/`, `pipeline/`, `scripts/`, `tests/`, `evals/`, `.claude/`;
a commit can count in both).

### What the true bottleneck is
1. **The queue to Albert (first, by a distance).** When he is there, he answers in minutes (v2 and v3: 7 and 8 minutes).
   When he is not, everything stops: 12 h 25 min for opening v1; 29 h and counting for the pilot. The design makes this
   worse in three ways. Each video is one line of work, so one unanswered ask idles it. Starting another video also
   needs his word (`ops/engine.json`:8 `start_without_asking: false`), although he set the launch order on 13 Dec
   (CONTENT_GUIDE.md:162) and the board showed room ("1 of 2 allowed", BOARD.md:32). And his asks are spread over a
   dozen pages (section 3).
2. **Rework from late taste feedback (second).** Large in effort, small on the clock: all of video 2's 28 reviews, 11
   drafts and 4 picture rounds fitted into about six hours. The repo has already named the cause and moved the opening
   test to straight after the script (PRODUCTION_PROCESS.md Phase 2b). Good fix; not yet proven on a video.
3. **The gates are not the clock problem, but they do not predict Albert.** Twenty-eight fresh reviews passed work that
   then drew five notes from him on the first 25 seconds, on things no gate measured at the time (a date said twice, a bar
   off the screen, sentences not joined, too slow, then too fast). So the gates catch a different class of fault from
   his eye. Keep them; do not expect them to replace an early look by him. (judgement, from `evals/gate_log.csv`)
4. **A single session and two CPUs are not binding yet.** One render at a time at about 80 minutes is far more than
   2-3 videos a week needs. The engine already supports two agents (`next --free`).
5. **The process moved under the video (a real cost).** Four process commits landed between 21:06 and 22:35 on 14 Dec
   while video 2 sat between its script review and its opening approval (`659f0bd`, `8a20f3c`, `b54e38f`, `61ad32d`).
   Albert had asked for the process audit that evening (research/process/2026-12-14_process_audit.md:3), so the work
   was wanted; the cost is in when it landed. Results visible at HEAD: `engine.py check` warns that the pilot's
   checklist lacks 23 of the template's boxes and video 2's lacks 6, and one new rule stopped the engine (G3).
6. **Nobody has seen a viewer.** The repo's own evidence page grades nothing A and most structure rules D, "nothing is
   published" (STATE.md:53). More checking before the first upload now buys less than the first retention graph would.
   (judgement)

### A lean path to the first ten uploads (every gate and every approval of Albert's stays)

**Decided once, in one sitting, and never again per video** (each is his to say):
- "Follow the launch order without asking." Sets `start_without_asking` (ENGINE.md:65). He still approves each topic,
  title and angle after its research gate.
- Publish days and time (for example two fixed days a week). Fills the blank "Publish date" column; the engine can then
  count back (opening yes by day -4, full cut by day -2, package by day -1).
- Which pair goes live at upload, and what happens when the A/B test is not available (G2).
- The end card rule (15-20 s; proposed 13 Dec, GROWTH.md:59), the logo rule (POLICY.md:197-205), joined-passage voice
  (video 2 status.md:53), music (none, or one licensed track for good).
- The parts "on trial" (engine, gate 11b, team, ledger, value standard, structure record): confirm them, or give them a
  review date such as "after video 3", so they stop being separate open questions.
- A freeze: process changes merge between videos or in one weekly window, never while a video is between its script
  review and its render. A correction Albert states is the exception (QUALITY_STANDARD.md:139-141 already allows it).

**In parallel, with no need for him or the renderer:** the research gate, the ledger, the outline and the script up to
the cold review for the next two or three topics at once, one branch each. On video 2 these stages took about three and
a half hours (02:41 to 06:12), with the 85 mark still to reach. This is the work that could have filled the 11 idle hours.

**Batched for one sitting (aim: two sittings a week of about 30 minutes):** every waiting packet in one message,
most-blocking first: the topic, title and angle packets (one phone screen each), the opening tests (25-45 s each), at
most one full cut (17 minutes), one package. ENGINE.md:111 already says "Batch them"; what is missing is the rhythm
and the one page.

**One at a time, on the machine, after an opening is approved:** body pictures, voice (four jobs side by side), render,
checks, package, safety review, store.

**Publish the pilot as soon as phone verification clears.** Do not hold it for the A/B feature or for video 2. He has
approved it; Buffett searches were +511% and "fade by the week" (LAUNCH.md:37-39).

**What that gives (my estimate, not a repo fact):** about one machine-day a video when answers arrive within the day,
so two a week is comfortable and three is possible. Ten public videos by late January 2027 needs the launch sitting
this week. Two dates already on the clock: 22 of video 2's ledger rows need reading again after 28 Dec 2026
(`claims.yaml`, `stale_after`), and the earning bar becomes 8,000 hours for applications from 1 Feb 2027 (GROWTH.md:10).

---

## 3. Things only Albert can do: is there ONE page? No.

His open items are in at least twelve places: STATE.md "Next step" (:125-130) and "Open questions" (:143-151);
`content/BOARD.md` "Waiting on Albert now"; `channel/LAUNCH.md` (boxes and two decisions); `sessions/active/main.state.json`
(`needs_albert`); the video 2 session file; `research/2026-12-14_gap-audit.md` "Still open"; each video's `status.md`;
ROADMAP.md (:59-60, :78-79); GROWTH.md sections 3-4; the "on trial" notes in QUALITY_STANDARD, ENGINE, TEAM and VALUE;
`ops/SCHEDULES.md` (two rows OFF); `pipeline/voice/README.md` ("Not done, Albert's call", line 60).
The board, which is the best of them, shows five lines and "11 more approvals later". Two of the pages are stale:
STATE.md was last changed at 02:40 on 14 Dec and still says the next step is to ask which topic is video 2 (:131-133);
the video 2 session file was last changed at 07:38 and says "the script is next" and "opening test v1".

Proof that it costs: the thumbnail wording was first recorded on 13 Dec at 21:30 (`git log -S"BUFFETT'S BORROWED"`).
On 14 Dec Albert gave at least ten recorded answers (memory/DECISIONS.md:78-89). The thumbnail ask is still open.

Nothing has waited long in absolute terms, because the project is three days old. The point is the count (about 30
after three days) and that no page ranks them.

### Draft contents for that one page (suggested name `content/ALBERT.md`; ages as at 14 Dec 2026)

**A. Blocks the first upload**
| # | The exact ask | Unblocks | Suggested answer (and whose suggestion) | First asked | Waiting |
|---|---|---|---|---|---|
| A1 | Create the channel: Google account, name Capital Unwrapped, handle @CapitalUnwrapped, picture, banner, watermark, description, country, contact email. Reply with the handle. | everything public | LAUNCH.md sections 1-2; claim the handle first even if the rest waits (judgement) | 12 Dec (STATE.md:16) | 2 days |
| A2 | Phone-verify the channel. | the pilot is 16:44 (over 15 min); custom thumbnails | LAUNCH.md:23 | 13 Dec | 1 day |
| A3 | Request "Advanced features" (ID or video verification). Do it the same day as A1: the wait is YouTube's. | the A/B test and the pinned comment | LAUNCH.md:24 | 13 Dec | 1 day |
| A4 | Pilot thumbnail A: "BUFFETT'S SECRET / $176 BILLION" or "BUFFETT'S BORROWED / $176 BILLION"? And a neutral face for the mascot on thumbnail B: yes or no? | gate 11b, then the package | "BORROWED" (compliance review, finding 1) | 13 Dec 21:30 | 1 day |
| A5 | Pilot: which pair goes live at upload, and if the A/B test is not open yet do we publish anyway? | upload day | pair 1 (title A with thumbnail B); publish anyway (this review, G2) | new | 0 |
| A6 | Pilot: the day and time it goes public. | the calendar | as soon as A1-A3 are done (LAUNCH.md:37-39) | 13 Dec | 1 day |
| A7 | Channel settings: not made for kids; Education; English; hold doubtful comments; three playlists; automatic dubbing off. | upload defaults | LAUNCH.md:27-30 | 13 Dec | 1 day |
| A8 | Have you checked your own country's financial-promotion rules? | launch | LAUNCH.md:49 says before launching | written 9-10 Dec (POLICY.md:26) | 4-5 days |
| A9 | Will you upload from the phone or a computer? (The A/B test is desktop only: PACKAGING.md:9.) | how the file and the steps are sent to you | new (G2) | new | 0 |
| A10 | Pilot: final yes on the whole package (after A4 and a fresh safety review). | upload | pilot status.md:77 | 13 Dec | 1 day |
| A11 | Rotate the two keys pasted in chat; also store the picture-maker key in the key store. | a fresh workspace can make pictures | LAUNCH.md:10; integrations/others.md:25 | 10 Dec | 4 days |

**B. Blocks video 2 and the videos after it**
| # | The exact ask | Unblocks | Suggested answer | First asked | Waiting |
|---|---|---|---|---|---|
| B1 | Video 2: is opening test v4 right? | body pictures, voice, render | his | 14 Dec about 22:12 | hours |
| B2 | "Follow the launch order without asking?" If not: which topic is third (the order says 31, SpaceX; LAUNCH.md:40-44 recommends 33, Berkshire after Buffett, which the pilot's end card promises)? | starting video 3 while video 2 waits | yes; and 33 third (LAUNCH's recommendation) | 13 Dec | 1 day |
| B3 | Cadence and days: 2-3 long videos a week, or one long and three Shorts (CHANNEL.md:11 against :14)? | the calendar; the 30-video date | two long a week on fixed days until the first ten are public (judgement) | open since 11-12 Dec (STATE.md:145-147) | 2+ days |
| B4 | Joined-passage voice (V13): standard from now? | every voice job | yes: his v1 note asked for joined-up delivery, and on v3 he wrote "the rest is good" (video 2 status.md:89-100) | 14 Dec | 0 |
| B5 | End card held 15-20 s: yes? | every close | GROWTH.md:59-66 | 13 Dec | 1 day |
| B6 | Names in video 2: do "Jensen Huang", "CUDA", "Mellanox", "Kress" sound right in the test lines? | body voice | no written ask exists (grep); test lines were voiced (`sessions/costs.csv` line 8) | not asked | - |
| B7 | A standing yes to clear local work folders of versions that are final and stored (the disk fell to 2.0 GB free during this review). | every later render | yes (G9) | new | 0 |

**C. One sitting, then closed**
| # | The exact ask | Source | Waiting |
|---|---|---|---|
| C1 | Confirm, change or set a review date for what is on trial: the engine and its starting values, gate 11b, the specialist team, the claims ledger and contract checks, the value standard, the structure record, the review pack. | STATE.md:128-129; main.state.json | 1 day |
| C2 | Switch on the daily engine pass and the monthly review? And three one-off reminders after each upload (48 h, 7 d, 28 d)? | ops/SCHEDULES.md:10-11 | 1 day |
| C3 | Keep our own copy of the voice's five weight files (3.2 GB, private)? Test a successor voice blind? | pipeline/voice/README.md:60 | 1 day |
| C4 | Audit pilot v6 against the new standard (full ledger, four reviewers): yes or no? | main.state.json (asked 13 Dec) | 1 day |
| C5 | Pilot: the list of old drafts to remove from GitHub. | pilot status.md:85 | 1 day |
| C6 | Logos: stay with "none unless you ask"? Economy news: a fast lane or drop it for now? The audience definition: right? | gap audit, "Still open" 4-6 | 0 |
| C7 | Music: none for good, or pick one licensed track? | QUALITY_STANDARD.md:51 (no record that options were put to him) | not asked |
| C8 | Connect the new channel to the analytics connector (read only), so numbers need no typing? | ROADMAP.md:37-38; not on LAUNCH.md | new |
| C9 | Register capitalunwrapped.com and the social handles; a free BLS key; a private-draft upload tool. | LAUNCH.md:11; gap audit 8; ROADMAP.md:39-42 | optional |

Rules for the page (judgement): every ask is written there the moment it is made; most-blocking first; each line has
the question in one sentence, the default, what it unblocks and the date; every message to Albert starts with the top
three; the board prints the page instead of its own short list; an answered line moves to DECISIONS.md the same day.

---

## 4. Fragility

| Depends on one... | What stops if it changes | Fallback written down? | Tested? | Label, severity, smallest fix |
|---|---|---|---|---|
| **Google / YouTube account** (not created yet) | everything public; a suspension ends the channel | 2-step and recovery are on the list (LAUNCH.md:9). No second owner, no Brand Account choice, no line on what we do if the channel is suspended | no | safe-but-noted, medium. One line in LAUNCH: a second owner (his own second account) and where a re-launch would start from (the masters). Effort S. Albert decides: yes. (judgement) |
| **Voice** (Chatterbox, archived by its maker, on Hugging Face Jobs) | no new narration; if the public weights go, the channel's voice goes | pinned version and weights revision; reference clip in git and in two Hugging Face stores (verified in the listings); Kokoro "free CPU fallback" is written, but it is a different voice, the one Albert moved away from | pin test 13 Dec gave the identical take; Kokoro last used on pilot v2 | **REAL, high over ten videos.** Copy the five weight files (3.2 GB) to a private store now. Effort S. Albert decides: yes (README:60 calls it his call) |
| **Picture maker** (one Cloudflare worker, one model, one key) | every new background and thumbnail B | "fallback not set up" (REGISTRY.md:17; others.md:26; ROADMAP.md:62). The key exists only in this workspace (others.md:25; SECRETS.md:10): a reset stops picture-making until Albert acts | no | **REAL, medium.** Store the key where the lab's key handoff restores it (S); redraw five pilot scenes on a second maker and look at them (M). Albert decides: yes |
| **Free tiers** | the research gate gets thinner; production does not stop | NexLev 50 calls a week (data/SOURCES.md:35; ran out 13 Dec, back 17 Dec), Gemini watch 20 a day, vidIQ 100 credits left until 13 Jan, search trends blocked from this address (429), BLS 25 calls a day. Written fallbacks: our own list-page tools first; Whisper and frame grabs (RUNBOOK.md:42) | partly: video 2's gate ran without fresh trends | safe-but-noted, low. The registry and the NexLev card give only "5 searches a day" and miss the weekly cap that actually stopped us (cosmetic, S) |
| **Hugging Face** (voice jobs and the only media store; one account, shared with the research lab) | voice jobs; access to every master | `export_video.py` can copy a video to other storage, "if wanted" (template status.md:115). The only exports I found are under `/tmp`. History was squashed on 13 Dec, so the store holds one copy with no older versions | fetch route worked once (a 13 Dec export in `/tmp/exp` holds the mp4 at v6's exact size, 388,266,428 bytes) | **REAL, medium.** After each final: one second home (his Drive, or the private YouTube upload itself). Effort S. Albert decides: yes (where) |
| **This workspace** | see the next four rows | RUNBOOK.md:3-16 "Set up a fresh workspace" | no record of a run on a clean machine (the cold-start tests on record used scratch copies: DECISIONS.md:63) | |
| ... its disk | a full render, when it fills | none. At 22:55 ET `df -h /` showed 2.0 GB available, 98% used, with 31 GB in `/tmp` (`v5render` 8.5 GB, `v5chk` 3.8 GB, `v6render`) and `/home/claude/pilot2` 12 GB, `pilot4` 6.8 GB. At 23:15 the first two were gone and 15 GB was available (81%). No tool checks free space (grep: nothing) and no step clears a work folder | it filled once in three days | REAL, medium (G9) |
| ... files that exist only here | the file Albert is being asked to approve | opening test v4 is at `/tmp/NVIDIA opening v4.mp4` only (`find`); video 2's `media.json` lists nothing (`"files": {}`); its mixed narration is git-ignored. Its raw voice takes are on Hugging Face (verified: `cu-tts-test/v2nv*`) | - | REAL, medium (S1) |
| ... keys that exist only here | pictures (above); rival-video watching; AI clips | "move to Supabase" is written against three keys (SECRETS.md:6-10); not done | - | REAL, medium; overlaps the known key rotation |
| ... tools set up by hand | a fresh machine | the RUNBOOK lists them (watch tool clone, Kokoro files, Chromium). Fonts are fetched from Google at render time (`page_tmpl.html`:2; `brand.py`:13); no copy in git | no | safe-but-noted, low. Put Anton and Inter (open licence) in git. Effort S |
| **GitHub** | nothing lost: the remote holds this branch at `de03d40` and `main` at `f3af9a8` (`git ls-remote`) | - | yes | good |
| **One orchestrating session** | a dead session leaves stale state pages | the engine reads each video's `status.md`, which is current; STATE.md and the session file are 20 h and 15 h behind | - | REAL, low (S3) |

---

## 5. Measurement before launch (GROWTH.md's targets)

| Question | What the repo has | Gap |
|---|---|---|
| Where are the numbers recorded? | `business/scoreboard.csv` (per video at 48 h, 7 d, 28 d), `business/channel_snapshots.csv`, the monthly row in `business/TRACKER.md`; A/B results in each `packaging.md` and CONTENT_GUIDE section 4; retention in `audits/` | all are headers only (expected). No column for the three numbers GROWTH names for the opening, the next view and the return: viewers at 0:30, end-screen click rate, returning viewers (GROWTH.md:38-41 against scoreboard.py:21) |
| Compared with what? | other videos at the same checkpoint, by median, once three exist (scoreboard.py); before that YouTube Studio's own "typical" marks (GROWTH.md:92-93) | no written number to aim at for videos 1 to 10 |
| Who owns it? | the analyst agent; Albert sends the numbers; a monthly review | the monthly review and the daily pass are OFF (SCHEDULES.md:10-11), so nothing triggers a 48-hour check unless someone opens a chat |
| Is a baseline defined? | rivals' median of 2,000-18,000 views a video; the views-needed table (GROWTH.md:13-24); click-through of 2-10% for half of all channels (POLICY.md:107) | 10 new subscribers per 1,000 views is marked an assumption (GROWTH.md:25); no baseline for viewers at 0:30 |
| Is there a decision rule? | yes, and a good one: five rules, including when a title or thumbnail may change and when it may not (GROWTH.md:83-96). On made-up numbers in a scratch copy the flags fired correctly | none for the ten-video mark; the niche is judged only at 30 videos (PROJECT.md:10), which is 15 weeks at two a week |

This is the best-prepared part of the money end. Its weak point is that every number reaches it through Albert's thumbs.

---

## 6. What a content business does not need here

All of it comes from the shared agent-team template. AGENTS.md:25-26 already says the trading rules "do not apply to
content", which is the right patch; the text is still loaded.

| Leftover | Where | What it costs |
|---|---|---|
| Trading and database rules loaded into every session | `.claude/CLAUDE.md`:42, :44, :46-47 (no live orders, the cycles bot, backtest cost, Alpaca page size, `pg_sleep`) and :51-54 (pre-registered experiments, A-E grades); AGENTS.md:42, :45, :48, :58 | a few hundred words read by every session and all 28 agents and then ignored; two meanings of "A-E" in one repo (research grades, and the borrowed letters in EVIDENCE.md: STATE.md:52) |
| Four agents with no job here | `data-auditor`, `quant-validator`, `ui-tester`, `security-reviewer` (54 lines; named in `.claude/CLAUDE.md`:30-33) | the router can pick them; 28 agents is already a long list |
| Five commands | `/experiment`, `/validate`, `/audit-data`, `/sweep` (a version-bump and route check for another app), `/new-feed` | menu noise |
| Playbooks and a template | `playbooks/research/`, `playbooks/engineering/`, `playbooks/product/`, `templates/experiment.yaml`; `playbooks/content/youtube-video.md` is a superseded stub | `playbooks/operations/backup-restore.md` is the one that matters: it lists Supabase and the lab, and has no row for this channel's masters |
| A weekday health job with trading secrets | `.github/workflows/health.yml`:19-22 (Alpaca, Polygon, Finnhub); it checks SEC and Treasury reachability each weekday | a possible phone alert about a source that is only used on demand |
| Data rules for market data | `data/CATALOG.md` (390 rows per symbol, inverse ETFs, survivorship) | none, until someone follows them |
| The template's own page | README.md lower half (old counts: 13 agents, 10 skills, 20 commands); `projects/agent-team-template/` | a new reader learns the template before the channel |
| One skill that cannot apply | `yt-edit` (an edit list from a raw recording; nothing here is recorded) | list noise. `yt-plan` is unused and is exactly what G5 needs |

Label: cosmetic, low. One tidy pass after the first upload, not before. Effort M. Albert decides: yes, because the files
are shared with his other repos and a template update may put them back.

---

## 7. The top ten gaps, ranked by how much they block the first ten published videos

| # | Gap | Evidence | Label, severity | Smallest fix | Effort | Albert decides |
|---|---|---|---|---|---|---|
| G1 | **No single page of what only Albert can do.** About 30 open asks in at least twelve places, two of them stale; the board shows five | section 3; `sessions/active/main.state.json`; STATE.md:125-151; thumbnail ask open since 13 Dec 21:30 while DECISIONS.md:78-89 records ten answers on 14 Dec | REAL, high | `content/ALBERT.md` with the contents drafted in section 3; the board prints it; every message to him opens with its top three | S | no (the format is his to change) |
| G2 | **The first upload cannot run as written.** (a) The A/B test and pinned comment need "Advanced features" (LAUNCH.md:24); no order of steps by waiting time, no fallback for upload day. (b) The upload step sends title A with thumbnail A (PRODUCTION_PROCESS.md:100; template status.md:119); our own lint calls that pair a duplicate: `title.py --title "How Warren Buffett Turned Insurance Into $176 Billion" --thumb "SECRET $176 BILLION"` prints "duplicate: thumbnail repeats the title on 176, billion", score 80; with thumbnail B's words it scores 98. (c) The 388 MB upload file is to be "sent into the conversation" (ENGINE.md:105, :109) or fetched "on Hugging Face" (UPLOAD.md:3), a private store; neither route has been tried to the device he will upload from, and no page says how a phone-first owner (PROJECT.md:20) does the desktop-only step (PACKAGING.md:9; UPLOAD.md:62). (d) Nothing triggers the 48 h, 7 d and 28 d checks (SCHEDULES.md:10-11 OFF) | as cited | REAL, high | a "first upload" page (section 9); change the upload step to "pair 1" from `metadata.json`; three one-off reminders set when the video id is logged | S | yes (which pair; phone or computer; reminders on) |
| G3 | **The engine is stopped at HEAD.** `python3 scripts/engine.py check` prints "STOP 2026-12-12-buffett-real-engine: approval ticked without Albert's word in the form **Albert (D Mon YYYY):** ..." and `next` prints "NEXT: WAIT ... nothing new starts until it is cleared". The rule came in at 22:29 on 14 Dec (`b54e38f`); the box was ticked on 13 Dec (pilot status.md:58). His exact words for that approval are not on record (DECISIONS.md:38). The saved board does not show the STOP | command output; `git show b54e38f --stat` | REAL, high (it blocks every engine-run step, video 2 included) | a new rule about how approvals are written applies from its date; older ticks are listed once for Albert to confirm in one line. Show STOP lines on the board | S | yes (one line confirming the 13 Dec approval) |
| G4 | **The machine waits when Albert is away.** `start_without_asking: false` (engine.json:8) although the launch order is his (CONTENT_GUIDE.md:162); room for a second video (BOARD.md:32); no commit on any branch 08:50-20:04 on 14 Dec | `git log --all --since/--until`: 0 commits | REAL, high | his one sentence (ENGINE.md:65); then research-to-script for the next two or three topics in parallel; one batched packet | S | yes |
| G5 | **No calendar and no cadence, with two clocks running.** 35 blank publish dates; CHANNEL.md:11 "2-3 a week" against :14 "TBD (3 Shorts + 1 long)"; `publish_at: null`; Buffett searches fading (LAUNCH.md:37-39); 22 NVIDIA facts to re-read after 28 Dec; the bar doubles on 1 Feb 2027 | the topics CSV; `grep stale_after claims.yaml` (22 at 2026-12-28, 32 at 2027-02-15) | REAL, high | two fixed publish days; dates on the next ten rows; `yt-plan` exists for this | S | yes |
| G6 | **The process changes while a video is in it.** Four process commits between 21:06 and 22:35 on 14 Dec, with video 2 mid-way (Albert had asked for the audit behind them); the pilot's checklist is 23 boxes behind the template and video 2's is 6 behind (`engine.py check`); G3 is the same thing | `git log` for 14 Dec (`659f0bd`, `8a20f3c`, `b54e38f`, `61ad32d`); command output | REAL, medium (the cost is my judgement) | a freeze between script review and render; process changes merge between videos or in one weekly window; a correction Albert states is the exception | S | yes |
| G7 | **About 13 touches a video for Albert, most by hand on a phone.** 9 boxes of his in the template (lines 17, 53, 97, 108, 113, 114, 119, 121, 126) plus numbers three times and the A/B result; PRODUCTION_PROCESS.md:9 says five. Numbers typed from screenshots; upload by hand; his minutes are not measured although objective 1 is about them (PROJECT.md:8) | `grep -c` on the template: 89 boxes | REAL, medium | connect the channel to the read-only analytics tools on launch day (ROADMAP.md:37-38; absent from LAUNCH.md); one monthly yes for housekeeping; log his minutes per video for the first five | S-M | yes |
| G8 | **The voice and the picture maker each hang on one thing** | section 4, rows 2 and 3 | REAL, medium now, high over ten videos | copy the weights; store the picture key; test a second maker on five scenes | S + M | yes |
| G9 | **Nothing watches the disk.** At 22:55 ET it had 2.0 GB free (98% used) and a render's work folder is 8 to 9 GB; by 23:15 two old render folders had been removed by someone else and 15 GB was free. Still true: no free-space check, no clean-up step for work folders, and the pilot's cheap re-render cache lives in `/tmp` | `df -h /` at both times; `du` on `/tmp` and `/home/claude`; grep for a disk check: none | REAL, medium (it filled once in three days, with one video made) | a free-space line in `render_video.py` and `pre_albert.py`; after a version is final and stored, clear its work folder and keep only the newest cache | S | yes (one standing yes; deleting is his: ENGINE.md:121) |
| G10 | **The scoreboard lacks the numbers the growth page says matter, and the cost per video is understated.** No 0:30, end-screen or returning-viewer column. The per-video brake counts a row only when it names the folder (ENGINE.md:120): for video 2 that is 1 row of 6, $0.20 of $1.46. Five rows have no actual cost. TRACKER.md:6 says $3.40; the board says $4.47 | scoreboard.py:21; a count of `sessions/costs.csv` through `engine.cost_rows()` | REAL, medium | three columns; a `video` column in the cost log (or fix five cells); TRACKER filled from the log | S | no |

## 8. Smaller findings

| # | Finding | Evidence | Label, severity | Fix | Albert decides |
|---|---|---|---|---|---|
| S1 | Video 2 has nothing in durable storage; the file awaiting his yes is in `/tmp` | `media.json` `"files": {}`; `find` | REAL, medium | upload each opening test and the mixed narration to `previews/` and `voice/`; list them | no |
| S2 | The finished pilot has one durable copy | Hugging Face listing; `media.json` note "earlier versions cannot be restored" | REAL, medium | a second home after each final; a row for media in the backup playbook | yes (where) |
| S3 | STATE.md is 20 h behind and the video 2 session file 15 h behind | `git log -1` on each; STATE.md:131-133; session file "Current task" | REAL, low | update both at the end of each pass, as ENGINE.md:55-56 says | no |
| S4 | The pilot's end card promises "What happens to Berkshire Hathaway now Buffett is gone?"; NVIDIA is second and that topic is sixth | LAUNCH.md:40-44 | safe-but-noted, medium | make topic 33 the third video | yes |
| S5 | The pilot's public description says "a $8.6 million"; the script says "an 8.6 million dollar deal" | UPLOAD.md:18; metadata.json; script.md:10 | cosmetic, low | "an $8.6 million" in both files | no |
| S6 | The pilot's ledger has no re-check dates, so the upload-day check has nothing to check | `grep -c stale_after` = 0; script.md:96 cites the Q3 2026 float | safe-but-noted, low | read the "two things to watch" figures again on upload day by hand | no |
| S7 | "No music until Albert picks a licensed track": I found no record that he was given tracks to pick from, and he approved v6 without music | QUALITY_STANDARD.md:51; BENCHMARK.md:59 | cosmetic, low | close it: none, or three options once | yes |
| S8 | The registry misses the limit that stopped us (NexLev 50 a week) and calls the picture maker a "free allowance" where a research note says the account is on the paid plan with no daily cap | REGISTRY.md:9, :17; data/SOURCES.md:35; research/image-models/2026-12-12_cheap-image-generation.md:6 | cosmetic, low | two cells | no |
| S9 | Three cost targets: $20 (PROJECT.md:9), $5 brake (engine.json), $1-2 (BENCHMARK.md:47) | as cited | cosmetic, low | one number | yes |
| S10 | No written ask on how video 2's new names should sound; the respelling table has only the pilot's names | grep; `pipeline/voice/prep_lines.py`:8 | safe-but-noted, low | B6 on the page | yes |
| S11 | Earning: one line under "Later" (LAUNCH.md:47). Nothing on how long account and tax checks take for a creator outside the US | LAUNCH.md:47 | safe-but-noted, low now | one line when the channel passes 500 subscribers. I did not check lead times | yes |

---

## 9. First upload: what is still missing (one page)

**Albert, in this order (about an hour in all; items 1-3 first because YouTube sets their waiting time)**
1. [ ] Choose the Google account; 2-step verification on; recovery phone and email.
2. [ ] Create the channel; claim @CapitalUnwrapped; set country and contact email. Then tell Claude it exists.
3. [ ] Phone-verify (the pilot is 16:44). Request Advanced features the same day.
4. [ ] Picture, banner, watermark, description (files and draft text: LAUNCH.md:17-18).
5. [ ] Settings: not made for kids; Education; English; hold doubtful comments; three playlists; dubbing off.
6. [ ] Your country's financial-promotion rules checked.
7. [ ] Thumbnail A wording, and the mascot's face on thumbnail B.
8. [ ] The day and time; phone or computer; which pair goes live first.

**Claude, after his answers (about half an hour of machine time)**
9. [ ] Rebuild thumbnail A; fix "an $8.6 million"; `package_check.py`, `safety_check.py`, a fresh compliance review: "Clear to publish".
10. [ ] Clear the engine's STOP on the pilot's opening box with his one line.
11. [ ] Bring the pilot's `status.md` up to the template's publish boxes (23 behind).
12. [ ] Upload-day read of the "two things to watch" figures (the ledger has no re-check dates); `contract_check.py --stage upload`.
13. [ ] Change the upload step to the pair he chose; write what happens if the A/B test is not open yet.
14. [ ] Put the file where he can reach it from the device he named, and write the steps for that device, with the desktop-only ones marked.
15. [ ] A second copy of the final somewhere other than Hugging Face.

**Albert**
16. [ ] Final yes on the package; upload (file, title, description, tags, thumbnail, category, audience, the AI question, playlist, captions file, end screen from 16:35); send the video id.

**Claude, the same day**
17. [ ] After-upload checks with him: audience line, captions track, playlist, end screen; the pinned comment and the A/B test when the feature opens.
18. [ ] `channel_created: true`; the contact email into `data/sources.yaml`.
19. [ ] Connect the channel to the read-only analytics tools; a feed card.
20. [ ] Three reminders: 48 hours, 7 days, 28 days.
21. [ ] The next video's publish date on the calendar.

---

## 10. What is good (keep it)

- **A finished, approved video with a complete package**, and proof it is stored: I listed the Hugging Face store and found the 388 MB upload file, the 2.1 GB master, both thumbnails, the phone preview and the voice.
- **Cost.** About $2.40 for a 16:44 video, logged run by run since 12 Dec.
- **The money page is honest.** GROWTH.md does the arithmetic, shows the low end only just reaching the bar, and writes down when a title may and may not change. Few channels have this before launch.
- **The scoreboard works.** On made-up numbers in a scratch copy it refused impossible inputs and raised the right three flags.
- **Publishing is Albert's alone, and guarded.** By its code (I did not run it) the guard blocks write tools and lets read tools through, which is what the analytics pull will need.
- **The safety gate earned its place on day one:** it caught a thumbnail that read as Buffett's own $176 billion.
- **The early opening test** (Phase 2b) is the right answer to the largest piece of rework.
- **The board is true to the engine:** `content/BOARD.md` matches its live output (it does not print STOP lines: G3).
- **The voice is pinned and its reference clip is in three places; every background is in git; all text is pushed to GitHub.**
- **The policy page is re-read on a timer, with sources and dates.**

## 11. What I did not check

- YouTube's own rules and dates (the 8,000-hour bar, feature access, A/B testing on a video that is already public, account and tax lead times): not checked on the web. Lines that rest on them cite the repo's pages.
- I did not run `tests/check_repo.py`, any paid job, any render or any voice job. I did not watch or listen to anything, so I say nothing about how the videos look or sound.
- Hugging Face: file names and sizes only (read-only listing). No download, no checksum. Supabase: not queried; where keys live is taken from the repo's pages.
- GitHub Actions results and repo settings; the NexLev and vidIQ connectors; the `structure-study-A` worktree: not looked at.
- Whether Albert has the files that were "sent in chat": I cannot see the chat.
- "No commit for 11 h 16 min" is what git shows. I cannot tell whether a session was open and working without committing.
- My time figures (one machine-day a video, about an hour for the launch list, 30-minute sittings) are estimates, not measurements.
- No retro was written and no session file was touched: the review was read-only. Scratch files are in `/tmp/setup_review/08/` (a few kilobytes); the reviewers' shared folder `/tmp/setup_review` had grown to 2.9 GB by 23:15 and should be cleared when the review ends.
