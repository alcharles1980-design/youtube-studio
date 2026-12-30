Area: pictures
REAL findings: 0
Reviewed: 7c5c0160a87448b553f02b043008a1acb5241c1d (change = origin/main..7c5c0160)

| id | label | finding | proof |
|---|---|---|---|
| A4 | safe-but-noted | The lines are true for the same-setting rule, but six of the nine changed pointers claim too much. They also cover "each picture shows what its phrase names", and four of them "a headline that stays, with text tied to every picture". No script checks either rule. The six are in the art-director card (the "relevant pictures" line), render-engineer card, qc-inspector card, BENCHMARK, FIRST_CUT and STYLE. Suggested fix: give the same-setting rule its own pointer and put the other two back to "(no check)", or write "pictures review" beside the scripts. | Diff read in full. No gate changes, so no fault gets through. Eight page and rule tests pass here; the full linter and the cloud suite were not rerun. |

Verdict: PASS
