# The pre-review gate

Albert, 23 Dec 2026: "Adding 1 to 2 hours each is crazy ... so we get it right first time". Machines look for what they can find before a fresh reviewer is called. **It does not replace the reviewer**: its best word is "ready for review".

```
python3 scripts/prereview.py --commit <pushed sha> [--work <that branch's work copy>] [--base origin/main] [--wait S] [--again]
python3 scripts/prereview.py --report <reviewer's report>      # first line "Area:", exactly one "Verdict: PASS|FAIL" line
```
A builder runs it before hand-off; the main chat runs it, **from a checkout of main**, before it starts any review.

Exit: **0** ready for review · **1** not ready (the lines to fix are printed) · **2** could not judge (never counts as ready) · **3** still running: run the same command again (it picks the same job up).

## What it is good for, and what it is not: "ready" does not mean the review will pass
It finds three things: a changed line that no test would miss (mutation), a few known bad patterns (lint and the listed checks), and a commit that is not ready to be read (dirty, unpushed, not green, stale records). It cannot find **missing** behaviour: a case nobody wrote, a guard that is not there, a wrong requirement. Most of our review findings are of that kind.

Measured on 24 Dec 2026 against reviews already done (each on the commit the reviewers read):
| Branch | REAL review findings the gate caught directly |
|---|---|
| ops/stall-monitor d08ad747 | 2 of 14 (also 1 finding marked safe-but-noted) |
| ops/fast-merge 72155d88 | 0 of 14 (near misses only) |

So the early attack pass by a fresh agent and the gated review both stay.

## What it checks (ship 1)
| Check | Blocks when | Where |
|---|---|---|
| What is pushed | the commit is not a pushed branch tip, or the work copy on it has uncommitted files (`sessions/costs.csv` aside: the gate writes it) | here |
| Green on the exact commit | GitHub's `validate` run or the Hugging Face suite is red, or neither is green (a suite result in the work copy for the same tree also counts) | here |
| Lint on changed Python lines | a broad `except` that swallows; a network call with no `timeout=`; `subprocess.run` whose exit code is never read | here |
| Lint on changed shell lines | `\|\| true`; `rc=$?` under `set -e` | here |
| Listed checks (`checks:` in `ops/prereview.yaml`) | records (`handoff_check.py --before-push`: placeholder next step, stale state or rules view ...); shellcheck 2164, 2155, 2310, 2311 on changed lines | the job |
| Changed-lines mutation (Python) | a survivor that is `raise` to `pass` or a removed `timeout=`. Other survivors (comparison, and/or, condition, return None, deleted statement) are LISTED for the reviewer | the job |

A new tool is one entry under `checks:` plus a planted-input test (a file that must trigger it and one that must not). Policy for a tool that has old hits on main: new findings on changed lines block; the old ones are listed, never blocking, and burned down rule by rule. The adopted rules of the tool study (6 semgrep rules, the heavy-lock lint, 3 contract checks) are not in yet. Bare rule-like ids in test comments are listed.

Tests are found by name (they import the file or mention `name.py`). A file no test names is a finding. Shell mutation, the failure-path harness and the acceptance table are later ships.

The reviewer's brief points at the JSON file the gate prints (`<git common dir>/ys_prereview/<sha>.json`): start from `findings` and `accepted`.

## Accepting a finding, or naming a test
Commit `ops/prereview/<branch>.yaml`. The reviewer sees it in the diff and in the gate's output; an entry with no written reason is refused.
```yaml
tests:
  scripts/x.py: [tests/test_other.py]     # in addition to the tests found by name
accept:
- {id: 1a2b3c4d5e, reason: "why this survivor or hit is right"}
```
An id does not hold a line number, so it stays valid when lines move.

## The branch cannot loosen its own judge
The gate takes `scripts/prereview.py`, `pipeline/cloudjobs/run_prereview.py` and `ops/prereview.yaml` from `origin/main`. When this checkout's copies differ, both run and both must be satisfied. A branch that changes anything else the gate relies on (the workflow, cloud_checks, paidjob ...) is named for the reviewer. Run from the branch's own checkout, a rewritten `prereview.py` could print anything: that is why the main chat runs it from main. Until main holds the gate, it judges itself and says so.

## Money and limits
- The job sends its result back in its own log (no commit to the Hugging Face dataset, which allows 128 an hour), so it also gets no token.
- cpu-upgrade (8 vCPUs, $0.03 an hour), launched once through `pipeline/paidjob.py`; estimate and worst case printed before launch; a worst case over $0.10 is refused. The ESTIMATE and ACTUAL rows change `sessions/costs.csv`: commit them.
- Settings, caps and the lint rules: `ops/prereview.yaml`.
- Time limits: git, gh and the Hugging Face reads this gate makes end in "could not judge". The launch itself goes through `pipeline/paidjob.py`, which this gate does not limit.
- A test file slower than 150 s is not run per mutant (listed). Mutants left unjudged make the answer "could not judge".
- A test that fails by chance counts as catching a mutant: a survivor list can be too short, never proof of good tests.
- Only one change per line, so a line with two faults shows one. Constants are not changed. `.py` files under `tests/` are not mutated.
