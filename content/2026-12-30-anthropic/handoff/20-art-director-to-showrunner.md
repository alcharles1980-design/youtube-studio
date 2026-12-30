# Handoff: art-director to showrunner (30 Dec 2026, picture order for script draft 4)

1. **Done:** `visuals/` is on draft 4: 281 pictures, 12 already made (sample), 269 to order. Order it only after the script passes; if words change, run `python3 content/2026-12-30-anthropic/visuals/join_scenes.py` first (0 FAIL).
2. **Checks run:** join, shot_kind, scene_check, note_screen, layout_variety, quote_ground, plan_holds: 0 FAIL (timing from a stand-in voice). Not run on real pictures: unique_images, text_fit, OCR, pictures review.
3. **Open doubts:** in the folder holding the 14 sample files (`/home/claude/youtube-studio-anth-pics`, or copy `visuals/backgrounds/` and `visuals/depth/` first). The p26 quote card reads "to decide now, literally now" (the builder refuses words the voice does not say, so not "I have to decide").
4. **For the next stage:** from the repo root, one version each, 4 jobs on a100-large, expected $1.40, worst $2.52:
   `YS_HEAVY_WAIT=570 python3 pipeline/imagery/gpu_images.py run content/2026-12-30-anthropic --jobs 4 --timeout 900 --wait 2400 --versions 1`
   Reads `visuals/image_notes.yaml` and `visuals/imagery.json`; writes `visuals/backgrounds/`, `visuals/depth/`, `visuals/jobs.yaml`, `sessions/costs.csv`. Then `python3 pipeline/imagery/media_sync.py push content/2026-12-30-anthropic`, and every picture is looked at.
5. **Definition of done met:** no: pictures not made or reviewed.
6. **Suggestion:** none.
