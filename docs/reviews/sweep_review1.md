Reviewed: f93aa4a7b763e8060b5b3d1d731941b591103721
Verdict: FIX FIRST
REAL findings: 4

| ID | Label | Where | Finding and proof |
|---|---|---|---|
| finding-1 | REAL | pipeline/qa/claims_sweep.py `report`, `__main__` | It reads nothing and says nothing is wrong. An empty script.md, a script whose paragraphs have no `[note]`, and the repo's own Short `content/_archive/2026-12-11-interest-rates-short` each print "0 of 0 spoken sentences and 0 other line(s) to read", exit 0. With no claims.yaml, or a ledger that is a bare list, "It has seven of its own suppliers." prints "0 of 1 ... to read", exit 0: LABEL, PERIOD and CUT are off and nobody is told. Fix: exit 2 with a plain line when no spoken sentence was read or when the ledger is absent or has no rows; malformed YAML is a raw traceback (exit 1), give it the same line. Add a test for each. |
| finding-2 | REAL | claims_sweep.py line 34 `LABEL` | A company name is in the rule: `Anthropic's`. "It came from Anthropic's suppliers." is flagged, "It came from Acme's suppliers." is not (same row). The next video loses this case, and the measured result is helped by it. Fix: any possessive (`[\w.&-]+'s`), then re-measure. |
| finding-3 | REAL | claims_sweep.py line 29 `WHEN` | Months are matched with re.I, so the verb "may" (and "march") counts as a time. "Five customers bring in 25 percent of sales." gets PERIOD; "Five customers may bring in 25 percent of sales." and "... of sales, and that may hurt." get nothing, same nine-months row. The missing period is the document's main fault kind. Fix: match month names case-sensitively (`(?-i:...)`); test it. |
| finding-4 | REAL | claims_sweep.py `card_figures` | "No row holds it" is far looser than stated. (a) The digits are searched in all quotes without unit: `CARD: $19 BILLION RAISED` passes on a quote "began trading on November 19, 2026". (b) `says` (our own words) is searched too, though the docstring says "value or quote": `$582 BILLION` passes when only `says` has 582. (c) 6% tolerance against every row. On draft 3's ledger, of invented cards `$N BILLION` only 15 of N=1..100 and 430 of N=1..999 are flagged. Fix: compare money with its unit (value, or money figures parsed from quotes), drop `says`, tighten the tolerance (card_sweep's SAME is 0.5%), re-measure; or state the limit plainly. |
| finding-5 | safe-but-noted | tests/test_claims_sweep.py | All six rules are killed by mutation. These survive: `(?<!^)` before "First", the "first three/half/quarter ..." exclusion, removing the speaker's quote (`bare`; the test's row quote holds the word anyway), `rest not in sentence` in CUT, and row matching in `rows_for`. Missing tests only. |
| finding-6 | safe-but-noted | claims_sweep.py docstring | Limits: the research file says plainly that the rules were tuned on the same drafts and that the figure flatters them. The docstring says only "measured"; one clause there would reach the person who runs it. |
| finding-7 | safe-but-noted | fact_review_prompt.md item 7, claims_sweep.py docstring | The output shows no earlier finding. But the docstring a fact reviewer may open names the findings file, and its examples ("suppliers", "outside buyers", "blunter") are that video's past findings. For a re-review of that one video this leaks; add "do not open the research file it names" to the prompt line. |

## Checked and sound
- Numbers re-run with script and ledger at the review-save commits (c8be95e3, 203aa0ba, d493efc4): draft 3: 12+1 = 13 of 188; draft 6: 12 of 202; draft 9: 8 of 203; SpaceX v7: 5 of 194. All match.
- Lines at a REAL: draft 3 six, draft 6 three, draft 9 none. Fact REALs 6 of 11 is true (one by the spoken line, not the card; the table says so). The 11 fact and 43 cold rows add up.
- Writes nothing tracked; flags always exit 0; no gate or script calls it. Rows without `says`, `says` as a string, null or odd quotes: no crash.
- Join: fix_rounds.csv, MEMORY.md, gate_log.csv, costs.csv and PROBLEMS.md equal main's. rules.py check passes; the branch's test passes.

Not run: the full repo check. Research grade: C (promising); an untouched next video's result would move it up.
