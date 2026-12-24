Area: cloud-render
# Cloud tail, review 3 (merge only): ops/cloud-tail after merging origin/main 0f8e2de0

Verdict: FAIL
Reviewed commit: 67f42aba903f2e8c91ffa56720c360d021d5ff10
REAL findings: 1

Scope: merge e896e7e5 (b08b9f11 + origin/main 0f8e2de0) plus 67f42aba (learn.py archive after pre-push refused MEMORY.md at 151 lines), as the main chat asked mid-review. Nothing in the repo was edited.

| id | label | finding |
|---|---|---|
| W1 | REAL | memory/MEMORY.md (merge=union) holds three lessons twice: lines 127-129 and 133-135 at 67f42aba ("a CI job limit equal to ship.sh's wait...", "order before ship: log reviews...", "any change to validate.yml must also pass..."). Each parent has them once (base, b08b9f11, 0f8e2de0: count 1). HEAD has them twice because main put its rules-kb lines in between and the union driver kept both copies. Effect: the merge went to 151 lines (the cause of the pre-push refusal). The dups still take 3 lines of the 150-line budget, so learn.py archived more old lessons than it otherwise would have, and merging to main would add the duplicates there. Fix: delete lines 133-135, then run `python3 scripts/learn.py` and `state.py check`. |
| W2 | safe-but-noted | 67f42aba itself is clean: 12 lines left MEMORY.md and the same 12 lines are appended to ARCHIVE.md, byte-identical and in the same order. The old ARCHIVE is an exact prefix, the remaining MEMORY order is unchanged and no line sits in both files. It fixes the 151-line pre-push failure (tests/check_repo.py:101, `>= 150`). |
| W3 | safe-but-noted | Merged CSVs are correct. ops/fix_rounds.csv: main's 26 lines are an exact prefix, then the branch's 2 rows (cloudtail_review1/2) in order, no duplicates, 28 lines. sessions/costs.csv: main's 364 lines are a prefix, then the branch's 52 extra lines in order, no duplicates, 416 lines. Every review row's sha256 matches its report. `fix_rounds.py check --base origin/main` printed ok, and status shows cloud-render 0 of 2. |
| W4 | safe-but-noted | fix_rounds row 7 (thaw, source memory/APPROVALS.md) has a sha that is not the file's sha256. This is by design: thaw rows hash the ledger row of Albert's words (fix_rounds.py:195, 220). It was already on main, and the check passes. |
| W5 | safe-but-noted | No resurrection in any union file. MEMORY: main's 3 lines moved to ARCHIVE are not back, and nothing either side added is lost. DECISIONS, processed.txt and retros/*.jsonl are clean. processed.txt has 4 repeated ids, which is harmless because learn.py reads it as a set. ARCHIVE.md has 2 duplicate 2026-12-18 lines that already exist on main and on the branch. |
| W6 | safe-but-noted | The rules KB has none of the tail's operating rules: push pipeline/ before a render, YS_TAIL_AGAIN=1 after two failed tail jobs, and keep the dataset master until the video is published. They exist only in docs/PIPELINE.md, which is not a KB source page. `rules.py for render-engineer render` (189 lines) and `find` show only R20z, PL208/215 and R20j/s/u/v/w/R21f. None of those is stale or contradicted: no rule page still says the tail runs locally. The push rule is enforced in code (render refuses). The keep-master rule is words only. `rules.py check` / `meta-check` pass, and the handoff_check kb gate passes. |
| W7 | safe-but-noted | No cloud suite exists for e896e7e5 or 67f42aba because neither is on origin (`git ls-remote`: ops/cloud-tail = b08b9f11). `cloud_checks.py suite --commit 67f42aba...` returned rc 2 ("push it first ... Nothing was launched"). No suite verdict to report. |
| W8 | safe-but-noted | Where each check ran. test_cloud_tail (48 s), test_cloud_render, test_cloud_switch_on and test_rules_kb ran at e896e7e5, each with YS_HEAVY_LOCK=/tmp/rv3tail.lock; 67f42aba changes only memory/*. test_rules_view, test_brief_rules, test_append_only, test_fix_rounds, `state.py check` and `handoff_check.py --before-push` (HANDOFF-READY, every gate ok) ran at 67f42aba. All passed. A full tests/check_repo.py run hit my 15-minute timeout with no output, so it proves nothing either way. |

Evidence logs: /tmp/r3_test_*.log, /tmp/r3_handoff.log, /tmp/r3_for.txt.
