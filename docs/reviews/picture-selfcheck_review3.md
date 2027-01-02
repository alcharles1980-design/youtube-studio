# Review 3 of the picture self-check by machine (screen_selfcheck.py)

Area: pictures
Reviewer: reviewer-selfcheck-3 (fresh context)
Reviewed: branch ops/picture-selfcheck, commit f0eb345adf588fcb98434d69abfd497489d1dfcc (main 4f69abda merged in). Read and run in clones under /tmp; the worktree and the film worktrees were not changed.

| id | Label | Where | Finding | Fix |
|---|---|---|---|---|
| third-1 | safe-but-noted | screen_selfcheck.py `contradiction` (the new "list of releases" line, and the `spare` line above it) | A line that honestly names the list fails as if it named a release. "Credo investor site, list of press releases, read 31 Dec 2026", on a screen whose only row is that list, now gives FAIL "no release of that date" (a WARN before this change). "Credo press releases page, read 31 Dec 2026" does the same. With a Credo results row also on the screen and not named in the line, both failed before this change too. Not REAL: no source line in 178 versions of the four films is worded so, the wording the film chose ("Credo investor site, read 31 Dec 2026") passes, and the exception file covers it. | Drop the kind "release" when the item itself says "list of ... releases" or "releases page"; add that line to the tests as not a FAIL. |
| third-2 | safe-but-noted | review 2: second-3, second-4, second-5 | Still open, as review 2 left them (an item skipped without a word, pictures not on the disk, the cv2 sentence). None blocks. | As review 2 says. |

REAL findings: 0

## Evidence

**1. second-1 is gone.** `python3 scripts/precheck.py content/<folder> --stage <stage>`, own process, PYTHONPATH unset. Nine runs, no traceback, a table every time:

| Video | script | pictures | render |
|---|---|---|---|
| SpaceX (17 Dec 2026, old) | PASS, 9 checks | 10 FAIL of 32, self-check SKIP | 10 FAIL of 32, SKIP |
| Credo | PASS, 9 checks | 8 FAIL of 32, self-check ran (38 s) | 8 FAIL of 32, ran |
| Marvell | PASS, 9 checks | 7 FAIL of 32, self-check ran (31 s) | 7 FAIL of 32, ran |

SpaceX has the same 10 FAIL that review 2 counted on main. In Credo and Marvell the self-check's 3 FAILs are "not measured: no built page", right for my copies: they had no pack, and when I added Marvell's the pack rule refused it because my clone has other commits. The packs were therefore read with --work, below.

**2. The change for second-2.**

- Credo at 597df441: po6 "Credo release, 31 Dec 2026" is a FAIL again and names row c238, the list of releases. The Broadcom call named as Credo's (c5d, c5e) and the Barclays date (c2j) still FAIL.
- Newest data with the newest pack: Marvell (d8dc2e2a) 0 FAIL, 29 WARN; Credo (73cb80ee) 0 FAIL, 7 WARN; Oracle (b2202126) 0 FAIL, 19 WARN. Anthropic, no pack: 6 FAIL, all right (3 "not measured"; 3 at c5b.9, where our own sums are highlighted on a document card). No source-line FAIL on any of the four.
- Old rule against new rule on all 178 versions of the plan and ledger of the four films: the only added finding is that po6 line, in 12 Credo versions.

**3. The rest of the change since 129082a4.** `video_hash` returns '' for a folder outside the repo, so no stamp is made for it; folders inside are unchanged. The new test runs the real command on an old and a new film at two stages. The release test now uses the three rows of the real screen, stricter than before. The stub in test_scene_advisory only gives the self-check its real last line; its asserts are unchanged. test_screen_selfcheck 20 passed; test_scene_advisory, test_speedup_precheck, test_precheck_placeholders, test_r19_near_copy and test_machinery_deps 33 passed.

**4. Guards broken, one at a time:** the path line in precheck.py, the "list of releases" line, the outside-the-repo line: three of three turn a test red.

Not checked: the full repo suite, a live GitHub or Hugging Face run, precheck with a pack it accepts.

Verdict: PASS
