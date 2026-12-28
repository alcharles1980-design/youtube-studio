Area: status
REAL findings: 10

Review 1, part B (detection, false alarms, step_beat.py, limits, tests). Branch ops/stall-monitor, HEAD d08ad747, 23 Dec 2026, about 22:55-23:10 ET. Fresh context.
Line numbers are for that commit: while this review ran, uncommitted edits to stall.py appeared in the worktree and they are NOT reviewed here. Probes used the tests' fakes in a scratch clone of d08ad747. The real `check` was run once, without --fix. Times are ET unless marked Z.

| id | label | where | what is wrong | evidence |
|---|---|---|---|---|
| B1 | REAL | scripts/stall.py:92-94 | **False alarm on every production branch.** BUILDER_RULES rule 17 tells tail, film, voice, pictures and driver branches to push with `[skip ci]`, so their head has no run on purpose. The tool calls that `ci-missing` after 10 min and advises "merge main, or close and reopen", which starts the 10-job run the rule is avoiding. | Real run: `STALLED ci-missing ... c753367c` (#151) and `97770376` (#149). `gh api .../commits/<sha>`: both messages contain `[skip ci]`; runs for each head: 0. #153, #154 and #157 were at 4-7 of 10 min in the same output. |
| B2 | REAL | scripts/stall.py:250-254, ops/stall_limits.yaml `restart_silent_min: 15` | **Healthy builders are reported as a restart.** A lease heartbeat moves only on a register, heartbeat, lease or commit step, not while an agent works or waits for a suite. Two quiet builders are enough, and the advice is to message ("resume") each one. | Lease file sampled every 30 s: from 23:03:28 to 23:05:58 builder-voice3, -fixrounds1 and -cispeed1 were all over 15 min (18.5 / 18.0 / 18.3 at 23:05:58), which meets the rule. By 23:07:28 fixrounds1 was at 0.5 and cispeed1 at 0.3: alive. Fake with 16 and 17 min beside a live third agent: `STALLED restart`. |
| B3 | REAL | scripts/stall.py:88-89 with :557-558 (`code`) | **The GitHub job does not alert for a conflict caused by main moving**, the 23 Dec case. The stall's age is taken from the pull request's `updated_at`, which a merge into main does not change. If the last push is over 20 min old, `--new-within 20` treats the new conflict as old and exits 0. | Fake, pushed 40 min ago, conflict new: `STALLED ... over_s 2400`, `exit --new-within 20: 0`. Live: #149 was not reported as conflicted at 03:57Z, main moved at 03:58:09Z, #149 is now `dirty` with `updated_at` still 03:47:36Z. `test_exit_codes_new_within...` asserts this behaviour as correct. |
| B4 | REAL | scripts/stall.py:86 | **`mergeable_state: unknown` is taken as fine.** GitHub works it out after main moves; until then a conflict cannot be seen. The tool prints nothing and exits 0, against its own rule "never taken as fine". | 04:06Z, 8 min after a merge to main: 7 of 12 open pull requests answered `unknown` (145, 147, 148, 150, 153, 154, 156). Fake with `unknown` and a green run on the head: no item, exit 0. |
| B5 | REAL | scripts/step_beat.py:78 and :36-37 (inside the `try` whose `finally` stops the command, :80-83) | **The wrapper kills healthy work when its own beat file fails.** A missing or unwritable file raises in `beat()`, and the `finally` then kills the command. Triggers: two steps with the same NAME (the first to end deletes the file), `step_beat.py done NAME` run by hand (the tool's own unstick advice for a dead step), or a full disk. For `--kind paid` it kills the client of a paid job. | Same NAME twice: the 8 s command never reached "LONG FINISHED"; `FileNotFoundError: .../steps/same.json`, `long rc=1`. `done man` by hand: same, rc=1. Unwritable steps folder (stands in for a full disk): `NotADirectoryError`, rc=1. |
| B6 | REAL | scripts/stall.py:77-125, 545, 557-559 | **One bad GitHub answer hides every GitHub stall and turns the scheduled job red.** All pull requests and runs are read in one function with no retry, so a single error discards what was already found. Exit is then 2, also with `--new-within`, so the workflow fails and notifies the owner although docs/STALLS.md:57 says red means a stall that began in the last 20 min. An outage or rate limit would do this every 5 min. | Fake: #7 conflicted, one HTTP 502 on #8: only `unknown github`, exit 2. A 35 min hung shard plus a conflict plus one in-progress job with `started_at: null`: only `unknown github: AttributeError 'NoneType' ... 'replace'`. `--github --new-within 20` while rate limited: rc 2. |
| B7 | REAL | scripts/stall.py:275, 280, 293 and :529 (`HfApi()`) | **The monitor itself can hang for ever.** Hub calls have no time limit (huggingface_hub 2.7.0 builds its client with `timeout=None`; `gh` calls do have 90 s). A silent Hub stops the whole local check, and it prints nothing because output comes at the end. | Local server that accepts and never answers, one open run record: `still hanging after 75 s`, 1 connection. `inspect_job` and `list_jobs` both accept `timeout=`. |
| B8 | REAL | scripts/stall.py:271, 289-290 | **Wrong command for finished paid jobs that are not suite shards.** For a `tail` job or a `cloud_checks.py tests` / `pictures` job that finished and was never collected, the only command given is `paidjob.py status; to give it up: ... abandon`. That closes the run and gives up paid results; the collecting command (run the same command again) is not named. BUILDER_RULES rule 18 now sends local tests to exactly this kind of job. | Fake: `STALLED paid-job tail1 ... FIX: ... paidjob.py abandon tail1`; the same for item `abc123:tests-1a2b3c4d`. |
| B9 | REAL | docs/STALLS.md:13, ops/SCHEDULES.md:14 | **Local stalls can still go unseen for 30 min or more.** Only the GitHub half runs every 5 min. Pushes, a dead ship, leases, paid jobs and step files are looked at only at a wake-up (every 30 min), so a hung push (5 min limit) is seen after 5 to 35 min and a dead ship after 0 to 30, against the owner's 6. "Not covered" does not say so. A local loop is needed, or the gap stated to the owner. | The one row in ops/SCHEDULES.md is `stall-check.yml` (`--github`). Three of the replayed 23 Dec stalls (pushes, dead ship, uncollected jobs) are local only. |
| B10 | REAL | tests/test_stall.py | **Rules guarding real 23 Dec stalls can be removed without a test failing.** 16 meaningful breaks survived out of 24 (list below), including: open pull request heads never judged for hung jobs, a setup failure on a pull request never found, the live ship holder's 45 min limit removed. | See "Deliberate breaks". |
| B11 | safe-but-noted | ops/stall_limits.yaml `shard: 15` | A hung shard is flagged at 15 min, not 6, and the 12.5 min setup hang quoted in the same line would not be flagged while running. The slowest good shard is 9.5 min, so this limit cannot reach 6; setup would need its own signal. | Fake: 6, 12.5 and 14.9 min not flagged; 15.5 and 35 min flagged with the cancel and rerun command. |
| B12 | safe-but-noted | scripts/stall.py:287-290 | The 8 uncollected-job lines in the real run are true but no longer matter: all are shards of one suite for 595200943054, which is already in main (#141, merged 16:30). They stay STALLED until someone collects them. One line per suite, and "commit already in main", would cut the noise. The printed command is right. | Keys recomputed read-only in 3 worktrees: all 8 are known, so nothing would be launched. |
| B13 | safe-but-noted | scripts/stall.py:500-506, scripts/watchdog.py:62 | A step file keeps no process start time. If the pid is reused (pid_max is 32768 here), a dead step looks alive until its limit, and the advice becomes `kill <pid>` of an unrelated process. scripts/agents.py already stores `pstart`. | Fake with a reused pid: 4 min `stalled False`; 6 min `stalled True ... FIX kill 26100`. |
| B14 | safe-but-noted | scripts/step_beat.py:62, 87 | Undocumented effects of wrapping: stderr is merged into stdout; a command killed by a signal gives another code; a NAME with a slash or space is refused only after the command has been started (it is stopped at once). | `run ... 2>/dev/null` still shows "err". Self SIGKILL: rc 247, the shell gives 137. `run "a/b c"`: rc 1. |
| B15 | safe-but-noted | scripts/step_beat.py:62-83 | Wrapper killed with SIGKILL: the command lives on and its file stays; once the command ends it is reported as DIED until someone runs `done`. SIGTERM cleans up. | After `kill -9`: `k9.json` left and `sleep 47` still running. After SIGTERM: rc 143, no file. |
| B16 | safe-but-noted | scripts/stall.py:96, 22, 154-163 | Not looked for: runs in status `pending` (concurrency), `pipeline/render/cloud_tail.py` as a local client, and a local `tests/check_repo.py`, `repo_ci.sh` or ffmpeg outside a push or slot. A silent tail or film job is seen only at its own timeout + 5 min (85 min tonight); that one is stated in the docs. | Fakes: pending 40 min, check_repo.py 40 min, cloud_tail.py 200 min: no item. |
| B17 | safe-but-noted | scripts/stall.py:31 | The negative-wait fix is right for a few seconds, but a time far in the future is also shown as 0, so that lease would not go stale. | Heartbeat 2 h ahead: `stalled False, idle 0`. |
| B18 | cosmetic | scripts/stall.py:183, 278 | The same negative-time mistake remains in text built before `item()` clamps it. | Fake: `running -1 min; log ... grew -1 min ago`. |
| B19 | cosmetic | docs/STALLS.md:11 | `--json` prints one JSON array, not an object, and its fields are not documented. Exit codes 0 / 1 / 2 are documented and held. | Unreadable source: rc 2, type list. Nothing found: `[]`, rc 0. |

## The one real run: 22 s, exit 1, 104 items, 10 stalled
- 2 false alarms: `ci-missing` on #149 and #151 (B1).
- 8 true but stale: one old suite's shards (B12).
- 0 stalls that needed action now. From 23:02:58 to about 23:06 it would also have reported a restart that had not happened (B2).

## Replay of the 22-23 Dec stalls
| Stall | Flagged? | After | Right command? |
|---|---|---|---|
| Hung package download in a GitHub shard | yes | 15 min + up to 5 for the schedule (GitHub may start it later) | yes |
| Three pushes inside local tests | yes, push and hook both | 5 min + up to 30 for the wake | yes (kill, fast-hook push) |
| Dead ship holding the queue | yes (the tests' own fake) | at the next wake, 0-30 min | yes |
| Agents stopped by a restart | yes | 15 min + up to 30 | yes, but it also fires for healthy agents (B2) |
| Conflicted pull request | locally yes, unless `unknown` (B4); scheduled job: no alert if the last push is over 20 min old (B3) | next look | yes |
| Paid jobs never collected | yes | 15 min + up to 30 | suite: yes; tail, tests, pictures: no (B8) |

## Slow but healthy
| Case | Flagged? | Right? |
|---|---|---|
| GitHub run queued 10-15 min (20-job limit) | yes, past 10 min | acceptable: it names the Hugging Face suite; expect it often while the lane is full |
| Silent tail client or film job | no, judged by the job's timeout | yes for false alarms, but a real hang waits up to 85 min. When progress lines land nothing changes until `quiet_ok` and the `paid` kind are edited by hand |
| One builder thinking 10 min | no | yes; two or more over 15 min: B2 |
| Local test waiting 6 min in slot.sh | no | yes |
| Ship waiting 12 min for GitHub | no (seen live, #146) | yes |
| gh rate limited | UNKNOWN, exit 2 | right locally, wrong in the workflow (B6) |
| Reviewer's scratch clone | NOT CHECKED beyond reading: its processes are judged like any others | - |

## Clocks
GitHub `Z` times read the same with TZ=UTC and America/New_York. A job 30 s ahead shows 0. Missing start time: B6. Pid reuse: B13; the ship lock stores the process start time and is safe.

## Deliberate breaks (scratch clone, whole test file each; the unbroken file passes in 9 s)
- 24 breaks: 7 caught, 17 survived.
- Caught (7): restart limit 0; uncollected limit removed; negative clamp removed; heavy lock limit removed; queued jobs skipped; silent-log rule off; paging stopped at page 1.
- **Survived, rule guards a real 23 Dec stall:** pull request heads dropped so only main's jobs are judged (:95); setup failure on a pull request never found (:91); live ship holder's 45 min limit removed (:223); uncollected limit set to 0 (:290); processes unreadable treated as none (:542).
- **Survived, other rules:** no-job-id launch never stalled (:273); hooks / test job limits ignored (:109); paid lock with a dead holder (:349); paid lock always stalled (:349); damaged paid record skipped (:265); unreadable heavy lock taken as free (:323); orphan hub job limit 0 (:295); unreadable step file skipped (:501); cloud_checks and render age limits removed (:180); no Hugging Face client treated as fine (:274); step after a reboot (:503).
- One more survivor, the lease limit raised from 30 to 37.5 min, is too small a change to count.

## Cost of the monitor
One check here: 22 s, 2 s of CPU. GitHub calls: 44 in a fake sized like tonight (12 pull requests, 8 active runs, 4 red), so about 530 an hour from the workflow. This machine's token allows 15,000 an hour; the limit of the workflow's own token was NOT CHECKED. Hub calls: one per open record (53 at the time), two for an ended one, plus the list. `gh` is bounded at 90 s a call; the Hub is not (B7).

## NOT CHECKED
A truly full disk (an unwritable folder was used); `--fix --json` output; the real workflow running on main; the CPU rule against tonight's load.

## Reviewer's own slip
While tidying, I ran `rm -rf /tmp/ys_stall_*x`, wider than my own folder. If another agent was running tests/test_stall.py at about 23:05-23:06 and its temp folder ended in "x", that run may have failed for this reason: re-run it. I cannot tell whether anything matched.

Verdict: FAIL
