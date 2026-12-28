Area: status
REAL findings: 1
Reviewed: ops/stall-monitor 1de6c01e (B5, B8, B12), f6c5ac96 (B9), bfb822f1 (docs/redesign/status.md; its code is the same as f6c5ac96), 24 Dec 2026, 03:35 to 03:58 ET. By the reader who wrote stall_review2_confirm.md, so this confirms my own findings; it is not a fresh reading. Probes ran in a scratch worktree with the tests' fakes.

| id | label | kind | file:line | command and output |
|---|---|---|---|---|
| B5 | CLOSED | at 9da0c02c (round 3b); was open at 1de6c01e: same hole, new spelling | scripts/step_beat.py:76 (`say`) | My old case is fixed: `>/dev/full`, `>/dev/full 2>&1`, `\| head -1`, a reader that exits at once, a read-only stdout -> rc 0, the command ended.<br>New: `step_beat.py run X -- CMD >&-` (stdout closed) -> `AttributeError: 'NoneType' object has no attribute 'flush'`, rc 1, command killed before its end; the same with all three closed. Unwrapped with `>&-`: rc 0, ended. Repeated on bfb822f1. |
| B8 | CLOSED | money | scripts/stall.py `collect_command` | 4 of 4 shards open -> `suite --commit <sha> --shards 4`. One missing, closed, without a job id, from another folder or another commit, 1of8 beside 4of4, plain `suite`, prereview, tail -> no command.<br>Printed command run through the real cloud_checks with a fake hub that counts launches: same code 0; code changed since the launch 0 ("REFUSED: run t1 is still open"). |
| B8a | safe-but-noted | an old report | scripts/stall.py `collect_command` | The promise holds when the line is printed, not for a copy pasted later: records closed AND the checkout changed since -> 1 launch asked. Closed only -> 0. |
| B9 | CLOSED | reader | scripts/state.py `stall_lines`, scripts/engine.py `board` | f6c5ac96, real state: `state.py show` and `engine.py board` both print "stall watch: no loop running (last report 272 min old). Start one: ...". Fresh fake report of 10 lines -> the NEW stall first, 3 more; 56 lines, so not cut at 60.<br>New spellings: a reader that raises -> "could not be read", show still works; the bundle does not hold the block; `board --check` stays current and no tracked file changes. |
| B9a | cosmetic | stale docs line | docs/STALLS.md:71 | Still says "`state.py show` and `engine.py board` do not print it yet"; since f6c5ac96 they do. |
| B12 | CLOSED | noise | scripts/stall.py `show`, `code` | 30 paid jobs, 6 conflicts and 1 hung step -> 9 lines, the step first, then one line per group with the count and the three oldest. `--new-since`: first run 1, second 0, one new paid job among 30 -> 1 and named. |
| B12a | safe-but-noted | a new stall not called new | scripts/stall.py:717 (`key_of_stall`) | A step `hung` already known in one worktree, then a step of the same name stalls in a second worktree -> no NEW, exit 0. It is still listed as STALLED. The key holds the name only. |
| B12b | safe-but-noted | a returning stall not called new | scripts/stall.py `save_keys` | Stall cleared for 2 runs and back while the hub stays unreadable -> not NEW (exit 2, still listed). The redesign page says keys are kept, so this is by design. |

Smallest patch
- B5: scripts/step_beat.py:76 `except (OSError, ValueError): pass` -> `except Exception: pass`. Tried in the scratch worktree: `>&-`, all three closed and `>/dev/full` -> rc 0, command ended. Add the `>&-` case to `test_step_beat_never_fails_its_command_over_its_own_output`.
- Optional: B12a, put the step file's path in the key; B8a, print "valid now: run check again before using an old copy"; B9a, drop the stale sentence.

