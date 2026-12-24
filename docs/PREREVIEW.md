# The pre-review gate

Albert, 23 Dec 2026: "Adding 1 to 2 hours each is crazy ... so we get it right first time". The cheap checks a machine can make are made before a fresh reviewer is called.

```
cd <a clean checkout of origin/main>
python3 scripts/prereview.py --work <the branch's work copy> [--commit <sha>]      # the commit is the work copy's HEAD
python3 scripts/prereview.py --report <reviewer's report>      # first line "Area:", exactly one "Verdict: PASS|FAIL" line
```
Local, no cloud job, no money, under a minute. Exit: **0** ready for review · **1** not ready (the lines to fix are printed) · **2** could not judge (never counts as ready).

## "Ready" does not mean the review will pass
It finds files that do not parse, a few known bad patterns on changed lines, three places that must agree, and a commit that is not ready to be read. It does **not** find missing behaviour (a case nobody wrote, a guard that is not there, a wrong requirement), and most of our review findings are of that kind. The study of 75 real findings (24 Dec 2026) puts its pattern and contract rules at 16 of 75, about 21% (measured there with semgrep and hindsight; this gate's own versions of the rules have not been replayed). The early attack pass by a fresh agent and the gated review both stay. It is also **not proof of green**: that stays where it is today (`reviewable.sh`, the GitHub run or the Hugging Face suite).

## What it checks
| Check | Blocks when |
|---|---|
| The work copy | it is not on the commit (exit 2), has uncommitted files, or the commit is not a pushed branch tip |
| `syntax` | a changed `.py`, `.sh` or shell hook, `.yaml`, `.json`, `.jsonl`, `.js`, or agent card (needs name and description) does not parse; files with a python or shell shebang count |
| `heavy-lock` | a `pipeline/` or `scripts/` file starts ffmpeg, a browser, whisper or a job and never takes the heavy lock |
| `stages-untracked` | untracked files are listed or staged |
| `missing-input-passes` | a shell guard exits 0 when its input is missing |
| `worker-swallows`, `swallowed-error` | an error is dropped by a per-item worker, or by a broad `except` |
| `child-own-session` | a child is started in its own session |
| `shell-network-no-limit` | a network command in a shell file, `.agent-team.yaml` or a workflow has no `timeout N` |
| `hub-or-urlopen-no-limit` | `urlopen` or a Hugging Face library call has no time limit (not inside `bounded(...)`) |
| `exit-code-ignored`, `ignored-failure`, `set-e-skips` | a failure is never looked at |
| `limits-nest` | the setup line's own limits are not under the outer limit, or a job's limit is not under `ship.sh`'s wait |
| `rule-in-view` | a new rule id in `channel/RULES.md` is not in `channel/CURRENT_RULES.md` |
| `ship-path` (listed) | the branch changes a file that `ship.sh`, the hooks, CI or this gate's commands run or read: READ THESE |
| `bare-id` (listed) | a bare rule-like id in a test comment |
| commands (`checks:`) | `state.py check` or `rules.py check` fails: a generated file is stale |

Python and shell rules look at changed lines only (a hit anywhere in a changed statement counts). Files under `tests/` get the syntax check and `bare-id` only. Every changed file it did not judge is named (`NOT JUDGED:`), as are removed lines and deleted files. If nothing could be judged the answer is 2; a branch that only deletes files says so and can be ready.

**Not covered:** network calls other than `urlopen`, the Hugging Face library and the shell commands above (`requests`, `subprocess` running `gh` or `git`, sockets ...); Markdown, HTML, CSV and other kinds; heavy work started through a helper.

## The gate is main's, or it does not say ready
It answers 2 when it runs inside the work copy it judges, when its own two files (`scripts/prereview.py`, `ops/prereview.yaml`) are not origin/main's, or while main has no gate. There is no `--base`: the base is the merge base with origin/main. The two commands under `checks:` are run **from the branch's work copy**, so a branch can change what they answer: such files are in READ THESE.

## Accepting a finding
Commit `ops/prereview/<branch>.yaml`. The reviewer sees it in the diff and in the output; an entry with no written reason is refused.
```yaml
accept:
- {id: 1a2b3c4d5e, reason: "why this hit is right"}
```
An id holds the file, the line's text, and which of the identical lines it is out of how many. Adding a second identical line voids the acceptance; moving the line does not.

A new rule is a few lines in `scripts/prereview.py` plus its entry under `rules:` and a planted-input test. A new tool is one entry under `checks:`.

The JSON file the gate prints (`<git common dir>/ys_prereview/<sha>.json`) is for the reviewer's brief.

## Not built yet: changed-lines mutation (ship 2, report only, never an exit code)
A first version ran mutants on a Hugging Face job. On the branches tried it caught 2 of 14 and 0 of 14 review findings, and the early attack found these open problems (ids of that attack) to solve in the design:
- G2: most guard shapes were only listed, with no floor, so "0 caught" could still be ready.
- G3: a line starting with `print(` and the whole `__main__` block were skipped without saying so.
- G4: removed lines were never judged or named (named now, still not judged).
- G11: the deadline was not checked between tests, so a slow run lost every result.
- G12: a stale `.git/index.lock` spoiled a worker's later mutants.
- G19: a test that hashes the source, or notices the mutant commit, "kills" every mutant; timeouts counted as kills. A no-op control mutant is needed.
- G20: "not run" could be accepted away, with no floor on how many ran.
- G23: the last result marker in a job log wins, and it can be forged from inside the job.
- G24: a failing check's output could hide its own failure (closed for the listed commands).
- G27: a pure move is judged as all new lines.
- G28: a process with an emptied environment outlives its test run.
- Also G1: with `--again`, asking again relaunched and paid again (any job-based design must collect a finished run first).
