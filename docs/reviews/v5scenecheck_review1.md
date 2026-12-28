Area: pictures
Reviewer: v5 scene checks, pass 1
REAL findings: 2
Reviewed: 78766fa9e17a4e70690183eecc22d4e6dd9a4459

Videos without SCENES.yaml get identical output, and most faults I planted in the real SpaceX scene file were still caught. Two protections are lost for scene-file videos without the change or its notes saying so: words edited after a passing fact review no longer make that review stale, and painted portraits of real people no longer trigger the archive-photo rule.

| id | label | what | proof command | file:line |
|---|---|---|---|---|
| 1 | REAL | Missed call site: `screen_sha` hashes only visuals/*.py. I edited SCENES.yaml, then v5/graphics.yaml, after a stamped passing fact review; it stayed "current", so SCREEN-CHANGED never fires. The same kind of edit in spec.py gives "stalescreen". Pictures and opening reviews use the same sha. Fix: hash both files. | `cd /tmp/scenecheck_rev1 && python3 b5.py` | pipeline/qa/versions.py:82 |
| 2 | REAL | ARCHIVE real-subject rule weakened. `real_subjects` now comes only from old scenes.py tags, so 8 pictures of Musk and Shotwell are untagged; chapters judged fall from 5 to 1. With chapter 4's archive rows removed, the old tree FAILs and the new one is silent. Today's film has the rows, so it is not failing now. | `python3 /tmp/b6.py` in /tmp/scenecheck_rev1_old, then in /tmp/scenecheck_rev1 | pipeline/qa/scene_plan.py:141 |
| 3 | safe-but-noted | Nothing checks that the film is built from SCENES.yaml. A stub file in a copy of NVIDIA dated 20 Dec cut FAILs from 23 to 11 (OVERLAP and SCENE-EVENTS gone). Only SCENE-UNMEASURED and VARIETY MOTION, which always FAIL, are sure to block it. If Albert drops those, this becomes REAL. | `python3 b4.py` | pipeline/qa/contract_check.py:517 |
| 4 | safe-but-noted | In folders dated before 17 Dec without panels.py, a stub removes HOLDS FAILs (Buffett 17 to 13) and skips BORDER, with no SCENE-UNMEASURED line. Missing narration_words.json turns HOLDS into a WARN. | `python3 b4.py` | pipeline/qa/plan_holds.py:76 |
| 5 | safe-but-noted | contract_check does not run scene_check. Placeholder text adds nothing to it; a missing credit, or an AI picture credited "Photo: NASA", only lowers the disclosure count. scene_check catches all three, but only the SpaceX folder's own builder calls it. | `python3 sc_break.py /tmp/scenecheck_rev1` | pipeline/qa/scene_check.py:3 |
| 6 | safe-but-noted | The new "answers No" test is partial. "Does the video contain altered or synthetic content? Answer: No." passes; "AI question: no AI music, but say Yes…" fails wrongly. The old check never read the answer, so it is not weaker. | run `ai_disclosure.NO.search` on those lines, lower-cased | pipeline/qa/ai_disclosure.py:28 |
| 7 | safe-but-noted | Every scene picture is hard-coded as moving, so MOTION's plan pass cannot fail. VARIETY MOTION says camera share is unmeasured, and the pixel pass still works when a pack exists. | read; `motion_check.py` passes on the plan alone | pipeline/qa/scene_plan.py:140 |
| 8 | safe-but-noted | An empty or broken SCENES.yaml crashes contract_check with a traceback. It fails closed, but hides every other result. | empty the file, run `contract_check.py --stage render` | pipeline/qa/plan_holds.py:75 |
| 9 | cosmetic | `contains_synthetic_media: true` on a stills-only film makes the upload sheet say AI video clips are used. The answer stays Yes. | read | pipeline/publish/publish_prep.py:146 |

What was checked and held
- Ran 15 check commands (contract_check at three stages) plus publish_prep on Buffett, NVIDIA and the template, base against new: all identical.
- Ran on broken copies, contract_check FAILs: picture repeated in another paragraph; missing source line; figure with no claims row; unlisted file; missing file; invented quote as the whole text. A partly quoted invention in the body gives the same WARN as before.
- Picture repeated within one paragraph: scene_check FAILs. contract_check only notices the longer hold.
- Altered-content answer, ran: ILLUSTRATION and PAINTED PORTRAIT give Yes; real photos with a synthetic voice give "as asked, truthfully". On SpaceX the old tree wrongly said "drawn (non-realistic)"; the new one says Yes (190 illustrations, 7 portraits, 76 photos). Drawn videos keep the old answer.
- Checks that crash on a scene file in strict videos now FAIL instead of WARN (read; the change's test covers it).
- Ran 31 test files in a clean clone, including both new ones and the card_sources, media_listed, plan_holds, variety, precheck, R18 and R19 tests: all pass.

What I did not reach
- The full test suite, tests/check_repo.py, test_stills_prep_guard.py and the versions.py selftest.
- I found no test file named for safety_check, publish_prep or contract_check; I ran those tools directly.
- `scene_check.py film` on a real film (only its synthetic clips, through the test), a pictures pack, embeddings and any render.
- precheck.py end to end on the real SpaceX folder.

Verdict: FAIL
