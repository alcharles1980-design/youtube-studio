# Review 2 of the picture self-check by machine (screen_selfcheck.py)

Area: pictures
Reviewer: reviewer-selfcheck-2 (fresh context)
Reviewed: branch ops/picture-selfcheck, commit 129082a4c3551a6a3375ea6dd3f10a0da6a33871 (main 4f69abda merged in). Read and run in clones under /tmp; the worktree and the film worktrees were not changed.

| id | Label | Where | Finding | Fix |
|---|---|---|---|---|
| second-1 | REAL | scripts/precheck.py line 320, `checks`: `import screen_selfcheck as selfcheck_rules` | `precheck.py --stage pictures` and `--stage render` crash for every video, old and new: `ModuleNotFoundError: No module named 'screen_selfcheck'`. precheck.py never puts pipeline/qa on the path before this line (the other imports from that folder do it just above themselves). No table and no stamp are made, so `review.py launch` refuses every review that needs a pictures or render stamp. Main at 4f69abda prints its table on the same video. The fault was already in 7c7728cd; review 1 did not see it. The tests stay green because the test file puts pipeline/qa on the path itself before it imports precheck. | `if str(QA) not in sys.path: sys.path.insert(0, str(QA))` before the import (as line 242 does). Test by running the command in its own process with PYTHONPATH unset, on an old and a new video, and look for the PRECHECK table. |
| second-2 | safe-but-noted | screen_selfcheck.py `contradiction`; tests, the third case of `WRONG` | One of the three true catches became a WARN on the real film. At Credo 5a15d78c and 538daaf8, po6 "Credo release, 31 Dec 2026" (no such release) now reads "not matched to a row of claims.yaml ... read it"; review 1 recorded it as a FAIL. The test holds it as a FAIL only because its ledger has an extra press release of 1 Sep 2026 that the real screen does not use. It is still printed, never silent, so not REAL. | Either FAIL when the publisher's only row with that date is a list or web page, or move the case to the WARNs with the real three rows. Correct the test's comment ("the true catches of the reviews"). |
| second-3 | safe-but-noted | `items_of`, `source_lines` | An item that starts with a stop word and names no known kind is skipped without a word: "transcript of the USC speech, 13 May 2016" with the year changed to 2015 gives no line at all (Oracle q3, q6, h3, h4), although the docstring promises a WARN for an item it cannot match. | WARN for a skipped item that has a date. |
| second-4 | safe-but-noted | `mirrored`, called by the self-check | Still open from review 1 (check-5): pictures not on the disk are dropped without a word when the self-check is run alone. In precheck the near_copy row fails for them. | One "not measured: n pictures not on this disk" line. |
| second-5 | cosmetic | `run`, no opencv | The self-check says "could not be checked: ModuleNotFoundError: No module named cv2"; near_copy names the package to install. | Use near_copy's sentence in both. |

REAL findings: 1

## Evidence

**second-1, by running it.** PYTHONPATH empty, clone at the commit:

- `python3 scripts/precheck.py content/2026-12-17-spacex-filings-story --stage pictures`: traceback, `checks`, line 320, ModuleNotFoundError. The same with `--stage render`, and with the Credo film (pictures and render) and the Anthropic film (pictures). `--stage script` works (9 checks).
- Same command, same SpaceX video, main 4f69abda: table printed, "10 FAIL of 31 checks". At 7c7728cd: the same crash.
- With PYTHONPATH=pipeline/qa set by hand, the branch prints its table: SpaceX "10 FAIL of 32 checks" with screen_selfcheck SKIP. So the missing path is the only cause.

**1. The three REAL of review 1.**

- check-1, wrong source-line FAILs: gone. The Anthropic film gives 0 source-line FAILs (12 WARN); the nine lines are WARN or silent. "Nvidia Q3 call" passes its test.
- check-2, mirrored pair in a pinned opening: gone at the cause. On the real Marvell data I replaced hook picture mv_p00_02 by mv_p00_01 flipped. With the pin gate forced open (my copy has no usable pin: it refuses for want of Albert's recorded yes): NOTE in the self-check and in near_copy.run. One hook picture and one body picture (mv_p04_01): FAIL in both. With no pin: FAIL in both.
- check-3, exceptions: gone. An exception for mv_p00_01 + mv_p04_01 gives a WARN in both checks; the same first picture with another partner (mv_p01_31) is a FAIL again. Changed text, short reason, '-' and "not measured" are refused (tests, and the broken guards below).

**2. False alarms.** Newest data with the newest pictures pack:

- Marvell, pack d8dc2e2a: 0 FAIL, 29 WARN. Credo, pack 4f257b62: 0 FAIL, 7 WARN. Oracle, pack 76f49d64: 0 FAIL, 19 WARN. 23 to 25 s each.
- Anthropic (no pictures pack): 6 FAIL, all right: 3 "not measured", and 3 own-words at c5b.9 (our sums highlighted on a card drawn as a document).
- Source lines, highlights and cards over the commits that changed the plan or the ledger (281 commits on five branches; three Marvell plans did not load): every source-line FAIL is a mismatch between the line and the rows of its screen. I opened the two new Marvell ones: c3db names the 10-K of 28 Mar 2019 while the screen uses the 10-K filed 10 Mar 2022; pr1 names a 10-Q while the row is the results release. The film has since changed both lines. Six Credo ones call a press release a Form 8-K; the film changed those too. Two Oracle own-words FAILs in that sweep come from my sweep having no saved source files; on the film itself they are WARN.
- Reworded lines (date left out, month only, long month, "earnings call", "earnings release", "Q3 call", "Inc.") on all four films, about 1,000 changed items: 0 FAIL.

True catches: Broadcom's call named as Credo's (c5d, c5e) FAIL; Barclays 10 Dec 2025 for 11 Dec 2024 (c2j) FAIL; the release that does not exist (po6) WARN only (second-2). Putting the year one back on every dated item: FAIL for 126 of 173 on Marvell, 151 of 154 on Credo, 29 of 56 on Oracle, 41 of 80 on Anthropic; nearly all the rest WARN.

**3. Combined code.** test_opening_pin 54 passed, test_scene_page_hook, test_scene_limits (67), test_scene_check, test_scene_events, test_v5_scene_tools, test_r19_near_copy, test_speedup_precheck, test_precheck_placeholders and test_machinery_deps all good; test_screen_selfcheck 19 passed. None of them runs the pictures stage as a command, so none sees second-1.

**4. Precheck**, with the path set by hand, because as shipped it crashes (second-1): Credo with no current pack gives FAIL with "not measured: no built page" for short-label, number-voice and edge, listed under the table; SpaceX is SKIP ("scene films dated 30 Dec 2026 or later only"). Without opencv (self-check and near_copy run directly): FAIL in both, never a pass. The Anthropic precheck did not finish in my 280 s limit; its self-check run alone is above.

**5. Guards broken, one at a time:** another company's document, another date, another kind, the pinned NOTE, "both must be in the opening", the exception's text, '-' and "not measured" in exceptions, the approved-opening WARN, "a list of releases is not a release": nine of nine turn a test red.

Not checked: the full repo suite, a live GitHub or Hugging Face run, the real Marvell pin (forced open instead).

Verdict: FAIL
