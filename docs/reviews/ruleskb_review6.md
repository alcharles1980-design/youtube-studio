Area: review-gates

# Rules KB, review 6 (merge only): 3f696683 = 93f93979 (ops/rules-kb) + 2231cc83 (origin/main)

Fresh context. Nothing in /home/claude/ys-rules was edited; scratch work in a copy at /tmp/rv6.

| id | label | finding | evidence | fix |
|---|---|---|---|---|
| K1 | REAL | memory/MEMORY.md (not in the conflict list, merged silently by `.gitattributes` `merge=union`) brought back 3 lines the branch had archived. Base had 9 lines of 2026-12-19; the branch moved all 9 to ARCHIVE.md, main moved 6. Union kept main's side of the overlapping hunk, so "approve.py ask refuses a rounds box...", "the viewer test reads no visuals...", "a pre-push failure printed only its last line..." are now in BOTH MEMORY.md and ARCHIVE.md. MEMORY.md is 146 lines (> learn.py's 145 trigger). | `python3 scripts/handoff_check.py --before-push` -> `FAIL learn: learn.py has unprocessed work ... would change memory/ARCHIVE.md, memory/MEMORY.md`, rc 1, "NOT handoff-ready". In the scratch copy `learn.py` appends those 3 lines to ARCHIVE.md a second time and archives 4 more. | Delete the 3 lines from MEMORY.md (they are already in ARCHIVE.md). Checked in the scratch copy: MEMORY.md = branch's file + main's 3 new 2026-12-23 lines (143 lines), `learn.py` then changes nothing, test_append_only passes. Lesson: after a merge, also check every `merge=union` file against its archive (a union merge undoes a removal). |
| K2 | safe-but-noted | "Every line present once" is not literally true: memory/ARCHIVE.md has 2 lines twice (2026-12-18 review.py / NASA spine) and learning/processed.txt has `80550566d859` twice. Both are the same in both parents and at the merge base, so the merge added no duplicate. | Counter over the lines of each parent and HEAD | none for this merge |
| K3 | safe-but-noted | The thaw row's `sha` (source memory/APPROVALS.md) is not the file's sha256. That is by design: it is the hash of Albert's recorded words (`fix_rounds.thaw`/`albert_words`). Every review row's sha256 matches its report file (22 of 22). | own sha256 recompute; `fix_rounds.py check --base origin/main` -> ok | none |
| K4 | safe-but-noted | Main's 3 new MEMORY.md lessons (CI limit vs SHIP_TIMEOUT, retro last, validate.yml + test_cloud_checks) cannot be found by `rules.py find`. MEMORY.md lessons are not KB records on the branch either (e.g. "a retrieval score on questions the builder has seen..." is not found). This was already true before the merge. But docs/RULES_KB.md opens with "Every rule, lesson and checklist line", and its "Not done yet" list does not name memory/MEMORY.md. | `rules.py find` with each lesson's own words | the doc's wording; to do later, not part of this merge |
| K5 | safe-but-noted | Main changed no rule page (channel/*.md, docs/SHIPPING.md, CI docs): only .agent-team.yaml, workflows, scripts/repo_ci.sh, scripts/fix_rounds.py, tests, MEMORY.md and logs. None of those is a KB source apart from MEMORY.md (K4), so nothing it added supersedes a rule, and nothing superseded is shown live. | `git diff --name-only 13a02d46 2231cc83` | none |

## Checks run
1. Conflict files. ops/fix_rounds.csv, memory/ARCHIVE.md and sessions/costs.csv:
   - main's file is an exact prefix of each;
   - every line of both parents is present (sets);
   - no line appears that neither parent has;
   - the tail equals the branch-only lines in branch order (5 / 3 / 32 lines).
   - The 22 review rows' sha256 values match their reports.
   - `fix_rounds.py check --base origin/main`: ok.
   - `status`: review-gates 0 of 2 and ship-checks 0 of 2 (the last rows are review 5 and ciapt review 3, both 0 REAL).
2. `state.py check`: current. `rules.py build` in the scratch copy: no diff against HEAD. `rules.py check`: current.
3. `rules.py meta-check`: ok. `coverage`: 0 stale, orphaned or contradicting records (190 low-confidence guesses).
4. `git diff 93f93979 HEAD --name-only`: every path is one of main's paths. The files that differ from main are only BOARD.md (spend $9.43 -> $9.54, regenerated), processed.txt, MEMORY.md (K1), fix_rounds.csv and costs.csv.
5. Tests, all rc 0: test_append_only, test_fix_rounds, test_fix_rounds_trailers, test_rules_kb, test_rules_view, test_ci_timeouts, test_cloud_checks.
6. `handoff_check.py --before-push`: FAIL (learn), which is K1.

Verdict: FAIL
Reviewed commit: 3f696683204368b3d2516c1b672ca9f674bb8f9d
REAL findings: 1
