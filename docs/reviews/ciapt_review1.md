Area: ship-checks

# Review 1 of ops/ci-apt (fresh context): apt retries and timeouts in ci_setup

Verdict: FAIL
Reviewed commit: 4475aea4598dcae2e64986526785ac311d964ce7
REAL findings: 3

Standout: the new `-o Acquire::...` options override settings the GitHub runner image already ships. The image sets Retries 1 and Timeout 15 s on purpose, so that a stalled mirror fails over quickly. The change makes a stalled mirror slower to escape, roughly 6.5 min instead of about 1 min for each stalled file. The incident happened while the image's 15 s settings were already in force, so these options would not have bounded it either. Keep `-q`. Drop or rethink the `-o` options.

## Findings

| id | label | finding |
|---|---|---|
| A1 | REAL | **The change overrides the runner image's own apt tuning and slows failover.** Job 158815270008 ran on image `ubuntu-26.04`, version 20261214.36. That image's build script (`images/ubuntu/scripts/build/configure-apt.sh` at tag `ubuntu26/20261214.36` in actions/runner-images) writes `/etc/apt/apt.conf.d/zz-retries` with `Acquire::Retries "1"` and `Acquire::http(s)::Timeout "15"` on x64. Its comment says this is "so a stalled mirror fails over in seconds instead of minutes": every retry is spent on the same URI before apt tries the next mirror in `/etc/apt/apt-mirrors.txt`. Values passed with `-o` on the command line win over the conf files, so the PR raises both settings. Measured here (apt 2.8; 26.04 has apt 3.x, not tested) against a local server that accepts connections and never answers: `Retries=2`, `Timeout=3` gave 6 connections and 18 s. That is 2 connections per attempt, each waiting the full timeout. At the PR's values that is about 6 x 2 x 30 = 360 s, plus about 31 s of backoff, so about 6.5 min per stalled URI before failover. At the image's values it is about 2 x 2 x 15 = 60 s. The change works against its own goal. Fix: remove the three `-o Acquire::...` options from both apt-get calls and keep `-q`. If a value is still wanted, use none higher than the image's (Retries 1, Timeout 15). |
| A2 | REAL | **The change does not bound the failure that motivated it, and the yaml comment overstates it.** The 12.5 min stall happened while the image's 15 s timeout and 1 retry were in force. So it was not a plain idle-socket stall, which is all that `Acquire::*::Timeout` limits (it resets on every byte that arrives). It was a slow trickle, or a chain of failovers. A slow transfer that keeps moving is never stopped by these options. The comment "a stalled mirror connection retries after 30 s" is wrong in two ways: each attempt can wait 2 x 30 s, and the timeout does not cover a slow transfer. A real bound needs a wall-clock limit around each apt-get, for example `timeout 180 sudo apt-get -q update` with one retry, and/or a lower `REPO_CI_SETUP_LIMIT` (A4). |
| A3 | REAL | **`python3 scripts/handoff_check.py --before-push` fails (exit 1):** `FAIL session: sessions/active/ops-ci-apt.md: the notes "Next step:" line is a placeholder or empty ('<the exact next command>')`. `ship.sh` runs this check, so the branch cannot ship as it is. Fix: `python3 scripts/state.py next "<command>"`. All other handoff items pass. |
| A4 | safe-but-noted (pre-existing; this incident shows it) | `REPO_CI_SETUP_LIMIT` defaults to 900 s, and the slowest shard's tests take about 9.5 min. Together that is more than the shard job's `timeout-minutes: 20`. In this run setup took 749 s and so passed the 900 s limit. The tests then started at 18:06:11 and the job was cancelled at 18:13:17 by the 20 min cap, with GitHub's generic "The operation was canceled" instead of repo_ci's own "setup ran past" message. Normal setup takes 24-35 s, so about 300 s would make a slow setup fail with the clear message and leave time for a re-run. `tests/test_ci_timeouts.py` does not check the setup limit plus the test time against the job cap. |
| A5 | safe-but-noted | `apt-get update` exits 0 even when index files fail to download. Measured here: rc 0, with only `W: Failed to fetch ... Some index files failed to download`. The install then runs against the image's 14 Dec package lists, which could lead to 404s on packages that have since been superseded. `apt-get update --error-on=any` (apt 2.2 and later; check on 26.04) makes this fail hard. |
| A6 | cosmetic | "progress is printed": `-q` prints one `Get:`/`Hit:`/`Ign:`/`Err:` line per file and a `Fetched ...` summary. There is no progress meter, and there would be none at any `-q` level in a non-tty anyway. This is the useful part of the change: next time the log shows which phase and which file stalled. Suggest rewording the comment to "prints each file it fetches". |
| A7 | safe-but-noted | `Acquire::https::Timeout` duplicates the http value: since apt 1.6 the https method falls back to the http setting, and the runner's sources are http mirrors. Harmless. Command syntax is valid: `apt-config -o ... dump` echoes all three values, and `apt-get -q -o ... -s install jq` parses. Retries also apply to `update`: in the experiment in A1 the index file was retried, giving `Ign:1` twice and then `Err:1`. |
| A8 | safe-but-noted | Cloud path (HF job, `pipeline/cloudjobs/run_check.py`): `RUNNER_APT` installs `sudo`, and `as_runner` gives the user `runner` NOPASSWD sudo, so `sudo apt-get` works. If no user is set and it runs as root, sudo still works. The `ubuntu:26.04` container has no `zz-retries` file, so the options apply over apt's defaults there. Nothing conflicts. `ci_setup` repeats the `apt-get update` that `RUNNER_APT` already ran: a few seconds, unchanged by this PR. The extra `-q` output lands in the step log. `repo_failures`/`tail` still find the failure lines. |
| A9 | safe-but-noted | Readers of ci_setup still work. The `tests/test_machinery_deps.py` regex still finds ffmpeg, jq, tesseract-ocr and wamerican as whole words, and the new options contain no program names. `scripts/adapter.py check` reports 4 keys and 0 problems. `cloud_checks.py`'s install regex still matches, so ci_setup runs as setup. `ship.sh` will report `.agent-team.yaml(test/ci_setup)` as checks-changed, which is expected. |

