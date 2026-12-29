Area: SpaceX v6 late changes (page label rule, upload sheet, ending)
REAL findings: 0
Reviewed: 123d4cbcf22792d3c5f654ebd6f0974f1064a11d (change = 496f1abd..123d4cbc, the files above plus tests/test_cloud_render.py)

| id | label | finding | proof |
|---|---|---|---|
| 1 | safe-but-noted | Six guards of the page rule, sheet and quote hold work but have no test in the two v5 test files. | 13 mutations at 9fae8af6: 6 caught, 7 passed. |
| 2 | safe-but-noted | `ai_facts` treats any `end: line` as the AI notice. | Reproduced; no current film affected. |
| 3 | safe-but-noted | P32 reads the end line's words, not its times. | Line at t0=t1=0 still passes. |
| 4 | cosmetic | QUOTE_AFTER comment promises more than the code knows. | Read only. |
| 5 | safe-but-noted | No test covers `block()` adding the small pictures. | Addition removed: tests pass. |
| 6 | safe-but-noted | `small_pictures` counts rows that no chart draws. | Read only; both rows here are drawn. |
| 7 | cosmetic | The status.md line on the sent film leaves out two items of the pre_albert record. | That record, lines 53-54. |
| 8 (new) | safe-but-noted | The empty month is set at import and never put back, so it leaks when files share one process. | pytest on test_cloud_render + test_test_budget together: 2 failures before, 27 now. check_repo.py runs each file in its own process, so GitHub is not affected. |
| 9 (new, older fault) | safe-but-noted | The month case in tests/test_paid_jobs.py does not test the month: its "another video" row is charged to the same video, so the video cap refuses. | Month check in spend_guard.py off: test still passes; output says "logged for this video $40.00". Other tests hold that check. |
| 10 (new, older gap) | safe-but-noted | The three cloud test files I tried do not check which month the film guard asks for. | Wrong month planted: test_cloud_render, _regressions and _harden pass; test_test_budget fails, so it is caught. |

**The test change hides no real money-guard fault**
- The old test fails here with our real month; the new one passes.
- Month check off in cloud_render.py, or the worst case left out: test_cloud_render and test_cloud_regressions both fail.
- Month check off in spend_guard.py: test_test_budget and test_pipeline_launch fail.
- This change emptied no month-budget test. Finding 9 was already so, and that file does not use this harness.

**Correction to the brief:** five test files import the harness directly, and two more through those. All seven pass, as does test_cloud_render. test_cloud_states took 502 s here, close to the default 600 s limit.

**Other changes since 0d79a310:** no film, script or status.md change, and no other .py file. Record pages only.

**Carried over, not rerun:** page check 0 faults on 271 pictures; sheet counts 195, 9 and 69; times 17:09, 17:11 and 17:17 agree. Not run: the full tests/check_repo.py. Not checked: rendered video frames.

My copies are removed and the merge worktree is clean.

Verdict: PASS
