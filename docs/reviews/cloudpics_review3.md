Area: pictures pack of a scene film as a cloud job
REAL findings: 0
Reviewed: a49d02c5410e0c73b947a06c300c67f5b7ab2d11 (change = origin/main..a49d02c5)

| id | label | finding | proof |
|---|---|---|---|
| F7 | safe-but-noted | `channel/imagery_targets.json` (the scene-film picture limits) is outside the watched files, so a changed limit leaves the pack's saved PACE line standing. A local pack has always behaved the same way, and UNIQUE judges the longest picture live against the same limits. | Edited it: the pack stays read. |
| F8 | cosmetic | `check_r19` carries a copy of the motion line that names `kw`, which that function never defines. It cannot run today, because no R19 check is `motion_check`. | Read `R19_CHECKS`. |

**F5, repeated on the real SpaceX folder:** a pack of this commit gives PACE PASS. With a finished film listed in media.json it still gives PACE PASS and is not stale.

**Changes that still make the pack stale (each tried)**
- **Video:** SCENES.yaml, build_scenes.py, graphics.yaml, page2.html, media_manifest.json, sentences.json, script.md.
- **Voice rows:** another sha256 for v6's body, and a new v7 row. The gate then says FAIL.
- **Programs and settings the pack runs on:** pace_check, shot_kind, scene_limits, plan_gate, the engine's shoot.py, picture_targets.json, a font.

**Changes that leave it read:** status.md, claims.yaml, metadata.json, pre_albert.py. The search counts 88 programs. I read the list of those left out and saw none that the pack runs.

**Real history:** after the last picture edit on 29 Dec (013f8070, 03:32), no later commit to this video touched its visuals, voice or script. The normal steps before sending would have kept the pack.

**F6 fixed:** motion without a probe film is now a WARN saying the film was not measured. Its test passes.

**F1 to F4:** the code that fixed them is unchanged since my last look, apart from the narrower stale rule tested above. Their tests pass, as do all four cloud test files.

**Not checked:** a full local pack (heavy lock), and the result of the paid job on 1e65a806. I launched nothing. My copy is removed and the work copy is clean.

Verdict: PASS
