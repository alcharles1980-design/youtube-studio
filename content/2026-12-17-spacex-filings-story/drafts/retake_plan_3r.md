# Retake plan, draft 3r (voice-producer, 19 Dec 2026). PREPARED ONLY: no job launched, nothing spent, real folder untouched.

V = content/2026-12-17-spacex-filings-story (the real folder). Files here: `retake_3r_lines.json` (the round), `body_joined_lines_3r.json` (the 62-passage body file for afterwards), `make_3r_lines.py` (makes both from the copy's lines.json; every unchanged passage is asserted word for word equal to what was voiced).

## 1. The retake set: 6 of 63 passages, 6 rows
Numbers are the passage number in the VOICED file (`body_joined_lines_3o_voiced.json`, 63 passages = the 63 wavs in `/tmp/pick_spx/wav`). Retaken passages are all below 61, so their number is the same before and after the renumbering.

| subset row | passage (full_row) | 3r para | 3r lines.json rows | what changed |
|---|---|---|---|---|
| 0 | 6 | p10 | 14-16 | "The first steps" -> "Some of the early steps" |
| 1 | 40 | p42 | 86-88 | adds "That cash is not profit: ..." (3q wording, never voiced) |
| 2 | 45 | p46 (2nd half; the passage 44 before it, rows 96-97, is unchanged) | 98-100 | adds the Moon-contract sentence (name: Moon) |
| 3 | 46 | p47 | 101-103 | "in that same quarter" |
| 4 | 48 | p49 | 105-108 | adds the Apollo lease sentence (name: Apollo; "fifty-one point three billion", 28 words) |
| 5 | 50 | p51 | 112-113 | "One customer of the AI business ... thirty-four point five percent ... in that quarter" |

Not retaken: the Close (words and rows 135-137 identical), every other passage, the hook. Dates: none of the six holds a date; DATES check on the file PASSES.

## 2. After the voice: the body, in this order
Prereq (showrunner, because I may not write the real folder yet): 3r in `V/script.md`; `prep_lines.py` -> `V/voice/lines.json` (3r, 138 rows); fact review of 3r passed; `cp content/zz-spacex-art/voice_prep/retake_3r_lines.json V/voice/`; remove the stale `V/voice/retake_p10_p42_lines.json` (3q wording, would voice p46-p51 old). `python3 pipeline/qa/contract_check.py V --stage voice` 0 FAIL (launch_job runs it itself and refuses on a FAIL; on the copy it shows only the missing status/audits FAILs, DATES and LINES pass, the file is read as a retake subset).

1. Launch four jobs (section 4), fetch each: `python3 pipeline/voice/launch_job.py --fetch JOB_ID <P> --into /tmp/cu_takes/<P>`.
2. Pick (6 rows, no halves needed): `python3 pipeline/voice/pick_takes.py V/voice/retake_3r_lines.json /tmp/pick_r3 /tmp/cu_takes/spxr3 /tmp/cu_takes/spxr3s2000 /tmp/cu_takes/spxr3s3000 /tmp/cu_takes/spxr3s4000` (parents, not wav/). Read its NUMBER and CLOSE-LISTEN lines.
3. Swap into a NEW pick (never over the old one): `python3 pipeline/voice/retake_passages.py swap V/voice/retake_3r_lines.json /tmp/pick_spx /tmp/pick_r3 /tmp/pick_spx3r --lines V/voice/body_joined_lines.json` (--lines must still be a 63-row file, so do this BEFORE step 4; the current body_joined_lines.json has 63). Check `retake 000..005 -> passage 006, 040, 045, 046, 048, 050`.
4. Remove the two quote sentences = drop their whole passage (it is its own passage, 61 in the voiced file, so there is no cut inside a passage and no new join point to make). Renumber the Close (voiced 062 -> 061); no tool does this (suggestion in section 6):
   `mv -f /tmp/pick_spx3r/wav/062.wav /tmp/pick_spx3r/wav/061.wav` (the quote clip is overwritten in the NEW pick only; /tmp/pick_spx still holds it) and `cp content/zz-spacex-art/voice_prep/body_joined_lines_3r.json V/voice/body_joined_lines.json` (62 passages; idx = rows 4..137 once, in order, which assemble_joined checks). Keep the 63-row 3q file as `V/voice/body_joined_lines_3q_prev.json`, as 3o was kept.
5. Assemble: `python3 pipeline/voice/assemble_joined.py body V/voice/body_joined_lines.json V/voice/lines.json /tmp/pick_spx3r/wav /tmp/body_3r` -> body.wav, body_sentences.json (134 sentences), body_joins.json, body_passages.json, sentences.json (hook_sentences.json from V/voice + body). Copy those into V/voice/. The gap between passage 60 ("Last, SpaceX assumes ...") and the Close is now made by assemble's body rule: read it in body_joins.json and listen to it.
6. `python3 pipeline/qa/voice_check.py V` (the old "1 line changed" FAIL should go; timings +-0.5 s).
7. Listen-back, both saved in V/audits/ and stamped: `python3 pipeline/qa/listen_check.py V/voice/body.wav V/voice/body_sentences.json V/audits/<date>_listen_body.md` and the same with `--close` -> `V/audits/<date>_listen_close.md`. 0 NUMBER?; listen to every flag and FORM?, in full to: "fifty-one point three billion", "thirty-four point five percent", Apollo, Moon, and the two by-ear doubts from the scriptwriter ("comes" within three sentences; "about ... billion dollars of" in p49). Then `contract_check.py V --stage render` LISTEN-BODY 0 FAIL.
8. Join check on the six new edges (the retaken passages' neighbours: passages 5/7, 39/41, 44/45/46/47, 47/48/49, 49/50/51) with the body_joins.md method (worst pitch step, gap) and the new 60 -> Close join.
9. Keep the pick: upload `/tmp/pick_spx3r` (wav/, takes.json, retake.json) to `Greattests/youtube-studio-media` `videos/2026-12-17-spacex-filings-story/voice/picks/body_3r_full/` and add it to media.json beside body_3o_full (no tool does it; if /tmp is gone, restore `body_3o_full` first).
10. Fetch costs: `launch_job.py --fetch` logs each actual. Then the art-director re-fits picture timings from the new `body_sentences.json` (every sentence after p46 moves; p46 and p49 each gain a step; the quote entry is gone).

## 3. Names (Apollo, Moon)
`known_names.txt` has neither (contract NAMES WARNs for both; Moon is a plain word, the WARN is only its capital). The rule is one test take per new name. The tools cannot fold test rows into the round: swap copies EVERY subset row into its `full_row` slot, so extra rows would overwrite real passages. A separate names job would be counted as four jobs again (about $0.27 at a 10-minute timeout) for what the round already gives: passage 48 and passage 45 carry Apollo and Moon in four seeds each, so they ARE the test takes. Proof by ear, not Whisper small (PL78): after the pick, check the picked take's heard text; once heard right, add `Apollo` to `pipeline/voice/known_names.txt` (I am allowed to), then run the `--close` listen so that sentence is cut out and heard with medium.en. If Apollo is said wrongly in all four takes: add a respell to V/voice/pronounce.json and retake passage 48 only (about $0.05, one more round).

## 4. Cost and launch
- Jobs: 4 (one per seed, R13), 6 passages each, t4-small ($0.40/h), timeout 1500 s (25 min). Estimate by launch_job's own rule: 6.7 min a job, $0.04 a job, about $0.18 the round; the real 63-passage round took 13 min for $0.09 a job, so expect about $0.02 a job, about $0.08 the round.
- Worst case (price x timeout x jobs) = 0.40 x 25/60 x 4 = **$0.67** the round. Under the $1.00 line in `spend_guard.py`, so no approval needed. Logged for the video $1.43 of $5.00 (so $3.57 left; worst case leaves $2.90); month $7.21 of $40. At the default 90-minute timeout the worst case would be $2.40 (the guard would ask for approval): so pass --timeout 1500. (Albert's $3 a run of 19 Dec is not in the code: `spend_guard.LIMIT = 1.00`; harmless here.)
- Not run: the dry run itself (the file must sit in V/voice/ for launch_job to find the status page); the cost numbers above are from `launch_job.costs()` and `spend_guard.check()` called with 6 lines, 1 take, 1500 s, 4 jobs.

Exact launch commands (run from the repo root once section 2's prereq is met):
```
V=content/2026-12-17-spacex-filings-story
python3 pipeline/voice/launch_job.py spxr3 $V/voice/retake_3r_lines.json --status $V/status.md --timeout 1500            # dry run first, then add --go
python3 pipeline/voice/launch_job.py spxr3 $V/voice/retake_3r_lines.json --status $V/status.md --timeout 1500 --go
python3 pipeline/voice/launch_job.py spxr3s2000 $V/voice/retake_3r_lines.json --status $V/status.md --timeout 1500 --seeds 2000 --go
python3 pipeline/voice/launch_job.py spxr3s3000 $V/voice/retake_3r_lines.json --status $V/status.md --timeout 1500 --seeds 3000 --go
python3 pipeline/voice/launch_job.py spxr3s4000 $V/voice/retake_3r_lines.json --status $V/status.md --timeout 1500 --seeds 4000 --go
```
Wait about 6-13 minutes, then fetch the four (job ids are printed at launch).

## 5. What I need
- Showrunner: 3r into `V/script.md`, `V/voice/lines.json` from prep_lines, the fact review of 3r passed (REVIEWED-VERSION), the retake file copied in, the stale retake_p10_p42 file removed. Albert's go to launch is not needed (under $1) unless the showrunner wants one before a paid step.
- Not mine to decide: which fact-review outcome could still change the words (any wording change after the launch voids the round).

## 6. Things that look wrong or missing
- `spend_guard.LIMIT` (1.00) and launch_job's text still say $1; Albert's limit is $3 since 19 Dec.
- No tool renumbers a joined body after a passage is removed (step 4 is by hand: mv a wav, copy the new body file). NEW suggestion: `retake_passages.py swap --drop 61` that drops passage(s), renumbers the wavs and writes the matching new lines file.
- The previous pick exists only in /tmp (`/tmp/pick_spx`, 63 wavs, intact) and on Hugging Face as body_3o_full; the new pick must be uploaded by hand.
- The current V/voice/body_joined_lines.json is the 3q file (63 passages, idx shifted by one from the voiced 3o one); voice_check keeps FAILing until step 6, as the handoff 31 said.
- Scriptwriter's open doubts (by ear): "comes" within three sentences (p46-ish and the Close), "about ... billion dollars of" (p42-49 number frame), the 28-word lease sentence.
