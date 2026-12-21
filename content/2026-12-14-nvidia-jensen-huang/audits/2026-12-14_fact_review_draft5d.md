Script sha: 09ab7d363d14
Claims sha: 6c3641b27336
Revision: e4242ae
Claims blob: f14153d97c779d15b29302e3e9a172ada8498a91

# Fact review, script draft 5d (confirmation round), 14 Dec 2026 (fresh fact-checker, read-only; saved by the showrunner)

Fact integrity: PASS

Stamp checked before starting (matches). The three REAL screen cards from 5c are fixed (spec.py 147, 388, 389), and the two optional cards changed (251, 378). Both split lines (59, 91) hold against their rows, and so do the changed `says` rows (c142, c253, c272). No UNSOURCED item, no OVERCLAIM.

## REAL findings
None.

## Confirmed (rows re-opened in the saved files)

| Item | Line | Rows | Check | Mark |
|---|---|---|---|---|
| "Yet that same year, data centres outsold gaming." | 59 | c67, c72 | FY2023 Data Center 15,005 vs Gaming 9,067; quotes word for word | SOURCED |
| "NVIDIA's annual reports give its sales by market back to the year to January 2014" | 59 | c272 | fy2016 10-K table's earliest column "January 26, 2014"; FY2015 10-K has no market table | SOURCED |
| "...the first full year in those figures that data centres came out on top" | 59 | c253 (own) | gaming led FY2014-22 (1,511/199; 2,058/317; 2,818/339; 4,060/830; 5,513/1,932; 6,246/2,932; 5,518/2,983; 7,759/6,696; 12,462/10,613); DC led FY2023; 5,938 = value; unit said aloud (N20); quarter case c273/c274 | SOURCED |
| "says it concerns Huang's relationship with a former executive of a customer. The question is whether that relationship broke U.S. law or NVIDIA's own policies." | 91 | c142, c157 | 10-Q p. 30 and Item 4 match c142 word for word; "customer" rests on c157 | SOURCED (s-b-n 1) |
| Card "NVIDIA'S WORDS: FOR THE FIRST TIME, PROGRAMS IN C" / "FOR ITS GRAPHICS CHIPS" | spec 147 | c30 | fy2007 extract, 1 hit; attributed now | SOURCED |
| Stamp "IN ITS ANNUAL REPORTS, FROM FISCAL 2014" | spec 251 | c272 | as above | SOURCED |
| Card "THE 10-Q ALSO REPORTED / MATERIAL WEAKNESSES IN FINANCIAL CONTROLS" | spec 378 | c154, c156 | Item 4 heading and "did not result in a misstatement" found | SOURCED |
| Card "THREE TIMES / PAID FIRST, BEFORE THE SALES CAME" | spec 388 | c13, c56, c247 | same wording as the voice; prospectus losses through Q3 1997; 2.45; 93% | SOURCED |
| "2023: ONE QUARTER" / "ONE QUARTER BEAT ITS OWN FORECAST" / "31x IN NINE YEARS" | spec 389 | c218, c213, c217, c126 | 22.8%; quarter to 30 Jul 2023, reported 23 Aug 2023; customer-group wording gone | SOURCED (cosmetic 2) |

**N20 sweep of every screen "first":** spec 83 "THE FIRST CHIP" (c11) and 117 "FIRST DAY OF TRADING" (c22) plain facts; 118 "THE WORLD'S FIRST GPU" quoted and labelled NVIDIA'S OWN WORDS; 147 now attributed; 201 DGX-1 "first" attributed by quotation marks and source strip only (s-b-n 2); 250 "FOR THE FIRST FULL YEAR" our check with the unit. No "record", "never before" or "ever" on screen; "IT NEVER WENT THROUGH" (c265) matches the voice.

## Safe-but-noted
1. Line 91 "The question is whether..." can sound like the investigation's only question; the 10-Q "also includes" other matters, left out on purpose (POLICY, Albert); the sentence is about "that relationship", so it holds. Softer option: "It asks whether that relationship broke U.S. law or NVIDIA's own policies."
2. spec 201 DGX-1 "first": add an "NVIDIA'S WORDS" label so all three match (optional).
3. Voice, line 91 "U.S. law": contract_check's splitter breaks at "U.S."; check the voice does not pause after it.

## Cosmetic
1. Sources and Changes not fully updated for 5d: Chapter 3 Sources line (script line 111) still gives the 5c "said as" text; no 5d Changes entry; title and line 3 say "draft 5c"; drafts/ has no 5c copy.
2. spec 389: "ONE QUARTER" twice; "ITS" can read as the quarter's own forecast. Option: kin "2023", stamp "ONE QUARTER BEAT NVIDIA'S OWN FORECAST".
3. Line 59 stage direction still says "stamp MARKET FIGURES GO BACK TO FISCAL 2014".
4. Ledger: c163 `says` "That quarterly report, signed..." vs voice "In that quarterly report, signed..." (still matches); c253's note gives the 5c spoken form.
5. spec 349 kin "THEN THERE'S TRADE" was cut from the voice in draft 5 (now "On top of that"); not a fact error. Other older-draft labels say the same fact in other words; none wrong.

## Tool runs
- versions.py stamp matches (spec.py sha afaeba6ed3ea, not covered by the stamp).
- contract_check --stage script: 0 FAIL, 4 WARN; 80/80 spoken numbers; 17 quotes word for word; LEDGER-CHANGED c142, c253, c272 re-opened.
- facts.py check: PASS (edgar_NVDA.csv, 141 rows).
- fact_diff 5c → 5d: 0 gone, 0 new.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE empty.
- Own sums redone: c253 = 5,938; c218 = 22.8%.

Fact integrity: PASS

1. **Done:** confirmation fact review of draft 5d (script, c142/c253/c272, spec.py 147, 251, 378, 388, 389) plus a light pass over all screen text. No file changed.
2. **Checks run:** as above.
3. **Open doubts:** line 91 "The question is" (s-b-n 1); spec.py outside the stamp; Chapter 7 rows stale 28 Dec 2026.
4. **For the next stage:** no spoken change needed. Optional tidy: Chapter 3 Sources "said as" text and a 5d Changes entry; spec 389; spec 349; spec 201. Voice-producer: listen for a pause after "U.S." in line 91.
5. **Definition of done met:** yes; verdict PASS.
6. **Suggestion:** NEW. Add spec.py's sha to `versions.py stamp` and to REVIEWED-VERSION so a screen-card edit after a fact review shows up like a script edit.
