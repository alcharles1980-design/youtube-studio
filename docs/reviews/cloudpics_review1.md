Area: pictures pack of a scene film as a cloud job
REAL findings: 2
Reviewed: 40da665cb9bcdbd7ee74564c86ab445207492158 (change = origin/main..40da665c)

| id | label | finding | proof |
|---|---|---|---|
| F1 | REAL | **An older commit's pack is taken for the current one.** `place_pack` (`pipeline/cloud_checks.py`) copies with fresh file times. `contract_check.newest_pack`, `check_frame_variety`, `scene_plan.built_pages`, `text_fit` and `legibility.newest` all pick by file time. Nothing reads the commit in `cloud_pack.json`. Collecting an older job after a newer pack exists, cloud or local, makes the old pack the one the gates judge. Collecting the current commit again does not repair it: the marker matches, so it returns early and prints the current pack's path while the gate still reads the old one. | Ran `place_pack` and `check_pace_overlap` on the test's stand-in packs. Current commit b (red): `FAIL PACE ... bbbbbbbb`. Then older commit a collected: `PASS PACE ... aaaaaaaa`, and the built page is a's too. Then b collected again: still `PASS ... aaaaaaaa`. A red became a pass. |
| F2 | REAL | **An older voice can be filmed with no warning.** `media_sync.narration` takes the highest `voice/v<N>/final` in media.json. Its docstring says the file is also checked "against the timing files by voice_check", but nothing in the pack path does that: `render_video.py --stills` exits before its `voice_check.check` call, and neither `pictures_pack.py` nor `plan_gate.py` calls it. The scene builder takes the film's end from `body.wav`'s length. If a commit has new timing files and media.json still lists the earlier voice, the sha check passes and the pack is built on the wrong narration. | Built the SpaceX v6 page in my own copy with silent wavs and placeholder pictures. Body 3 s short: build exit 0, TOTAL 996.905. Body 6 s long: exit 0, TOTAL 1005.905. Right length: 999.905. On the same two wrong files `voice_check.py --stage render` says FAIL (-3.00 s, +6.00 s). Today's v6 is not affected: committed `sentences.json` and `narration_words.json` match the v6 shas in media.json. |
| F3 | safe-but-noted | `pictures_report` says it places "the newest finished job's pack" but loops over every job of the commit, oldest first. All of them share one download folder, which holds the last job's files. After `--again`, an older job without an error can be placed under its own tag with the newer job's files, then replaced. Same commit, and the newest ends up in place. | Read `observe`, `book`, `pictures_report`. |
| F4 | safe-but-noted | OCR readings are shared across commits by `VERSION` and tesseract version only. A commit that changes how `ocr_check.py` reads without raising `VERSION` would leave its readings for every later job. | Read `ocr_prefix`, `ocr_cache_keep`. |

**Checked and sound**
- **NOT RUN:** with no built page or pictures, MOTION, TEXTFIT, NEARCOPY and SCENES read NOT RUN. A missing verdict line fails the job.
- **Job result:** the three saved results are red with no error, and note_screen is listed as skipped. A failed step cannot read green.
- **Probe film:** all three hold 5,000 frames, as TOTAL 999.905 requires.
- **Media:** a wrong sha256 stops the fetch. Unsafe paths in the cache archive are ignored.
- **Money:** three jobs, each with one ESTIMATE and one ACTUAL row, and the amounts agree with the minutes.
- **Suite, tests and repeat modes:** I found no change to their paths. `test_cloud_pictures`, `test_cloud_checks`, `test_cloud_job` and `test_cloud_told` pass here.

**Not checked:** a full local pack was not run (heavy lock); I only read that path. No job was launched. My copy is removed and the work copy is clean.

Verdict: FIX FIRST
