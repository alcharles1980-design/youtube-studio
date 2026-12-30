Area: money
REAL findings: 4
Reviewed: e8390d882d18a10eac32d6e963fbacb4ed8a728a (change = origin/main..e8390d88)

| id | label | finding | proof |
|---|---|---|---|
| B1 | REAL | after_voice.py result_of: when one job is red and the other is still filming past its 480 s child call, the running job is labelled FAIL and no longer waited for; the new commit it asks for has new keys, so nothing reads the paid job again. | Fake hub, both directions: exit 1, one run record left open with no actual cost. |
| B2 | REAL | rc 1 with own slot GREEN becomes a green row, but cloud_checks only downgrades "nothing usable placed" when its code is 0: missing sound reports and an unplaced pictures pack read as green. | Suite red plus failed pack download: both rows green, exit 0, NEXT = film. |
| B3 | REAL | After exit 3 the printed rerun line has no --commit: a records-only commit in between buys both jobs twice. | 4 jobs instead of 2. |
| B4 | REAL | The pictures box of SpaceX was ticked from "1. Accept and yes" with no word of his 19:11 answer that he has not watched v6. | engine.gate_decision: accepted True. |
| B5 | safe-but-noted | Three of ten mutants survive the new tests. | Mutation run. |
| B6 | cosmetic | A docstring, and estimate rows that sum to $0.0080 against $0.0084. | Read, run. |

(Shortened by the main chat from the reviewer's report of 29 Dec 2026, 20:20 ET.)

Verdict: FIX FIRST
