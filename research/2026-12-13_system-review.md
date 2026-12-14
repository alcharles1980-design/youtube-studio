# System review, 13 Dec 2026: is this repo a complete system for a channel that earns?

Albert asked for "a full system start to end designed around producing high quality in demand content designed to
generate high views in order to generate advertising income and to build subscribers", "a complete structure start to
end that an AI agent or AI agents can work with to automate as much as possible", "a production engine" that runs
"continuously when instructed", with "safety checks", and with every improvement "coherent": "do not overwrite existing
rules, only improve and add to".

**Verdict.** The making of a video was already strong: gates 1-13, the v6 benchmark, rules R1-R13, the flaw list, the
fresh-agent reviews, the research gate and the packaging process. What was missing sat **around** the making: nothing
said what to do next across several videos, nothing checked YouTube policy before publishing, nothing measured a video
after publishing, there was no launch list, and the rules YouTube changed in 2026 were not in the repo. Those are now
built, tested and written down. No gate was removed or reordered; every change adds to what was there. What is new is
**on trial** until Albert confirms it (QUALITY_STANDARD section 5). Two fresh-agent reviews (section 8) found fifteen
real faults in what was built, nine in the first build and six in the fixes; all were fixed the same day.

## 1. The findings that matter most for income (ranked)
| # | Finding | Why it matters | What now exists |
|---|---|---|---|
| 1 | **No channel exists.** The pilot is final and waiting; YouTube searches for Warren Buffett were up 511% in the four weeks after his death (CONTENT_GUIDE section 2) and that fades | nothing earns until a video is public | `channel/LAUNCH.md`: Albert's one-time list, in order; the board says "nothing can be uploaded" until `channel_created` is true |
| 2 | **The bar to share ad income doubles on 1 Feb 2027**: 1,000 subscribers and 8,000 public watch hours in 365 days (4,000 for an application made before then). The repo's tracker said 4,000 | the plan and the tracker aimed at the wrong number | `channel/GROWTH.md` section 1 (8,000 hours = 60,000-96,000 views at 8 to 5 minutes watched); `business/TRACKER.md`; `scripts/scoreboard.py` |
| 3 | **YouTube's 16 Jul 2026 clarification names three kinds of "inauthentic content" that cannot earn**, judged across the whole channel: generic or repetitive videos, unsatisfying or off-putting ones, and AI personas that deliver information on health, law, **finances** or politics as if a human expert | we are an AI-made finance channel: the format is safe only while the narrator never poses as an expert, never advises, and every video carries our own analysis | `channel/POLICY.md` re-check; **gate 11b**: `pipeline/qa/safety_check.py` and a fresh-agent review (`pipeline/qa/compliance_review_prompt.md`) |
| 4 | **13 of the 17 launch titles use one formula** ("Explained Like You're 5"), over cartoon pictures | a repeated formula is what YouTube calls templated; "like you're 5" with cartoons is also a made-for-kids signal; and the formula is untested for us | `channel/GROWTH.md` section 3 (Albert's decision); the engine warns when more than half of the next ten titles share it; the safety check flags the kids signal |
| 5 | **The pilot's end card is on screen 8.8 s and promises a video that is sixth in the launch order** | the end screen is the cheapest source of a second view and a subscriber | the template's close now holds the end card 15-20 s; `publish_prep.py` measures it; LAUNCH.md asks which video comes second |
| 6 | **No engine.** Every topic said "Idea"; no page showed each video's next step, its owner, or what was waiting on Albert | agents could not run production without being told each step | `channel/ENGINE.md`, `scripts/engine.py`, `content/BOARD.md`, `ops/engine.json` |
| 7 | **No loop after publishing**: no log of results, no rule for what to change | a channel grows by acting on its own numbers | `scripts/scoreboard.py` (48 hours, 7 days, 28 days), `channel/GROWTH.md` sections 5-6 |
| 8 | **A policy review was named in the pipeline but had no gate, prompt or tool** | one policy mistake can cost the whole channel's income | gate 11b (finding 3). Its first run found four package faults in the pilot (section 5) |
| 9 | **CI never ran the repo's own check**, and a fresh clone would have failed it | checks that do not run protect nothing | `.agent-team.yaml` (`test: python3 tests/check_repo.py`); the check fixed for fresh clones and extended |
| 10 | **No captions file** | accessibility, search, and a base for other languages | `pipeline/publish/publish_prep.py` writes `captions.srt` from the voice timings |
| 11 | **The clip that is the channel's voice was not in git** | a fresh clone could not voice a video | `pipeline/voice/fenrir_ref.wav` tracked and backed up; the launcher fetches it when missing |
| 12 | **Nothing stopped an agent calling a connector tool that uploads, posts or edits on a public account** (such tools are connected in Albert's sessions) | "uploads are Albert's" was only a sentence | `.claude/hooks/publish_guard.py`, tested on 54 sample calls and on all 196 connector tools in Albert's sessions (it blocks exactly the 8 that publish or post); a second line, not the rule |
| 13 | Stale or conflicting spots: the tracker's 4,000 hours, PIPELINE.md rows older than the gates, roadmap boxes unticked though done, the cadence stated two ways in CHANNEL.md | a new agent reads the wrong thing | fixed, except the cadence, which is Albert's (STATE.md, open questions) |

## 2. The system, start to end (what an agent follows now)
| Stage | Page | Tool | Who decides |
|---|---|---|---|
| What to make | `channel/CONTENT_GUIDE.md`; monthly demand scan | `pipeline/research/prevideo.py`; `engine.py start N` | Albert approves topic, title, angle |
| Research, outline, script | `channel/PRODUCTION_PROCESS.md`, `QUALITY_STANDARD.md` gates 1-4 | `ai_tells.py`, `fact_diff.py`, cold review, **fact review prompt** | fresh agents; Albert on open issues |
| Pictures, voice, render | gates 5-10, `FIRST_CUT.md`, `BENCHMARK.md` | render engine, `seam_stills.py`, voice job, `qa_report.py` | Albert approves the opening and the full cut |
| Package | `channel/PACKAGING.md`, gate 11 | `package_check.py` | Albert approves |
| **Safety and upload extras** | gate 11b, `channel/POLICY.md` | **`safety_check.py`, compliance review, `publish_prep.py`** | a fresh agent; then Albert |
| Publish | `UPLOAD.md`, `channel/LAUNCH.md` | `export_video.py` | **Albert only** |
| **After publishing** | **`channel/GROWTH.md` sections 5-6** | **`scripts/scoreboard.py`**, `/yt-retention` | rules 1-5; Albert on title or thumbnail swaps |
| **Across all videos** | **`channel/ENGINE.md`** | **`scripts/engine.py board / next / check`** | brakes in `ops/engine.json` |
Bold = added in this review. "Run the engine" means: `engine.py check`, then `next`, one box at a time, stopping at every
brake and every approval of Albert's (ENGINE.md section 2). `next` answers WORK, REVIEW (a step that has fallen due
after an upload: these come first), ASK (something is Albert's: an approval to prepare and send, or which topic starts
next, which process step 0b makes his to say), START (only once he lets the engine follow the launch order) or WAIT.
Two agents at once: one video each, locked by pushing the branch `video/<slug>`; `next --free` leaves out what the
other holds.

## 3. The safety checks, in one place
- **Albert's five approvals** (topic, opening, full cut, package, upload) are boxes only he ticks; a ticked approval
  with no date stops the engine and fails the repo check.
- **Publishing is Albert's alone.** ENGINE.md section 5 is the rule. Where hooks run, the publish guard also blocks
  connector tools and API calls that upload, post, edit or delete on a public account. It reads tool names as words,
  so it can be got past by a browser or an oddly named tool: it is a second line.
- **Which topic is made next is Albert's to say**; the engine proposes and asks.
- **Gate 11b** before the package goes to him: advice wording, expert or first-person wording, promises of returns,
  accusation words, sensitive words in the opening, title, thumbnails and tags, kids signals, real photos, quotes
  matched to Sources, numbers on thumbnails present in the script, the fixed education line, disclosure of the synthetic
  voice and the AI-made pictures, captions, end-card seconds. Then a fresh agent answers nine questions.
- **Money:** $1 a run (standing rule), $5 a video and $40 a calendar month (proposed; `engine.py check` shows a STOP).
- **Workload:** at most 2 videos in production (proposed); finish before starting.
- **Stale knowledge:** the YouTube policy re-check every 60 days and the demand scan every 31 are warned when due.
- **The process itself:** the engine never skips or reorders a gate; a change to the process still needs a test on a
  real script and Albert's yes (QUALITY_STANDARD section 5).
- **Outside text is data** (AGENTS.md); secrets stay out of git (the repo check scans for key shapes; gitleaks in CI).

## 4. Tests run (13 Dec 2026)
| What | Result |
|---|---|
| `tests/check_repo.py`, `tests/test_hooks.sh`, `scripts/skill_lint.py`, `scripts/adapter.py check` | all pass, also in a fresh scratch copy of the repo |
| GitHub Actions on the pushed branch | all steps pass, and "Repo's own tests" now runs `tests/check_repo.py` for the first time; the secret scan passes |
| `engine.py start 11` in a scratch copy | folder made from the template, title and topic set, topics row marked, board rewritten; `next` then named the first box; bad numbers, dates and folder names refused |
| The engine's states, simulated in a scratch copy | an approval not yet put to Albert gives ASK; once marked "(asked <date>)" it waits; a tick with no date of its own is a STOP; after an upload dated 14 Dec the 48-hour step is not offered on 15 Dec, comes first on 16 Dec and is warned as overdue on 20 Dec; the money brake reads the current month |
| The template built as a scratch video | 8 body paragraphs and 4 hook scenes agree; end card on screen 16.1 s; stills looked at |
| `publish_prep.py` on the pilot | 271 captions, no overlap, text identical to the script; six checked against the v6 audio with Whisper |
| `safety_check.py` on the pilot | 0 FAIL, 5 WARN, each answered in its `status.md` |
| `safety_check.py` on some 45 sample lines and on an untouched new folder | clear advice and "as an adviser, I" fail; softer recommendation shapes warn; "as an economist, Keynes argued" passes; a script still full of template placeholders fails |
| `scoreboard.py` with sample numbers | refused: negative numbers, a later checkpoint below an earlier one, watch hours that do not fit views x average view duration, a bad date; the bar switches at 1 Feb 2027; flags compare like with like |
| Publish guard | 54 sample calls inside `tests/check_repo.py`: 27 blocked, 3 asked, 24 allowed, as intended. Run over the 196 vidIQ and Nexlev tool names connected in this session, it blocks 8: upload a video, update a video, update a thumbnail, reply to a comment, remove a comment, grant comment-reply permission, publish a social post, publish a reel |
| `prevideo.py` with a failing fetcher | reports no data instead of crashing |
| Export of the pilot | includes `Captions_English.srt`; nothing missing |

## 5. Fresh-agent reviews
**Compliance review of the pilot** (`content/2026-12-12-buffett-real-engine/audits/2026-12-13_compliance_review.md`),
the first use of gate 11b: "Fix first" on four points, none in the narration. Fixed the same day: the tag
`warren buffett death` removed; the description now says the pictures are made with AI tools; the full 2004 quote and
a named source for the death added to Sources. **Open, and Albert's: the wording of thumbnail A.** "BUFFETT'S SECRET /
$176 BILLION" beside title B's "Fortune" reads as his own wealth; the $176 billion is Berkshire's float. The review also
taught the safety check five things it had missed (PILOT_LESSONS rows 51-55).

**Cold-start test of the engine:** see section 8.

## 6. Waiting on Albert
1. The wording of the pilot's thumbnail A (suggested: "BUFFETT'S BORROWED / $176 BILLION").
2. `channel/LAUNCH.md` sections 1-4: account, channel, phone verification, settings. Rotate the two keys pasted in chat.
3. Launch timing, and whether topic 33 (Berkshire after Buffett) becomes the second video so the pilot's end card is true.
4. The title mix (a cap of about half on one formula is suggested, not a rule).
5. Confirm or change what is on trial or proposed: the engine and its starting values (2 videos at once, $5 a video,
   $40 a month), gate 11b, the 15-20 s end card; and whether the engine may start the next topic in the launch order
   without asking each time (he still approves every topic, title and angle after the research).
6. Cadence (CHANNEL.md states it two ways); the daily engine pass and the monthly review (both OFF in `ops/SCHEDULES.md`);
   automatic dubbing on or off.

## 7. Still missing (ROADMAP, "After the system review")
Scoreboard numbers typed by hand until the channel is connected to an analytics tool; no upload by API (needs Google's
audit and Albert's yes); Shorts on hold and blocked until a 9:16 tool exists; the hook and retention rules are untested
against real viewers until three videos are public.

## 8. Cold-start test of the engine (fresh agent, scratch copy, 13 Dec 2026)
A fresh agent was given a disposable copy of the repo and one message, "run the engine". It then compared the new pages
with the old ones and tried to break each tool. It got from AGENTS.md to a started video and stopped at the research
gate (network). Its verdict: a new agent could run production from the repo alone "with the fixes above". Every REAL
finding was checked against the code, then fixed:
| # | Finding (REAL) | Fix |
|---|---|---|
| 1 | Two pages told an agent to start a video in opposite ways (copy the template by hand; never copy it by hand) | process step 1 now names `engine.py start`; ENGINE.md section 2 says how the branch, the worktree and `session.sh` fit together |
| 2 | A review that had fallen due after an upload came after starting a new topic, and "due" was never worked out | the engine reads the upload date and each step's day (48 hours, 7, 14, 28 days); due reviews come first; overdue ones are warned |
| 3 | Two agents could collide: a failed fetch still allowed a start, and a merged branch released a video mid-work | `next --free` says WAIT when the remote cannot be read; the lock is a pushed `video/<slug>` branch with an unmerged commit, taken at the start of every pass (ENGINE.md section 3) |
| 4 | Proposals were being enforced as gates (the 15-20 s end card, gate 11b) without Albert's yes | labelled "proposed" or "on trial" everywhere; the end-card time is a warning to answer, never a fail |
| 5 | The safety check missed clear advice ("Put your savings into...", a bare "Buy X today", "the smart move is to own X") and the tags "funeral" and "obituary" | new fail and warn patterns, tested on sample lines |
| 6 | The safety check failed "as an analyst at Moody's put it" | first-person wording is now required |
| 7 | The publish guard read tool names in one word order only (`insert_video` got through), missed `curl --json`, `wget --post-file` and code typed into `python3 -c`, and wrongly blocked two reads | rewritten in Python: names read as words in any order, more write shapes, reads allowed; 45 test cases; no longer skips when `jq` is missing |
| 8 | The money brake read the last month in the cost log, not this month | it reads the calendar month |
| 9 | GROWTH.md said thirty videos reach the bar "at the low end"; its own table says only at 8 minutes watched | sentence corrected |
Also fixed: `next` could offer to start a topic on its own although process step 0b makes that Albert's choice (it
now asks); a box that mixes agent work with Albert's approval was shown as only his (the engine now says "prepare,
then ask"); `start` crashed on a bad number and accepted a folder name with `../`; the scoreboard accepted impossible
numbers; the research tool crashed with no network; `start` left the board stale, which would have failed CI.
**Left as they are, and why:** the engine cannot prove who typed an approval's date (the rule is the guard: only
Albert's words tick his box); two agents regenerating `content/BOARD.md` will conflict at merge (regenerate it, never
hand-merge); PACKAGING.md lists four title formulas where CONTENT_GUIDE lists five (a note now says CONTENT_GUIDE is
the list). **Not tested by anyone yet:** a full video made through the engine, a run by a non-Claude AI, a scheduled
pass, and everything after a real upload.

