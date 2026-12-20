1. **Date:** 20 Dec 2026. art-director to showrunner.
2. **Done:** pictures rebuilt to R17 (v3): scene backdrops, sized varied cards, cam rotation, r11 fixes. Boxes with evidence: variety_check PASS, border_check 0 FAIL, overlay_overlap 0 FAIL, info/note 0 FAIL, plan_holds 0 FAIL, docpage 0 FAIL, NUMBERS/PICTURES PASS (audits/2026-12-20_art-director_pictures_checks_v3.md).
3. **Not done:** full pack, frame_fill, pace and seam read (disk 4.4 GB, guard 6 GB; WORK/full_v2 is 11 GB and yours).
4. **Next:** free 2 GB, then `rm -rf WORK/pictures_v2a WORK/pictures_v2a_work; python3 pipeline/qa/pictures_pack.py content/2026-12-17-spacex-filings-story WORK/pictures_v2a`, then frame_fill.py, then fresh pictures and fact reviews.
5. **Open:** render-engineer must re-render; hook unchanged; stills not yet looked at in full.
6. **Suggestion:** NEW: make pictures_pack's disk guard report which WORK folders to delete.
