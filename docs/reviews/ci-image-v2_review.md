Area: cloud checks (prebuilt image), third look: only what came after 9e9e737d (inbox rows worked off, new and changed checks)
REAL findings: 0
Reviewed: 386cf4bfb5679ed64395385c165aa3f69fab8a02 (change = 9e9e737d..386cf4bf)

| id | label | finding | proof |
|---|---|---|---|
| C0 | safe-but-noted | Image work unchanged since the last pass. | `git diff 9e9e737d HEAD -- pipeline/ci_image.py pipeline/cloud_checks.py pipeline/cloud_gate.py pipeline/cloudjobs ci .github`: empty |
| C1 | safe-but-noted | Secret scan not weaker: secret_patterns.sh gets one shellcheck comment line; the patterns file is untouched. | the diff; `bash tests/test_hooks.sh` in a clean clone: ALL PASSED |
| C2 | safe-but-noted | Approvals not weaker: `ask --ask` writes only the `asked` day; it cannot tick a box, write a word or answer an ask, and an unknown id changes nothing. Side effect: asking again replaces the old day, so an old question moves down the oldest-first queue. | scripts/approve.py mark_asked; with ask_problem taken out of `ask`, tests/test_approve_close.py is red |
| C3 | safe-but-noted | The five new quotation exceptions are tied to page plus exact words, so a changed word is still caught. Four of the five have no saved source; they are printed as MARKED, not hidden. | one word changed in the FIRST_CUT.md quotation: red; one word changed in his R14 quotation in RULES.md: red |
| C4 | safe-but-noted | R14 refuses no existing video. It never judges a folder dated before 2026-12-21, so SpaceX v5 (folder 2026-12-17) is not checked; a missing outline.md is a WARN only. | contract_check on NVIDIA, Buffett and SpaceX at script, render and upload: output and exit codes identical to origin/main (d7b141bc) |
| C5 | safe-but-noted | Nothing found that turns red by the calendar in 8 of the 10 touched test files (not r18_imagery_tools, ship_fast). | run with Python's clock at +3, +40 and +400 days: all pass |
| C6 | safe-but-noted | Shellcheck half: not installed here, so the test alone holds only `bash -n`, and says so. | with shellcheck 0.10.0 put on the path: 29 scripts clean; the old secret_patterns.sh gives SC2148 |
| C7 | safe-but-noted | Five drops (i143, i217, i419, i421, i423) say new videos no longer use spec.py. True of the SpaceX v5 build (visuals/SCENES.yaml on video/spacex-v5-build), but content/_template still ships visuals/spec.py. The one live fault among them, a tag hidden under a cover (i143), stays on record in open row i184. | `git ls-tree` on that branch and on HEAD; evals/INBOX.md i184 |
| C8 | safe-but-noted | i424's second reason is stronger than the code: the 1.5 GB floor is read when a step of the job starts, not while one long encode writes. Its first reason (renders run in the cloud by default) holds. | pipeline/render/engine/heavylock.py acquire and hard_floor; RULES.md R20z |
| C9 | safe-but-noted | i212 and i231 are closed as duplicates of i209, but part of each is in no check: "a new card in the last 1.5 s before a chapter cut" and "within 3 vh of an edge". seam_stills.py only shoots a still there for a person to look at. | pipeline/qa/text_fit.py; pipeline/qa/seam_stills.py line 96 |
| C10 | cosmetic | i004 asked for check_repo to refuse other file names; what holds it is review.py's label check, so a report named by hand is not caught. | scripts/review.py derive_draft |

Closed rows sampled: 38 of 57, each with the fault planted in a scratch clone; the named test went red every time. i004, i024, i030, i031, i048, i054, i067, i070, i089, i121, i122, i155, i173, i181, i182, i190, i192, i209, i215, i218, i219, i253, i255, i263, i275, i276, i317, i318, i405, i407, i408, i411, i422, i425, i435, i438, i442 and i454 were planted (i155 as a new test file). For i425 my first fault (copy instead of rename) stayed green because the output was still whole; with the rename removed it is red.

All 18 drops read: i050, i129, i143, i177, i217, i418, i419, i420, i421, i423, i424, i432, i433, i443, i449, i450, i452, i453. No real lesson lost to an untrue reason; see C7 and C8.

Touched test files: all 10 pass in a clean clone (approve_close, border_check, docs_quotes, pace_invariant, r14_outline, r18_imagery_tools, review_structure, scorecard_accepted, shellcheck, ship_fast). `check_repo.py --no-tests`: all good.

State: uncommitted ESTIMATE and ACTUAL rows of a new cloud run appeared in the worktree's sessions/costs.csv during this look (not mine), so content/BOARD.md reads stale until `state.py write` is run.

Not reached: the full suite and the cloud gate for this commit; the other closed rows, whose tests I did not plant a fault for; the job program on the image (still open from the first review).

Verdict: PASS