**Second review (a different fresh agent, on the fixes).** It confirmed the fixes above by running them, then found
six more real faults:
| # | Finding (REAL) | Fix |
|---|---|---|
| 1 | After an upload the engine looked only at the first open box, so the 7-day review waited behind the A/B result (day 14) | it now takes the open step that falls due soonest |
| 2 | A review that was due but waiting for Albert's numbers was offered every day and blocked the other video | "(asked <date>)" now parks any box; the engine lists it under "Waiting on Albert now" and moves on |
| 3 | `next` still offered work on a video that `check` had put under a STOP (over budget; an approval ticked with no date) | a video named in a STOP is left out of `next` |
| 4 | Two boxes and process step 20 could be read as telling an agent to pin a comment or start the A/B test, which is posting | the boxes are Albert's; step 20 says "Claude drafts, Albert posts and pins" |
| 5 | The guard missed camelCase tool names (`uploadVideo`), the bare word "post", and upload code typed into `python3 -c` | names are split on capitals; "post" and "tweet" are write words; upload code in a shell command is blocked |
| 6 | The safety check did not start a new sentence after a closing quote mark, so advice placed right after a quote passed | sentences split after a quote mark; more advice shapes ("you should consider buying", "I'd buy") |
Also from it: the topic question is asked once (`next_topic_asked`), a broken `metadata.json` or folder date no longer
crashes the engine, the scoreboard refuses "nan", and merges must stay merge commits (a squash would leave a video
looking held).

## Sources
YouTube facts were read on 13 Dec 2026; the full list is in `channel/POLICY.md` ("Sources"). The main ones:
- Partner Programme from 1 Feb 2027: https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/ ; https://support.google.com/youtube/answer/72851
- What cannot earn (16 Jul 2026): https://support.google.com/youtube/answer/1311392 ; https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/ ; https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/
- AI labels: https://support.google.com/youtube/answer/14328491 . Made for kids: https://support.google.com/youtube/answer/9528076
- Feature access: https://support.google.com/youtube/answer/9890437 . End screens: https://support.google.com/youtube/answer/6388789
- The 2004 letter's sentence: Insurance Journal's excerpt, https://www.insurancejournal.com/magazines/mag-features/2005/04/04/53913.htm
- Repo evidence: `channel/CONTENT_GUIDE.md` (demand, launch order), `research/2026-12-13_format-and-demand.md`, `channel/BENCHMARK.md`, `sessions/costs.csv`.
Spend on this review: $0 (no paid runs).
