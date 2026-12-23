Area: review-gates

# Rules KB, review 7 (confirmation of the review 6 fix): 2aad2fb0 on top of 3f696683

Fresh context. Nothing in /home/claude/ys-rules was edited; scratch clone at /tmp/rv7.

| id | label | finding | evidence |
|---|---|---|---|
| Q1 | safe-but-noted | The fix is exactly what K1 asked for. `git diff 3f696683 HEAD` touches 3 files: docs/reviews/ruleskb_review6.md (new), memory/MEMORY.md (-3 lines, the 3 K1 lines), ops/fix_rounds.csv (+1 row). MEMORY.md at HEAD (143 lines) equals 93f93979's MEMORY.md (140) with main's 3 new 2026-12-23 lines inserted, in main's order, after the branch's own 2026-12-23 line; removing those 3 gives the branch file exactly. Each removed line occurs exactly once in memory/ARCHIVE.md. ARCHIVE.md is byte-identical to 3f696683. No non-blank line in MEMORY.md is duplicated. | python line compare against `git show` of 13a02d46 / 93f93979 / 2231cc83 / 3f696683 |
| Q2 | safe-but-noted | No other `merge=union` file has the resurrection problem. For every tracked file matching a union pattern (MEMORY, DECISIONS, BACKLOG, costs.csv, processed.txt, UPSTREAM, GUARDRAIL_IDEAS, 63 retros/*.jsonl, 2 skill LEARNINGS.md), a 3-way count (merge base 13a02d46, branch, main, HEAD) finds no line that either side removed but HEAD still holds, no line duplicated beyond either parent, and no line from neither parent. The same check run on 3f696683 flags exactly the 3 K1 lines, so it does detect the fault. sessions/ledger/*.csv is untracked. memory/ARCHIVE.md is not a union file. | counts per file: processed.txt 187/192/190/195, costs.csv 292/324/308/340, DECISIONS 148/149/148/149: additions only |
| Q3 | safe-but-noted | The fix adds no automatic guard for the lesson "after a merge, check every union file against its archive". The fault was caught anyway by `handoff_check.py` (learn step) and by review, so this is not a gap in the gates. It is a possible later test only. | fix commit file list (Q1) |
| Q4 | safe-but-noted | Review 6's row is right. sha256 d343479d...f7b5 equals both docs/reviews/ruleskb_review6.md and /home/claude/ruleskb_review6.md; real=1 and findings K1 match the report. `fix_rounds.py status` shows review-gates at 0 of 2. That is correct under `failed_rounds`: review 5 was clean, so review 6 is the first REAL and starts a new loop; a further REAL review would make it 1 of 2. ARCHIVE.md still has its 2 duplicate lines from before (review 6 K2), unchanged. | `sha256sum`; scripts/fix_rounds.py lines 52-60 |

## Checks run
1. `python3 scripts/learn.py` in a clean clone at 2aad2fb0: rc 0. Run twice, it changes no tracked file; only the git-ignored QUEUE.md and REPORT.md are rewritten.
2. `python3 scripts/fix_rounds.py check --base origin/main`: `fix rounds: ok`. Every review row's sha256 matches its report.
3. Tests, all rc 0: tests/test_append_only.py, tests/test_fix_rounds.py, tests/test_learn_flow.py.
4. `python3 scripts/handoff_check.py --before-push`: rc 0, HANDOFF-READY (learn ok, clean ok, kb ok). `rules.py check`: current.

Verdict: PASS
Reviewed commit: 2aad2fb09a3f653f440aafba181bdd5d0440bffe
REAL findings: 0