Redesign page docs/redesign/status.md (spec sha256 7fb8749a4798dd1f67b2098d11228b1f47f2deb10098e07afefea0af5d80c1a1): NOT approved, no approval file written.
- What holds: it says what was redesigned, why patching was not enough, what is removed and what is not covered.
- Tried to break: 1 (collect command) holds when printed, see B8a. 3 holds: GitHub, load, disk, process list and leases made unreadable one at a time -> code 2 each, with `--new-within 20`. 4 holds: six kinds of damaged file -> first run red, second green.
- What is missing: invariant 5 ("a failure of step_beat's own output ... never changes the command's result") is false at this commit (B5).
- With the one-line B5 patch and its test in, the page's text can stay as it is. Worth one line under "Not covered": B8a and B12a.

Not checked: invariants 2, 6 and 7 were read, not attacked again; the full test file was not run on these commits; the code outside these four findings.

## Round 3b: 9da0c02c, 24 Dec 2026, 04:10 to 04:16 ET
The redesign paragraph above is about bfb822f1; the one below replaces it.

| id | label | kind | file:line | command and output |
|---|---|---|---|---|
| B5 (3b) | CLOSED | wrapper output | scripts/step_beat.py:76 | `>/dev/full`, `\| head -1`, `>&-`, `>&- 2>&-`, all three closed, `2>&-` with a command that ends in exit 3 -> rc 3 and the command ended, 6 of 6. |
| N2-1 | CLOSED | at 4aa29396 (round 3c); was open at 9da0c02c: launch line while a suite is open | scripts/stall.py `suite_instead`, `of_this` | An open one-job suite (`--shards 1`, item `<sha>:suite`) is not matched, only `suite-` is -> "if no suite runs for this commit yet (...), this LAUNCHES paid jobs: ... suite --commit <sha>". Two such records were open on this machine at 04:15. docs/STALLS.md promises the collect line instead.<br>Sharded suites are right: 4 of 4 open -> collect line; 1 of 4 open, or an unreadable record -> no launch line. |
| N2-2 | safe-but-noted | prefix match | same | Two commits sharing 12 characters: the launch line is silenced, so it fails safe on money (and the collect command would name the short id). A 6-character record also silences. 11 shared, 5 characters, empty, junk or UPPER case -> no match, launch line printed: the unsafe side, but cloud_checks always writes 12 lower-case characters. |
| N2-3 | safe-but-noted | records not looked at | same; `context` | `check --github` run on this machine has no `paid_dir`, so an open suite is not seen and the launch line is printed (with its "if no suite runs yet"). |
| H1 | CLOSED | at 4aa29396 (round 3c); was open at 9da0c02c: `rm` printed while the holder lives | scripts/stall.py:439 | Lock record of a LIVE pid, cut off or without its name -> `pgrep -af "render_video\|pictures_pack"; if nothing heavy runs: rm <lock>`. The pid is never looked at, and the pgrep misses most holders (chunks, shoot, prefilm, cloud_render, final_check, voice). Rare, since the lock is written whole. |
| H2 | safe-but-noted | an old copy of the `rm` | scripts/stall.py:447 | The bare `rm` has no second look: a new job that takes the lock after the report loses it if the line is run later. `--fix` looks again under the guard. Better to print `python3 scripts/stall.py check --fix`. |

