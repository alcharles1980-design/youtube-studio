Area: picture-cache

# Review of the redesign docs/redesign/picture-cache.md (code at c03f0935, local HEAD 14664eb8)

Reviewer: reviewer of rounds 4 and 5, 23 Dec 2026
Spec sha256: 73217c07e55be225e69bed884d2d295d7593f8d589667c224c698a8e04a6d05f
Redesign verdict: APPROVE
REAL findings: 0

I also wrote review 4, so this confirms my own findings; it is not a fresh reading. Nothing in the work copy was edited. All probes were local, with limits shortened to 3 s where a limit was tested.

**The cause is the right one.** Every REAL fault so far came from trusting something the cache does not control: an entry's file set, the library's exception classes, its time limits, and its threads ending. The new design removes the last three together. Hub code runs in a separate process, and the build only reads a pipe, waits against its own clock, then kills and reaps. Entries are still checked by exact file set, sha256 and image width. Building to this spec would have prevented P1, Q1, S1 and V1.

**Invariants against code and tests.**
1. File set, hashes and width: `valid`, `_sound`; covered by the damaged-entry and bad-image tests.
2. No Hub call in the build process, nothing left at exit: `Hub._job` kills and reaps in a `finally`. My round 4 probe (no hf_xet, silent on the file PUT) had still been running at 100 s; it now exits 0 at 4.8 s with the right files. The same holds with hf_xet for a stalled upload (4.8 s) and a stalled download (4.6 s). The test file now has the silent PUT.
3. Nothing more is asked after a failed call: the upload is skipped after a failed read, and the second stage is skipped with a message. The old clash between invariants 3 and 4 is gone: a proven-broken entry waits for a later build, which a test shows.
4. One total per build (`BUDGET_S`, 900 s): tested with a shortened total.
5. Any kind of fault: a non-`Exception` in lookup, download or upload no longer stops the build, and each is reported once. Tested, together with a killed Hub process at each stage. I also killed the real Hub process during a lookup: `HubProcessDied`, right files, 1.3 s.
6. A Hub process whose build was killed ends by its own alarm: tested.

Late data: the process is dead before the pull returns, so my late-writer probe left no temporary folder, and there is a test.

**The path that works.** The tests' successful transfers use a forked fake, so I ran the real client in the real child interpreter against a small working local Hub, without hf_xet. An upload, a full pull on an empty machine with nothing rebuilt, and the repair of an entry missing one file all gave the right files.

**Test run.** `tests/test_media_cache.py`: all good (1 min 36 s).

**Smaller points, none blocking.** (a) safe-but-noted: the test file has no successful transfer through the real child interpreter; /tmp/pcr4/ok.py can be adapted. If that path broke, builds would be slower, not wrong. (b) safe-but-noted: a rate-limit wait over 90 s still ends a pull; the spec says so.

**Not checked.** The real Hub, a successful hf_xet transfer through the new process, a full-size video, the full-length limits, and GitHub's run of this commit (not pushed yet).
