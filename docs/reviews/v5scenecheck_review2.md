Area: pictures
Reviewer: v5 scene checks, pass 2
REAL findings: 3
Reviewed: 8bb6145bce1221e9ff31015e27e8baf884039c98

Findings 1, 2, 3, 5 and 8 are fixed as reported, and videos without SCENES.yaml give identical output. Three new faults: the new page check fails 30 correct pictures of the real film, a wrong number in an opening graphic passes, and one existing repo test now breaks.

| id | label | what | proof command | file:line |
|---|---|---|---|---|
| 1 | REAL | Wrong FAIL. I built the page with the video's own builder: SCENE-PAGE fails 30 of 247 pictures. 18 are takeaway lines the builder leaves out on purpose when the graphic already says them (`takeaway()`). 12 are "Photo: NASA" credits it leaves out on full-frame graphics. Same 30 with the live builder at about 04:45 ET. The builder's "all 272 matched" predates `takeaway()`. Fix: accept the takeaway omission; settle the credits separately (RULES.md says credit NASA, so those 12 may be a true film fault). | in /tmp/scenecheck_rev2/new: `build_scenes.py VIDEO WORK/pictures_rev_work --body`, then `--hook`, then `scene_plan.page_faults(VIDEO)` | pipeline/qa/scene_plan.py:187 |
| 2 | REAL | NUMBERS misses drawn text. Only graphics.yaml entries with `mode`, plus `screens`, are read. I changed the `split` total from $19.6bn to $91.6bn: the hook page draws it, but contract_check never mentions it. `payer_pictures` captions and `ops` are also unread. The old check missed this too, but the table says every number on screen is sourced. SCENE-PAGE never reports page words absent from the plan. | edit `split`, build `--hook`, run `contract_check.py --stage render`, `grep 91.6` gives 0 | pipeline/qa/scene_plan.py:49 |
| 3 | REAL | An existing test breaks: `test_the_render_stage_calls_it` looks for a line starting with `check_pictures(`, and the change put `check_scene_film` before it. Passes on base, StopIteration here. check_repo.py runs every test, so CI goes red. The check itself is still wired. | `python3 tests/test_picture_checks.py` | pipeline/qa/contract_check.py:1258 |
| 4 | safe-but-noted | Embedded payer JPEGs (base64) are read as page words, so a short lost word on those cards can be hidden. | read | pipeline/qa/scene_plan.py:143 |
| 5 | safe-but-noted | For scene videos, "PASS NUMBERS: every number the hook page draws" reads 0 texts, and precheck's docpage_quotes passes while contract_check fails DOCPAGE. The render gate covers both, except the text in finding 2. | render output | pipeline/qa/contract_check.py |

What was checked and held
- Ran, finding 1: one edit each in SCENES.yaml, graphics.yaml, build_scenes.py and page2.html made fact, pictures and opening reviews stale; contract_check FAILs. `review.py save` rejected the first three edits, `launch` refused an uncommitted one, and the precheck stamp stopped matching.
- Ran: screen sha, stamps and input records of Buffett, NVIDIA, the template and the committed SpaceX folder (sha only) equal the base.
- Ran, finding 2: with chapter 4's archive rows removed, ARCHIVE FAILs, naming Musk and the portrait.
- Ran, findings 3, 5, 8: stub, empty, broken, no-scenes, wrong-type and no-pictures files on Buffett and NVIDIA. Every render and upload run FAILs with SCENES lines, no traceback. The script stage ignores the file.
- Ran, planted and caught: wrong panel figure, wrong graphic amount, wrong source document, missing credit, swapped or repeated picture, wrong headline number, "Photo: NASA" on an AI picture. Missed: finding 2 only.
- Ran, no SCENES.yaml: 66 command comparisons, 0 differ; publish_prep identical.
- Ran: 81 test files. 78 pass, including both new ones; test_heavy_lock passed on a longer re-run; test_picture_checks fails (finding 3); check_repo timed out.
- Ran: precheck at all three stages, no crash.

Remaining FAIL kinds on the real video (my copy, about 04:14 ET)
- True faults: NUMBERS and CARD-SOURCES (-$4.5bn; a later commit says a row was added), DOCPAGE (our summaries), ARCHIVE rows, SPEND rows, DISCLOSURE flag, SHOTS labels and runs, UNIQUE holds.
- Steps not run: FRAME, PACE, TEXTFIT, SCENES embeddings, REVIEWED-VERSION, SCORECARD, PICTURES-REVIEW, ROUNDS-PICTURES.
- Old rules the format does not meet: LAYOUT, VARIETY RUN and SHARE (measured correctly).
- Old rules it cannot meet: VARIETY MOTION, SCENE-UNMEASURED.
- Wrong FAIL: SCENE-PAGE takeaway lines (18). Its 12 credit lines need a decision.

What I did not reach
- tests/check_repo.py to the end: stopped at 570 s.
- A real pictures pack (stills, text-fit in a browser, pixel motion, embeddings): the machine's heavy lock was held by another job.
- review_pack.py and export_video.py on the scene video.
- Findings 4, 6, 7 and 9 of review 1, left open by the builder.

Verdict: FAIL
