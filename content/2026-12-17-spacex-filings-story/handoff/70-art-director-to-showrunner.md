# Handoff: art-director to showrunner (2026-12-28)

1. **Done:** picture round 15 fixes (34 pictures; `visuals/`, shot labels, five NASA photos swapped in, new pictures, `words:` on dated archive rows); package credits gained "Image: NASA / Robert Markowitz" (`UPLOAD.md`, `metadata.json`); pack `WORK/pictures_v5_rev5`; sheet `/home/claude/v5_handoff/look/round15.jpg`.
2. **Checks run:** limits-copy `scene_drawn.py` 4 PASS; limits-copy UNIQUE 0 findings; `spend_check.py` PASS; `scene_check.py plan` PASS; archive, near-copy, scene-similarity PASS; screen words 0 differ from SCENES.yaml.
3. **Open doubts:** screen words changed (p08.1.0 p34.1.0 p37.1.0 p40.2.1 p42.1.1 p44.2.0 p44.2.1 p46.1.0 p48.1.0 p49.3.0 p60.2.0) need a fresh screen fact check and pictures review; the pack's `map.md` still shows FAIL lines under the branch's old limits.
4. **For the next stage:** limits-copy `plan_gate.py` prints SPEND and SCENES FAIL because it reads its own cost log and embedding cache; see `/home/claude/v5_handoff/BUILD.md` for the later list.
5. **Definition of done met:** no; no fresh visual review yet of the changed pictures.
6. **Suggestion:** NEW: `plan_gate.py` run from another copy should read the cost log and embedding cache of the video's own repo (seen this round).
