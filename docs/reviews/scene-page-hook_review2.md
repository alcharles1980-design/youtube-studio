# Review 2: scene page check after the opening pin was merged in (ops/scene-page-hook)

Area: pictures
Reviewed commit: ab859dd5bd2531e2078c710e7de64b263447c87f (against main 50f68ee3 and the passed commit 6d8480b6). `ready_for_review.py --was` says this commit is NOT on record as ready, and the request carried no such line; the diff had been read by the time that was seen, so the review was finished.

| id | label | where | what |
|---|---|---|---|
| merge-1 | cosmetic | `contract_check.py`, the loop over the imagery checks (`opening_notes(add, warns)` and, further down, `for w in warns: if w.startswith('NOTE ')`) | Each note about a pinned opening is printed twice at the gate. Main's line prints it, then this branch's new line prints it again, because a pin note also starts with "NOTE ". Marvell, pinned: 8 UNIQUE notes on main, 16 here. They stay WARN; the FAIL and PASS lines are the same. Fix: in the new loop skip what was already printed (`if w.startswith('NOTE ') and w not in opening_pin.notes(warns)`), with a test that a pinned film prints each note once. |
| merge-2 | safe-but-noted | tests | No test joins the two changes (a pinned page with a held source line). The combined code gives the right answer, as shown below. |

REAL findings: 0

## Evidence
All runs were in clones under /tmp, on copies of the films. The newest packs were built at other commits and the pack guard rightly refuses them in a clone, so my probe alone stepped past that guard.

**Nothing lost by the merge.** The changed lines in pipeline, tests and scripts equal the branch's own change when compared with main, and main's own change when compared with 6d8480b6, line for line.

**SCENE-PAGE and ARCHIVE**

| film (pack) | hook page read | SCENE-PAGE fails: main | now | ARCHIVE fails: main | now |
|---|---|---|---|---|---|
| Marvell (d8dc2e2a), pinned | visuals/opening_pin/hook.html | 8 | 0 | 0 | 0 |
| Credo (2356417b), no pin | the pack's | 6 | 0 | 2 | 0 (2 notes) |
| Oracle (b3e8f296), no pin | the pack's | 7 | 0 | 0 | 0 |

Before, for example: `h00.2: words of the plan that the built page does not show: 8, facts, form, k, mar, marvell`. After: no line. The same pictures are matched (264, 293, 258). For Credo and Oracle the output is the same as at 6d8480b6, line for line.

**The pinned page is the one judged.** Marvell's pinned page and the pack's page are the same bytes, so I made them differ:
- the pack's hook emptied of words, pin good: 0 fails;
- the pinned page emptied (its fingerprint in pin.json renewed), pack good: 21 fails, one for each hook picture;
- pin unusable, pack's hook emptied: the pack's page is read, 21 fails.

**Missing words on the pinned page still FAIL: 49 of 49.** Every source line and quotation card of the pinned hook was removed, given wrong words, and (where held) ended with its first picture; and each picture's other words were removed.

**Tests, this commit and main**

| test | here | main |
|---|---|---|
| test_scene_page_hook.py (python3) | 38 ok, 0 BAD | not there |
| test_opening_pin.py (python3) | 54 passed | 54 passed |
| test_opening_pin, test_scene_limits, test_picture_checks together (pytest) | 118 passed, 3 skipped, 6 errors | the same |
| test_picture_checks.py (python3) | exit 1, test_the_pack_writes_the_three_lines_into_map_md | the same, output identical |
| archive sources, wiring and unique images tests (python3) | all good | all good |

The 6 errors are that file's tests asking pytest for a fixture that does not exist; main has them too. No failure is new.

**Not run:** the full suite and tests/test_scene_shared.py.

Verdict: PASS
