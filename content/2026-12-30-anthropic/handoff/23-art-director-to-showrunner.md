# Handoff: art-director to showrunner (30 Dec 2026, pictures moved onto script draft 6)

1. **Done:** `visuals/` is on draft 6: 281 pictures, 12 made (none of their subjects changed), 269 to order. `page2.html`: the rolling-digit figure now rises in as one line (TEXTFIT failed on the split digits).
2. **Checks run:** join, shot_kind, scene_facts, note_screen, layout_variety, quote_ground, plan_holds, text_fit: 0 FAIL; scene_check: only "picture file is missing". Timing, scene_facts and text_fit from a stand-in voice and placeholder pictures, in a throwaway copy.
3. **Open doubts:** `voice/lines.json` is still draft 5, so SCENE-VOICE fails on the real folder until the voice moves. Draft 7 word changes: rerun `join_scenes.py`. Not run: unique_images, OCR, pictures review.
4. **For the next stage:** order from the repo root: `YS_HEAVY_WAIT=570 python3 pipeline/imagery/gpu_images.py run content/2026-12-30-anthropic --jobs 4 --timeout 900 --wait 2400 --versions 1` (expected $1.4, worst $2.52), then `python3 pipeline/imagery/media_sync.py push content/2026-12-30-anthropic`; every picture is looked at.
5. **Definition of done met:** no: pictures not made or reviewed.
6. **Suggestion:** none.
