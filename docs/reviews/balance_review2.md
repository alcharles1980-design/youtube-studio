Area: money and launch pages
REAL findings: 0
Reviewed: ba49a564461541720749e5ab4a3b512dc846257e (change = origin/main..ba49a564)

| id | label | finding | proof |
|---|---|---|---|
| H13 | safe-but-noted | The budget guard and the off switch still stop a half-launched film before the job that is already out is taken in. In `_continue_launch` the guard counts that job as one to launch, and on refusal still prints "abandon it or fix the cause"; `start()` returns on the off switch before reaching `launch_jobs`. Both orders were there before this change, no new job is made and the run stays open. But the new comment in `launch_jobs` is true only for the empty account. Suggested later: take in what is out before the guard, and drop "abandon it" from that message. | Fake hub, job 1 alive, its id missing. Guard refusing: rc 2, id still missing. Paid jobs off: rc 2, id still missing. |
| H14 | safe-but-noted | Two parts of the new code have no test that fails without them: the sum of jobs already out handed to the look in `paidjob.start`, and the share of the estimate in `launch_jobs` for only the jobs still to create. | Two mutations stayed green. |
| H15 | safe-but-noted | The LOW warning adds only jobs with a `paidjob` record. A cloud film keeps its own record, so it is not counted. It affects the warning only, never a refusal. | Read `credit_left` and its three callers. |
| H16 | cosmetic | The corrected sentence on the voice page is wrong: voice 1 has no figure at all, voice 2 has two (+0.023, +0.087, neither falling) and voice 3 has one (-0.344). | `measures.json`, `fall` of each take. |
| H17 | cosmetic | The Oracle cell on the next-video page: the 9 is a number of videos over 500K views in 12 months, not of searches. | The page's own comparison table. |

**The two earlier REAL faults, proofs repeated: both gone**
- **Job already out, empty account:** at $0.00 the live job is adopted, rc 3, with no new job, upload or row.
- **Token and redirects:** 301, 302, 303, 307 and 308 to a second server all gave "could not be read"; the second server received no request.

**New faults looked for in the fixes:** order of adoption and the launching mark, a job never made on an empty account, the refusal reaching the render, the thread, the records, proxy and TLS: none found.

**Mutations:** eight of ten turned a test red; the other two are in the table.

**Tests run, all green:** paid_jobs, cloud_render, cloud_tail, cloud_checks, spend_one_source, money_type_grid, cloud_regressions, cloud_states, heavy_lock, cloud_bounds, cloud_fast, stall, test_budget.

**Not checked:** the full suite on this commit; a real low balance or a real redirect at Hugging Face; the web sources of the research pages; the voice samples by ear.

Verdict: PASS
