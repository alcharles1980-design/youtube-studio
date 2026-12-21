Script sha: f5277baf9362
Claims sha: 463c45bccbc1
Revision: a7008d0e
Claims blob: 5a5b4bb819f2e51f82168c64e258a43f994405b4
Spoken sha: ffa225f5754f
Screen sha: 0c7894756911
Scope: full

# Fact review, draft 4, round 40 (2026-12-17-spacex-filings-story), 20 Dec 2026

Fact integrity: PASS

This is a short confirmation round after round 39 (audits/2026-12-20_fact_review_draft4_r10.md, PASS, 0 REAL). I read the text files from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-20_fact_4/). The Script sha, Spoken sha, Claims sha and claims blob are the same as round 39. Only the Screen sha changed. `git diff a6622917 -- content/2026-12-17-spacex-filings-story` shows one content change outside audits/: two lines in visuals/spec.py. panels.py, charts.py, scenes.py and the background images did not change, so no card, chart or stamp text changed. The two changes are:
- P44, step 1: `dict(BG('cash_stacks'), frac=0.3)` is inserted between PN('tbl', 3, 0.05) and CV('perdollar', 2, 0.55).
- P49, last step: `dict(BG('balance_scale'), frac=0.3)` is inserted between PN('tbl', 2, 0.05) and the stamp "MEANS: MOST OF THE MONEY GOES TO AI" (frac 0.5).
I viewed both pictures (visuals/backgrounds/cash_stacks.jpg and balance_scale.jpg) and read their prompts in background_prompts.py.

## Findings

1. **safe-but-noted (picture).** P49, last step (script line 69, "Rockets, satellites and computers are where the money is going, and AI takes by far the most."). From frac 0.5 the stamp "MEANS: MOST OF THE MONEY GOES TO AI" sits over the balance_scale cutaway, not over the recap table. The picture shows a brass scale with a pan of gold coins (the lower, heavier pan) and a small model rocket (the lighter pan). It carries no text or numbers and does not show AI, so it states nothing about who gets the money. It does not say rockets get more, because the rocket pan is the lighter one. The spoken line and the stamp carry the claim (c-rows behind $1.6B / $1.5B / $16.4B, unchanged since r38/r39), and the recap table with those figures is shown at the start of the same step. This is not an overclaim. A viewer who links the stamp to the picture could read it as "money against rockets", but that does not contradict the line. The same image is already the table's own scene ('tbl' -> 'balance_scale' in scenes.py).
2. **safe-but-noted (picture).** P44, step 1 (line 62, "For every dollar of AI sales that quarter, SpaceX spent about 2 dollars and 18 cents building for the AI business."). cash_stacks (banknote bundles and a few coins on a table, "the notes show no numbers or words" in its prompt, and none are visible) covers the frame from frac 0.3 to 0.55. Then the perdollar chart ($2.18 / $0.29 / $0.91) comes in, and the stamp "EVERY $1 OF AI SALES" lands at 0.8 on the chart, not on the cutaway. No figure is hidden at the moment it is spoken, as far as the step fracs show. Nothing in the picture implies an amount.
3. **safe-but-noted (carried from r39, not re-opened).** The louisiana_coast tower behind the PLAN card. The dragon_docked, dish_roof_close and chip_wafers placements. c170 "main sources of cash" against the 10-Q's "primary sources of liquidity" (THIN). Three spoken months without a year. "Date not yet announced" must be re-checked on upload day.

Findings: 3
REAL: 0

## Items

| Item | Checked against | Mark |
|---|---|---|
| Script / claims unchanged | Script, Spoken and Claims sha and the claims blob are the same as r39; the diff touches only spec.py | unchanged |
| P44 cutaway cash_stacks | image viewed: no text, no numbers; chart and stamp follow it | no overclaim (F2) |
| P49 cutaway balance_scale | image viewed: no text, no numbers; the stamp lands on it | no overclaim (F1) |
| Card, chart and stamp text | panels.py and charts.py unchanged; the stamp strings in spec.py unchanged | unchanged |
| Spoken numbers, quotes, Sources | contract_check: 98 of 98 in the ledger; 3 quotes word for word | unchanged |
| Dates in the viewer's terms | calendar fiscal year; Q3 = July to September | correct |
| N19 / N17 / N20 | no wording changed | pass |

## Tool runs

- **ai_tells** (..._ai_tells_fact_draft4_round40.txt): no KNOWN-WRONG or SAME FACT TWICE entries. The style lists are the same as round 39.
- **fact_diff** (..._fact_diff_fact_draft4_round40.txt): it compares against the 19 Dec pictures review, as in round 39, and shows the same 2 new figures (93.5bn, 6.5bn) and the same c156 / c170 Sources edits, which earlier rounds confirmed. No on-screen text was left behind.
- **contract_check** (..._contract_check_fact_draft4_round40.txt): the calc rows are re-worked and pass. 98 of 98 spoken numbers are in the ledger and the quotes match. The WARNs (amounts written in words, and voice names) are the same as before and are not fact errors. I used the launcher's output and did not run the check myself, as the brief says.
- **facts_check** (..._facts_check_fact_draft4_round40.txt): "no saved pulls". This video uses research/sources/ only.
- I read the commit diff with git and viewed the two background images. I changed no file apart from this report.

Handoff (six lines):
1. Stage: fact review (gate 4), draft 4, round 40 (confirmation). Verdict: Fact integrity: PASS.
2. The only change since r39 is the two full-frame cutaways in spec.py: P44 cash_stacks at 0.3 and P49 balance_scale at 0.3. Neither carries text or numbers.
3. Neither cutaway misleads. The P49 stamp "MOST OF THE MONEY GOES TO AI" now sits on the scale picture (coins against a lighter rocket), which does not contradict it.
4. REAL 0. Earlier picture notes are carried.
5. Next: the showrunner runs `python3 scripts/review.py save fact content/2026-12-17-spacex-filings-story`, then `engine.py next` (the opening stage 4b).
Suggestion: have the launcher's fact_diff compare against the last fact review that passed (here r10), not the older pictures review, so that a screen-only round shows "0 gone / 0 new" directly (cf. i094).
