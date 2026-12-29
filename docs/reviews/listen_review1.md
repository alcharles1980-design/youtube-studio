Area: listen-back of a finished narration as a cloud job
REAL findings: 1
Reviewed: 1e05311a48a325e4e44ca61e43444d93deef36a4 (change = origin/main..1e05311a; up to a49d02c5 as reviewed before)

| id | label | finding | proof |
|---|---|---|---|
| L1 | REAL | **An older cut can be passed off as the listen-back of the new timings.** `media_sync narration` copies the wav into `voice/`, then refuses if `sentences.json` is not the one recorded with that cut. `run_listen` catches the refusal and only logs it. `one()` then finds a wav with the "right" sha256 and runs all 7 checks. The reports carry the NEW timings' stamp, which is all LISTEN-BODY reads. Fix: a sound whose fetch was refused makes its checks NOT RUN. | Ran the real `run_listen`, `media_sync`, `place_listen` and `check_listen_body`, with a fake hub and stubbed check programs. The fetch was refused 3 times for each sound, "no check ran". Still 7 of 7 DONE, reports placed, and LISTEN-BODY PASS twice ("stamped with the current body timings"). This state exists in history: 827d7981 holds v6 timings while media.json's newest cut is v5, with v5's `sentences.json` sha recorded. |
| L2 | safe-but-noted | The summary hides results. Monotony shows "DONE ... Stamp: wav=" although its report says FLAT (6 limits missed, 2 stretches). Quotes and joins shows only its title, not "5 of 86 under 1.00". The contract check still warns on monotony. | `2026-12-29_listen_cloud.md` beside the reports. |
| L3 | safe-but-noted | If media.json or the timings change after the commit, every report is refused as NOT RUN, but the command still ends "LISTEN PASS", exit 0. That verdict is about the commit; the contract check still needs the report files. | Read `run` and `place_listen`: placement never touches the exit code. |
| L4 | cosmetic | If an `--again` job dies in setup, it sends no pack, so the first job's folder stays and its reports are listed under the second job's tag. Same commit and sound; the exit is still no verdict. | Read `book`: the folder is cleared only when a pack came down. |

**Checked and sound**
- **Real SpaceX reports:** each names its sound's full sha256, matching media.json v6. The answers file is untouched and not matched by the report search. The 4 FORM? lines left in the cloud close listen are all among its answered times. The cloud run's flags differ slightly from the local run's: Whisper variation on the same sound.
- **Crashes, time-outs, missing or unstamped reports:** NOT RUN, never green. Only a scrap FAIL is a red.
- **Cost:** ESTIMATE and ACTUAL ($0.0096) are both booked. The date is outside the job key, so a rerun the next day buys nothing.
- **Older videos:** fetched for real. Buffett and NVIDIA still get their plain files and SpaceX gets v6; all lengths match their timings within 0.02 s.
- **Other modes:** all cloud test files pass, as do the voice, monotony and close-listen tests I reached. I stopped my wider test loop at the time limit; 31 files had passed, none failed.

**Merge with ops/coach-dec29b (ba710953)**
- It does not merge cleanly: conflicts in `pipeline/voice/scrap_check.py` and `ops/fix_rounds.csv`.
- In `scrap_check.py`, keep BOTH lines ("Stamp: sound" and "Sentences sha:"). The four named tests and `test_cloud_checks.py` then pass.
- SCRAPS accepts the merged program's report: PASS for a clean one, FAIL for one with a scrap (model stubbed). The job's own judge reads both correctly.
- The saved `2026-12-29b_v6_scrap_check.md` has no "Sentences sha:" line, so SCRAPS will not count it. SpaceX gets a WARN until the check is run again.

**Not checked:** no paid job launched and no speech model run here. My copy is removed and the work copy is clean.

Verdict: FIX FIRST
