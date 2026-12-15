# Growth and income: how views, subscribers and ad money are built, measured and acted on

Albert, 13 Dec 2026 (system review): the whole system exists to make in-demand videos that earn views, subscribers and
advertising income. This page is the money end of the process: the target in numbers, the six levers and where each one
is handled, what to log after every upload, and the rules for acting on it. It adds to `channel/CONTENT_GUIDE.md` (what
to make) and `channel/PRODUCTION_PROCESS.md` phase 7 (learn); it replaces nothing. YouTube facts: `channel/POLICY.md`
(re-checked 13 Dec 2026). Numbers marked *assumption* are replaced by our own as soon as `scripts/scoreboard.py` has them.

## 1. The target in numbers
**To share ad income a channel needs 1,000 subscribers and 8,000 public watch hours in 365 days** (from 1 Feb 2027;
4,000 hours for an application made before that date). Only public long videos count: Shorts-feed views do not.

| If viewers watch on average | Views needed for 8,000 hours | For 4,000 hours |
|---|---|---|
| 5:00 | 96,000 | 48,000 |
| 6:00 | 80,000 | 40,000 |
| 7:00 | 68,600 | 34,300 |
| 8:00 | 60,000 | 30,000 |

- **What that means for us:** channels in this format get a median of 2,000-18,000 views a video, and one breakout
  carries the channel (CONTENT_GUIDE section 5). Thirty videos (the number we publish before judging the niche,
  PROJECT.md objective 3) is 60,000-540,000 views at those medians. At the low end that only just reaches the bar, and
  only if viewers watch 8 minutes on average; at 5 to 7 minutes it falls short (the table). At the high end it passes
  the bar several times over, and one breakout does the same. **Topic choice and the package decide which.**
- **Subscribers:** 1,000 needs about 10 new subscribers per 1,000 views over 100,000 views (*assumption*; the scoreboard
  shows our real rate per video).
- **Income after that:** finance channels earn about $4-11 per 1,000 views (`research/2026-12-11_niche-research.md`):
  100,000 views a month is roughly $400-1,100 a month. A video costs about $2 in tools (BENCHMARK.md), so the cost
  that matters is time: Albert's five approvals and about three hours of machine time a video.
- Log progress: `python3 scripts/scoreboard.py channel subs=N hours_365=N` (from YouTube Studio > Earn), monthly into
  `business/TRACKER.md`.

## 2. The six levers, and where each one is handled
| # | Lever | What moves it | Handled at | The number that shows it |
|---|---|---|---|---|
| 1 | **Topic** (the biggest) | a famous name with proven or rising demand and room left | research gate (gate 1), `yt-video-research`, CONTENT_GUIDE sections 2 and 7 | views against our other videos at the same age |
| 2 | **Package** | title A/B and thumbnail A/B that promise one clear thing the video keeps | PACKAGING.md (gates 1 and 11), the A/B test | impressions click-through rate; the A/B winner |
| 3 | **Opening** | the click confirmed in 5 s, the question by 0:30, 25+ changes a minute | RULES R2 and R13, the opening test (gate 9) | viewers still watching at 0:30 |
| 4 | **Hold** | a story that turns, a new picture every 2-4 s, bridges between chapters | outline (1b), RULES R1, seam check (7b) | average percentage viewed; where the retention graph drops |
| 5 | **Next view** | an end card held 15-20 s that points to a video that exists; playlists by pillar | section 4 below; UPLOAD.md extras | end-screen click rate; views per viewer |
| 6 | **Return** | a steady rhythm of uploads, one recognisable look and voice, replies in the first 48 hours | STYLE.md, ENGINE.md (the queue), `/yt-comment` | returning viewers; subscribers gained per 1,000 views |
Income is views x the rate advertisers pay. The rate is helped by length (videos of 8 minutes or more can carry ad
breaks, placed at chapter starts: UPLOAD.md extras), by staying advertiser-friendly (gate 11b), and by the audience
(finance pays well; "made for kids" pays almost nothing: POLICY.md).

