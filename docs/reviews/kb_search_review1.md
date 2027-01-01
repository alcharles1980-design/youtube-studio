Area: review-gates
Reviewed: 98a33beeecabe524b5d7eba2049101d7da5157f1
REAL findings: 1
Verdict: FIX FIRST

## Findings
| Name | Label | Where | What | Exact fix |
|---|---|---|---|---|
| Placeholder next step | REAL | sessions/active/ops-kb-search.md, hand-kept notes "Next step:" (line 28); generated "## Next step" says only `python3 scripts/state.py show` | `python3 scripts/handoff_check.py` at HEAD (clean clone) ends "NOT handoff-ready: 1 failing (session)": the line is `<the exact next command>`, and ship.sh runs this check. The old branch's session file named the ship command; the move to the new branch lost it. | On ops/kb-search: `python3 scripts/state.py next "bash scripts/ship.sh 'Look up before, save after: one search over everything we know; tonight's lessons as checks'"`, commit, rerun handoff_check.py. |
| Old-code failure hidden by a crash | safe-but-noted | tests/test_kb.py line 74 (os.rename) | With kb.py from a5fcaf5c the test fails by FileNotFoundError before printing its list. The cause does fit: printing the list just before that line shows "back on a later branch: open there" failing, and no row written in the new work copy. | Optional: guard the rename so the fail list prints. |

## What was confirmed
- Diff from the review-6 commit over scripts, pipeline, .claude, channel, docs, AGENTS.md, tests: only tests/test_kb.py (one line) and docs/reviews/kb_live_review6.md.
- Throwaway clone: tests/test_kb.py passes at HEAD; fails with kb.py from each of the four old commits, for reasons matching the next fix (reopen row on the current branch; join rows by write time; one search row per lesson; read every branch on GitHub).
- evals/INBOX.md: 540 rows, no duplicate id; rows equal the old branch's apart from ids; no stale reference to old ids found; lesson cards current.
- learning/live/ops-kb-search.jsonl is byte-identical to ops-kb-live.jsonl on ops/kb-live.
- `python3 scripts/kb.py open --here`: 0 open. Work copy left unchanged.
