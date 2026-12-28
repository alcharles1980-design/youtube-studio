# Handoff: render-engineer to showrunner (28 Dec 2026)

1. **Done:** the whole v5 video built as scenes from SCENES.yaml revision 2 on the final 15:37 narration (visuals/v5/build_scenes.py, page2.html, graphics.yaml); SELF_CHECK part A and GRAPHIC_FACTS applied; scene_check runs first in the build (closes P84). Pipeline change: render/engine/build.py hands a spec with BUILDER to that file. Review packet: /home/claude/v5_handoff/review/ (map.tsv, sheet_00 to 11). No full render. Boxes: none to tick.
2. **Checks run:** scene_check PASS 0 FAIL; built words = SCENES.yaml in all 11 parts; 273 stills, no overlap or off-screen text; test_v5_builder OK; contract --stage render (audits/2026-12-28_v5_render_contract_scenes.txt). pace, motion, final_check not run (no film).
3. **Open doubts:** contract FAILs that read the old plan (VARIETY, LAYOUT, SHOTS, COUNT, NEARCOPY, SCENES); pictures review stale; three v5_p6 pictures and the new ones may be missing from media_manifest; blank coloured phone screens at p24.3.0 and p60.1.2.
4. **For the next stage:** counted pictures review on the packet; full render only on the showrunner's word (command and worst case in /home/claude/v5_handoff/BUILD.md, line 10); push the branch first.
5. **Definition of done met:** no: no film, gates 9-12 open.
6. **Suggestion:** NEW: COUNT, SHOTS, LAYOUT, SCENES and NEARCOPY should read visuals/SCENES.yaml, the plan the page is built from, not imagery_plan.json.
