Area: pictures
Reviewer: v5 tools, pass 2
REAL findings: 0
Reviewed: 8d22679817741716729e19b46bc65d2b066e5a78

F1 and F2 are both fixed, proven with my own cases run through a whole spec video and with the engine's own drawing code on every real overlay. I found no wrong result that breaks the written rules, no crash on a real folder, and no change in the money answer; N1 is the one worth reading before the v5 spec is written.

| id | label | what | proof command | file:line |
|---|---|---|---|---|
| N1 | safe-but-noted | Two numbers in one sentence: only the first `number_style` is kept. A styled tag plus an unstyled "34%" pie gives PASS. A second overlay in the same style as the next number step also gives PASS. 14 sentences in today's SpaceX spec have two or more number overlays (e.g. P39 step 2, two splits). Not REAL, because SOURCES_YAML.md asks for one style per step, and the step has one. If Albert wants every number styled, collect all styles per step. | `ip.number_of([{'k':'tag','a':'14','number_style':'C'},{'k':'chart2','kind':'pie','pct':34}])`; also run through `spec_video` in tests/test_v5_pictures.py: exit 0 | pipeline/qa/imagery_plan.py:216 |
| N2 | safe-but-noted | An old-style `pie` with words in both `big` and `rest` prints no digit, but `pct` still counts as a number: a wrong FAIL. No real spec does this; SpaceX uses `chart2`, which always prints the figure. | `python3 /tmp/v5r2w/own.py`, line "pie that prints words only" | pipeline/qa/imagery_plan.py:190 |
| N3 | safe-but-noted | A big note that is a picture credit with a date ("ARCHIVE PHOTO: FALCON HEAVY, FEB 2018") counts as a number step and needs a style. Small notes do not. It errs on the strict side. | SpaceX spec entries 15 and 49 (counted from 0) | pipeline/qa/imagery_plan.py:222 |
| N4 | cosmetic | With `--paras 27-28` the warning says "paragraphs 0-26 (the hook)" are not in the plan. The hook is only 0-3; the rest were left out by the option. | `shot_kind.py <SpaceX as v5> --paras 27-28` | pipeline/qa/shot_kind.py:133 |
| N5 | safe-but-noted | The version "version five" (a word, no digit) is read as old, so the v5 checks are skipped. | `ip.version_kind('version five')` | pipeline/qa/imagery_plan.py, version_kind |

What was checked and held
- Commit (ran): HEAD fcb9fd62 adds only the board, review 1, fix_rounds.csv and costs.csv. My clone is still clean.
- F1 (ran): 14 overlay cases, each with an unstyled number, all FAIL with "no number_style": map, pie, bars, blocks, chart2 pie, chart2 bars, tl, split, jar, formula, name, paper, years, split2. The real map "170 MISSIONS, 2025 / OVER 80% BY WEIGHT" (P27) now reads as a number.
- F2 (ran): a stamp with `r: -1`, a digit-free map, bars with words, a docz source line, and position, gap and frac values all PASS. A then/now split with p48 and p49 raises no number failure.
- Engine comparison (ran): I drew every overlay of the SpaceX, NVIDIA, Buffett and template specs with page_tmpl.html's own functions and compared the digits. The check never called a digit-free overlay a number. It missed digits only in source lines, quote credits, paper journals and small notes, which the code leaves out on purpose.
- Unknown kinds (ran): none of the four real specs has one.
- Real SpaceX folder copied and set to v5 (ran): no crash. It FAILs as expected: 330 pictures without labels, 36 white-card steps, 79 number steps without a style. The hook (P0-3) is reported as not checked.
- 23 version forms (ran): no crash. "v5 draft", "v5.1.2", "version 5", "v 5", "5,1" and a list all FAIL by name. v5, V5, 5, 5.1, v05 and v10 are read as v5.
- Older videos (ran): without the new number fields, the plans and shot_kind results of all four folders are identical at 0153c8e3 and 8d226798.
- gpu_images (read): it uses the same version reader and refuses an unknown form before launch.
- Money (ran): engine.py, spend_guard.py, cloud_render.py, spend_check.py, paidjob.py, pm.py and ops/engine.json are identical since 0153c8e3. video_budget gives SpaceX $11, and NVIDIA, Buffett and a new folder $7.50, on both commits.
- Tests (ran to the end, exit 0): test_v5_pictures.py, test_gpu_style.py, test_video_budget.py, test_monotony_gate.py, test_hooks.sh ("ALL PASSED").

What I did not reach
- The full test suite and tests/check_repo.py.
- contract_check, plan_gate and pictures_pack run on a v5 folder (I only looked up where they call shot_kind).
- Any cloud job, and a fresh attack on the money code: I confirmed only that it is unchanged.
- A finished v5 spec: none exists yet, so the PASS cases use the test's small video.
- Numbers spelled out in words are not seen; the code says so.

Verdict: PASS
