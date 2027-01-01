# Marvell opening pictures: checks without a render (1 Jan 2027, art-director, art-marvell)

Passed: join_scenes 0 FAIL; scene plan 0 FAIL 0 WARN; legibility hook.html 0 FAIL 1 WARN (6 screens faster than reading time, worst 0:07: 22 words in 5.22 s); number holds (hold_problems) pass; card_sweep 0 FAIL 5 WARN (body); near_copy 0 pairs; shot_kind, spend_check, ai_disclosure, clips_check, layout_variety PASS; scene_similarity 0 FAIL 3 WARN (no picture times); cloud OCR 0 FAIL on 262 pictures; cloud note match 0 clear mismatches, 1 doubtful (mv_p10_08, body).

Hook build: 20 pictures in 57.7 s (20.8 a minute), 2.0 to 5.2 s each, 7 under 2.5 s.

Not run: pace_check, the full opening_check (both need the film). Nobody has watched the film.
Open in the body: note_screen 1 FAIL (p21: a note says 'not drawn' for $2.67B, which is on screen; the note is in the script's picture notes).

## contract_check --stage render, FAIL lines (local run; OCR-PICTURES fails here for want of a dictionary, and passed in the cloud)
```
FAIL  SCREEN-CHANGED: 2027-01-01_fact_review_draft9_r5.md: Screen sha 54f575c8d5c6 is not the screens now (8163a2a61990): a screen file (visuals/*.py, or for a scene video SCENES.yaml or visuals/v5/) 
FAIL  SCENE-PAGE: no built page to compare with visuals/SCENES.yaml (python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round> builds it)
FAIL  VARIETY MOTION: no built page holds the scene file's pictures, so movement was NOT measured
FAIL  CHART-COMPLETE: no built page holds the scene file's pictures, so nothing was measured (run the pictures pack)
FAIL  GRAPHIC-EMPTY: no built page holds the scene file's pictures, so nothing was measured (run the pictures pack)
FAIL  CARD-OVERLAP: no built page holds the scene file's pictures, so nothing was measured (run the pictures pack)
FAIL  SCENE-UNMEASURED: event pictures in the right place (SCENE-EVENTS): no field says which words an archive picture belongs at, so nothing was measured (only Albert may drop it)
FAIL  UNIQUE: how long pictures stay was NOT measured on a built page (build it: python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round>)
FAIL  TEXTFIT: this video's text was never measured (python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round> measures it; or text_fit.py measure)
FAIL  PACE: no pictures pack of this video yet, so its pace was never measured (python3 pipeline/qa/pictures_pack.py content/<folder> WORK/pictures_<round>)
FAIL  SCRAPS: no report of the body as it is timed now (1 report(s) in audits/): python3 pipeline/voice/scrap_check.py NARRATION.wav content/2026-12-30-nvidia-invested-billion-marvell/voice/sentences.
FAIL  OCR-PICTURES: could not run ocr_check.py (RuntimeError: no English dictionary: apt-get install wamerican)
FAIL  PICTURES-REVIEW: no pictures review in audits/ (python3 scripts/review.py launch pictures content/<folder> --attach <hook stills> --attach <chapter-break stills>); a gate closes on a saved fresh
```
