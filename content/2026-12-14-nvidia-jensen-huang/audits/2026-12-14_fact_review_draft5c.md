Script sha: 32c4a52213df
Claims sha: 626d76cbc2e8
Revision: 3918b16
Claims blob: 71035b0094c3a74549915b69fbf46af03b6b85f8

# Fact review, script draft 5c (confirmation round), 14 Dec 2026: fix first (3 REAL, all on screen in visuals/spec.py)

Fact integrity: FAIL

Fresh fact-checker, read-only (saved verbatim by the showrunner). Before starting I checked that script.md and claims.yaml still match the stamp (sha256 32c4a522…, 626d76cb…). **Every spoken line passes**, including the line 59 fix and the new Payoff line. The FAIL comes from three screen cards in `visuals/spec.py`. Two of them still show the Payoff wording that draft 5c cut. The third states a company's "first" in our own voice.

## REAL findings

**1. spec.py line 388 (Payoff card): "THREE TIMES / PAID FIRST, BEFORE THE BUYER ARRIVED". OVERCLAIM.** This is the claim draft 5c removed from the voice. The script's own Payoff Sources line (script line 116) says it went "because bet one had buyers". The prospectus agrees: Diamond bought 86% and 82% of sales in 1995 and 1996, and STB and Diamond bought 94% in 1997 (c18; prospectus lines 2104-2106). Rewrite: "THREE TIMES / PAID FIRST, BEFORE THE SALES CAME" (c13, c56, c247).

**2. spec.py line 389 (Payoff): kin "WHEN THE DATA-CENTRE CUSTOMERS FINALLY CAME" beside the stamp "SALES BEAT ITS OWN FORECAST". OVERCLAIM.** The second clause draft 5c cut. On screen it names a customer group as the reason for the forecast beat. The Sources line says "no customer group is named as the cause", and c218 / c221 name none. The stamp also leaves out the scope the voice now gives ("In 2023, one quarter's"); next to "31x IN NINE YEARS" it can read as yearly sales. Rewrite: drop the kin, or "2023: ONE QUARTER"; stamp "ONE QUARTER BEAT ITS OWN FORECAST" (c218; the quarter to 30 Jul 2023, c217 / c213).

**3. spec.py line 147 (chapter 2): kin "FOR THE FIRST TIME, PROGRAMS IN C" / stamp "FOR ITS GRAPHICS CHIPS". A "first" (N20) shown as our fact.** The voice attributes it ("For the first time, the company said...", c30, fiscal 2007 10-K: "a technology and compiler that, for the first time, allows for programmers to write C language applications for GPUs"). The card attributes nothing. The other two "first" cards (line 118 GPU, line 201 DGX-1) use quotation marks and "NVIDIA'S OWN WORDS". Rewrite: kin "NVIDIA'S WORDS: FOR THE FIRST TIME, PROGRAMS IN C".

No spoken item is UNSOURCED or an OVERCLAIM.

## Safe-but-noted
1. **Line 27, "a run that ended only in the last months of 1997".** True as the prospectus puts it (c13). The next sentence (prospectus line 2058) says NVIDIA lost money again in the quarters to 26 Apr and 26 Jul 1998. The script doesn't say it stayed profitable, so this holds. Under N20's spirit it's an "ended" checked at year level.
2. **spec.py line 251 stamp "MARKET FIGURES GO BACK TO FISCAL 2014".** The voice was narrowed to "in its annual reports"; c272's note says it is not supported that no earlier figures exist anywhere. Suggest "IN ITS ANNUAL REPORTS, FROM FISCAL 2014".
3. **Line 59, "first full year".** Correct by fiscal year: all four kept market tables re-read. FY2014-22 gaming led, closest FY2021 7,759 vs 6,696; FY2023 data centre 15,005 vs gaming 9,067. Rolling twelve-month windows not checked; nothing claims them.
4. **Line 98, "In 2023, one quarter's sales beat even NVIDIA's own forecast".** Within c218 / c221: 13.51 vs 11.00, +22.8%. Other 2023 quarters also beat the outlook (Q1 FY24 7.19 vs 6.50; Q3 FY24 18.12 vs 16.00). "One quarter" reads as "a quarter": an understatement, not a "first" or "only".
5. **Sources lines stale on wording (cosmetic, N15).** Payoff line (116) and Changes (121) still quote "In 2023, NVIDIA's sales beat even its own forecast". Chapter 7 (115) quotes "That quarterly report, signed…"; the voice now says "In that quarterly report, signed…". Update the "said as" text.
6. **spec.py line 378 "THE 10-Q ALSO REPORTED / WEAKNESSES IN FINANCIAL CONTROLS".** Fine; could match the voice's "material weaknesses" (cosmetic).
7. **Line 98, "before the sales came".** Bet one had sales during its loss years; read as the sales that paid off. Storyteller's spine, no causal claim.

