Area: coach's checks and lesson rows, with the parked tools
REAL findings: 0
Reviewed: 62440eaa9140fc67a9cdf728ce27c04631bc718f (change = origin/main..62440eaa; up to 428b0cca as reviewed before)

| id | label | finding | proof |
|---|---|---|---|
| C3 | safe-but-noted | `fact_diff.sources` returns nothing when Changes stands above Sources. No video has that order. | Code reading; headings of the three scripts. |
| C4 | safe-but-noted | Notes that show a rocket under another name ("steel spaceship", "missile") lose the no-windows, no-fins sentence. | SpaceX `image_notes.yaml` against the pattern. |

**Settled this round**
- D1: "c71 - c76" is no longer read as a range; "c34-c50" and "c1 to c3" still are. On SpaceX as a new video, with c72 taken off its Sources line, the check gives FAIL "does not name its row c72" again.
- D2: P102 is back to WORKING and says the balance check before a gate or film is still to build.

**Settled earlier:** C1, C2, C5 and C6. `--says` still gives the same count as the plain run on that altered copy (4 FAIL, 17 WARN both ways).

**Real videos, script stage:** Buffett, NVIDIA and SpaceX all give 0 FAIL.

**Tests:** `test_contract_says`, `test_claim_words`, `test_quote_ground`, `test_review_frozen_clean` and `test_problem_register` pass on this commit. I did not run `tests/check_repo.py` to the end in any round, so the cloud suite has to cover it. My worktree is removed; your copy is unchanged.

Verdict: PASS
