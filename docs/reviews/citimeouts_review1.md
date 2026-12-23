Area: ship-checks
Verdict: FAIL
Reviewed commit: 9cf82d758bf2745d824f1e798c2cad5db18dacc6
REAL findings: 2

# Fresh-context review 1: ops/ci-timeouts (git diff origin/main..HEAD)

## Findings
| id | label | finding | evidence | fix |
|---|---|---|---|---|
| C1 | REAL | `python3 scripts/handoff_check.py --before-push` FAILS at this commit (1 failing: session). So `session.sh end` and `ship.sh` will refuse it. | sessions/active/ops-ci-timeouts.md:28 `Next step: <the exact next command>` (placeholder) | `python3 scripts/state.py next "bash scripts/ship.sh \"<title>\""` and commit |
| C2 | REAL (mismatch between systems) | The shard limit (30 min) and the hooks limit (30 min) equal ship.sh's wait (`TIMEOUT="${SHIP_TIMEOUT:-1800}"`, scripts/ship.sh:43). The job clock starts about 8 s after the run is created, and the test job then needs about 6-10 s more. A hang like 23 Dec's therefore still uses up the ship's whole 30-min wait, and the ship ends with rc 2 "no finished test run after 30 min" (KEEP=1), not "red". The stated motive (stop a hang holding the ship queue) is only partly met: it saves runner minutes and turns the run red afterwards, but it does not shorten the ship. | Slowest successful job times on GitHub over 13 sharded validate runs (21-23 Dec): shard 572 s (9.5 min), hooks 379 s, static 31 s, test 11 s | shard `timeout-minutes: 20` (about 2.1x the slowest, and under ship's 30); hooks 15-20 (2.4-3.2x). Or state in the comment that the limit is meant to equal the ship wait |
| C3 | cosmetic | The comment says "shards take 5-8 min". Measured: 195-572 s (3.3-9.5 min). The test docstring says "the others under 2 min", but hooks takes 263-379 s (4.4-6.3 min). | GitHub jobs API, runs listed below | Correct the numbers |
| C4 | safe-but-noted | The shard comment cites "check_repo's own per-file limit is 600 s", but the 23 Dec hang never reached check_repo. Attempt 1 of run 51355104380: shard (4)'s log ends at `repo_ci: setup` (14:23:40) and is then cancelled at 14:58:38. So the hang was in ci_setup (`sudo apt-get update ... install ffmpeg jq tesseract-ocr ...; pip install`), which has no limit of its own. Only the new job limit bounds it now. | GitHub job 158660472313 log lines 154-155; .agent-team.yaml:4 | Optional: put `timeout 600` on the apt/pip setup, or reword the comment |
| C5 | safe-but-noted | The test globs only `*.yml`. A future `*.yaml` workflow would be unchecked. `isinstance(t, int)` accepts `true` (a bool counts as an int, so it reads as 1). | tests/test_ci_timeouts.py:18,27 | Glob both extensions; add `not isinstance(t, bool)` |

## Checks done
1. Limits compared with measured times (GitHub jobs API). All limits are at least 2x the slowest recent successful run:
   - validate, sharded runs 51299095215 to 51381218358 (13 runs): static 18-31 s (limit 15 min); hooks 263-379 s (30); shards 192-572 s (30); test 3-11 s (10).
   - main-guard 6-9 s (10); archive-session 6-9 s (10); learning-loop 8-17 s (20); feed-health 9-19 s (15); secret-scan 11-60 s (20); delete-merged-branches 98 s (10); claude-review 3-7 s (30). sync-to-projects has no runs (15).
   - On GitHub, hooks (test_hooks.sh) takes 4.4-6.3 min, not the 13 min seen on HF.
   - Before sharding (runs on or before 51279454729), the single test job took up to 2,813 s (47 min). That no longer applies.
   - Nothing is too tight.
2. Required check `test`: it has `if: always()`, and its first step exits 1 unless every entry of `needs.*.result` is `success`. Live proof: attempt 1 of 51355104380 had shard (4) = cancelled and test = **failure** (red, not skipped). A timed-out job reads `cancelled` or `failure`; both are red. If the run itself ends `cancelled`, ship_state.jq returns cancelled and ship rc 5 does not merge.
3. YAML: all 9 files pass yaml.safe_load. Every timeout-minutes sits at job level (12 jobs) and none at step level. There are no reusable-workflow jobs.
4. New test: it passes on HEAD. With the test copied onto `git archive origin/main`, it fails as it should (12 jobs listed, rc 1). The cap is 60. The `'uses' in job` skip is correct (a reusable-workflow call job does not allow timeout-minutes).
5. Other parsers pass: test_machinery_workflows, test_ci_shards, test_review_1217_struct and test_cloud_checks all print "all good" / ok with rc 0. pyyaml is in requirements-agent-team.txt, which the shards install. handoff_check fails only on C1.

Verdict: FAIL
