# Quality system: rules that stop error loops (spec, 21 Dec 2026)

Albert, 21 Dec 2026: "we need to set up rules, systems and checks to ensure this doesnt happen" (22:05 ET); "world class automated content production system" (22:12); "we need our new improved and efficient world class systems in place first before making any more video versions" (22:41).
**Gate: no new video version (SpaceX v5 or any other) until the master plan phases are done. A repair of v4 is allowed.**

Columns: invariant = what must always hold; fails safe = what happens when the guard cannot decide. **Built** = enforced by code today; **Planned** = a rule only, nothing enforces it yet.

| Rule | Invariant | Enforced by | Fails safe | State |
|---|---|---|---|---|
| Q1 spec before code | a risky area has written invariants before it changes | spec check in ship (risk paths need a reviewed spec) | no spec: refuse | Planned |
| Q2 invariant tests, hostile fakes | each invariant holds under lost replies, 404s, crashes, repeats | state-machine tests; fake pinned to real responses | unpinned fake: fail | Planned |
| Q3 fail first | a fix's test fails without the fix and passes with it | `scripts/failfirst.py` in `ship.sh` fast checks (commit trailer `Fixes: <id>`) | no test, timeout, signal, worktree error: refuse | Built |
| Q4 two rounds, then redesign | no third patch round on an area without a reviewed redesign | `scripts/fix_rounds.py` in `ship.sh` fast checks; `ops/fix_areas.yaml`, `ops/fix_rounds.csv` | unreadable log or areas, removed log row, unlogged finding, unknown area: refuse; only that area freezes | Built |
| Q5 mutate every guard | breaking a guard turns a test red | mutation checks inside each new guard's test; a full runner | survivor: fail | Planned (done per test for Q3, Q4, Q12, Q13) |
| Q6 guard the guards | no check is loosened unseen | `ship.sh` changed-checks list | changed: needs a reason | Planned (today: 3 files and the test command only) |
| Q7 a rule is real only if wired | every "Auto" rule has a caller | wiring check | no caller: relabel Manual | Planned |
| Q8 run the real thing | pipeline changes film real frames | smoke list keyed by path | cannot film: fail | Planned |
| Q9 small changes | one area per branch | size check | over limit: split reason | Planned |
| Q10 risky paths behind a switch | off by default, local fallback | spec lists the flag | switch unset: off | Planned (cloud path already does) |
| Q11 money is idempotent | one launch site, record before launch | invariant test and lint | lost reply: stop for a person | Planned (cloud path branch) |
| Q12 one heavy job, disk floor, temp cap | two heavy jobs never overlap; disk never fills | `pipeline/render/engine/heavylock.py` in render_video, chunks, shoot, voice assemble, final_check, text_fit, pictures_pack, full test_cloud_states, failfirst (slow fix tests only), every HF `run_job` file; `scripts/tempcap.py` in check_repo | lock record unreadable or disk under 6 GB: refuse; over cap or processes left behind: test stopped and failed | Built |
| Q13 no claim without evidence | a progress line names file, time and value | `scripts/status_now.py` is the only source; `scripts/evidence_lint.py` in `ship.sh` and tests | unreadable: "unknown"; claim without evidence: fail | Built |
| Q14 back up on creation | an asset counts only when the remote lists its hash | media_sync verify | listing unreadable: no delete | Planned |
| Q15 stale on content change only | reviews rerun exactly when content changed | `seen.py` keys | unknown: stale | Planned |
| Q16 stop the line | red main, spend mismatch, lost asset, false status stop that area | `ops/andon.yaml`; engine and ship refuse | only a passing named test closes | Planned |
| Q17 blameless postmortem | a repeated class gets a check | postmortem check | missing: Urgent | Planned |
| Q18 quality budget | two escaped REALs in a week: fixes only | counter from gate log | unknown: count it | Planned |
| Q19 review order | scripts first, then one reviewer | `review.py launch` precheck | red precheck: no launch | Planned (precheck exists for some kinds) |

## Definitions for the four built now (invariants)
- **Q4** I1: a **failed fix round** is a review that still finds a REAL problem in an area after an earlier REAL one since the last thaw. So the first finding is not a failed round; the third REAL review of an area freezes it (the research text's "a second review" counts only the reviews after the first fix; this spec is the rule). I2: frozen area = no commit on the branch may touch its paths or carry `Area: <it>` (the redesign documents excepted), and its paths may not be narrowed. I3: only two things thaw it: new words of Albert's that say thaw and name the area, not already written in the records (`approve.py record --thaw <area>`, then `fix_rounds.py thaw`), or `fix_rounds.py redesign` with `docs/redesign/<area>.md` and an `<area>.review.md` (`Reviewer:`, that spec's `Spec sha256:`, `Redesign verdict: APPROVE`, `REAL findings: 0`) saved with `review.py save code`. I4: review rows are written only by `review.py save code`, each matching a report kept in `docs/reviews/`; no row is removed or changed.
- **Review budget** (Albert, 21 Dec 22:03: "3 rounds, then me") is separate: it bounds reviews of one piece of work and is not the redesign rule.
- **Q3** I1: each commit with `Fixes:` adds or changes a `tests/test_*.py` or `tests/test_*.sh`. I2: with that commit's test files on its parent's code at least one of them fails. I3: all of them pass on the commit and on HEAD.
- **Q12** I1: one holder per machine (`/tmp/ys-heavy.lock`; its pid, boot id and process start time). I2: a record from another boot, a dead or reused pid is stale and cleared, unless a process started under that holder still runs (when the holder named its one child, as failfirst does, only that child counts). A check the lock or the disk floor refused says 'not run' (pace_check and opening_check: exit 3, and every caller of them), never pass, warn or fail. I3: the holder's own child processes pass. I4: a second job refuses, or waits `YS_HEAVY_WAIT` seconds. I5: 6 GB free is the floor, checked when a job starts; what the holder starts itself only meets a hard floor of 1.5 GB (not run, exit 3). I6: each test file runs in its own temp folder, capped (default 1500 MB; `tests/temp_caps.txt`), removed afterwards. I7: light checks never wait for the lock: `check_repo` (the pre-push hook and ship) takes none; if a render holds it, `test_cloud_states.py` runs only its quick set there and says so loudly; `failfirst.py` takes it only when a fix's test is listed in `tests/slow_tests.txt`. I8: a test that leaves processes running fails and they are stopped.
- **Q13** I1: every line `status_now.py` prints ends `evidence: <source> @ <time> = <value>`. I2: in status files and templates a live-progress claim without that form fails; older lines are frozen in `tests/evidence_baseline.txt`.

## Record ids across parallel branches (`scripts/ids.py`)
Rule, PILOT_LESSONS and INBOX numbers are claimed in one shared git ref, `refs/ids/claims`, updated by compare-and-swap, so two branches cannot take the same number; `ids.py check` fails a branch that adds an unclaimed or someone else's number, and `ship.sh` pushes the claims. Chosen over renumbering at merge because the record pages are append-only and code cites the ids, so renumbering would rewrite records. A claim made offline is only safe on this machine until it is pushed.

## Limits
A fix commit without the `Fixes:` trailer is not tested fail-first, and a review nobody saves with `review.py save code` is not counted: saving is forced only through `Fixes:` ids. The tools cannot tell a fresh reviewer's report from one the builder wrote, or Albert's words typed into a source file by an agent; both are committed where he and a reviewer can read them. Content reviews are not in this log: `evals/gate_log.csv` and the round budget cover them. Claude hooks are not relied on; `ship.sh` is the gate, and it is a convention GitHub cannot enforce here.
