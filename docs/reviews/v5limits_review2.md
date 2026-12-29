Area: V5 picture limits for scene videos (branch ops/v5-limits), second and last look at the fixes of R1 to R4
REAL findings: 0
Reviewed: 648a0166d014e974acfdaf197fe64e59433ac52e (change = 9aeb182a..648a0166, pipeline scripts tests channel); film from 3ff8acce with the pack pictures_v5_rev4

| id | label | finding | proof |
|---|---|---|---|
| R1 | fixed | Only drawn figures, bars, rows, pins and terms count as building; a page with nothing drawn is a normal picture (6 s) and counts for reuse. | Same plants, all refused now: finished chart + late label 11.9 s ("nothing new for 11.50 s"); photo + empty panel 11.8 s; unknown layout "wide" 12 s; chart layout with only labels drawn 12 s; one photo twice as "wide" ("used 2 times"). None gets a PACE excuse. A chart that really builds passes at 11.9 s. On the film p33.1.0 and p40.2.0 now fail. |
| R2 | fixed | The tail job gets SCENES.yaml, spec.py, the builder, graphics.yaml, meta.json, hook.html and hook_meta.json; each is in its key. | `gather` with a stand-in chunk: changing any of the seven moves the key; NVIDIA's key is the same as by the old formula. Missing builder, meta.json or hook.html: refused before launch, with the reason. The folder unpacked from the spec gives exactly this machine's PACE arguments. On the rev4 probe: 5 SLOW (23 with no arguments); each of the five is a graphic UNIQUE also fails. With meta.json taken out in the job: "PACE: NOT RUN" and the reason, not a verdict. |
| R3 | fixed | A scene video with no page passes the scene checks of the gate, and it says what waits; the real check copy is still that scene video and its page builds. | make_copy: filmed(copy) True; no page: UNIQUE, LAYOUT, VARIETY 0 FAIL. A photo used twice: FAIL with no page. In render_video's order (hook page, body page, gate) on the copy: UNIQUE 8 FAIL, VARIETY pass; with a depth layer planted: VARIETY FAIL; page of another plan: VARIETY FAIL. That gate stands before the cloud launch in render_video.py. |
| R4 | fixed | Every place now quotes only what he wrote; the limits are "put to him and accepted"; new_part_max_s, 0.6 s, 25% and 1.0 s are marked as ours. | Search of pipeline, channel, scripts and tests for the old quotes and "his words": none left for these limits. |
| M1 | safe-but-noted | Two missing inputs are not named: graphics.yaml, and SCENES.yaml or spec.py taken away altogether (then the video reads as no scene video and gets the older, stricter limits). hook_meta.json missing is harmless: the hook's clock starts at 0. | `gather` launched in each case. The film cannot be built without these files, so this needs a file lost between build and tail. |
| M2 | cosmetic | A map or payer row with nothing new on it is judged as a normal picture, so its background file counts for reuse. | rev4 counts 188 scene pictures, 187 before; no fail comes from it. |
| M3 | cosmetic | CURRENT_RULES.md now names scene_limits as the check of voice flaw V5 "Even pauses": the generator matched the word "V5". | channel/CURRENT_RULES.md line 244 |

Older videos: Buffett, NVIDIA, _template and the archived short, c08eb7ca against HEAD, through unique_images, layout_variety, variety_check, scene_similarity, contract_check --stage render and plan_gate: 594 lines each, identical, no traceback. Without their media files.
Tests in the worktree: tests/test_scene_limits.py 60 passed in 2.53s; tests/test_cloud_tail.py 12 passed.

For the film, not a fault of the code: built from the frozen files, eight graphics fail UNIQUE (p25.1.0, p33.1.0, p40.2.0, p45.1.0, p51.1.1, p58.1.0, p60.2.0, p61.1.0), the same list as LIMITS.md. On the build folder's uncommitted files with the rev5 pages, five are left: p25.1.0, p33.1.0, p51.1.1, p58.1.0, p61.1.0. The render is refused until they are changed.

Not reached: the full suite, a real pictures pack or render, a real cloud job (pyyaml is now installed in it by name; not seen running). The gate's SCENES and SPEND lines were not judged (no embeddings or job records in the scratch copy).

Verdict: PASS
