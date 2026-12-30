Reviewed: 43500e192adf5a160e37dcb39bc0140369b7caa3
Verdict: FIX FIRST
REAL findings: 4

Area: local-render. Merge base 0fa82556. Checked in a scratch clone; no network, no film renders (four single stills in Chrome only).

## Findings
| # | Label | Where | Finding | Proof |
|---|---|---|---|---|
| R1 | REAL | pipeline/render/scene/new_video.py (`there` check) | The documented first step refuses on every folder `engine.py start` makes. `start` copies `content/_template`, which holds `visuals/spec.py` and `visuals/hook_page.py`, and new_video writes nothing if either exists. The tool itself, PRODUCTION_PROCESS and the engine README all send a new video this way. The test misses it because it starts from an empty folder. | Copied `_template`, ran new_video: exit 1, "nothing written, these are already there: visuals/spec.py, visuals/hook_page.py". Fix: accept a file identical to the template's and replace it; test from a real `_template` copy. |
| R2 | REAL | build_scenes.py `full_el`, kind `document` (`k > 2`, `k < 3`) | `k` is a module global left by the shots loop (last picture's word index) or the quotation loop (a picture index), not the number of lines. A film whose last picture starts at word 0-2 of its paragraph gets the "few lines" sizes for every document. Lines are cut off, and the build still passes. | Same 4-line document, only the LAST picture of the film changed. k=0: size 92, msize 66; lines 3 and 4 are not on screen. k=4: size 74, tight; line 4 is cut. So `len(ps)` alone is not enough for 4 lines with a note and a chapter kicker: the sizes must fit the box too, or the build must stop. Inherited from the older copies, but now shared by every new video. |
| R3 | REAL | push_voice.py | It uploads and records any sound as the finished narration. It never calls voice_check, and media_sync.narration does not either (its docstring says it does), so a first cut has no later check at the fetch. | New hook.wav 4.0 s with an old hook_mix.wav 9.5 s left beside it: voice_check says "FAIL hook: narration 9.50 s, timings end 4.00 s"; push_voice (upload stubbed) recorded both files and exited 0. Bytes that are not a wav are accepted too. It also accepts another video's `folder` (would overwrite that video's sound on the hub), and v2 after v3 (then ignored, the highest wins). Fix: run voice_check first, require folder == videos/<name>/, refuse a version not above the highest. |
| R4 | REAL | build_scenes.py MAPFILE, worldmap.json | The shared outline covers the Pacific and the Americas. A new film with a map elsewhere builds cleanly with pins on empty sea. Only a docstring in worldmap.py warns. | London and Frankfurt pins: build exit 0, still shows a London pin on a blank grid and no land. Frankfurt is at x=-2626 and London at x=4398 (the 0-degree wrap), so they can never share a view. Fix: stop the build when a pin or view is outside the shared outline. |
| N1 | safe-but-noted | page2.html lines 65, 174 | The Anthropic copy changed its rolling digits (fade plus a small lift) at 1e629875, 06:31, after this commit. The shared page still has the old version, so the two now differ in those two lines. The commit gives no reason; decide whether to port it. | diff of both page2.html files and both built pages |
| N2 | safe-but-noted | tests | Three changes have no failing test: `shared_screen_files` inside `screen_sha`, the pace_probe scene.yaml line, and the scene_plan stops.py fallback. The code is right by reading. push_voice's upload path is untested as well. | Each mutated in turn; test_scene_shared.py stayed OK |
| N3 | cosmetic | stops.py `FRAMED` comment | Names tests/test_v5_builder.py; the shared page is tested in tests/test_scene_shared.py. | read |

## Answers
1. New video: only from a truly empty folder (test passes); not from the engine's folder (R1). No company name, date or paragraph number found in the shared .py files; colours are in scene.yaml. The map is the one film-specific leftover (R4). My name search of page2.html errored, so that file was only read in part.
2. Equality: REPRODUCED for the page as it was at this commit. Full Anthropic inputs (281 pictures), stand-in voice timed from script.md, old folder builder against new_video + shared builder: hook.html and page.html have equal sha256 (d8be17e2..., 9214064a...). SCENES.yaml, image_notes.yaml and shots.json are equal apart from the header line. With Anthropic's current page2.html, only template lines 65 and 174 differ (N1).
3. Stale `k`: yes, it shows a wrong picture (R2).
4. Finished films: screen_sha of Buffett, NVIDIA and SpaceX is the same on base and head. By reading, versions, pace_probe and scene_plan change only for a video with visuals/scene.yaml (none of the four has one). directed.py: SpaceX's count is still 4; Anthropic becomes 6, which is right. Buffett is 9 and NVIDIA 5, relevant only if re-voiced with directed.py.
5. push_voice: yes (R3).
6. Fail-first: the directed test fails on the old directed.py (hook [0,1,2,3]). Removing the "Facts:" fix or the scene.yaml stamp fails test_scene_shared. The three page2 renderer faults were not mutated. Gaps in N2.

Not run: the full test suite, a film render, any network call.
