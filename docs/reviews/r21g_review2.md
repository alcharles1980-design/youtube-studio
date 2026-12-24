Area: cloud-render
# R21g review 2 (fresh context), ops/r20j-fix
Verdict: PASS
Reviewed commit: 0da2a453cab10f3cf00532c1cd4df54b3966d059
REAL findings: 0

Base origin/main 0f8e2de0 (PR 141, rules KB), an ancestor of HEAD. Diff vs main: CHECKLIST.md +1, CURRENT_RULES.md (rebuilt), RULES.md +1 (R21g), rules/meta.jsonl +1, tests/test_rules_view.py cap, docs/reviews/r21g_review1.md, ops/fix_rounds.csv +1, session file + state.json. Nothing in the repo was edited.

## Findings
| id | label | finding | evidence | fix |
|---|---|---|---|---|
| J1 | safe-but-noted | H1 is fixed on the path agents are told to use, but `stage render --full` still shows only the clipped line. In `for render-engineer render`, which the render-engineer card line 7 tells the agent to run, R21g prints in full twice: CL-bb4c7521 at line 56 and **R21g** at line 85. CURRENT_RULES.md:298 and `stage render` / `--full` carry only "R21g (23 Dec 2026) -> a failed cloud ...", because clip() keeps a few words. The "Full text" block of `--full` expands only bold own-id units, so it still prints PL208's stale "STOPS with the local command" in full (line 57) and not R21g's text. R20z and R21f work the same way, so this is not new. | /tmp outputs of `stage render --full` lines 18/32/57 and `for render-engineer render` lines 31/54/56/71/83/85 | Optional: in `--full`, also expand the full text of checklist lines that start with a rule id, or cite the later id when expanding PL208 / R20j. |
| J2 | safe-but-noted (H8 carried over) | `show R20j` and `show PL208` still print the stale clause with no pointer to R21g. That is correct as far as it goes: they stay live (enforced), as the brief requires. | `rules.py show R20j` / `show PL208` | Optional: have show list later dated lines that cite the id. |
| J3 | safe-but-noted | The cap moved from 5800 to 6000. The new limit is dated and honest ("5800 until 23 Dec 2026 (R21g and its checklist line: 5805 words)"). It leaves 195 words of headroom, about 9 companion lines. That is sensible, but it is the fourth raise of this ratchet (4500, 5200, 5300, 5800, 6000). No other test pins the view's size. test_brief_rules and test_gate_order cap the brief above the rules block (800 words), and engine RULES_CAP is 120 lines / 2500 words. Both pass. | tests/test_rules_view.py:78; grep of tests/ and scripts/ | Consider trimming before the next raise. |
| J4 | safe-but-noted (H3 carried over) | test_cloud_switch_on still matches only the literal strings `--path local` / `local path` (lines 45, 71, 117, 125). The test and the pipeline are unchanged since 1801b32f. | `git diff 1801b32f HEAD -- tests/test_cloud_switch_on.py pipeline/` is empty | As in review 1 H3: a `\blocal(ly)?\b` check on the fixed message text. |
| J5 | cosmetic | ca3a3cd9 is titled "Merge origin/main (rules KB) into ops/r20j-fix" but it is a one-parent commit holding the H1 fix. The `Fixes: r21g_review1:H1` trailer is on 0da2a453, which holds only the review log and the fix_rounds row. The 0da2a453 message also describes changes that are in ca3a3cd9. | `git log --format='%H %P %s'` | none (history) |
| J6 | safe-but-noted | The meta record for R21g (`stages: ["render"]`) has no `checks` field, unlike R21f's record. The KB still derives `checks test_cloud_switch_on` for it. | rules/meta.jsonl last line; `show R21g` | none |

## Brief items
1. H1 fixed. `grep R21g channel/CURRENT_RULES.md` gives line 298, in section 9 render (40 rules, was 39; total 353). R21g is in `stage render` and `--full` (clipped, see J1) and in `for render-engineer render` (in full). `show R21g`: enforced; stages render; checks test_cloud_switch_on; approved: ours.
2. The checklist line has its own id (CL-bb4c7521). It is not attached to R20j or PL208. `show R20j` and `show PL208` both say enforced. meta.jsonl gained no superseded_by R21g record. "Left out on purpose" stays at 11. CHECKLIST.md:220 "[superseded] PILOT_LESSONS 208 ..." comes from main (CL-b833e667, superseded by R20z) and only covers that box line.
3. The cap is covered in J3.
4. The merge is sane. origin/main 0f8e2de0 is an ancestor of HEAD. In sessions/costs.csv (364), memory/MEMORY.md (144) and memory/ARCHIVE.md (147), main's copy equals the branch's copy. In ops/fix_rounds.csv, main's 26 lines are a prefix and the branch adds 1 row (r21g_review1, H1). The branch had no lines of its own in these files before the merge, so nothing was lost. `git diff origin/main HEAD` shows only the 9 files of this branch, so nothing was brought back.
5. H3 is still noted (J4).

## Commands run (all exit 0)
tests/test_rules_view.py (5805 < 6000), test_rules_kb.py, test_append_only.py, test_ids.py, test_cloud_switch_on.py, test_brief_rules.py, test_gate_order.py, test_docs_quotes.py; `scripts/rules.py check` (current); `rules.py meta-check` (every record matches); `scripts/fix_rounds.py check --base origin/main` (ok); `scripts/handoff_check.py --before-push` (HANDOFF-READY; pushed skipped).

## Research grades
This change contains no research conclusion, so no A-E grade applies.
