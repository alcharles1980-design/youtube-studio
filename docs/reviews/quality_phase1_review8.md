Area: ship-checks

# Quality system phase 1: fresh review 8 (confirmation of the R7-1 fix, ops/quality-system)
Reviewer: fresh-context sub-agent (review 8), 22 Dec 2026
Scope: `git diff 22fe946b..5e6c8b2a -- scripts/fix_rounds.py tests/test_fix_rounds.py docs/QUALITY_SYSTEM.md`, and all of `check()` and `record_review()`.

What was run:
- `python3 -m pytest -q tests/test_fix_rounds.py`: 11 passed (51 s).
- `python3 scripts/fix_rounds.py check --base origin/main`: "fix rounds: ok", exit 0.
- Fail-first: HEAD's tests were run with 22fe946b's fix_rounds.py in a `git archive` copy (/tmp/r8ff). Four tests fail, but three of them fail on string-anchor asserts (`SCRIPT.count(old) == 1`, the ast shape of LEGACY_BARE), not on behaviour. So the scenario was also run directly against the old script: `real_ids_name_their_report` fails at its behaviour assert ("a bare REAL id is refused: fix rounds: ok"). The old `unsaved_review_cannot_borrow_an_old_id` passes on the old script, which is expected because it covers R6-1.
- LEGACY_BARE: the nine pairs equal `git log --format='%H %(trailers:key=Fixes,valueonly,unfold)' origin/main..HEAD` exactly, as full shas, with matching ids. Each sha is an ancestor of HEAD and not of origin/main. 5e6c8b2a itself uses `quality_phase1_review7:R7-1`.
- The '#' ids of ce2901a6 (#3, #4, #5) and 3d965a11 (#2) are REAL numbered rows of docs/reviews/quality_phase1_review.md and still pass.
- Probes run in scratch repos through the test's own Repo harness on HEAD's script (/tmp/r8probe/p.py):
  - Refused, as they should be: an old saved REAL `N1` borrowed bare; `N#1`; `rev9:3`; a bare `3`; a saved report edited later (hash mismatch, and its ids drop out of the accepted set).
  - Passes, as it should: `rev9#3, rev9:R9-2`.
  - Freeze counting: `from_report` and `failed_rounds` are untouched, and three REAL saves followed by a patch still give FROZEN.

| # | Issue | File:line | Label | Fix |
|---|---|---|---|---|
| R8-1 | R7-1 is closed. Every accepted id now starts with a saved report's stem (`qualified` on all rows; `logged = noted`). Bare ids pass only for (full sha, id) in LEGACY_BARE, and that list matches the branch exactly. | scripts/fix_rounds.py:114-127, :215, :220, :230 | safe-but-noted | None. |
| R8-2 | The namespace is the report **stem**, and stems are not unique. Probe p1: a saved `rev9.txt` with a cosmetic `R9-1` (plus "REAL findings: 0") lets an unsaved `rev9.md` with REAL `R9-1` be named `Fixes: rev9:R9-1`, and check passes. Probe p2: when a new review is written under an already-saved name, `save` refuses loudly ("already holds another report"). If the fixer goes ahead anyway, `Fixes: rev9:R9-1` matches the OLD report's row and passes. Both need either a decoy saved on purpose or a reused report name plus a skipped or ignored save, so this is not accidental id reuse the way R7-1 was. | scripts/fix_rounds.py:116-117, :137-138 | safe-but-noted | In `record_review`, refuse a report whose stem matches an already saved report with a different name, or accept only `.md`. Add the reused-name limit to the Limits line at docs/QUALITY_SYSTEM.md:45. |
| R8-3 | R7-2 remnant: `qualified` keeps any id that starts with `<stem>#` bare, not only `<stem>#<digits>`. A saved `a.md` with the row cell `a#b:R1` mints `a#b:R1`, which is the qualified name of R1 in an unsaved `a#b.md` (probe p3, check passes). In the same way, a saved `a.md` with the row `b:R1` gives `a:b:R1`, which is R1 of an unsaved `a:b.md` (probe p4). Both need report names containing '#' or ':', and none exist. | scripts/fix_rounds.py:117 | safe-but-noted | `return i if i.startswith(stem + '#') and i[len(stem) + 1:].isdigit() else f'{stem}:{i}'`. Optionally refuse report names containing ':' or '#' in `record_review`. |
| R8-4 | `test_legacy_bare_list_is_closed` checks only the count (9) and the sha length (40). Swapping one entry for another (sha, id) still passes, so "the test pins that list" (I7, and the comment at :120) overstates it. R7-4 asked for an equality test. Mitigations: a commit cannot name its own sha, and the area freeze covers this file once frozen. | tests/test_fix_rounds.py (test_legacy_bare_list_is_closed); docs/QUALITY_SYSTEM.md:34 | safe-but-noted | Assert `got ==` the nine literal pairs. Better still, assert that it equals the bare `Fixes:` uses in `git log origin/main..HEAD` when that range exists. |
| R8-5 | Fail-first evidence for 5e6c8b2a is anchor-based. Against the parent script, the new and changed tests fail on `SCRIPT.count(...)` and AttributeError asserts before any behaviour is run, so failfirst.py would report "fails on parent" even if the fix did nothing. Checked by hand: the behaviour scenario fails on the parent. | tests/test_fix_rounds.py:161, :193, :205 | safe-but-noted | Run each scenario on the unmutated SCRIPT before the anchor asserts, or keep a behaviour-only test without anchors. |
| R8-6 | I6 is now stale and contradicts I7. It says "a bare id matches REAL logged ids only" and "the two earlier bare uses ... LEGACY_BARE". | docs/QUALITY_SYSTEM.md:33 | cosmetic | Mark I6 as replaced by I7, or reword it. |
| R8-7 | `record_review` prints the qualified REAL ids, then the "logged:" line shows them bare ("ids R9-1") when they are not numbered, which could be pasted by mistake. If so, check refuses it, so this fails safe. | scripts/fix_rounds.py:147, :149 | cosmetic | Print the qualified ids in the "logged:" line too. |

Verdict: PASS
Reviewed commit: 5e6c8b2ad82339e50d8ecbf78fbf5c5c60a64acd
REAL findings: 0
