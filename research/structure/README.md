# The structure study: how we find, record and test the skeleton for each video type

Started 14 Dec 2026 (Albert: "what do we have in place to research the optimal structures... and then... to go
replicate that and find the winning formula?"). Before this, each blueprint rested on two or three hit videos watched
once, with no ordinary videos to compare them with. This page is the method; `channel/STRUCTURE.md` is the result.

## The question
For one video type (A company story, B founder or investor, C money disaster, M markets explained, E economy news):
**what do the videos that break out do differently from the ordinary videos of the same channels?** Then: does it
hold on our own videos?

## Step 1. The sample
- **Breakouts:** about 10 videos of the type that got at least 4 times their channel's usual views (the "multiple").
- **Ordinary:** about 5 or more videos of the same type from the same channels, at 1.5 times or less. Without these
  we would only learn what every video does.
- Prefer faceless explainer channels like ours; note the presenter where a video is not.
- Where they come from: `research/data/2026-12-13_format-scan/competitors_*.csv` (channel, views, multiple, minutes),
  `python3 pipeline/research/prevideo.py study ...`, the NexLev and vidIQ connectors (limits: `data/SOURCES.md`).

## Step 2. Coding (the codebook: `research/structure/codebook.yaml`)
- Each video is read from its timestamped transcript or watch notes and coded with the same closed fields: how it
  opens, when the question is stated, how the body is ordered, whether the mechanism is explained, where the turn
  lands, how it ends, and so on.
- **Two coders, separately** (two fresh agents; neither sees the other's file). Both files are kept in
  `research/structure/coders/` (dated, `_A` and `_B`). Then
  `python3 pipeline/research/structure_study.py agree A.json B.json --write`: a field they agree on in fewer than 80%
  of videos is not reliable and is not used. Tighten its question in the codebook, or drop it. The result is kept in
  `reliability.json` with the two files it came from, and the repo check works it out again from them on every push.
- `... merge A.json B.json` writes the agreed rows to `research/structure/videos.csv`. A field they disagreed on is
  left blank and named in `disputed`.
- Transcripts are read, not kept: the table holds our coding, never a rival's words (rule R9).
- Since 14 Dec 2026 the coders read notes made by our own watch route (`pipeline/research/watch_notes.py`): a timed log
  in the model's own words, kept in `research/structure/notes/<type>/` so a third coder can check the coding. The
  notes are not transcripts and are never quoted in a script.

## Step 3. The comparison
`python3 pipeline/research/structure_study.py compare A --write` -> `research/structure/findings_A.md`: for each field,
breakout against ordinary. With fewer than 5 videos in a group it only describes. A difference is a **lead**, graded D
or C in `channel/EVIDENCE.md`, never a rule on its own: views depend on topic, title and thumbnail before structure.

## Step 4. Into the blueprint
A lead goes into the type's blueprint as an "Evidence" line with its numbers, and at most one becomes the next video's
**planned change** (one change per video, so its effect can be read). The blueprint's version number goes up when its
beats change.

## Step 5. Our own videos are the real test
- Every video records its structure choices in `outline.md` ("Structure choices") and `metadata.json` (`structure`),
  with the same field names as the codebook, plus the blueprint and its version, the title formula and the one
  planned change.
- After publishing, `python3 pipeline/research/structure_study.py ours` lists each video's choices beside its results
  (`business/scoreboard.csv`); `python3 scripts/scoreboard.py report` groups results by type, hook and title formula.
- Judge a type after about five of our videos of that type, on our own numbers: the percentage viewed, where viewers
  leave (`/yt-retention`), the click rate. Then the grade in `channel/EVIDENCE.md` moves, up or down.

## When to run it
- Before the first video of a type (a small study is better than none).
- Each video's research step adds its two or three studied rivals to the table (`yt-video-research`, step 4).
- Again when our own results disagree with a blueprint, and at least every six months per type.

## What exists (14 Dec 2026)
- The ten hit videos watched on 12 Dec, coded twice from their saved notes: `research/structure/videos.csv`,
  agreement in `research/structure/agreement.md` (13 of 17 fields reliable). All ten are hits, so there is nothing to compare yet.
- **Company stories, the first full study:** 18 videos picked from four faceless channels (7 breakouts, 11
  ordinary): `research/structure/sample_A.csv`. Waiting for transcripts: the free connector allowance was used up
  on 13 Dec and returns on 17 Dec; vidIQ could do it now for 90 of the 100 credits left this cycle (Albert's call).
- **Albert, 14 Dec 2026: "we already have our own independent YouTube research tool, so use that."** The study's
  notes are made with our own watch route, `python3 pipeline/research/watch_notes.py run research/structure/sample_A.csv
  --out research/structure/notes/A` (34 parts of up to ten minutes; the free allowance is 20 a day, so two nights).
  The connectors (NexLev, vidIQ) are used only when he asks.

## What exists (21 Dec 2026; added, the 14 Dec list above is kept as written)
- **Watch notes for all 18 company-story videos** (34 of 34 parts, finished 21 Dec after eight nights; the free model was
  busy on several): `research/structure/notes/A/`.
- **Steps 2 and 3 done for type A** (commit 85e89c9e): two coders, 17 of 17 fields reliable in this round (13 of 17 in the 14 Dec round; pooled 16 of 17, see the correction below)
  (`research/structure/reliability.json`, coders' files in `research/structure/coders/`), agreed rows merged into
  `research/structure/videos.csv`, comparison in `research/structure/findings_A.md`: 9 breakouts (the 7 sampled plus the
  two 12 Dec hits, which have no ordinary videos from their own channels) against 11 ordinary videos.
- **Caveat:** both coders were the same model reading the same watch notes, so the agreement overstates how reliable the
  coding is. A coder of another model, or a person, on a few videos would test it.
- **Step 4 done (21 Dec):** five leads went into `channel/blueprints/1-company-stories.md` as dated Evidence lines and into
  `channel/EVIDENCE.md` rows 25-29, all grade D (none passes its test, Fisher exact or Mann-Whitney, p 0.18 to 1.0): big-number hook 6/9
  against 3/10; first number at a median 3 s against 6 s; question stated at 21 s against 30 s; spoken roadmap 3/9 against
  1/11; chapters 6 against 4. One planned change for the next company-story video: the first spoken sentence carries the
  big number, said by 0:03. Blueprint version unchanged (1): no beat changed.
- **Next: step 5** on our own company-story videos (`structure_study.py ours` after each is published); about five before
  any grade moves.
- **After merging main (21 Dec):** main had added two SpaceX breakouts coded by one coder only (18 Dec, the SpaceX video's
  research). `findings_A.md` (9 against 11, two coders) is kept as the basis of the step 4 lines; re-running
  `compare A` now gives 11 against 11 with the same direction (big-number hook 7/11 against 3/10, first number 3 s against
  6 s, question 24 s against 30 s, roadmap 4/11 against 1/11, chapters 5 against 4). A second coder on those two rows would
  let `compare A --write` replace the file.
- **Correction (21 Dec 2026, after a fresh review; appended):** `agree --write` had replaced the 14 Dec round in
  `reliability.json`. It now keeps every round (date, videos, the two coders' files), appends and never replaces, and
  `compare` judges each field on all double-coded videos pooled (the rule and why: `POOL_RULE` in
  `pipeline/research/structure_study.py`; test `tests/test_structure_reliability.py`). Pooled, **chapters is 21 of 28 (75%):
  not reliable**, so the chapters lead (EVIDENCE row 29) is withdrawn; the question-time lead stands (24 of 28). Four leads
  remain, all D. `findings_A.md` was re-run (11 against 11, with main's two single-coder rows) and carries the same note.
- **Correction 2 (21 Dec 2026, second fresh review; appended):** the pooled rule was chosen after the counts were seen. The
  stricter "fail a field if any round failed it" would also stop comparing question_stated_s (6/10 on 14 Dec), twist_pct
  (5/9) and ending_type (7/9), and would withdraw EVIDENCE row 27. By the study's own lead rule only row 25 (the big-number
  hook) is a lead; rows 26-28 are descriptions (gaps under twice the agreement tolerance, or under 30 points). All stay D;
  the planned change rests on row 25. A coder from another model on the type A videos would settle the rule question.
