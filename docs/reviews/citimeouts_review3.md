Area: ship-checks

# CI timeouts, review 3 (narrow): the Fixes/Area trailer split in scripts/fix_rounds.py

Reviewed commit: 992140e977512fd6d23bbd6a9ce1f90cfb5e4dda
Scope: fd255a52 (records only) and 992140e9 (`trailers()` splits on `[,\s]+`; tests/test_fix_rounds_trailers.py). Nothing was edited in /home/claude/ys-ci or /home/claude/ys-rules; the scratch work was done in /tmp clones.

## Findings

| # | Finding | Label |
|---|---|---|
| E1 | scripts/failfirst.py line 85 still reads the `Fixes:` trailer with a comma-only split. This is a second parser of the same trailer, and the change missed it. It does no harm: failfirst only tests whether the list is non-empty and puts the ids into its message. A space-separated trailer gives one long id there instead of eight, so only the text differs. If failfirst ever starts to use the ids for something, it will disagree with fix_rounds. | safe-but-noted |
| E2 | The wider split can only produce more tokens, and every token must be a qualified id from a saved, hash-matched report (or a LEGACY_BARE pair). Prose fails loud. Test: in a scratch commit, `Fixes: ruleskb_review1:T1 and ruleskb_review1:T9 partly` / `Area: ship checks` gave "Fixes: and", "Fixes: partly", "Area: ship" and "Area: checks" all refused, rc=1. There is one new way to pass: `Area: ship-checks review-gates` used to be refused as an unknown area and is now read as two known areas. That is the intended meaning, and the freeze test `a in said` gets stricter, not looser, with more tokens. | safe-but-noted |
| E3 | Nothing stops an id that contains a space in the future. `row_id`/`findings_of` would accept a first cell such as "R 1", and `record_review` copies a report file name with a space, such as "my review.md". `record_review` would then print a trailer that check can never accept, because the split breaks the id apart. This fails loud (ship refuses) rather than silently passing. None exists today: there are 0 ids or stems with a space or comma in the 13 reports in ys-ci or in ys-rules' reports, and none of the 9 area names has one. Checking for spaces in `record_review` would turn it into a clear refusal at save time. | safe-but-noted |
| E4 | Commit 570b4681 (22 Dec, "media_sync...", on origin/main 13a02d46, after fix_rounds.py existed) has `Fixes: v4pack_review-1`. No review on any branch logs it: there is no docs/reviews/v4pack*, and there is no row in ops/fix_rounds.csv. This existed before the change and parses the same under the old and new split (it has no whitespace). `check --base <root>` on this branch fails on it alone. Checks against `--base origin/main` never reach it. | safe-but-noted |
| E5 | The brief asked for `git archive HEAD` of ys-rules as the scratch copy. An archive has no git history, so `check` (rev-list, log trailers) cannot run there. I used a local `git clone` at ys-rules HEAD aa1f551e instead, which is the same test with history. | cosmetic |

REAL findings: 0

## Evidence

1. Prose and ids with spaces: see E2 and E3. I searched every `qualified()` / `row_id()` / `#<n>` id and every report stem in both repos for whitespace and commas and found none. LEGACY_BARE entries hold no spaces.
2. `Area:` trailers in history (`git log --all`, 157 refs): the only value is `ship-checks` (22 commits). None has a space.
3. `python3 scripts/fix_rounds.py check --base origin/main` in ys-ci: `fix rounds: ok`, rc=0.
   ys-rules scratch clone at aa1f551e, `check --base 13a02d460ade1485cc741afec082e9b98be25b1f`:
   - ys-rules' own fix_rounds.py (comma split): rc=1, b00dfef5 read as one unknown id.
   - ys-ci HEAD~1 fix_rounds.py: rc=1, the same.
   - ys-ci HEAD fix_rounds.py: `fix rounds: ok`, rc=0.
   ruleskb_review1 T1-T8 are REAL rows of docs/reviews/ruleskb_review1.md, logged in ops/fix_rounds.csv row 13 (review-gates, 8 REAL). The pass is legitimate.
4. Every `Fixes:` trailer on every branch (17 commits) parses the same under the old and new split, except b00dfef5. With the new split:
   - ys-ci's log accepts 15 of them, including the comma list in ce2901a6.
   - ys-rules' log accepts b00dfef5.
   - 570b4681 is accepted by neither (E4, existed before the change).
   origin/main 13a02d46 is an ancestor of HEAD. `check` from the root commit of HEAD's history flags only 570b4681.
5. tests/test_fix_rounds_trailers.py fails on the parent (AssertionError `['a:T1 a:T2', 'a:T3']`) and passes on HEAD.
6. Tests, each rc=0: tests/test_fix_rounds.py, tests/test_fix_rounds_trailers.py, tests/test_ci_timeouts.py, tests/test_ship_fast.py. `python3 scripts/handoff_check.py --before-push` printed HANDOFF-READY with rc=0.

Verdict: PASS
