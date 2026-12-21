# The faster process, tested on the SpaceX body (19 Dec 2026, 04:45-11:30 ET)

Albert, 19 Dec 2026 04:45 ET: "comprehensively review these processes and optimize them starting from now and ensure the repo is fully
ready for hand off also / Make sure no errors in our set up like before and this video will be a good test of these processes".
This page records what the test showed. The rules it produced are dated additions in channel/ENGINE.md, the agent cards and
pipeline/PIPELINE.md (all 19 Dec 2026); each mistake is also a retro (learning/retros/video-spacex-filings-story.jsonl).

## What the new process does (PR 122, merged 07:45 ET; follow-ups on the video branch)
- Picture plan in parallel parts (scripts/spec_join.py): four builders in about 5 minutes each, against an hour or more for one.
- Body voice beside the pictures (engine PARALLEL {7: {6}}).
- Fact, pictures and viewer reviews side by side; while they read the video folder, fixes wait in drafts/ (scriptwriter) and in a
  content/zz-<name>-art/ copy (art-director), and land when the reviews are saved.
- Pre-film (pipeline/render/engine/prefilm.py): the chunk cache fills while reviews and voice retakes run, so the final render
  re-films only the changed paragraphs.
- The pictures pack in one command (pipeline/qa/pictures_pack.py), with the recorded timings and hybrid estimates for changed lines.
- $3 run limit (Albert, 05:02 ET).

## Measured
- Art-director fix batches: 25 findings in about 10 minutes (two batches in a copy), then 5-7 findings in 2-5 minutes a round.
- Reviews: a fact review 15-25 minutes, a pictures review 20-29 minutes; run side by side.
- Pictures review REAL findings by round: 13 (r1), 10, 7, 7, 5, 5 (r6). Fact reviews: 4 (r21), 2, 0, 2, 0 (r25).
- Pre-film: 59 paragraphs in about 50 minutes on 2 CPUs, beside the reviews; later passes re-filmed 11-32 changed paragraphs.
- Voice round: 4 jobs, 0.35 dollars actual; the 3s retake is 7 passages, worst case 0.67 dollars.

## What broke, and what now stops it
| What happened | Cost | Fix (file) |
|---|---|---|
| A tool edit in pipeline/qa/ while a viewer test ran voided the test (round 7, the last automatic one); main had filed the lesson on 18 Dec but no card said it | one viewer round | rule in ENGINE.md and the showrunner card; tool code voids only reviews that run tools (scripts/review.py) |
| The pictures pack was built on 2.6 words/s estimates though the voice was recorded | holds misread by about 10% | stills_prep.py timings refuses; pictures_pack.py |
| A rewrite after the voice round broke the page build (new sentence counts) | the first pre-film blocked | hybrid timings (prefilm.py, pictures_pack.py) |
| The GitHub run took 16 min; ship.sh waited 15 and stopped a green ship | a manual resume | SHIP_TIMEOUT 30 min (scripts/ship.sh) |
| The chunk cache key missed the previous paragraph's beats after the P21 cross-fade fix | would have reused stale chapter-start chunks | key v2 (chunks.py) + test |
| A test file with test_ functions and no runner passed without running | none caught | check_repo lint |
| The hooks self-test copied 5.9 GB of renders into /tmp: disk full, a pre-film died | about 15 minutes | copy only what git can see (tests/test_hooks.sh) |
| pm.py counted a re-opened rounds ask as answered (REAL) | handoff_check failed | pm.py skips asks with stop: + test |
| The voice launch checked the boxes, not the rounds rule | none (caught in review) | launch_job.py asks engine.gate_decision + test |
| A paragraph left with only a picture note | would break build.py | rule in the scriptwriter and art-director cards |
| prefilm.py wrote a 2.3 GB joined body nobody uses; a stopped pre-film left its copy | disk | prefilm fills the cache only; stop removes the copy |

## Still open (for the coach and the next process change)
- Pictures reviews find new REAL items every round (fresh eyes; the reviewer does not read earlier rounds). Rounds fall slowly
  (13 to 5); a self-check by the art-director with the same prompt before each round may cut a round or two.
- Picture notes in script.md drift from the drawn screens between scored drafts (PL72 keeps notes-only edits out until a scored
  draft); reviewers asked for a NOTE-SCREEN diff in contract_check.
- approve.py ask refuses a rounds box that already carries any word of Albert's, so a second round-limit hit is filed by hand in
  ops/asks.yaml (with stop: status-behind-the-work).
- The viewer test reads no visuals, so R14 items that are on screen only must also be in the script's picture notes.

## Added 19 Dec 2026, 12:30 ET (the last automatic rounds)
- Fact review round 26 (draft 3t): PASS, 0 REAL. Pictures review round 7: FIX FIRST, 2 REAL. Pictures REAL by round are now
  13, 10, 7, 7, 5, 5, 2, and the reviews cost nothing in money. Both the viewer test and the pictures review have reached the
  7-round limit, so one word from Albert on the rounds box decides both (yes accepts, no allows one more round of each).
- Running the pre-film beside the pictures review saved no time this round. Finding 2 was an engine bug (page_tmpl.html drew
  a blank note as a white chip), and the template's hash is in every chunk key, so all 58 filmed paragraphs went stale. That is
  about 50 minutes of filming again; the money cost is nil.
  - Lesson: the pre-film pays only when the next review will not change the shared engine.
  - Engine faults show up in the pictures review, so run it before the pre-film when time allows. If not, keep both, and
    expect a full re-film whenever an engine fix lands. Shared-engine fixes should land in one batch.
- The two fix agents ran side by side in about 5 minutes (render-engineer: 1 line + test; art-director: 7 findings + 2
  painted-out backgrounds) because no review was open, so they could edit in place. While a review is open, fixes still go
  to copies.
