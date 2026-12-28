Area: pictures
Reviewer: v5 scene checks, pass 3 (last)
REAL findings: 0
Reviewed: 119a56139745c4a36591fe09bfae2c576629fe2a

The three REAL findings of review 2 are fixed; each was run on the real film and each planted fault was caught. The new ffmpeg chain counts the same cuts and flashes as the old one. Buffett and NVIDIA differ from origin/main by one added PASS line. No REAL fault found. Seven small points are listed; none can come out of the video's present builder, except note 3, which needs a typing error in graphics.yaml.

All runs were in clones under /tmp/screv3 (`new` = 119a5613 with a copy of the real SpaceX folder taken at 06:58 ET, `base` = origin/main d7b141bc). The page was built with the video's own builder (`--body`, `--hook`).

| id | label | what | proof command | file:line |
|---|---|---|---|---|
| 1 | safe-but-noted | SCENE-PAGE catches an extra picture only when it is an extra entry on the page. A second, wrong picture inside an existing entry passes: 0 of 247 caught. Same for one wrong image where the page has a second framing (0 of 6 on 3 pictures). It asks "is the right picture among those shown", not "is it the only one". Not REAL because the builder makes a second framing only by copying the first (`dict(shot, ...)`). One-line fix: compare the set of images with the one planned. | `python3 /tmp/screv3/mut.py img` | pipeline/qa/scene_plan.py, page_faults, `if stem not in shown` |
| 2 | safe-but-noted | Words are compared as a set per picture, against all plan files together. So these pass: a text copied from another picture (0 of 199 caught); an extra "Photo: NASA, March 2019" beside ILLUSTRATION; a stale page still showing a panel deleted from graphics.yaml; a lost "PAINTED PORTRAIT" caption on the payer card. Two whole graphics can also vanish unseen: p03.1.0 (six "?" cards) and p21.2.1 (its words are in the headline). The set comparison was the same at review 2, so it is not a new weakening. | `mut.py drop`, `mut.py img`, `plant.py`, `plant2.py` in /tmp/screv3 | pipeline/qa/scene_plan.py, page_faults |
| 3 | safe-but-noted | A bar's drawn height is never compared with the figure written on it. With p33.1.0's 2024 value changed from 14.0 to 41.0, the bar still says $14.0bn but is over twice the height of 2025's $18.7bn, and no check mentions it. Never covered or claimed, but the film has several bar charts: worth a follow-up. | edit graphics.yaml, build `--body`, `contract_check.py --stage render`, diff with the clean run | pipeline/qa/scene_plan.py, NOT_DRAWN and ROW_DATA |
| 4 | safe-but-noted | A number held in a key called `to`, `from`, `d`, `max` or `size` is taken as geometry. The template's old `count` element prints `to`, so its number would be skipped. The v5 builder does not make that element today. | read | pipeline/qa/scene_plan.py, GEOMETRY |
| 5 | cosmetic | For a scene video, "PASS NUMBERS: every number the hook page draws ... (0 text(s) read)" is still printed (review 2 note 5). The next line reads all 2,149 texts, hook included. | render output | pipeline/qa/contract_check.py |
| 6 | cosmetic | In the builder's note, "extra" in the SCENES / SCENE-PAGE row promises more than note 1 shows. | read | v5_handoff/SCENE_CHECK.md |
| 7 | safe-but-noted | Merge order. SCENE-PAGE trusts spec.py's BUILDER because "the engine builds the film from it", but on this commit engine/build.py does not read BUILDER; that two-line change is only on the video's branch (eeb1225a). Until both are merged, the engine here would build a scene video from spec.py. It fails closed: a page built that way holds none of the plan's picture ids, so SCENE-PAGE FAILs. | `grep -n BUILDER pipeline/render/engine/build.py` on both branches | pipeline/qa/scene_plan.py, builder() |

What was checked and held
- Finding 1 of review 2, ran: clean page 247 pictures, 0 faults (27 takeaway lines, 1 split bar and 12 NASA credits accepted and named in the output).
  - Caught: every single picture dropped (244 of 244) or swapped (244 of 244); every credit dropped (235 of 235); every source line dropped (108 of 108); all 19 takeaway lines the builder's rule keeps; a wrong headline; a foreign word; a wrong credit year; an entry added or removed; ILLUSTRATION lost from a full-frame graphic.
  - Dropped texts not caught (16 headlines, 15 tags): their words are elsewhere on the same picture or in the scene's headline.
  - A NASA credit may be missing only on a full-frame graphic with a NASA credit line in sources.yaml: removing that line for p37.4.0 FAILs. At upload and render, ARCHIVE FAILs when a credit line is not in the package description (planted, caught), so the exception does not lose the credit.
- Finding 2 of review 2, ran: I ran the page's own JavaScript drawing functions and compared their text with what NUMBERS reads, element by element. No number or word drawn in the 247 pictures is missed (only step numbers 1 to 6 on payer cards and ?, tick and cross marks, which are typed in the template). Caught: $91.6bn in graphics.yaml before a rebuild; the same after a rebuild through the full contract_check; on the page alone; an invented number in a payer caption, in a sum's sign and in a credit.
- Finding 3 of review 2, ran: `test_the_render_stage_calls_it` passes, and fails when check_picture_content is unwired. In this container the file's one other failure (no English dictionary, apt package wamerican) is the same on origin/main.
- measure(), ran old against new on 12 clips: hard cuts, flashes, no cut at all, dropped frames, 10-bit, sound first, late video start, 2,000 s offset, two v5 samples and the 898 s probe film. Same duration, cuts (0, 2, 3, 31, 108) and flashes every time. A sound-only file and a one-frame file FAIL as before.
- Older videos, ran: contract_check at script, voice, render and upload on Buffett, NVIDIA and the template: identical, except one MONOTONY line at render and upload (PASS on both videos, "voiced before 22 Dec 2026"; WARN on the template, which has no voice). 20 single checks on Buffett and NVIDIA (40 comparisons), the screen sha and the review pack's events: identical.
- Weakened or skipped checks, read and ran: the spec-only checks a scene video cannot run are one FAIL line (SCENE-UNMEASURED); a check that crashes on a scene file is a FAIL.
- Test files run, all pass: test_v5_scene_tools, test_scene_check, test_v5_pictures, test_monotony_gate, test_video_budget, test_gpu_style.

The real video at render: 65 FAIL, none a wrong FAIL from SCENE-PAGE, NUMBERS, DOCPAGE, SCENES, CARD-SOURCES or DISCLOSURE. They are the four old limits waiting on the owner (LAYOUT, VARIETY, UNIQUE, SHOTS), steps not run in my copy (TEXTFIT, PACE, embeddings, pictures review), SCENE-UNMEASURED, SPEND rows, SCREEN-CHANGED and SCORECARD.

What I did not reach
- The words drawn inside a picture's own screen (T-Mobile, Starlink: 2 pictures): their drawing code is not one of the page's element functions, so my text comparison did not cover them.
- The full suite and tests/check_repo.py (the cloud runs them). I could not see the cloud result: `gh run list` printed nothing.
- A newer ffmpeg: only 6.1.1 is here, so the claim that newer versions failed the old two-output form is not confirmed. The new form was tested on 6.1.1 only.
- A real pictures pack (stills, text fit in a browser, embeddings) and any render.
- review_pack.py run to its end on the scene video, and export_video.py on it.
- The builder's folder was being edited while I worked; this judges the copy of 06:58 ET.
- No tracked file was changed by me. sessions/costs.csv already showed as modified when I started.

Verdict: PASS
