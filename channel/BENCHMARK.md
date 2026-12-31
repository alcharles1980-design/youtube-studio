# The benchmark videos: SpaceX v7 (style, in every aspect) and the Buffett pilot v6 (the numbers where stricter)

Albert, 13 Dec 2026, on the pilot: "really good... make this the benchmark". 29 Dec 2026, on SpaceX v6: see the dated section at the end.

Every new video is measured against this one. Its first cut must be **at least this good**, not reach it after six
versions. How to get there first time: `channel/FIRST_CUT.md`. Every mistake made on the way from v1 to v6, and what
now stops each one: `channel/PILOT_LESSONS.md`.

**"How Warren Buffett Turned Insurance Into $176 Billion"** (title A since 13 Dec 2026; title B and the working name: "The Real Engine Behind Warren Buffett's Fortune"), folder `content/2026-12-12-buffett-real-engine/`.
- Files: Hugging Face `Greattests/youtube-studio-media`, `videos/2026-12-12-buffett-real-engine/` (`final/upload-1080p.mp4`,
  `final/master-1080p.mp4`, `previews/v6-phone-720p.mp4`; list in the folder's `media.json`).
- Script: `script.md` draft 7, with a Sources line beside every fact. Pictures: `visuals/spec.py` + `visuals/hook_page.py`.
  Voice: `voice/lines.json`, `voice/sentences.json`. Upload text: `UPLOAD.md`, `metadata.json`.
- Its reviews and checks: `audits/` (scorecards, fact diffs, listen-backs, seam check, final check, QA report). Not saved
  there: the v5 picture cold reviews (their findings are flaws P17-P19 in SCRIPT_FLAWS) (the hook listen-back is v5's, `audits/2026-12-13_v5_listen_hook.md`: the hook audio is unchanged since v5).

## What good looks like (watch it before you write a new video)
- **Story:** a question in the hook ("how did he really get rich?"), then a misconception taken apart. Chapters turn:
  what float is, how he got it, what it bought, what researchers found, the other side, the real engine, what to watch.
  Every chapter opens with a bridge from the last (M19) and closes on something new on screen (P20).
- **Words:** one person telling a story (R10). Every number is dated and sourced and the same on screen and in the
  voice. One name per company in a sentence. Actions are given to whoever does them (M16-M18). There's an "other side"
  chapter, and no advice.
- **Pictures:** an illustrated period scene for every paragraph (54 backgrounds; none used more than twice except the
  plain paper card), cards and stamps that land on the words, charts that say what the voice says, real people drawn and
  labelled in the right era, a chapter title shown alone at each clean cut (P21).
- **Voice:** Chatterbox voice D at the R13 settings. Four takes a line, picked as one performance. Gaps follow the
  meaning. Punches and sparse effects in the hook only. No music.

## The numbers to meet or beat
| Measure | v6 | Where it is measured | Target for a new video |
|---|---|---|---|
| Length | 16:44 (hook 45 s) | final_check | 11-17 min (CONTENT_GUIDE) |
| Words | 2,695 in 176 lines (hook 119) | voice/lines.json | ~150 words a minute |
| Visual changes | 17.5 a minute (280 beats, 70 paragraphs) | `pipeline/qa/pace_check.py` on the render (changed 14 Dec 2026; before that build.py counted the plan, not the picture) | 15+ (RULES); 25+ in the first 45 s |
| Opening: longest gap without a visible change (added 14 Dec 2026) | not measured on the pilot | `pipeline/qa/pace_check.py <opening-test.mp4> --opening` | no gap over 4 s |
| Opening loudness (added 14 Dec 2026) | not measured separately | measured on the opening test before it is sent (AGENT_STANDARDS section 4) | -16 LUFS +/- 1 |
| A number or comparison picture holds (added 14 Dec 2026; Albert, video 2 opening v3) | not measured | stills and the picture review (P27 -> opening_check) | about 2.5 s or more |
| Chapter breaks | 7, each with a bridge line and a clean cut | seam_stills.py | every break |
| Holds into a chapter (HIGH) | **0** (v5 had 2) | seam_stills.py before render, final_check.py after | 0 |
| Holds of 8 s+ (MEDIUM) | 4-5 | seam_stills.py / final_check.py | 5 or fewer, each answered in status.md |
| Loudness / true peak | -16.2 LUFS / -1.1 dBTP | final_check | -17 to -12 LUFS, peak at or below -1 dBTP |
| Sync, black, dead air | none | final_check | none |
| Number misreads by the voice | **0** | listen_check (NUMBER?) | 0 |
| Listen-back flags | 49 of 167 body lines (UNCLEAR?, RUSHED END?, ENDS RISING?) | listen_check | each one listened to; fewer than v6 |
| Script scorecard | 80 (round 3 on draft 5, facts FAIL; fixes in drafts 6-7; a fresh fact review of draft 7 on 13 Dec still found 3 unsourced word claims: audits/2026-12-13_fact_review_draft7.md) | cold review | **85+ with facts PASS on the final draft** |
| Known-wrong wordings | 0 | ai_tells.py KNOWN-WRONG | 0 |
| QA report | 0 CRITICAL, 0 HIGH | qa_report.py | 0 CRITICAL, 0 HIGH |
| Cost | voice ~$2 in all (v5 $1.85 + v6 $0.12); images on the free Cloudflare tier | sessions/costs.csv | about $1-2 a video |
| Albert's notes on the version shown | v5: 8; v6: none beyond "really good" | his watch-through | aim for none on the first cut |

## Where v6 is still not the ceiling (raise the bar here, don't copy it)
- The scorecard stopped at 80 after three rounds, and the final draft fails a fresh fact review on three claims made in words
  (no wrong numbers). A new script must reach 85 with facts PASS on its final draft.
- The hook asks its question at about 37 s. Albert accepted this for the pilot only; R2 (question by 0:30) applies to
  every new video.
- There are 4-5 held pictures of 8-10 s (9:28, 9:38, 11:05, 12:21). Albert didn't flag them, but a new video should have
  fewer.
- Many of the voice lines flagged by the listen-back are v5 takes Albert accepted. A new video's picks should give fewer
  flags.
- No music yet (waiting for Albert to pick a licensed track), and no Shorts (blocked: ROADMAP "Before video 2").

## Added 14 Dec 2026 (video 2's opening notes)
Albert, opening v3: his words are in `memory/CORRECTIONS.md` and `channel/SCRIPT_FLAWS.md` P27 (opening_check).
Our reading: a number or comparison picture that holds under about 2.5 s fails the benchmark even when the count of changes
passes (P27 in `channel/SCRIPT_FLAWS.md`). The opening-pace row above is now measured on the render, not the plan (P26).

## Corrections added 14 Dec 2026 (setup review; the lines above stay as written)
- The pilot's opening gap was written "not measured". `pace_check.py` (its header, 14 Dec 2026) gives pilot v6's first 30 s as 30 changes a minute with a longest gap of 6.2 s. That would not pass the 4 s rule set above; the pilot was accepted by Albert before the rule existed. The whole-video 17.5 a minute was counted on the plan; a render count has not been made for v6 here.
- Length: "11-17 min (CONTENT_GUIDE)" in the table has no saved word of Albert's behind it; see `channel/AGENT_STANDARDS.md` section 5.
- Pace: "25+ in the first 45 s" is a rate of 25 a minute as `pace_check.py` measures it (see the correction under `channel/QUALITY_STANDARD.md` item 7); the pilot fails the newer 4 s gap rule, and the band is Albert's to set.
- Jargon, plain: LUFS is a loudness unit; dBTP is the highest peak in the sound.

## Added 28 Dec 2026: what the next first cut is also measured against
- Text and flow: the NVIDIA video v2 (Albert: "much better"); in the minute 2:00 to 3:00 nearly every scene has a headline and building text, and one hard cut (measured 28 Dec 2026).
- Look, SpaceX v5: P29, P30 -> scenes, headline, tied text, each picture once (no check)
- Look, SpaceX v5: P28 -> no setting or picture style comes back (contract_check, shot_kind)
- Voice, SpaceX v5 "raw take A": V15, V16, V17 -> varied, close, unprocessed, a minute heard first (first_chapter)
- SpaceX v5, first full cut (Albert, 28 Dec 2026 23:23 ET: "Overall, the video is very good."; "everything else is very good"): the reference for look, pace, text and voice until a later film beats it

## Added 29 Dec 2026: SpaceX v6 is the benchmark for story, quotes, pictures and text on screen
Albert, 29 Dec 2026: "the story telling approach made all the difference and so did the quotes".
Which film each row is measured against (the split is ours):

| What | Film | Note |
|---|---|---|
| Story and quotes | SpaceX v6 | `channel/STORY_STANDARD.md`; replaces the "Story" line under "What good looks like" where they differ |
| Pictures and text on screen | SpaceX v6 (`content/2026-12-17-spacex-filings-story/`) | replaces the pilot's "Pictures" line and the NVIDIA "Text and flow" line above |
| Words and voice | as above (R10, R13; Albert, 28 Dec 2026 on v5) | unchanged |
| The numbers in the table "The numbers to meet or beat" | the pilot v6 | stay as the floor wherever they are stricter than v6 |

## Added 31 Dec 2026: SpaceX v7 is the benchmark for style in every aspect
Albert, 02:42 ET: "Remember we need to follow our latest video spcx v7 style in every sense and aspect". 02:56 ET, asked whether anything in v7 should not be copied: "V7 is great".
He named nothing to leave out. It is not a yes to upload v7.

- v7 takes v6's place in the 29 Dec table above, for story, quotes, pictures, screen text, words, voice, opening and package. v6 stays as history; v7 is v6 with corrected facts and a few new pictures.
- **The floor stays:** the Buffett pilot v6 for the numbers where stricter, in the table "The numbers to meet or beat". So do the rules: where v7 itself misses one, the rule stands (`channel/STYLE_V7.md`, "Where v7 does not meet our own rules").
- The style line by line: `channel/STYLE_V7.md`. Your list: `channel/STYLE_V7_CHECKLISTS.md`. Examples: `python3 scripts/style.py find "<words>"`.
- Compare a video: `python3 pipeline/qa/style_v7_check.py content/<folder>` (a report, not a gate). It judges by our existing rules: which rule covers which number, and what v7 misses, is in `channel/STYLE_V7_RULES.md`.
