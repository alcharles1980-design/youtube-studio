Area: money
Reviewer: v5 tools, pass 1
REAL findings: 2
Reviewed: 0153c8e31af620aa3dd57a0a106e5341a25f2aad

Money: no way found to get more than $11 for SpaceX or more than $7.50 for another video. Both REAL findings are in the v5 picture checks.

| id | label | what | proof command | file:line |
|---|---|---|---|---|
| F1 | REAL | Wrong PASS. For a spec.py video, a number on a `map`, `pie`, `bars` or `blocks` overlay is not seen (number_of lists 8 overlay kinds only), so a number step with no number_style passes. In the test video three such steps (34.5%, 63 billion, $11.4bn) give SHOT_KIND: PASS, exit 0; the same words on a `tag` give FAIL. Real case: SpaceX's own spec, map p27a "170 MISSIONS, 2025 / OVER 80% BY WEIGHT", reads number=False. On an entry without `v4`, a `chart2` pie whose figure is a number, not text, is missed too. Fix: read every overlay that draws text, and numeric values. | `python3 /home/claude/scratch_v5tools_rev/repro.py` (R1); `cd /home/claude/scratch_v5tools_rev/repo && python3 ../real_spec.py` | pipeline/qa/imagery_plan.py:187 |
| F2 | REAL | Wrong FAIL. For `v4` spec entries (the way SpaceX is written) the older `numeric` flag is passed in, and it finds digits in picture names (`p48`) and in the rotation `"r": -1`. A then/now split, or the stamp "WHICH PAYS FOR THE OTHERS?", counts as a number step and FAILs for having no number_style; adding a style makes it count as a number. On SpaceX's current spec 49 of 304 plan steps are counted this way. The change's own test says a picture name with digits is not a number, but tests number_of alone, not this path. Fix: do not pass `numeric` to number_of. | same two commands (R2; 'false': 49) | pipeline/qa/imagery_plan.py:211 (flag made at :201) |
| N1 | safe-but-noted | Version text such as "v5 draft", "v5.1.2" or "version 5": r19_video says strict, v5_of says not v5, so the v5 checks are skipped in silence. gpu_images refuses such a version when a style is set, but uses the house style when none is. "v5", 5 and "v5.1" are right. | `python3 /home/claude/scratch_v5tools_rev/versions.py` | pipeline/qa/shot_kind.py:59 |
| N2 | safe-but-noted | A v5 of an older folder that R19 does not name (NVIDIA, Buffett): shot_kind.py on its own FAILs, contract_check and plan_gate only WARN. SpaceX and every folder dated from 21 Dec 2026 are strict in both. | same script, last two lines | pipeline/qa/contract_check.py:662, pipeline/qa/plan_gate.py:48 |
| N3 | safe-but-noted | If the $11 entry is broken, SpaceX falls to $8.50 (its ticked box of 20 Dec), not $7.50. The box is backed by his recorded yes, so this is not extra money, but spend_guard now uses it for every kind of job, where before only the cloud render did. The box says "for the R18 rebuild of v4". | call engine.video_budget with a broken entry | scripts/engine.py:497 |
| N4 | safe-but-noted | An entry lower than the general limit (for example $5) is kept by the money guards, but spend_check uses the larger figure ($7.50). No such entry exists. | reading; not run through spend_check | pipeline/qa/spend_check.py:79 |
| N5 | safe-but-noted | follow-up: no test runs number detection through a whole spec.py video (F1 and F2 would have shown). | tests/test_v5_pictures.py | tests/test_v5_pictures.py |
| N6 | cosmetic | budget_entry says "the general limit then holds" for a bad entry, and the brake says "it gives no video more money"; a ticked box can still apply (N3). | reading | scripts/engine.py:449, :993 |
| N7 | cosmetic | A broken visuals/imagery.json while finished pictures are being collected says "Nothing was launched", though the job has run. | reading | pipeline/imagery/gpu_images.py:38 |

What was checked and held
- Money: full path, relative path, trailing slash, `/.`, `x/../`, slug, upper case, trailing space, a subfolder, another date with the same slug, empty, None, list and number. Only the exact folder name gets $11, and its spend is counted with it. A slug gets $7.50.
- Entries: NaN, infinity, 0, negative, text, true, above the month budget, dates before the video, in the future or impossible, missing keys, wrong types. None gave more money and none crashed. $3.01 a run is refused for SpaceX.
- spend_guard, cloud_render and spend_check all answer $11 for SpaceX on the real files. The brake, board and pm.py call the same function (read, and their tests pass).
- gpu_images: all 337 SpaceX prompts, sizes and seeds are the same as on origin/main. The change does not touch the model, licence or run-limit code. With an own style, "No people." is dropped only for `people: true` or `portrait: true`. It is a prompt instruction, not a check of the finished picture: a note naming a person without either flag is still sent, with "No people." after it.
- Monotony: at the render stage the three existing videos each gain one PASS line and nothing else changes, apart from SpaceX's spend line ($8.5 to $11).
- Commit e3d1e5a9 (inbox rows out of the test sandbox): only takes live data out. It edits the sandbox copy in tests/test_hooks.sh; no hook or script changes. The overdue-row rule is still proven with a fixed row in tests/test_learn_flow.py:133-135. Both test files pass.

Tests: the change's four new files and tests/test_hooks.sh pass, and so do 44 further files on money, engine, approvals, pictures, state and learning, and 4 on the render gate, rules and ship.

What I did not reach
- tests/check_repo.py did not finish: stopped at 200 s and again at 570 s, with no result either way.
- The full test suite; any real cloud job; the monotony measurement on real audio beyond its own tests; pipeline/voice/job_full.py (read only).

Verdict: FAIL
