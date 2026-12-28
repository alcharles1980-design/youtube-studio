Area: status
REAL findings: 0
Reviewed: commit 42181b59 against 4aa29396, ops/stall-monitor, round 3d (confirmation), 24 Dec 2026

Part B: the heavy lock, the ship lock and the redesign page only. By the reader of rounds 2 to 3c, so this confirms my own findings; it is not a fresh reading.

| id | label | kind | file:line | command and output |
|---|---|---|---|---|
| H3 | CLOSED | heavy lock, `--fix` | scripts/stall.py `heavy_record`, `check_heavy_lock` | 27 records that must be kept (my five; pid 0, true, -1, float; `child` as a string, 0, [], {}, one or three long; start Infinity or a list; cut off, empty, live from another boot) -> 27 of 27 KEPT, no `rm` printed. Boot id unreadable with a live holder -> KEPT.<br>Dead, reused pid, dead from another boot, child dead, child pid reused, child null -> 6 of 6 freed. |
| H4 | CLOSED | ship lock, `--fix` | scripts/stall.py `holder_gone`, `check_ship_queue` | Live holder with the boot id unreadable (also with phase pushed, 200 min old), pstart null / empty / a number, pid as text / null / true, boot null / empty / other, record cut off or a list -> KEPT and UNKNOWN each time; plain live -> KEPT, ok.<br>Dead, reused pid, dead from another boot, dead and pushed 200 min ago -> freed; dead and pushed just now -> kept for `--resume`. |
| T1 | safe-but-noted | two guards with no test of their own | scripts/stall.py `holder_gone` | 14 fix lines broken one at a time: 12 go red, 2 survive. (a) The pid type check: without it, pid `true` counts as gone and the turn would be freed. (b) The check that the record's boot is a filled-in text: without it a live holder is still kept, because its pid and start time still match. The code is right today. Add `('pid', True)` to `fix_keeps_a_ship_turn_unless_the_holder_is_seen_gone`. |

Redesign page docs/redesign/status.md at 42181b59 (spec sha256 f2c09506330d90d5f0de46d5ebd5859fda8dc8c27e7fe964017d318109682d7a, recomputed with spec-sha, same as the builder's): it holds. The approval is in /home/claude/stall_redesign_review.md.
- Invariant 6 is true now (H3, H4). The `check --github` limit is named under "Not covered", and the code does what that line says.
- Invariant 2 still holds: one hung local source and both remotes silent, limits scaled down -> 9.0 s of a 9 s budget, the good source's stall printed, three UNKNOWN, exit 1.
- Invariant 5 still holds: full disk, `| head -1`, stdout closed, all three closed -> the command's own exit 3 and the command finished, 4 of 4.
- Invariant 7 still holds: conflict, cancelled and queued runs, an old push, finished, overdue and damaged paid records with `--fix` -> 0 posts, 0 launches or cancels, the process alive, no cost row, the damaged record kept.
- Every test the page names exists. tests/test_stall.py on 42181b59: "stall test: all good".

NOT CHECKED: the rest of the delta (agents, step files, paid records), which the other reader has; the real machine state; the full test suite; invariants 1, 3 and 4 were not attacked again on this commit (their tests pass; I tried them in rounds 3 to 3c).

Verdict: PASS
