Area: coach's checks and lesson rows, with the parked tools
REAL findings: 1
Reviewed: ef53a143ba2c0cd4d7c4a83fcda8ca562f49364c (change = origin/main..ef53a143; up to 428b0cca as reviewed before)

| id | label | finding | proof |
|---|---|---|---|
| D1 | REAL | The C2 fix reads a subtraction as a range. Own sums in Sources are printed "(ours: c71 - c76, = ...)", so that line now counts as naming c72 to c75, and a missing row passes. The version before caught it. My C2 note prompted this; the spaces around the hyphen are the fault. Allow a hyphen range only without spaces ("c34-c50") and keep "c1 to c3". Add a test with "ours: c1 - c3". | SpaceX as a new video, with c72 taken off the Sources line "Most of what it is building is for AI": 5f191b64 gives FAIL "does not name its row c72"; ef53a143 says nothing. With the tighter pattern the FAIL returns and `test_contract_says.py` still passes. |
| D2 | safe-but-noted | P102 is marked DONE, but only the plain "NO CREDIT" message on a refused launch is built. The row's own remedy, a probe before a gate or render and an early request to top up, is not. | `paidjob.py` line 96; P102 text. |
| C3 | safe-but-noted | `fact_diff.sources` returns nothing when Changes stands above Sources. No video has that order. | As before. |
| C4 | safe-but-noted | Notes that show a rocket under another name lose the no-windows, no-fins sentence. | As before. |

**Earlier findings**
- C1 fixed. SpaceX as a new video gives 3 FAIL with and without `--says` (it was 3 and 17). NVIDIA gives 8 and 8. The false "no saved copy" findings are gone, and the new test covers it.
- C2: real ranges now work, including "c01-c03" and the long dash, but see D1.
- C5 fixed: i195 and i605 are open again, due 8 January.
- C6 fixed: the brief names earlier reviews as left out only for cold and viewer.
- P104 done: the pair warning is built and its test passes.

**Real videos, script stage:** Buffett, NVIDIA and SpaceX all give 0 FAIL. SpaceX's two SOURCES-ROWS warnings (c204, c205) are true.

**Tests:** the nine related test files I ran pass. I did not run `tests/check_repo.py` to the end in either round. My worktree is removed; your copy is unchanged.

Verdict: FIX FIRST
