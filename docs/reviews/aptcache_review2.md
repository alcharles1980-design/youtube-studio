Area: ship-checks
Verdict: FAIL
Reviewed commit: 822ad752c5dc5a4ac873c4081c1dae8dd2de13e8
REAL findings: 1

| id | label | where | finding |
|---|---|---|---|
| Q1 | **REAL** | `tests/test_ci_timeouts.py:72` (new comment "aptcache_review1 P1"); `channel/CURRENT_RULES.md:172` | The bare id in the new comment is also the id of content flaw P1 (fake lettering in AI pictures). `scripts/rules.py` reads tests/*.py for ids, so a fresh build now names `test_ci_timeouts` as that flaw's check instead of `border_check`. The committed view is therefore stale and GitHub's run on this commit is RED. |
| Q2 | safe-but-noted | `validate.yml:50`; `tests/test_ci_timeouts.py:43` | "slowest shard seen 10.4 min" / 10.5 is too low. Run 51475772306 shard 5 (00:44Z, before this commit) took 661 s = 11.0 min for the tests; run 51451851550 shard 1 took 632 s. The limit of 24 still fits (section B). Use 11.1 (10 + 11.1 + 2 = 23.1). |
| Q3 | safe-but-noted | ci_setup, both `sudo dpkg --configure -a` and the pip line | No limit of their own (review 1's P5, unchanged). Only the outer 900 s bounds them; setup that reaches it fails without running tests. |
| Q4 | cosmetic | `tests/test_ci_timeouts.py:5` and `:41` | Comments still say 9.5 min beside the new 10.5. |

## Q1 evidence and fix
- `python3 scripts/rules.py check` in a clean scratch checkout: 822ad752 -> "channel/CURRENT_RULES.md differs from a fresh build", rc 1; 320b1343 (before the change) -> current; 822ad752 with only the comment's id removed -> current, rc 0.
- `python3 tests/test_rules_view.py` at 822ad752: rc 1, same message.
- GitHub run 51494720898: shard 7 fails on that message; shard 5 fails on "session.sh start changed tracked files:  M channel/CURRENT_RULES.md". Same cause for both.
- /home/claude/ys-aptc already had the rebuilt CURRENT_RULES.md uncommitted when this review started (not made by this review).
- **Fix: reword the comment so it carries no bare flaw id** (e.g. "aptcache_review1, first finding"), then `python3 scripts/rules.py build`, which returns the file to its committed text. Do NOT just commit the modified CURRENT_RULES.md: CI would go green, but the view would claim a CI-timeout test catches fake lettering.
- `tests/test_no_bare_review_tags.py` exists for this class of mistake but only matches the form "pass N X1", so it passed. Widening it to "reviewN X1" would stop a repeat (optional).

## A. P1 of review 1 is fixed
- By hand: `(install || (sudo dpkg --configure -a || true; install))`. The `|| true` absorbs the dpkg failure, so set -e cannot end the inner subshell before the second install.
- `python3 tests/test_ci_timeouts.py` at HEAD: rc 0.
- Scratch copy with `|| true` removed: rc 1, "after a failed install and a failed dpkg --configure -a the second install did not run".
- Extra stub run, both installs and dpkg failing: update, install, dpkg, install, then rc 100 and no pip. A real failure still ends setup.

## B. Arithmetic
- Inner limits: 120 + 2x60 + 2x180 = 600 s; plus five 10 s kill graces = 650 s. Under REPO_CI_SETUP_LIMIT 900 s, leaving 250 s for dpkg --configure and pip.
- Shard as the test states it: 10 + 10.5 + 2 = 22.5 <= 24, 1.5 min spare. With the real slowest: 10 + 11.0 + 2 = 23.0 <= 24, 1.0 min spare. The 2 min covers checkout, first install step, graces and pip.
- Ship: 24 min shard + the short test job (measured about 11 s; own limit 10 min) is under SHIP_TIMEOUT 1800 s = 30 min, leaving about 5.8 min for queueing.

## C. Cloud plan
- `cloud_checks.py --help` works. There is no dry mode, so `ci_plan('822ad752...')` was called directly: 7 shards, ci_setup kept with the new `|| true`, cache and image-id steps skipped, nothing refused. Nothing was launched.
- test_cloud_checks, test_cloud_harden, test_cloud_regressions: rc 0. Not run: test_cloud_render, _states, _switch_on, _tail (not touched by this change).

## D. GitHub's run on 822ad752
- Run 51494720898 (pull_request, started 02:48:27Z): completed, **failure**. static, hooks, shards 1, 2, 3, 4, 6 green; shards 5 and 7 red (Q1); so the required job "test" is red.
- The cache step itself worked: all 7 shards "Cache not found" (new key, as expected) and "kept 96 packages". This run shows no warm install.

## E. Other changed lines
- docs/reviews/aptcache_review1.md is identical to the original report; the fix_rounds.csv row matches it. The branch merges cleanly with origin/main.
- Scratch worktree removed; nothing edited, committed or pushed in ys-aptc.

VERDICT: FAIL
