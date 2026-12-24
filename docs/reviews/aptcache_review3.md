Area: ship-checks
Verdict: PASS
Reviewed commit: 71dd3c10226404e9ccf155d43b68c3b990ba6b85
REAL findings: 0

| id | label | where | finding |
|---|---|---|---|
| T1 | safe-but-noted | `tests/test_ci_timeouts.py:43` | 11.1 min leaves only 5 s over the slowest measured shard (661 s; shard 5 took 659 s again in this run). The job limit has room: 10 + 11.1 + 2 = 23.1 of 24 min, 0.9 min spare. If shard 5 grows by about a minute, rebalance the shards before raising the limit. |
| T2 | safe-but-noted | `.github/workflows/validate.yml`, cache step | The first run on main after the merge will probably be cold: GitHub does not let main read a cache saved under a pull request's ref. Expected, not a fault. From GitHub's scoping rules, not tested; the caches API is blocked here (HTTP 403), so the cache's ref was not read. |

## 1. Q1 is fixed
- `python3 scripts/rules.py check` at HEAD: "channel/CURRENT_RULES.md is current", rc 0.
- `python3 scripts/rules.py build`, then `git status --short`: empty. The branch does not change CURRENT_RULES.md, so the view also equals main's.
- `channel/CURRENT_RULES.md:172`: the fake-lettering flaw lists `[border_check]` again. `test_ci_timeouts` appears nowhere in the file.
- Other bare ids: a grep of the added lines in tests, scripts, pipeline, .agent-team.yaml and .github finds none. Ids do occur in docs/reviews/ and the session state file, which rules.py's check scan does not read (it reads pipeline/qa, scripts, evals/golden, tests).
- Older ids left in changed files: "ciapt_review2 B1" in test_ci_timeouts.py (already on main; no rule B1 in CURRENT_RULES.md or SCRIPT_FLAWS.md) and R18 in test_cloud_checks.py (not added by this branch).
- `tests/test_rules_view.py` and `tests/test_no_bare_review_tags.py` pass.

## 2. Numbers
- SLOWEST_SHARD_TESTS_MIN = 11.1; the comments in both files say 11.0 min / 661 s. No 9.5, 10.4 or 10.5 left in the files checked (.github, test_ci*, .agent-team.yaml, repo_ci.sh, CLOUD_CHECKS.md, SHIPPING.md, the session file).
- Recomputed from the log of run 51475772306 shard 5: 661.1 s from "repo_ci: python3 tests/check_repo.py" to the next step.
- `python3 tests/test_ci_timeouts.py`: rc 0.

## 3. Log
- `python3 scripts/fix_rounds.py check --base origin/main`: "fix rounds: ok", rc 0.
- ops/fix_rounds.csv: this commit adds one line, at the end (the branch adds two, both at the end). The row's sha equals `sha256sum docs/reviews/aptcache_review2.md` (9bdfbc25...).

## 4. GitHub's run on 71dd3c10
- Run 51496930556 (pull_request): completed, **success**, 03:03:33Z to 03:16:02Z. Required job `test` is green; static, hooks and all 7 shards are green, including 5 and 7, which were red before.
- **Warm cache in all 7 shards.** Shard 5 (job 159145964625):
  - 03:04:26.18 `Cache Size: ~74 MB (78026140 B)`
  - 03:04:26.31 `Cache restored successfully`
  - 03:04:32.90 `ci_setup: installed from the cache, nothing downloaded`
- No "Need to get", "Fetched" or "Get:" line in any shard log. This covers ci_setup's packages; pip and the separate `apt-get install jq` step are outside the cache.
- Not the first warm run ever: attempt 2 of run 51479909884 (push, temporary trigger) also installed from the cache in all 7 shards. This is the first warm one seen on the pull request; its previous run (51494720898) was cold.
- Whole setup (packages and pip): 17.3 to 27.8 s per shard. The cold run 51475772306 shard 5 took 26.0 s with a fast mirror, so on a good day the saving is only seconds; the gain is protection from a slow mirror.

| shard | setup s | tests s |
|---|---|---|
| 1 | 17.8 | 626.5 |
| 2 | 17.8 | 260.7 |
| 3 | 27.8 | 335.9 |
| 4 | 20.7 | 401.2 |
| 5 | 18.0 | 659.0 |
| 6 | 20.0 | 334.7 |
| 7 | 17.3 | 525.0 |

The run is as slow as shard 5: shards 1 and 5 take about 2.5 times as long as shard 2 (mean 449 s). Rebalancing would shorten each run far more than the cache does.

## 5. The changed lines
- Nothing wrong: comments and one constant only. The branch merges cleanly with origin/main (e3b88639). Nothing edited, committed or pushed in ys-aptc.

