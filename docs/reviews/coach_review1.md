Area: coach's checks and lesson rows, with the parked tools
REAL findings: 1
Reviewed: 5f191b640c848bd57005e29140f307f087d87b1d (change = origin/main..5f191b64; up to 428b0cca as reviewed before)

| id | label | finding | proof |
|---|---|---|---|
| C1 | REAL | `contract_check.py --says` can never reach 0 FAIL on a video dated from 21 Dec 2026 whose rows have saved sources. `with_says` symlinks `research/` into the scratch folder. `quote_ground.saved_file` (line 73) resolves the link, finds the file outside the folder and returns None. So i079 (duplicates i083, i095, i113, i124) is closed on a tool that does not do its job for new videos. Copy `research/` instead of linking it, and test with a saved source: `test_contract_says.py` rows have no quote and no saved file. | SpaceX copied to `content/2026-12-29-zz`, `--says` given the ledger's own says: 3 FAIL without the flag, 17 with it. The extra 14 lines are 191 QUOTE-GROUND ("no saved copy on disk") and 191 EVIDENCE findings, all false. On the real SpaceX and NVIDIA folders the same findings show as WARN. |
| C2 | safe-but-noted | SOURCES-ROWS does not read ranges. NVIDIA's Sources uses "c34-c50"; a new video would FAIL for a spoken row inside a range. | Scratch: "c1-c3" with c2 spoken gives FAIL. NVIDIA itself passes (149 phrases). |
| C3 | safe-but-noted | `fact_diff.sources` cuts at "## Changes" first, so a script with Changes above Sources loses its Sources comparison. No video has that order. | Code reading; headings of all three scripts listed. |
| C4 | safe-but-noted | Own-style notes that show a rocket under another name ("steel spaceship", "missile") lose the no-windows, no-fins sentence. | SpaceX `image_notes.yaml` against the new pattern. |
| C5 | safe-but-noted | Two duplicates are not the same lesson. i195 (planned says forgotten) is not i079; an unbacked figure still fails CLAIMS. i605 (loudness flattened) is not i607 (echo and noise); `directed.py` already uses one fixed gain. | INBOX rows; `directed.py` header. |
| C6 | cosmetic | The brief tells every reviewer that earlier reviews are left out, but fact, pictures, opening and compliance copies keep `audits/`. | `clean_frozen` and `brief`. |

**Real videos, script stage:** Buffett, NVIDIA and SpaceX all give 0 FAIL. SpaceX gets 9 CLAIM-WORDS warnings, several of them noise, but warnings only. Its two SOURCES-ROWS warnings (c204, c205) are true.

**Reviewer inputs:** no prompt needs what was removed. The viewer copy keeps `claims.yaml` and `outline.md` for its R14 check.

**Lesson rows sampled (20):**
- Checks: i025, i027, i079, i102, i116, i204, i581, i602, i606, i611. I broke the code for i025, i027 and i116, and each test failed as claimed. The rest I checked by reading or running the named test; only i079 falls short (C1).
- Dropped: i074, i078, i096, i099, i123. No owner's rule or money, safety, rights or fact guard is lost. i074, his request, is now on the story-editor card. i078 and i096 asked to loosen guards.
- Duplicates: i083, i091, i195, i605, i638. See C5 for two of them.

**Tests:** 24 related test files pass, and the golden sets pass 232 of 232. `tests/check_repo.py` was NOT completed: I stopped it after over three minutes. My worktree is removed and your copy is unchanged.

Verdict: FIX FIRST
