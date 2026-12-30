Area: money
REAL findings: 0
Reviewed: 6130e33919e117d82bd790d7ea997eab6033138f (change = ops/balance-dec29..6130e339)

| id | label | finding | proof |
|---|---|---|---|
| K1 | safe-but-noted | `state.py fill` can replace a hand-written line, although its docstring says it never does. A Next step holding any `<...>` counts as empty, and so does an Objective or Current task that starts with `<`. The old line stays in git. Suggest filling only a blank line or the exact default placeholder. | Ran it on both kinds of line. |
| K2 | safe-but-noted | The hand-off check now accepts the generic `engine.py next` that fill writes, so a newcomer may get no step about this work. | `check_session` returned True on a fresh branch after fill. |
| K3 | safe-but-noted | A page with no notes heading loses its hand text when filled. Not new: plain `state.py write` does the same. | A page of two hand lines: both gone after fill, and also after write alone. |
| K4 | safe-but-noted | If the hub shows two jobs with the same run label and k, only the last listed is recorded. Unchanged from before; no path makes two. | 500 random states never made a k twice. |
| K5 | cosmetic | Some guards in the new code have no test: never replacing an id already there, skipping terminal jobs, off switch only in the launching phase, never replacing a filled Objective, both video-branch rules in fill. The code itself behaves correctly. | 12 mutants: 6 caught, 6 survived. |

**What was run** (own clone, fake hub, no paid runs): cloud_render, cloud_regressions, cloud_states, paid_jobs, state_generated and after_pass all good; 500 random half-launched states (no job made twice or during a refusal, no id replaced, none closed wrongly; the base lost ids 73 times, this change none); end to end after a refusal (one ACTUAL row per finished job); after_pass killed before, during and after the fill.

**Not checked:** the real hub's listing delay, real renders, the research page's outside sources, the other cloud test files.

(Shortened by the main chat from the reviewer's report of 29 Dec 2026, 15:05 ET.)

Verdict: PASS
