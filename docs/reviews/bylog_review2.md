Area: cloud checks (results come back through the job log), second and last look at the fixes of R1 and N1 only
REAL findings: 0
Reviewed: a391d7caf57ac223d14e3d36e75f258e48bb30ab (change = 6eb73b940c0e88066e687b5ed95fa76bce25760e..a391d7caf57ac223d14e3d36e75f258e48bb30ab, pipeline and tests)

| id | label | finding | proof command |
|---|---|---|---|
| R1 | fixed | U+0085, U+2028 and U+2029 in a test's output: pass reads GREEN and fail reads RED for all three (all six were PENDING before). An ordinary non-ASCII character (U+2501) still reads rightly. Real job program and real client; a local server stands in for the hub. | `NO_PROXY=127.0.0.1 python3 /tmp/bylog_e2e.py /tmp/bl_new 85 0` (also 2028, 2029, 2501; exit 0 and 1) |
| R1b | holds | No way round `Run.say` found. All step and setup output goes to a file and then through `say`; YS-RED lines, network notes and caught errors go through `say`. The three direct prints cannot carry such a character: RESULT PRINTED/UPLOADED (fixed words), YS-END (tag and counts), the emit block (tag, checksum, base64). The two prints in the test counter run inside a step. The other subprocesses capture their output; the job's source holds none of the three raw. With them planted in a step name, a step's output, an error, a setup failure and the result: none on stdout or stderr, YS-RED and the block read back. By reading only: an uncaught error's traceback (stderr) comes from the job's own code and JSON messages, not from test text. | `python3 /tmp/bylog_probe2.py`; `grep -nE "print\(\|subprocess" pipeline/cloudjobs/run_check.py` |
| N1 | fixed | The token is masked before the cut. Token planted at each position from 940 to 1009, alone, three in a row, and also at the line's start: 0 of 210 blocks hold a piece. | `python3 /tmp/bylog_probe2.py` |
| T1 | holds | Both new tests fail without their fix: the old job program fails the character test, and cutting before masking fails the token test. | test_cloud_bylog.py in the scratch copy /tmp/bl_new with each fix undone |

Tests one by one, exit 0: test_cloud_bylog, test_cloud_job, test_cloud_told, test_cloud_outcome, test_append_only. costs.csv: the lines of 6eb73b94 unchanged and first, new rows after them.

Not reached: a real job on this commit; the full suite; the other cloud test files. N2, N3 and N4 of the first look stand (safe-but-noted, safe-but-noted, cosmetic). The hub was not contacted in this look.

Verdict: PASS
