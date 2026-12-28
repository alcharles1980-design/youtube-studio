Area: cloud-gate
Reviewer: pass 6, attacker B (verdict, job program)
REAL findings: 0
Reviewed: 1fd782091c99f8d34d9ebb0a53b2b4d2e55acb44

| id | label | what | proof command | file:line |
|---|---|---|---|---|
| N1 | safe-but-noted | Reproduced in the code as it is; new with the cap under the lock. `tests` never reads the commit's other jobs, so the record of ANOTHER command's job that has ended but was not read again stays "open, RUNNING" and counts at its worst case. The next `tests` is then refused at each try with "run the same command again", though nothing runs and repeating it never helps. No wrong verdict and no money out. Not called REAL because the commit is not stuck: the first command had said "STILL RUNNING, run the same command again", and doing that clears it, as do `cloud_gate.py`, `suite` and `paidjob.py reconcile`. At today's cpu-upgrade price a `tests` job is $0.01 at worst, so it needs dearer `--flavor`s, `--timeout 14400`, or many different `tests` calls left unread beside an unread gate. Shown with a price of $0.013 a minute. Likelihood very low. Follow-up: the message names `python3 pipeline/paidjob.py reconcile` | `cd /home/claude/scratch_core_rev_6b/x && python3 stale.py` | pipeline/cloud_checks.py:551-554 |
| N2 | cosmetic | "told apart by name and first line; A lambda or a name ...": a semicolon followed by a new sentence | read | docs/CLOUD_GATE.md, "What a file ran" |

Counts: 0 REAL, 1 safe-but-noted, 1 cosmetic.

What was run (scripts in /home/claude/scratch_core_rev_6b/x; no paid job, no commit, no push):
- Newest code, `mk.py`: 46 made-up test files through the real `run_file`. No false green, no sound file red. Among them: redefinitions, the same test name in two classes, a class with a test's name, decorators that replace the test, conditional and nested defs, generated code, a coroutine or generator never started, fork, thread, spawn, os._exit, atexit. The `global` def is green when called and red when not.
- The whole job program, `drive.py`: 22 runs with real processes, then read by the real `read_job`. Upload refused, `began/` refused, SIGKILL / SIGTERM / SIGINT before and after a red, a full disk before and after a red, out of memory, the job's deadline, a missing file. Every red stayed RED; no unfinished run was GREEN or, once a test had begun, BROKEN. Stood in for: the apt and node setup, the user `runner`, the pip installs and the upload call.
- Histories, `fuzz.py`: 107 random ones over gate, `suite` and `tests` (hub calls failing, lost results and logs, lost records, `--again`, `--accept-lost`, abandon). No PASS after a red, none with a job out or a slot without a green job; no FAIL without a red; the cap held; every history ended in PASS or FAIL. Stand-in hub, not the real one.
- All 18 test_cloud_*.py and test_paid_jobs.py: exit 0 in the clean clone. The changed test files (all but test_cloud_states.py) once each under the job's own counter: 19 of 19 green.
- `python3 scripts/state.py check` on branch ops/cloud-gate-core: current.
- Earlier live faults that are gone: 5b-B7 (`global` def), 2b-B1 and 3b-B1 (unittest file never run), 4b-B1 (nested test) by `mk.py`; 2a-A2 (404 in the text of a 503), 2a-A3 / 2c-C1 (abandoned launch), 2c-C2 (cut log), 3a-A1 (price rise after launch), 3b-B2 (red, then an outage), practice Q1 (gate buys after another command's red), 5a-C1 (two commands past the cap: now $0.473) by `old.py`.

Not reached: a real Hugging Face job (real log stream, real upload limits, the real ubuntu image and its Python 3.14: the job program ran on this machine's Python); ten repeats of the changed files; `pictures` mode; two machines at once inside the hub's listing lag; the other earlier findings one by one; the money guard's ledger rules beyond the cap.
Verdict: PASS
