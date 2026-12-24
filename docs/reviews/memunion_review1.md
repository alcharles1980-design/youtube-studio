Area: ship-checks
Verdict: PASS
Reviewed commit: 9cfd53a5a7121811d79d5332475a11393b1e8970
REAL findings: 0

# Fresh-context review 1: ops/memory-union (check_repo memory union block + tests/test_memory_union.py)

## Findings
| id | label | finding |
|---|---|---|
| L1 | safe-but-noted | learn.py `append_under(MEMORY, ...)` dedupes new lines against MEMORY.md only, never ARCHIVE.md. Reproduced in a scratch clone (MEMORY padded to 147 lines, a new retro re-filing the gotcha of ARCHIVE's last line with the same day, branch and model): learn.py exits 0, rolls 10 lines, and leaves a MEMORY line that is also in ARCHIVE. The new check then fails it and says "a union merge brought them back", which is the wrong cause. It needs a verbatim gotcha with the same day, branch and model as an archived line, so it is rare. It fails closed and the fix it suggests (delete from MEMORY) is right. Suggested fix: add ARCHIVE.md's line keys to `have` when the target is MEMORY. |
| L2 | safe-but-noted | When a union leftover duplicates a dated auto line and learn.py rolls, `roll_memory` moves one copy by index. The other stays, so "listed twice" turns into "already in ARCHIVE". Reproduced. The check still refuses, which is correct. ARCHIVE then also gets a second copy. |
| L3 | safe-but-noted | Things the block does not catch: (a) duplicates inside ARCHIVE.md: main has 2 duplicated dated lines in ARCHIVE today, the symptom memory/MEMORY.md:99 warns about; (b) undated lines; (c) copies that differ only by trailing spaces; (d) ARCHIVE.md is NOT merge=union, so merging main conflicts on it, and resolving with "ours" silently drops main's archived lessons. That last case is the reverse of what this check looks for. In the simulation, merging origin/main conflicts on ARCHIVE.md for ops/picture-cache, ops/hf-cloud-v2, video/spacex-filings-story, tools/imagery-rules and tools/speedup. These conflicts already existed and this change does not cause them. CRLF is fine: splitlines strips \r on both sides. |
| L4 | safe-but-noted | The test exec's a copy of the block, so it proves the logic but not the wiring. Moving the block under a branch that never runs would still pass the test. It is not brittle in a silent way: on the parent commit, `src.index` raises ValueError (checked); renaming `_mem` gives ValueError; renaming `fails` gives NameError; a blank line inserted inside the block cuts it short, and then the `len(f)==1` asserts fail. A dependency on other check_repo names would give NameError. |
| L5 | cosmetic | The "Checks:" docstring at the top of tests/check_repo.py does not list the new check. |
| L6 | cosmetic | Both messages name "a union merge" as the cause. L1 shows learn.py can be the cause too. |

## Answers to the brief
1. **Main and branches.** The block passes on origin/main. It passes on all 5 remote heads (main, ops/cloud-checks, structure-study-A, video/spacex-filings-story, wip/setup-review-backup). It passes on all 35 local branch heads with commits since 18 Dec, and on each of them after a simulated real union merge of origin/main (scratch clone; the .gitattributes union driver is active). Five of those merges stop on an ARCHIVE.md conflict (L3d), so no MEMORY result was checked for them. No branch turns red.
   History: across the 193 commits that touch MEMORY or ARCHIVE, it flags exactly the known bad states and no others: 81069143 (6 lines in both), 3f696683 (3, an ancestor of main), e896e7e5 and 67f42aba (3 twice each, ops/cloud-tail), and 79ce0daa (32 in both, 217 lines, an ancestor of main). It produced no false positives in history.
2. **False positives.** None found. learn.py only archives lines; it never puts a line back on purpose. Its fuzzy and exact dedupe stops it from writing duplicates. A missing ARCHIVE is handled (it becomes an empty set). CRLF is fine. Trailing spaces can only cause misses (L3c), never false alarms. The only check failure that is not a merge leftover is L1.
3. **learn.py near 145 lines.** In normal runs (padded to 147 lines plus a new unique gotcha) it rolls to 139 and the check is clean. It produces a refused state only in the L1 case (and in L2, starting from a leftover that was already there).
4. **The test's exec approach.** See L4. It fails loudly on the parent and on renames. It cannot see wiring changes.
5. **CI and pre-push.** The block is top-level lint code, placed before the test files run. It runs with `--no-tests` (ship.sh line 532), with `--fast` (pre-push via repo_ci.sh) and in every CI shard: CHECK_REPO_SHARD only slices TEST_FILES (check_repo.py line 317 on).

## Runs (all at 9cfd53a5, nothing edited)
- tests/test_memory_union.py: all good
- python3 tests/check_repo.py --no-tests: all good (exit 0)
- tests/test_learn_flow.py, test_append_only.py, test_ci_shards.py and test_check_tracked_only.py: all pass
- python3 scripts/handoff_check.py --before-push: HANDOFF-READY (exit 0). The worktree stayed clean.
