Reviewed: 98139fa286a5b4e868ff28371035a761da2869be
Verdict: FIX FIRST
REAL findings: 1

| Finding | Label | Where | What |
|---|---|---|---|
| 1 | REAL | pipeline/render/engine/chunks.py `SCENE_DRAW` (line 21) and pipeline/render/scene/page2.html | The two sides of the join do not know each other. Main's new render keys (P113) reuse parts of a scene film only when the hash of the page's draw section is in SCENE_DRAW. It holds the SpaceX page only (73930a834aacc97f). The shared page's section is c7346e848137e72e, so page_kind says "unknown" and every part is keyed by the whole page: any change re-films the whole film, for every video made with the shared builder. Never a stale picture, but partial re-render is lost. No test covers it: test_chunks_key.py reads only the SpaceX page. |
| 2 | safe-but-noted | tests/test_scene_shared.py | Two of its 8 tests (`test_a_document_is_measured`, `test_a_document_needs_a_browser`) could not be judged here: the disk guard refused (5.0 GB free, needs 6). The guard was not bypassed. |

## Proof of finding 1
Four-part scene film of test_chunks_key.py on the shared page2.html; one word changed in the last part. Parts whose key moved are listed below ("now" = 98139fa2, "hash" = the same with the hash added in memory, "old" = chunks.py and fingerprint.py of 76ce15ff).
- old (before the join): part 4 only
- now: all 4 parts
- hash: part 4 only; the scene tests of test_chunks_key.py pass on the shared page too

Fix: read the shared page's draw section and add c7346e848137e72e to SCENE_DRAW; add the shared page to `test_scene_page_of_the_repo_is_known` (fails today). In that section the only difference from the SpaceX page is fitDoc, which measures the document's own box and reads no film data, so scene_drawn() needs nothing new.

## Checked and clean
1. Nothing lost from main, nothing doubled. ops/fix_rounds.csv and sessions/costs.csv: main's file is an exact prefix, no repeated row, no row of 76ce15ff missing. Against main, the three pages and PROBLEMS.md differ only by this branch's own lines (P115 seen again, count 2). `rules.py check`: CURRENT_RULES.md is current.
2. A fresh merge of 76ce15ff and main differs from this commit only in CURRENT_RULES.md, PROBLEMS.md, fix_rounds.csv (the two conflicts and the P115 row) and the two session files. No conflict marks.
3. pipeline/render/scene, pipeline/voice/directed.py, pipeline/qa/*.py: identical to 76ce15ff.
4. Tests, own clone: test_directed_hook_count, test_problem_register, test_ship_faults, test_chunks_key pass. test_scene_shared as a file: exit 1 (finding 2); its other 6 tests pass one by one. The scene code is unchanged since review 2, where the file passed.

Not run: full suite, a film render, any network call.

Note added by the builder when saving: the two row ids read "finding 1" and "finding 2" in the reviewer's report; written here as 1 and 2 because a "Fixes:" trailer cannot name an id with a space. Nothing else changed.