## The incident log (job 158815270008 = run 51399628707, attempt 1, shard 1, main at 6766abc2)
- `repo_ci: setup` at 17:53:20.586. The next line is `Preconfiguring packages ...` at 18:05:49.480: 749 s with no output. `Setting up ffmpeg` at 18:05:55. Tests start at 18:06:11. The job was cancelled at 18:13:17, at the 20 min job cap.
- **Was it update or the downloads? The log cannot tell.** With `-qq`, a successful update prints nothing and the download phase prints nothing. What the log does rule out: there is no `W: Failed to fetch` or `Some index files failed` line (both print even at `-qq`), and no `E:` line. So the update ended without a failed index, and every download eventually succeeded.
- Only 1 of the 7 shards stalled. All 7 started within the same 2 seconds, and the other six finished setup normally (shards done in 4-7 min). So it was one runner's network path or mirror choice, not a mirror outage.

## Tests run (at 4475aea4)
- `tests/test_machinery_deps.py`: pass. `tests/test_ci_timeouts.py`: pass. `tests/test_cloud_checks.py`: pass (`ok: cloud checks ...`). `python3 scripts/adapter.py check`: 0 problems.
- `python3 scripts/handoff_check.py --before-push`: **FAIL**, 1 failing item (session placeholder; see A3).

## Better root-cause options (worth noting, not required)
1. Keep the image's failover settings (no `-o` overrides). Add a wall-clock bound with one retry around each apt-get, e.g. `timeout 150`.
2. Lower `REPO_CI_SETUP_LIMIT` to about 300 s, and add a test that setup limit + slowest shard < `timeout-minutes` (A4).
3. Caching the .debs with `actions/cache`: `/var/cache/apt/archives` is root-owned, so it needs a chown or a `Dir::Cache::archives` path. `actions/cache` is also not in `CI_USES` in `pipeline/cloud_checks.py`, so the cloud parity check would refuse the workflow until it is added. Gain: about 100 debs are not fetched, but `update` still runs. Moderate effort; the benefit only shows on rare stalls.
4. Do not skip `apt-get update`: the image's lists are 9+ days old, and superseded versions return 404.

## Next steps
1. Fix A1 and A2: remove the `-o Acquire::...` options and keep `-q`; optionally add the `timeout` wrapper and update the comment.
2. Fix A3: `python3 scripts/state.py next "<command>"`.
3. Re-run the tests listed above and `handoff_check.py --before-push`. Then run review 2.
