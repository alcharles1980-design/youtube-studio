Area: ship-checks (ship faults and the merge command), second and last look at the fixes of R1 and N2, and the moved fetch stop
REAL findings: 0
Reviewed: 992fe440903242da19cf5fc7d4e51f3a10e8ea7b (change = 3c7f58a0..992fe440, scripts, .githooks and tests)

| id | label | what | proof |
|---|---|---|---|
| R1 | fixed | `merge_main.py` no longer leaves a half merge in silence, and its printed commands put the folder back. A signal waits for git's child, then undoes. A failed undo says "THE MERGE IS NOT UNDONE". After SIGKILL the next run says an earlier run was interrupted. | 310 interrupted runs on origin/ops/v5-scene-check plus main; table below |
| N2 | fixed | A bad `Fixes:` below a `---` line is refused at commit time. The hook now agrees with `git log` on every `---` form tried. | 5 message forms in a scratch repo; the bare id under `---` is refused, the full id is accepted |
| F1 | holds | The later stop for a failed fetch lets nothing through. Before it a new ship only takes its turn (given back) and rebuilds the generated pages; archiving is skipped. The base commit, review, main's state and the push all come after it. | fake gh and fake origin: exit 1, no call to GitHub, no push, lock released, finished session not archived |
| F2 | holds | There is no scratch exemption in the code. A scratch copy with no origin stops at the same line, so a real ship cannot use it to skip the fetch. | no origin; COLLECT, PREFLIGHT, FETCH_WHY and RESUME set from outside; SHIP_NET_SECONDS=0 and 0.0001: all stopped with exit 1 |
| F3 | holds | --resume offline still stops at once, before it takes a turn. With auto-merge on record it also asks GitHub to switch that off. Both preflights list the failed fetch. | same setup, four runs |
| S1 | safe-but-noted | The killed run's note (`.git/merge_main_running`) stays after a hand recovery. If the person then edits a tracked file before the next run, that run calls the edit "half a merge" and prints `git reset --hard HEAD`, which would drop it (tried with one new cost row). It takes a SIGKILL plus an edit before the rerun, and the text does say to save later edits first. Printing `rm -f` of the note among the commands closes it. | reproduced once on purpose |
| S2 | safe-but-noted | After a SIGKILL of the Python process alone, git's commit and its hooks can run on for a moment. Recovering before they end can need the commands twice. The text already says to check first that no other git is running. | 12 runs on purpose, each taken to the end: waited for, 6 of 6 needed one recovery; not waited for, 1 of 6 needed two; same final tree in all 12 |
| S3 | safe-but-noted | With `git commit -v` a bad `Fixes:` still passes the hook, because the diff below hides the trailer. ship.sh refuses it later, as on main today. | `Fixes: R1` through an editor with -v: accepted |
| S4 | cosmetic | A new ship that is offline can first make a local "prepare: rebuild generated pages" commit and then stop. Nothing is pushed. The conflict message in ship.sh names the hand merge again, not merge_main.sh. merge_main.py is no longer in ship's list of checks; it judges nothing. | run; diff |

## Interrupted runs (none silent)
| how | runs | stopped clean or undone | merge finished | left, and said so |
|---|---|---|---|---|
| SIGTERM to the command | 90 | 33 | 57 | 0 |
| Ctrl-C to the whole group | 60 | 58 | 0 | 2 |
| SIGTERM to the whole group | 60 | 58 | 0 | 2 |
| SIGKILL to the command, then a new run | 50 | 4 | 0 | 46 |
| SIGKILL to the whole group, then a new run | 50 | 2 | 0 | 48 |

- The printed commands were run in all 98 "left" cases and the next merge then went through in 90. The other 8 were all SIGKILL of Python alone at 0.9 to 1.2 s, recovered while git's own commit was still running (S2). Repeated at 0.9, 1.0 and 1.1 s, waiting first: one recovery was enough each time.
- Index lock held for 1 s and for good, and a refusing hook that edits sessions/costs.csv: each says NOT UNDONE; the printed commands bring the folder back and the next merge succeeds.

## Tests
In a scratch clone of this commit, one by one, all exit 0: test_ship_faults, test_merge_main, test_machinery_ship, test_ship_fast, test_ship_lock, test_ship_status, test_fix_rounds, test_fix_rounds_trailers, test_failfirst, test_append_only, test_agents_merge_lease, test_c9_clean_tree. tests/test_c9_clean_tree.py is identical to main's.

## Not reached
The full suite, and any real GitHub or cloud run. The 120 s limit on one git command was read, not run.
HEAD carries a skip-CI mark, so one more commit without it is needed before the ship. The uncommitted rows in sessions/costs.csv were there before this look.

Verdict: PASS
