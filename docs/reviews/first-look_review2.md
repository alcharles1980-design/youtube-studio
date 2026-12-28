Area: cloud tail first look (change request 152), second and last look: only `git diff 706002e0..HEAD -- pipeline tests`
REAL findings: 1
Reviewed: c4ba07a2022be15def3719013dfc8ce7c4035054 (one line in pipeline/render/cloud_tail.py; one new and one changed test in tests/test_cloud_first_look.py; the rest is records)

| id | label | finding | proof |
|---|---|---|---|
| F1 | fixed | The wait survives a hub outage as long as main again. | sim_outage.py: main and HEAD both survive 180 and 280 s and both give up at 317 s (first look shown). The new test fails on the old cloud_tail.py ("200 s: without a watcher True, with one False") and passes at HEAD |
| F1b | holds | The pace returns to 30 s after a recovery. | outage2.py, 200 s outage from 900 s: asked at 900, 960, 1020, 1080, 1140, then 1170, 1200, 1230 ... |
| F1c | holds | An early outage is no worse than on main, apart from up to 10 s of poll timing. | outage2.py, longest outage survived, main / HEAD: from 0 s 190 / 300; 5 s 245 / 305; 10 s 240 / 300; 20 s 290 / 310; 30 s 280 / 300; 60 s 310 / 300. HEAD never gives up before 300 s in the ten start times tried |
| G1 | REAL | `test_a_silent_step_of_the_job_prints_a_line` is still red at HEAD, on and off, so the checks can fail with nothing wrong in the product. The 3 s sleep does not reach the pip step: the stand-in `lib/pip` has no `__init__.py`, so `python -m pip` runs the REAL pip, which ends in well under a second here, and only one "setting up (pip)" line prints where two are wanted. It passes on a slower machine and fails on a quicker one. The test also really runs pip install. | HEAD, that test alone: 10 of 10 red on a quiet machine, 0 of 10 red with 6 busy loops; whole file, three runs: exit 1, 0, 1. The output has 1 pip line and about 15 for each 3 s step. `PYTHONPATH=<stub> python3 -m pip --version` prints the real pip 26.2.1; with an empty `__init__.py` added it runs the stand-in. Fix tried on a scratch copy: also write `lib/pip/__init__.py` (empty); then 0 of 8 red |

watch_silence switched off: the test does fail, with no "still" line at all, both at HEAD (2 of 2) and with the G1 fix (1 of 1). So the test does guard the feature; only its pip stand-in is wrong.

Correction to my first report: it listed test_cloud_first_look as passing (one run). The same fault was there: the older version of this test was red 8 of 25 when repeated.

Nothing else changed under pipeline/: the diff is the one line `if watch and fails: gap = 60`, which does nothing without a watcher. test_cloud_tail: exit 0 (run at b703394a; pipeline/ and that test are unchanged since).

Not reached: the real hub. The open notes F2 to F6 of the first report were not looked at again, except F6 (outage test), which is now there.

Verdict: FAIL
