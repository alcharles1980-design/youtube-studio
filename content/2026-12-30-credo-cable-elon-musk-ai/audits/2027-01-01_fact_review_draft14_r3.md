Script sha: d1334e1da33d
Claims sha: 369c825ee570
Revision: 21afa07d
Claims blob: f5ec9473f13e47f70db843a052bd6bb1726bd29b
Spoken sha: c3d6e5237d68
Screen sha: a41489645418
Scope: full

Fact integrity: PASS

Both REAL findings of the last review are fixed, and the reworded cards hold to their sources. Nothing REAL is left in the opening. Five small notes follow; none blocks.

Read: `visuals/SCENES.yaml`, `visuals/hook_page.py`, `visuals/v5/graphics.yaml`, the page built at 03:02 ET (`/tmp/credo_hook/hook.html`) and the 02:49 ET stills. The stills still show "Credo reports forecast cut" on the 14 February card; the page built after them has the new words, so that card was judged from the page's text, not from a picture of it.

**The two REAL findings**
- **The 14 February card: fixed.** It now reads "14 Feb / Credo reports customer's cut". The date belongs to Credo's report, which is what the 8-K supports (c101). The "29 Apr" point is gone. The voice says "cut its forecast" over the same picture.
- **The name card: fixed.** "Credo chief Bill Brennan" stands over `cr_p02_office`. I opened the picture at full size: an office at dusk with nobody in it. The man at the window is in no scene. The card now cites c83, his post as chief executive.

## Findings

1. **Safe-but-noted. Scene h03, 26.3 to 30.6 s: no source while the claim is on screen.** "Out: light-carrying cables" and "In: Brennan's copper cables" rest on Brennan's word alone (c06). The source line arrives at 30.7 s, over the question card, when both labels have gone. Fix: add h03 to `source_all` in `visuals/v5/graphics.yaml`, as was done for h01.
2. **Safe-but-noted. Scene h00, 6.8 to 9.6 s: "More than all year-earlier sales".** True: about $275M against $268.0M, and it holds at the low end of the rounding, $272.8M (c46). Read alone, it could mean the whole earlier year. The bar label "All sales, Aug-Oct 2025" is up at the same time and settles it. A clearer card: "More than all of Aug-Oct 2025".
3. **Safe-but-noted. Scene h02, 20.2 to 22.7 s: "Credo reports customer's cut".** True, but the card does not say what was cut. The 8-K says a "demand forecast for certain Credo products", not orders. The voice supplies "forecast". With the sound off, "Customer cut forecast, Credo says" is fuller.
4. **Safe-but-noted. Scene h01, 14.9 to 17.8 s: the hall behind "Our reading: xAI, Elon Musk's AI company".** An AI-made data hall with purple cables overhead, in Credo's known colour, can pass for xAI's site. Nothing on screen says it is an illustration; the film says so only at its end. The card claims no place, so this is no false statement. A small "Illustration" label there would close it.
5. **Cosmetic, records only.** (a) c101's fact line and `happened_on` still say the customer cut on 14 February 2023; only the report has that date. (b) `cr_p02_window` is still in `media_manifest.json` though no scene uses it. (c) `NUMBER_HOLDS` still names "How safe is Credo?", while the page draws "How safe?".

Findings: 5
REAL: 0

## Items

| Where | What was checked | Mark |
|---|---|---|
| h00 | "Credo: about $275m, one customer": 51% of $540.189M = $275.5M, range $272.8M to $278.2M | SOURCED, sum redone (c26, c37, c45) |
| h00 | "August-October 2026" | SOURCED (c26; quarter to 31 October) |
| h00 | "Credo sells cables for data centres" | SOURCED, rows now given (c60, c62) |
| h00 | "More than all year-earlier sales"; $268M: 1.03 times | SOURCED, sum redone (c38, c46); note 2 |
| h00 | 51%, "of sales, Aug-Oct 2026" | SOURCED (c26) |
| h01 | "Customer A: 51% of sales"; "No name" | SOURCED (c26) |
| h01 | Source: "Credo Form 10-Q, 2 December 2026; the name is our reading", up from 12.2 s, the scene's first picture | Right document and date |
| h01 | "Our reading: xAI, Elon Musk's AI company" | Marked ours (c26, c04); note 4 |
| h02 | "Early 2023: sales drop" | SOURCED: the drop is in the quarter to 29 April 2023 (c105 to c107) |
| h02 | "Credo chief Bill Brennan", empty office | SOURCED (c83) |
| h02 | "14 Feb / Credo reports customer's cut" | SOURCED (c101); note 3 |
| h02 | $54.3M to $32.1M, down 40.9% | SOURCED, sum redone (c105 to c107) |
| h02 | "Credo blamed economy too" | SOURCED (c227): the 8-K gives the customer's cut "and macroeconomic headwinds" for its lower forecast. The card now says whose reason it is |
| h02 | Source: Forms 8-K, 14 February and 31 May 2023 | Right documents and dates |
| h03 | "From light to copper"; Out / In | SOURCED as Brennan's account (c06); note 1 |
| h03 | Source: "Facts: Bill Brennan, Credo earnings call, 1 December 2026 (a third party's transcript)" | Right: speaker, call, date and kind. Three saved transcripts agree on the switch from optics to copper |
| Spoken script and ledger | Same shas as the last review | Its marks stand |

**Looked for again across the opening:**
- A report's date given to the event: none left. The other dates are quarters or source dates.
- A picture that makes a claim: no person is in any opening picture. Note 4 is the nearest case.

## Tool runs

Read from the launcher, not run again:
- contract_script: 0 FAIL, 61 WARN. The only change from the last round is the SCREEN-CHANGED line, which is the reason for this review. The 13 counterparty exceptions are the same ones, closed or not deals.
- fact_diff: 4 gone, 7 new, the same as last round. Its base is draft 12, not the last review.
- facts_check: PASS, 75 rows.
- ai_tells: SAME FACT TWICE empty; no KNOWN-WRONG item. Same as last round.

**Limits:** this round reopened the saved sources behind the opening only: the 10-Q, both 8-Ks, the December call, the proxy statement and Credo's April 2026 blog. I did not recheck the body's sources, because the script and ledger are unchanged. Saved excerpts were used, not live pages.

## Handoff note

1. Done: this review only.
2. Checks: see Tool runs.
3. Open: notes 1 to 4 are optional; note 1 is a one-word edit. Any edit to a screen file changes the Screen sha and needs another short fact round.
4. Next: the showrunner runs `review.py save fact`, then `engine.py next`. Make fresh stills so the 14 February card is seen as drawn.
5. Definition of done met: yes. Facts: PASS
Suggestion: have card_sources.py warn when a card that cites a row is on screen before its scene's source line appears.