When the heavy lock's `rm` is printed: dead pid; pid reused by another process; record from another boot; record that cannot be read (H1). Not printed: live holder; dead holder whose child still runs. One odd case: when this machine's boot id cannot be read, a live holder counts as stale (heavylock.py's own rule) and the `rm` is printed.

Smallest patches (both tried in the scratch worktree: the one-job suite then gives no launch line, and a damaged lock of a live pid gives no `rm`; the dead-pid and sharded cases are unchanged)
- N2-1: `check == 'suite' or check.startswith('suite-')` in `of_this`, plus a `--shards 1` case in the new test.
- H1: replace the text with `cat <lock>; ps -p <the pid in it>; the lock stays while that pid lives`, plus a test with a damaged record of a live pid.

Redesign page docs/redesign/status.md at 9da0c02c (spec sha256 6bdac4906c3e4afdb332be76ad986cbe8729920017171d93e1b72350ab96ef18): NOT approved, no approval file written.
- Invariant 5 is now true (B5 above). B8a and B12a are named under "Not covered".
- Invariant 6 is false: it says the heavy lock's `rm` is printed for a dead holder; it is also printed for a record that cannot be read, holder alive or not (H1).
- Its goal "without ever costing money" is not met by N2-1, and no invariant speaks of the queued-run launch line. Add one: "no launch line while any suite for that commit is open", with its test.

Not checked in 3b: the full test file on this commit; N2 against the real GitHub queue.

## Round 3c: 4aa29396 (fixes at 449121dc), 24 Dec 2026, 04:38 to 04:50 ET
The REAL count at the top is the state now: one row, H3. This section replaces the redesign paragraphs above.

| id | label | kind | file:line | command and output |
|---|---|---|---|---|
| N2 (3c) | CLOSED | launch line | scripts/stall.py `suite_instead` | Open one-job suite, one without a job id yet, 4 of 4 and 1 of 4 shards -> no launch line. No suite open, or only a `tests` job -> the line, saying it LAUNCHES. |
| H1 (3c) | CLOSED | printed `rm` | scripts/stall.py `check_heavy_lock` | 19 lock states (live, dead, reused pid, other boot, child alive, cut off, empty, wrong types, boot id unreadable) -> no `rm` in any. |
| H3 | REAL | `--fix` removes a lock it should keep | scripts/stall.py:437 and :446 | The record is only checked for having its four names, not for their types. LIVE pid with `start` null or a word -> "held by a dead process", `--fix` REMOVES it; pid null or a word -> the same. `heavylock.read()` calls these four unreadable and refuses every job. LIVE pid with `start` as text (readable to heavylock) -> also removed.<br>No writer in the repo makes such a record today, so it is rare; but it breaks the rule "never removed while its pid lives or its record cannot be read". |
| N2-3 (3c) | safe-but-noted | page wider than the code | scripts/stall.py `context`; docs/redesign/status.md invariant 1 | `check --github` does not read the paid records: with a suite open it still prints the launch line (with "if no suite runs for this commit yet"). The page says "No launch line while any suite for that commit is open" without this exception. |
| H4 | safe-but-noted | ship lock, the same odd case | scripts/stall.py `check_ship_queue`; scripts/agents.py `alive` | With the boot id unreadable at check time, a live ship holder counts as dead and `--fix` frees its turn. agents.py's own rule does the same; the heavy lock is now guarded against it, the ship lock is not. |

Smallest patch for H3 (tried in the scratch worktree: all five bad cases kept, dead and reused pids still freed, the three heavy-lock tests pass)
- One reader for both places: `def parse(t): r = json.loads(t); return dict(r, pid=int(r['pid']), start=int(r['start']), boot=str(r['boot']), name=str(r['name']))`.
- Line 437: `try: rec = parse(t)`. Line 446: `try: cur = parse(lock.read_text())`, `except (OSError, ValueError, KeyError, TypeError): cur = None`.
- Test: a live pid with `start` null, and a pid that is a word -> `collect(fix=True)` keeps the file.

Redesign page docs/redesign/status.md at 4aa29396 (spec sha256 a70d7c5dec8ba2de6f5be1e37fe72baf706ef6e06e5055f4823de2e84da11f34, checked with spec-sha): NOT approved, no approval file written.
- Newly tried: invariant 2 holds (one hung local source and both remotes silent, limits scaled down: 9.0 s of a 9 s budget, the good source's stall printed, the other three UNKNOWN, exit 1). Invariant 7 holds (conflict, cancelled run, queued run, old push, finished and overdue paid jobs with `--fix`: 0 posts, 0 launches or cancels, the process alive, no cost row).
- Invariant 6 is false in one place: "`--fix` frees a dead holder's ... heavy lock" also frees a live one's (H3). With the patch it is true.
- Add one line under "Not covered": `check --github` does not see the paid records (N2-3).

Test file on 4aa29396, unpatched: "stall test: all good". Not checked: the merge of main itself, the other reviewer's S3 findings.

Verdict: FAIL
