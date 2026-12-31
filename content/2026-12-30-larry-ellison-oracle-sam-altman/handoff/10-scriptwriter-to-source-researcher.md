# Handoff: scriptwriter to source-researcher, then cold-reviewer and fact-checker (31 Dec 2026), script draft 5

1. **Done:** `script.md` is draft 5 (copy: `drafts/script_draft5.md`): 2,705 words, about 16:42 at 162 words a minute (draft 4: 2,728, about 16:50; outline 16:08). `drafts/says_proposed_draft5.yaml`: says for 9 rows, no new rows. `drafts/changes_log.md`: every changed sentence with its source line. Sources section rebuilt. `claims.yaml` untouched. Line numbers are the same in drafts 4 and 5.

| Line | Now | Row |
|---|---|---|
| 11 | "In that partnership, Ellison's side is to build. Oracle builds the data centres, great halls of computers, and OpenAI, which Sam Altman runs, is the customer that pays to use them. The terms aren't public, so we can't say who pays how much, or when." Card: no arrow, no sum | c123 |
| 19 | "His wife divorced him." | c16 |
| 52 | "... a pace of more than 20 billion dollars a year, about a third of our figure. That was the customer Ellison's Oracle was building for. We call it a bet, and the word is ours." Card: ONE YEAR OF THE PARTNERSHIP, OUR SUM, IS ABOUT THREE TIMES OPENAI'S YEARLY SALES PACE | c132, c127 |
| 59 | "In those six months, the building took 29.8 billion dollars more cash than the business brought in." Card the same | c286 |
| 28, 34, 61, 69, 75 | Section B and D of handoff 09: "Ellison remembered"; the managers undated; "today's leases" only; the rule named on the card as OUR MATCH; the cash wording | c45, c275, c163, c290, c262 |

**Second sweep of the 300 billion: 3 more found and fixed.** Line 50 (voice): July's agreement stood right before the jump in Oracle's orders, as if it caused it; now "It didn't name the customers behind the jump." (c236). Line 54 (card): THE NUMBER: OPENAI'S is now THE $300B FIGURE: OPENAI'S STATEMENT. Line 66 (voice): "OpenAI's figure covers five", set against rent "to be paid over 15 to 19 years", could be heard as payments; now "the partnership OpenAI announced covers five". No sentence or card links the 22 September change of chief executives to the 23 September figure; line 52's "The next day" gives order only.

2. **Checks run:** `precheck.py --stage script`: 5 of 6 PASS; contract script 8 FAIL, all awaiting the says. On a check copy with the says applied: contract 0 FAIL, `safety_check.py` 0 FAIL. `ai_tells.py`: as draft 4 (two filler words inside his quotes; months whose year stands just before). `claims_sweep.py` with the says: 14 sentences, plain words or absences answered in handoff 08, none on a changed line. `fact_diff.py` against draft 4: only the changes above.
3. **Open doubts:** (a) length: 34 seconds over the outline; more needs cuts beyond these fixes. (b) Line 50 rests on an absence: c236 counts three customers; the saved excerpt names none, but the full release was not re-read here. (c) `number_meaning.py` (advice) still lists 8.65 percent with no yardstick.
4. **For the next stage:** apply the says, and re-read line 50 against the full release of 9 September 2025. `metadata.json` and `packaging.md` still hold the older title "$300 Billion on Sam Altman", which has the sum going to him: the packager must change it. `outline.md` still says "promise" and "meant to go the other way"; the script no longer follows it there.
5. **Definition of done met:** yes for the draft; the contract check closes when the says are applied.
6. **Suggestion:** NEW: `known_wrong.tsv` could hold "money is meant to run", "handing 300 billion" and "more went out than came in", so a later rewrite cannot bring them back.

Boxes for the showrunner: PILOT_LESSONS 95, the Sources section is rebuilt (draft 5).
