Area: pictures pack of a scene film as a cloud job
REAL findings: 1
Reviewed: 1e65a80677fcad769d014edf221f9a1bbeecfafd (change = origin/main..1e65a806)

| id | label | finding | proof |
|---|---|---|---|
| F5 | REAL | **A right case is refused: listing the finished film makes its own pack unread.** `packs.VIDEO_INPUTS` holds the whole of media.json. `pre_albert.py` requires the film's sha256 in media.json (`media_check`), then runs `contract_check --stage render`. So a good cloud pack goes stale before every pre-send check, and the way out is a second job for an unchanged film. Only media.json's voice rows feed the pack. | Real SpaceX folder with a cloud mark at HEAD: `PASS PACE`. After adding one film-copy row: `FAIL PACE: no pictures pack of this video yet`. Commit 673fd8b7 changed only such a row among these inputs. |
| F6 | safe-but-noted | With a stale pack, `check_r18` runs MOTION with no probe film. For a strict video it drops the "only the plan was read" warning, so MOTION can print PASS. An existing path, now reached by stale packs too. The PACE and FRAME FAILs still block. | Read `check_r18` and `motion_check.run`. |

**Your reproductions, repeated**
- **F1 fixed:** current b red, then older a (green) collected, then b again. The gate and the built page stayed on b, FAIL each time. Collecting a says the gates will not read it.
- **F2 fixed:** body 3 s short and 6 s long both stop `pictures_pack.py` with exit 1 before anything is filmed. The right length gives no fault.
- **F3 fixed:** only the newest job with a result is placed (code read, its test passes).
- **F4 fixed:** cache names carry the reader's source hash. Old readings are ignored, so the next run reads the film's pictures afresh.

**Right cases tried**
- **Local pack with no marker:** read as before, also after the video changes.
- **Older-style videos:** NVIDIA's recorded hook and body sizes match its timings (25.2 s, 784.2 s). Buffett's recorded hook length also matches (45.2 s); its body length is not recorded, so that is unchecked.
- **Packs made before this change:** the three SpaceX cloud packs carry a marker and are now stale, because the pipeline code changed. That is intended and blocks safely.
- **OCR on film pictures only:** 209 of 951 for SpaceX. Every picture name found in the last built pages is covered.

The four cloud test files pass. A full local pack was not run (heavy lock). I launched nothing; my copy is removed. `sessions/costs.csv` is modified in the work copy by an ESTIMATE row for a job on 1e65a806, not mine.

Verdict: FIX FIRST
