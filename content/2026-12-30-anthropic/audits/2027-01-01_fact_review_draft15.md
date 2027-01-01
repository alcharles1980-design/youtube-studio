Script sha: bd53116035d5
Claims sha: 2cc8de10591b
Revision: b2937443
Claims blob: b69926c990b4d22ca4bbef05cb53b8162a213d9d
Spoken sha: 3070d3955f61
Screen sha: 134bb20f4622
Scope: full

Fact integrity: PASS

Facts: PASS.

**Who wrote this:** the same reviewer as the last round (draft 14, round 23), not a fresh one, although the brief asks for a fresh reader. This round I compared the two frozen scripts and checked every changed line, note and row against the saved source. For the unchanged lines I rely on my draft 14 review; I did not read them all again.

## Findings

1. **Safe-but-noted, carried over: the hook's scene plan is still the old film.** `visuals/` is identical to draft 14's. `visuals/parts/00_hook.yaml` and `SCENES.yaml` have no card for the 17.5 billion, the 1.1 billion shares, the $119.5B or the $280M. Their old cards are true but sit on other sentences. Rebuild them, then have the cards fact-read. This PASS does not cover hook cards still to be made.

2. **Cosmetic: the hook note treats the $17.523B as our sum only.** It says "c58 to c61 added" and stamps OUR SUM. The filing prints that total itself (c351). Name c351 in the note and leave the stamp off these two bars. The stamp belongs on the cents in chapter 1.

3. **Cosmetic: the note on row c66 still says "the 103 cents explains this day-to-day loss only".** The hook no longer says that figure. Update the note.

Findings: 3
REAL: 0

## Items

**What changed.** Of 52 spoken paragraphs, three differ: 0, 4 and 9. All other paragraphs match draft 14 word for word, and so do their notes. Six ledger rows differ: c66, c81, c168, c170, c172 (only the `says` words) and c351 (new). The Sources lines changed for these sentences only, and no old figure or quote was edited to fit.

| Line | Source, as read | Mark |
|---|---|---|
| Hook: "But running the business day to day cost about 17.5 billion" | 424B4 p.165, quarter to 30 September 2026: "Total operating expenses", 17,523 million (c351). The four cost lines add to the same: 9,863 + 1,711 + 2,361 + 3,588 | SOURCED |
| "so it still made a loss" | Same table: 16,956 - 17,523 = -567, the printed operating loss (c66). The sentence names the day-to-day business, and the card keeps the net loss of 23.291bn apart with BEFORE THE RE-VALUING OF NOTES | SOURCED |
| Hook card: SALES $17.0B, COST OF RUNNING IT ABOUT $17.5B, LOSS $567M, NOT ALL CASH | Same table. Footnote 1 gives $1.1bn of pay in shares, and the charity match is $2.0bn not in cash (c62), so "not all cash" is needed and is there | SOURCED (finding 2) |
| Hook: "far more in the years ahead, about 900 billion, nearly all on computers" | 424B4 p.178 (c81); $451.6bn before the end of 2030, nearly all the rest 2031 to 2045 (c85, c209). It answers my draft 14 finding 2 | SOURCED |
| Chapter 1: "about a dollar and three cents", "by our sum" | 17,523 / 16,956 = 103.3 cents (c172) | SOURCED |
| "58 cents of that, more than everything else put together" | 58.2 cents, against 45.2 for the rest (c168) | SOURCED |
| "about 14 cents, and that includes fees to partners" | 13.9 (c170); the line is "Sales, marketing, and partnerships" | SOURCED |
| "Staff took about 10, and everything else about 21" (unchanged) | 10.1 and 21.2. Jars: 58 + 14 + 10 + 21 = 103 | SOURCED |

**Row c351:** the quote is word for word, the last column is the right quarter, the page is 165, and its note's two checks (sum of four lines; sales less the loss) hold.

**Agreement inside the film (N1):** the hook's 17.5 against 17 and chapter 1's $1.03 for each $1 are the same fact in two forms.

## Tool runs

- **fact_diff:** against draft 14, 5 gone and 3 new, all from the lines above and all intended.
- **contract_check:** 0 FAIL. Its LEDGER-CHANGED list is the six rows I reopened.
- **ai_tells:** KNOWN-WRONG, SAME FACT TWICE and FRAGMENTS are empty.
- **facts_check:** no saved pulls, so nothing to compare.
- **My own comparison:** read-only, outside the repo. No web page was opened, as the prompt orders.

## Handoff note

1. Done: fact review of draft 15, round 24; this file only.
2. Checks run: the four attached outputs read; drafts 14 and 15 compared; changed sums redone.
3. Open doubts: none on facts. The reviewer is not fresh.
4. For the next stage: rebuild the hook's scene plan before filming. Before upload, recheck SpaceX's January 2027 date and the Washington rehearing.
5. Definition of done met: yes, for the script.
6. Suggestion: the last line below.

Suggestion: NEW: have contract_check warn when an on-screen note stamps OUR SUM on a figure whose ledger row is primary (here c351), so a total the filing prints is not shown as our own.
