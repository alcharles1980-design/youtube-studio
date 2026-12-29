# Handoff: art-director to showrunner (2026-12-28, v6 look)

1. **Done:** 8 pictures replaced (p02.1.0, p04.1.1, p05.2.0, p06.1.1, p36.1.1, p39.1.1, p41.1.0, p42.1.1; new files `visuals/backgrounds/v6_p*`, pushed to Hugging Face); ILLUSTRATION chip off by one switch (`ILLUSTRATION_LABEL` in `visuals/v5/build_scenes.py`); SCENES.yaml `end:` 8 s tail with the AI line, default 0; test in `tests/test_v5_builder.py`.
2. **Checks run:** `tests/test_v5_builder.py` OK; `scene_check.py plan` PASS; builder `--all` 247 pictures, 944.5 s, 0 layout findings on the stills taken; `near_copy.py` PASS; `contract_check.py`, `unique_images.py`, `shot_kind.py`, `archive_sources.py` show no FAIL that HEAD did not already have.
3. **Open doubts:** v5p_p07_20, v5p_p07_03, v5p_p33_02 have AI hand or lettering faults but show only blurred behind full graphics (left as they are); no full render, so the 8 s tail has not been heard or through final_check.
4. **For the next stage:** the screens changed (new end line, pictures), so fact and pictures reviews are needed again; `media_sync.py check` lists 213 files missing both here and in the v5 build folder (old manifest rows).
5. **Definition of done met:** no; no fresh visual review of the changed pictures yet.
6. **Suggestion:** NEW: the picture review should judge every generated picture at full size for hands, folders and emblems (Albert found the folder; a van emblem slipped into a candidate this round).
