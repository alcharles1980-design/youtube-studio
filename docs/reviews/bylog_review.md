Area: cloud checks (results come back through the job log), first fresh review
REAL findings: 1
Reviewed: 6eb73b940c0e88066e687b5ed95fa76bce25760e against origin/main 9ad6a1376c4235baf49980966c9090db62f81fc9

| id | label | finding | proof command |
|---|---|---|---|
| R1 | REAL | One U+0085, U+2028 or U+2029 character anywhere in a test's output makes the finished, paid result unreadable for good. Hugging Face sends log text as raw UTF-8 JSON lines; the client (huggingface_hub 2.8.0) splits lines at those characters and `fetch_job_logs` raises JSONDecodeError on every read. On main the result came from the dataset, so this did no harm: a green stayed GREEN, a red stayed RED. Now both are PENDING (exit 2) on every rerun, the red is not seen, `--again` buys nothing, and the only advice is "a new commit", which fails the same way if the output repeats. It fails safe: never a false pass. Likelihood is low: no such character in the 814 real job logs read, none in the repo's text files. Not proved live: a real job printing one; raw UTF-8 delivery was seen on a real log for U+2501 and U+2192. Cause: `Run.say` in pipeline/cloudjobs/run_check.py prints the text as it is. Fix tried in a scratch copy: in `Run.say`, `text = re.sub('[\x85\u2028\u2029]', ' ', text)` before the print; all six cases (3 characters, pass and fail) then read GREEN / RED. Add that as a fail-first test. | `NO_PROXY=127.0.0.1 python3 /tmp/bylog_e2e.py /tmp/bl_main 85 0` -> GREEN; `... /tmp/bl_copy 85 0` -> PENDING; exit 1 case: RED -> PENDING; `/tmp/bl_fix`: GREEN / RED. Real job program, real client, local server standing in for the hub. |
| N1 | safe-but-noted | `emit` cuts a line to 1,000 characters BEFORE it masks the token, so a token across the cut stays in the block in part (planted: 30 of 35 characters readable). It adds no new exposure: the same line, whole and unmasked, is printed above it by `Run.say` (as on main), the token is out of the tests' environment, and an anonymous read of a job log is refused (401). Mask first, then cut; docs/CLOUD_CHECKS.md says the token "is replaced". | `cd /tmp/bl_copy && python3 tests/zz_probe.py` ("tail of cut line") |
| N2 | safe-but-noted | A block damaged in the middle with a whole end line (reds=0 open=0) is BROKEN, so a person's `--again` buys a second job although a later read could be whole. It is never bought by itself, and a log cut from its tail gives UNPROVEN, where nothing is bought. The run record stays open; that did not block the purchase. | same probe ("damaged+again": 2 jobs) |
| N3 | safe-but-noted | The log is the only copy: if Hugging Face stops serving it, a green commit has no verdict on the next read. The page says so. Logs from 23 Dec are still served. | `python3 /tmp/bylog_real.py` |
| N4 | cosmetic | Planted faults that test_cloud_bylog, outcome, told and job do not catch: line count not checked (the checksum covers it), first block taken instead of the last, the tag inside the block not checked, garbled treated as absent, no newline before the block, `shard` left out of LOG_MODES (shard jobs would go back to dataset commits). | `python3 /tmp/mut.py` (works on /tmp/bl_copy) |

What held:
- Real jobs read with this code: suite jobs 1 to 7, 9 and 10 of 10, all four repeat jobs and dfa742 GREEN from the log; 7a15f8 (older job program) GREEN from the dataset; suite job 8 still running at the last look. `python3 /tmp/bylog_live.py`
- Log delivery: 820 completed jobs asked; 734 of the 740 whose program prints the present end line came back whole to that line, the other 6 were refused by a rate limit (429) that my scan caused. The 80 others are of an older end-line format. The longest log had 118,517 lines and was read whole. `python3 /tmp/bylog_scan.py`
- Block reader: doubled log and an old cut block before the new one: read rightly. Each line doubled, a fake BEGIN after the block, an indented block: no result, never a pass. A look-alike needs the run's own tag, which the tests are not given.
- Carriage return, U+000B, U+000C, U+001C, arrows and a lone surrogate do not break the read. `python3 /tmp/bylog_sse.py`
- No hang: log reads do not follow a running job (5 s limit on silence), as on main; running jobs took 5.1 to 5.9 s.
- `job_state`, the verdict table, launch, buy, price and image code are not in the diff.
- Records: costs.csv is main's file unchanged and first, then 120 new rows; 0 doubled, 0 rows of any merge parent missing. No line of main's MEMORY, INBOX, processed or ARCHIVE is lost.
- Tests one by one, exit 0: test_cloud_bylog, test_cloud_job, test_cloud_outcome, test_cloud_told, test_append_only.

Not reached: suite job 8; the full suite here; the other cloud test files (the notes report them passing); a red result from a real job through the log.

Verdict: FAIL
