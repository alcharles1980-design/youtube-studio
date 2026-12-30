Reviewed: 1ba0739d30e29e5a5b041c2c31d666912db7af77
Verdict: PASS
REAL findings: 0

| Finding | Label | Where | What |
|---|---|---|---|
| finding 1 | safe-but-noted | pipeline/qa/card_sweep.py (LETTERED, PERIOD) | A few FAILs are still not sure: "Vitamin A" and "Rated triple A" give a cut-off FAIL; card "February to April" with "First quarter sales rose" gives a months FAIL when the sentence does not say "fiscal". No gate reads it and all real plans give 0 FAIL, so nothing is wrong now. |
| finding 2 | safe-but-noted | pipeline/render/engine/pagefonts.py | The new stop asks only whether the linked file exists. A fonts.css that is there but empty declares no face and passes the check. fonts.install compares the bytes and copies the file again, so a normal run mends it first. |

## Checks
1. Diff 9a9b4bb4..1ba0739d read in full (13 files). The record files match review 1; the README and docstring lines match the code.
2. Both noted faults were reproduced on 9a9b4bb4 and are gone:
   - Fonts: shoot.py on the Anthropic body page without fonts.css exits 0 and films on 9a9b4bb4; now "FONT FAIL", exit 1, no film.
   - Card sweep: all seven false FAILs of review 1 were shown on 9a9b4bb4; now none, or WARN. True faults still FAIL (July to September against nine months; ends on "the"; a quote never said).
   - Both new tests fail on the 9a9b4bb4 code and pass here.
3. Wrong stops: none found. 17 built pages opened through the new check (SpaceX v6 and v7 preparation body and hook pages, Anthropic body and hook pages): 6 faces, all pass. A folder with a space, "#", "%20" and an accent, and a link with "?v=2", also pass. Every caller of shoot.py builds through a step that installs the fonts (build.py, build_scenes.py, render_video.py, cloud_render.py). Cloud: a real bundle of the Anthropic page carries fonts/fonts.css, the five font files and pagefonts.py; unpacked alone, shoot.py filmed 3 frames, exit 0.
4. The optional_imports reason is true: the import sits inside no_browser(). With playwright made missing, the test prints NOT RUN, checks the call sites and exits 0. CI does not install playwright. Without the line test_machinery_deps fails. One wording point: the function is reached; the import error is caught there.
5. Passing here: test_machinery_deps, test_page_fonts (with a browser), test_card_sweep, test_early_look, test_no_external_fonts, test_cloud_render, and check_repo --no-tests (all good, 81 s).
6. card_sweep on the real plans, old and new alike: Anthropic 14 WARN, SpaceX v7 2 WARN, the SpaceX plan in this branch 5 WARN; 0 FAIL.

Not run: a full film, a real cloud job, the whole test suite. The SpaceX v7 pages were those already built in the preparation folder, not built again. Clone removed; nothing written in the work copies.
