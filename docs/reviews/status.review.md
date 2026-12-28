Area: status

# Review of the redesign docs/redesign/status.md (code at 42181b59, ops/stall-monitor)

Reviewer: reader B of the stall monitor, rounds 2 to 3d, 24 Dec 2026
Spec sha256: f2c09506330d90d5f0de46d5ebd5859fda8dc8c27e7fe964017d318109682d7a
Redesign verdict: APPROVE
REAL findings: 0

I also wrote the earlier confirmations, so this confirms my own findings; it is not a fresh reading. I refused this page three times (bfb822f1, 9da0c02c, 4aa29396) because an invariant was false. All probes were local, in a scratch worktree with the tests' fakes.

**The cause is the right one.** The faults came from the monitor concluding too much from what it had not read in full: a command rebuilt from a check's name, a holder called dead from a half-read record, time limits that did not add up, and a wrapper whose own output could stop the command. The page removes those causes, not only the cases that were found.

**Invariants against the code**
1. Collect and launch lines: a printed command run through the real cloud_checks with a fake hub launched nothing (1de6c01e, before the off switch was added). An open one-job or sharded suite silences the launch line (4aa29396). The one exception, `check --github`, is named under "Not covered".
2. Budget: a hung local source and two silent remotes, limits scaled down, ended at 9.0 s of 9 s with the local stall printed (42181b59).
3. Unreadable is not green: GitHub, load, disk, process list and leases made unreadable one at a time gave exit 2 (bfb822f1).
4. New stalls: six kinds of damaged file, all red on the first run and green on the second (bfb822f1).
5. The wrapper: full disk, closed pipe, stdout closed, all three closed; the command finished with its own exit code (42181b59).
6. Locks: 27 heavy-lock records that must stay all stayed; 6 with a dead holder were freed. A live ship holder kept its turn in every state tried, also with the boot id unreadable (42181b59).
7. `--fix`: no post, launch, cancel, kill or cost row (42181b59).

**Tests.** Every test the page names exists; tests/test_stall.py passes on 42181b59. Of 14 lock-fix lines broken one at a time, 12 turned a test red.

**Smaller point, not blocking.** safe-but-noted: the pid type check in `holder_gone` has no test of its own; add pid `true` to the ship-lock test.

**Not checked.** The agents, step-file and paid-record part of the last delta (another reader has it), the real GitHub and Hugging Face services, the full test suite. If that reader finds a REAL fault that makes an invariant false, this approval should not be used.