## Changed lines and LEDGER-CHANGED rows (all re-opened in the saved file)

| Line | Item | Rows | Mark |
|---|---|---|---|
| 27 | losses every year to Q3 1997 | c13 (prospectus line 2057) | SOURCED (s-b-n 1) |
| 28 | 63% / 31%; "nearly all … hung on two buyers" | c18 (lines 1023-1031: "sales are highly concentrated") | SOURCED |
| 59 | first full year DC > gaming; annual reports from year to Jan 2014 | c253, c272, c67, c72; c273 / c274 scope | SOURCED |
| 94 | "what it calls material weaknesses"; no misstatement | c154, c156 | SOURCED |
| 98 | 2023 quarter beat forecast; 31x yearly sales | c218, c221, c217, c213, c126 | SOURCED |
| 107-121 | Sources / Changes | n/a | cosmetic (s-b-n 5) |
| spec 147 / 388 / 389 | screen cards | c30 / c18 / c218 | REAL 3 / 1 / 2 |

- c273 / c274 re-fetched from SEC EDGAR (q2fy21pr.htm): "Record Data Center revenue of $1.75 billion", gaming "$1.65 billion", same as the kept copy.
- Own rows worked out again: c126 215.938 / 6.910 = 31.25; c218 13.51 / 11.00 − 1 = 22.8%; c253 15,005 − 9,067 = 5,938.

**N20 sweep (every "first / record / never / ever" in voice and screen):** "very first chip" / "THE FIRST CHIP" (c11); "the world's first GPU" (attributed, c25); C "for the first time" (voice attributed; screen REAL 3); "first full year after AlexNet's win"; "the world's first deep learning supercomputer" (attributed, c231); "It never went through" (c265); "first full year" line 59 (both levels checked); "FIRST DAY OF TRADING" (c22). No "record" spoken or shown.

**Light pass over the rest:** unchanged since round 2; all 183 row quotes found in their saved files (c57's only miss is the "ﬁ" ligature).

## Tool runs
- versions.py stamp: matches the brief.
- contract_check.py --stage script: 0 FAIL, 4 WARN; 80/80 spoken numbers; 17 quotes word for word.
- facts.py check: PASS (edgar_NVDA.csv, 141 rows).
- fact_diff.py 5b → 5c: 0 gone, 1 new (`2023`, the Payoff's "In 2023", intended).
- ai_tells.py: KNOWN-WRONG empty; SAME FACT TWICE empty.

Fact integrity: FAIL

1. **Done:** confirmation fact review of draft 5c; no file changed.
2. **Checks run:** as above; quote-in-saved-file on 183 rows; SEC re-fetch; own sums; the four annual market tables re-read.
3. **Open doubts:** spec.py is not covered by the stamp shas. Rolling twelve-month DC vs gaming not checked. Chapter 7 rows go stale 28 Dec 2026.
4. **For the next stage:** spoken script needs no change. Fix spec.py lines 147, 388, 389 (s-b-n 2 optional) and the "said as" wording in Sources lines 115-116 and 121; re-render affected stills, re-stamp, short confirmation fact review of the screen cards.
5. **Definition of done met:** yes; verdict fix first.
6. **Suggestion:** NEW. When a spoken line is cut for a fact reason, grep spec.py for the cut words (draft 5c removed "before the buyer arrived" and "data-centre customers finally came" from the voice, but both stayed on screen). Add a check that flags spec.py text matching phrases deleted from script.md since the last reviewed draft; add "screen cards repeat every spoken 'first' with its attribution" to N20.

*Showrunner note (14 Dec 2026): spec.py lines 147, 251, 378, 388, 389 changed to the rewrites above the same evening; the Sources "said as" wording waits for the cold review so the script sha changes once.*
