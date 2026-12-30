Reviewed: 9d3572d4a055c46790e29ad5c00bd241ea7a93e5
Verdict: PASS
REAL findings: 0

Area: review-learning. Base: origin/main a72ace38. Second review; own clone, no network.

| ID | Label | Where | Finding and proof |
|---|---|---|---|
| finding-1 | safe-but-noted | claims_sweep.py `MONEY` | The filings' way of writing a loss, `$(657) million`, is not read as money: `money('$(657) million')` is empty. So SpaceX v7's sound card "-$657M" gets "no row holds it" although c27's quote holds it (f93aa4a7 did not flag it). It is the one card line in SpaceX's 6, counted there honestly as noise. Errs towards a line to read, never silence, and closes no gate. Eight SpaceX rows use the form, so allow the brackets in `MONEY` at the next change. |
| finding-2 | safe-but-noted | claims_sweep.py `card_figures` | Other over-flags of the stricter match: "$1.2-$1.5 BILLION" reads the first figure as 1.2 dollars; "$900K" as 900 dollars; a value of 8060 with unit "USD million" is taken as 8,060 dollars (no ledger measured has such a unit). All warn, none hides a fault. |
| finding-3 | safe-but-noted | claims_sweep.py `card_figures` | `fact` counts as proof, though it is our own paraphrase as `says` is. The docstring and research file say so plainly, so nothing is hidden; a wrong figure in `fact` would pass here. The fact review reads the source. |
| finding-4 | safe-but-noted | tests/test_claims_sweep.py | Missing tests only; the code answers right. Three changes survive: `says` put back into the money loop (the test's `says` has no "$" or "dollars", so it cannot see it), the dollar-unit condition on `value` (test compares 19 percent with 19 billion, unequal anyway), and the 3% cap on rounding. |

## The four earlier REALs: each reproduced on f93aa4a7, gone on 9d3572d4
| Earlier | f93aa4a7 | 9d3572d4 |
|---|---|---|
| finding-1, nothing read | empty script, no ledger, the archived interest-rates Short: "0 of ..." exit 0 | "NOT READ: <reason>", exit 2; also bare list, no rows, broken YAML, no row matching |
| finding-2, company name | "Anthropic's suppliers" flagged, "Acme's suppliers" not | both flagged, straight or curly apostrophe; no company word in either file's code |
| finding-3, "may" | "may bring in 25 percent", "that may hurt": no flag | both PERIOD; "In May ..." still counts as a time |
| finding-4, loose money | "$19 BILLION" held by "November 19"; "$582 BILLION" held by `says` | both flagged; invented "$N BILLION" cards flagged on draft 3's ledger: 62 of 1..100 and 900 of 1..999 (were 15 and 430) |

card_sweep.py: "may"/"march", whole-word quotes, and no rows or no pictures (exit 2) are fixed too. Its findings on Anthropic drafts 3, 6, 9, the current Anthropic plan and SpaceX v7 are unchanged; only the new "read N" line is added.

## Checked and sound
- Numbers re-run (script and ledger at c8be95e3, 203aa0ba, d493efc4; SpaceX v7 at its branch head): 12+2 = 14 of 188; 12+1 = 13 of 202; 8+1 = 9 of 203; 5+1 = 6 of 194. All match the research file. The spoken flags are the same as before the fix; only card lines were added.
- Row matching, old against new, on drafts 3 and 9, SpaceX v7 and Nvidia: one link lost (draft 3, "About half of it" inside "half of its", a false match), seven gained.
- Exit 2: no script, gate, hook or workflow calls either sweep; only cards, prompts and docs name them, as advice. An Anthropic or SpaceX run exits 0.
- Tests: both new test files fail on f93aa4a7's code; `failfirst.py --base a72ace38` ok (1 fix commit). 10 of 14 mutations tried are killed; three survivors are finding-4, the fourth (dropping the "no spoken sentence" stop) is harmless: the next stop still exits 2.
- `python3 tests/check_repo.py --no-tests`: all good (87 s). test_machinery_deps, test_claims_sweep, test_card_sweep pass.

Not run: the full test suite. Research grade: C (promising), tuned on the drafts it was measured on; the next video's result would move it up.
