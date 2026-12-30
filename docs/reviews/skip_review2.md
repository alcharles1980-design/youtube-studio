Reviewed: 12ac99e99a082b740677ffd7a82b6823c4ec0afb
Verdict: PASS
REAL findings: 0

Fresh code review of ops/skip-truth against dfdf27ce. Area: review-gates.

| # | Label | Where | Finding |
|---|---|---|---|
| finding-1 | safe-but-noted | scripts/precheck.py, stamp_ok; scripts/review.py, precheck_gate | An older PASS stamp still wins over a newer FAIL of the same version. |
| finding-2 | safe-but-noted | scripts/precheck.py, main | The version hash is taken after the checks end, not before they start. |
| finding-3 | cosmetic | scripts/precheck.py, describe | A result file that is valid JSON but lacks a field stops the launch with a KeyError. |
| finding-4 | cosmetic | scripts/ship.sh, usage text | The --preflight-fast line names channel/ and evals/ only, not learning/PROBLEMS.md, learning/LOOP.md and AGENTS.md. |
| finding-5 | cosmetic | scripts/precheck.py, review.py, tests | They cite P118, which has no row in learning/PROBLEMS.md on this branch. |

## finding-1
Run in a scratch repo: a PASS stamp of this version (hand-written) plus a newer real FAIL. A launch with --skip-precheck printed "precheck script PASS at <old commit> (<old time>)"; the FAIL and the reason were not shown. The line is true of the older run and carries its time, and this is older behaviour (skip_review1, finding 4), so not REAL. But "always prints the last result" does not hold here. It needs two runs of one version with different results, such as after a tool change. Suggested fix: a FAIL removes that stage's stamp, or stamp_ok reads last_result.

## finding-2
Read, not run. A commit to the video during the check would file the result under the new version. The PASS stamp already worked this way before this change. Take the hash before and after, and keep nothing if they differ.

## finding-3
Run: removing "fails" gave exit 1 with a traceback. No row can be written at that point, so it fails safe. Broken JSON is handled ("none on record").

## Is the stored result the true one (run in a scratch repo)
- No precheck: "NOT A PASS: none on record for this version".
- FAIL: "NOT A PASS: script FAIL, 1 FAIL of 6 checks at <commit> (<time>)", as the precheck itself had printed.
- Older version: after a new commit the old result is not used ("none on record").
- Dirty tree: a precheck there kept no result; the launch shows the committed version's result, then stops on the uncommitted files.
- Later stage: the stage is named ("pictures FAIL ..."). By reading, an earlier stage than the review needs is ignored.
- Other draft: --draft is only a label; the result is matched to the folder's committed content.
- PASS on the skip path: only when the newest result of this version is a PASS. No wrong PASS was found there.

## Nothing else changed
- When a skip is allowed: still 15+ characters and no leading dash (both refusals run). No wording is refused.
- Round counts: one row per launch, rounds 1 then 2, also after a hostile reason.
- CSV: a reason with a comma, quotes, LF, CRLF and an accent came back exact as one row; the next launch worked. The row then spans several lines in the file, which csv readers handle.
- Readers: "repeat-of" in a note is acted on by learn.py only for rows found by Albert. No reader parses the "precheck:" text. evals/gate_log.csv is unchanged on this branch.
- test_append_only, test_review_flow, test_launch_rounds_guard and test_learn_flow pass.

## Page tests
- About 22 s together here (one_record 14 s, rules_view 8 s, the other three under 1 s each). All pass.
- The trigger covers every page test_problem_register reads.
- A failure is a real failure of a repo test. The one way to block wrongly is the 90 s limit per test on a very loaded machine (not seen).
- With no merge base they are silently not run (read, not run).

## Fail-first
With main's precheck.py, review.py and ship.sh, test_speedup_precheck fails and test_ship_fast fails on its three new cases. On this commit both pass.

Limits: test_ship_fast ran with SHIP_FAKE_FREE_GB=50, as disk sat near the 6 GB floor. test_review_1217_loop passes too. The whole suite was not run. The work copy was only read.