## 3. Title mix (a decision for Albert)
Fact: 13 of the 17 titles in the launch order use "Explained Like You're 5". The formula has the strongest evidence
(CONTENT_GUIDE section 3), it is also copied by at least five channels, and the same guide shows it failing without a
sharp angle (594 views for one Enron video). YouTube's 2026 wording also names formats copied until videos feel
interchangeable as content that cannot earn (POLICY.md, re-check section 2).
- What already protects us: every video has its own angle and analysis, and **title B always uses a different formula**
  (PACKAGING.md section 1), so every A/B test tells us whether the formula wins for us.
- Counted again on 14 Dec 2026 by an independent audit: 7 of the first 10 in the launch order use it, it is another channel's signature format, and our own safety check flags "Like You're 5" over cartoon pictures as a made-for-kids risk. The audit's advice is a hard cap of 4 in any 10. **Still Albert's decision.**
- **Albert, 14 Dec 2026: "7 of the first 10 planned titles, we will edit those as we go along."** Our reading: no cap rule; each planned title is looked at again when its video is made (gate 11, `channel/PACKAGING.md`), with title B on a different formula as before. The made-for-kids check on the title and pictures stays (gate 11b).
  (Correction, 15 Dec 2026 ET (setup review): the first part of the quote above, "7 of the first 10 planned titles", is not in the saved record. Albert's words are only "we will edit those as we go along." (`memory/DECISIONS.md`, 14 Dec 2026); "7 of the first 10 planned titles" is our description of what he was answering.)
- Suggested, not yet a rule: no more than about half of any ten uploads in a row with one title formula; rotate the
  formulas listed in CONTENT_GUIDE section 3. `python3 scripts/engine.py check` warns when the next ten topics pass that share. After five A/B
  tests, the tally in CONTENT_GUIDE section 4 settles it.

## 4. The last 20 seconds (proposed 13 Dec 2026, waiting for Albert's yes; the pilot's end card holds 8.8 s)
YouTube's end screen can only use the last 5-20 seconds, and it is how a viewer gets to the next video.
- **Aim: the end card is on screen for 15-20 seconds.** The close itself is unchanged (STRUCTURE.md: what to watch
  next, one comment question, the education line, an end screen to the next video); what is new is how long the end
  card stays up. Write the close so its last paragraph carries three sentences on the
  end card: the line that sets up the next video, the comment question, and "Educational only. Not investment advice."
  (about 12 s of speech plus the 4 s hold). Something still changes every few seconds (RULES R1): a step for each sentence.
  `python3 pipeline/publish/publish_prep.py content/<folder>` prints the time; the safety check warns under 15 s (a warning to answer, never a fail).
- **The end card names a video that will exist:** the next one in the launch order, or one already public. The pilot's
  end card promises "What happens to Berkshire Hathaway now Buffett is gone?", which is sixth in the launch order: see
  the open decision in `channel/LAUNCH.md`.
- In YouTube Studio: Subscribe, plus one video ("Best for viewer" until the next video is public; then that video). End
  screens can be changed after publishing without touching the video.
- One plain line asking for the subscription, after the payoff and never before it (voice.md), is worth testing on
  video 2 (*assumption*: compare subscribers per 1,000 views with the pilot).

## 5. After every upload: log, compare, act
| When | Albert sends (numbers or a Studio screenshot) | Agent does |
|---|---|---|
| 48 hours | views, impressions, click-through rate, average view duration, average percentage viewed, watch hours, subscribers gained, top traffic source | `scripts/scoreboard.py add <folder> 48h ...`; reply drafts (`/yt-comment`); check the audience line is still "not made for kids" |
| 7 days | the same, plus the retention export | `scoreboard.py add <folder> 7d ...`; `/yt-retention`; lesson into the docs |
| When the A/B test ends | winner and watch-time shares | log in the video's `packaging.md` and the tally (CONTENT_GUIDE section 4) |
| 28 days | the same numbers; revenue once monetised | `scoreboard.py add <folder> 28d ...`; `scoreboard.py report`; `business/TRACKER.md` |

**The rules** (`scoreboard.py report` prints the flag and the rule number):
1. **LOW CLICKS** (click-through under 70% of our other videos at the same age, with 1,000+ impressions): it is the
   package. Let the A/B test finish and keep its winner. If both lost, make a new thumbnail and test again. Never change
   a title or thumbnail while a test runs: that stops the test (PACKAGING.md).
2. **LOW HOLD** (percentage viewed under 85% of our other videos): run `/yt-retention` on the export. More than 25% lost
   in the first 30 seconds is the opening; one steep drop is that moment (usually a chapter seam); a steady slide is pace.
   The lesson goes into FIRST_CUT.md and PILOT_LESSONS.md the same day.
3. **BREAKOUT** (3x our other videos at the same age): its follow-up topic moves to the front of the queue (Albert
   confirms), and the end screens and pinned comments of related videos point to it.
4. **Fewer than three videos:** no comparisons yet. Read the "typical" marks YouTube Studio shows, and change nothing on
   the strength of one video.
5. **Never:** judge click-through before about 1,000 impressions or 48 hours (our threshold; YouTube's advice is not to
   judge it right after uploading, to wait for a substantial number of impressions, and that videos under a week old
   or under 100 views show a wider range); re-upload a video; chase a small change in one number.

**Structure is tested the same way (14 Dec 2026):** each video records its structure choices and one planned change
(`metadata.json`, `structure`). `python3 pipeline/research/structure_study.py ours` and `scoreboard.py report` (results
by type, hook and title formula) read them against the numbers. One change per video; about five videos of a type
before a blueprint's beat is re-graded in `channel/EVIDENCE.md`. A wrong fact found after upload: `channel/POLICY.md`,
"Corrections".

## 6. Every month (the engine warns when it is due)
1. `python3 scripts/scoreboard.py report`: by pillar, what earns the views. Propose changes to the launch order; Albert decides.
2. The demand scan (CONTENT_GUIDE section 7; PRODUCTION_PROCESS step 0a), then set `last_demand_scan` in `ops/engine.json`.
3. Every second month: the YouTube policy re-check (POLICY.md), then set `last_policy_check`.
4. `business/TRACKER.md`: the month's row (videos, views, subscribers, income, spend).

## 7. Levers we are not pulling yet (and why)
- **Shorts:** on hold (Albert) and blocked until a 9:16 tool exists. From 1 Feb 2027 Shorts income also needs 10 million
  Shorts views in 90 days, so for a new channel Shorts are a way to be discovered, not a way to earn.
- **Other languages:** YouTube's automatic dubbing is open to all channels (2026). It is a switch in the upload
  defaults; a finance explainer dubbed by machine needs a listen before we trust it. Decision in `channel/LAUNCH.md`.
- **Ad breaks:** only once the channel is in the Partner Programme; the slots are already written in each UPLOAD.md.
- **Sponsors, affiliates, memberships:** selling sponsorships is out of scope for now (PROJECT.md); affiliates and
  memberships are not decided. None of them ever comes before the first chapter (RULES R2 and R8).

## Proposal (ours, proposed 15 Dec 2026, awaiting Albert; it blocks nothing): dates for the first ten uploads
Nothing here is decided (ask `upload-days`). The topics list has a "Publish date" column that is blank on all 35 rows and no cadence is fixed (`channel/CHANNEL.md` says 2-3 a week in one row and "TBD" in another). Review 08 proposes two fixed publish days a week until the first ten are public, with the engine counting back from each date: Albert's yes on the opening by day -4, the full cut by day -2, the package by day -1. The pilot goes first as soon as the channel, phone verification and the package are done (`channel/LAUNCH.md`); video 2 second unless Albert makes topic 33 (Berkshire) the second, because the pilot's end card promises it. Two clocks make dates matter: 22 of video 2's ledger rows need reading again after 28 Dec 2026, and the earning bar rises to 8,000 watch hours for applications from 1 Feb 2027 (section 1 of this page). Questions for Albert: which two days and what time; follow the launch order without asking, or not (`ops/engine.json` `start_without_asking`); two long videos a week or one long and three Shorts.
(Dated correction, 15 Dec 2026 ET (final fixes): the question id named above, `upload-days`, is a typo. The question is `cadence` in `ops/asks.yaml`. The line above is the old text, kept.)
