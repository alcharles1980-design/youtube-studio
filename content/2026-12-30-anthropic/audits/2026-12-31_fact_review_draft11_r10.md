Script sha: 544645ae1875
Claims sha: 1df9d2976f18
Revision: e1ca408c
Claims blob: 87283c30a7656bfba2c5457ba0283457786932be
Spoken sha: e220eef4f669
Screen sha: dd2a726a2fef
Scope: full

Fact integrity: PASS

Facts: PASS. Every changed word in h00b.0, h01.1, h02.0, h03b.1 and h03c.1 is supported by its row and the saved prospectus. No other scene's words changed.

What was opened and what was not: the five changed scenes word by word, in the plan (`visuals/parts/00_hook.yaml`, `SCENES.yaml`), in the built page (`WORK/art61/hook_meta.json`) and on stills of the local film `WORK/art61/opening-test.mp4`. The film was made before the commit, but its words match the plan. The prospectus lines behind each row were read in `research/sources/anthropic-2026-11-19-424b4.txt`. The body rows were not re-read by hand: the script and ledger are unchanged since the last PASS. A throwaway script looked for each ledger quote in its saved file (result under Tool runs).

## Findings

None is REAL.

1. **Safe but noted. h03b.1, the period left the ring screen.** "26%" now stands under "Our sum" with no dates. It still holds: the screen just before, under the same headline, says "Nine months of 2026: January, September", and the voice says the period. "At most", "paying" and "our sum" are all kept. A still of this screen used alone (a Short, a thumbnail) would need "Jan to Sep 2026" back.
2. **Safe but noted. h01.1, "the prospectus calls it" was cut.** "Committed spend" is the filing's own phrase and "About" stays, so nothing is overstated. The visual note in `script.md` line 7 still asks for the longer small print; align it at the next script edit.
3. **Safe but noted. h00b.0, no source line on the first screen.** The three yearly figures stand from 9.9 to 12.5 s without one; it arrives with the next screen, which repeats all three. Adding h00b to `source_all` in `graphics.yaml` would fix it.
4. **Safe but noted. Ledger `used_in`.** c81 does not name screen h01, and c256 does not name screen h03b (carried over).
5. **Safe but noted. `visuals/media_manifest.json`** says "GPU job: Z-Image-Turbo" for dr_p00_years and dr_p02_inflow; `visuals/drawn_hook.py` draws both. Not on screen.

Findings: 5
REAL: 0

## Items

| Scene | On screen | Row and source opened | Mark |
|---|---|---|---|
| h00b.0 | "Sales by year" | 424B4 revenue row, columns 2023, 2024, 2025 (full years), US dollars in millions | SOURCED |
| h00b.0 | "2023 $41m" | c43: $41 million | SOURCED |
| h00b.0 | "2024 $386m" | c44: $386 million | SOURCED |
| h00b.0 | "2025 $4.6bn" | c45: $4,585 million, rounded | SOURCED |
| h00b | "One quarter beat three years" (unchanged) | c48: $16,956m against 41 + 386 + 4,585 = $5,012m | SOURCED |
| h01.1 | "Promised to spend"; "About $900bn"; "committed spend" | c81: "aggregate committed spend of approximately $900.9 billion" | SOURCED (finding 2) |
| h02.0 | "Money goes in"; "ANTHROPIC" on the slot; "$" on notes and coins | No row needed. It draws the spoken question, "when money goes into Anthropic". It shows no amount, payer or destination | no claim |
| h03b.1 | "Our sum"; "26%"; "at most, to serve paying customers" | c255: c230 $4,812m / c71 $18,808m = 25.6%. Filing note (1): "Substantially all of cost of revenue" is computer cost, hence "at most" | SOURCED (finding 1) |
| h03b.1 | "(grey: the rest)" | c256: 74.4% of the same bill | SOURCED |
| h03c.1 | "June 2025" | c227: the company's tender offer; Dario Amodei sold. Page 280 also says shares were "repurchased from Dr. Amodei in our June 2025 tender offer" | SOURCED |
| h03c.1 | "April 2026" | c265: he sold; the accounts say the offer "closed in April 2026" | SOURCED |
| h03c.1 | "November 2026" | c112: his own line in the sellers' table, 3,378,378 shares offered; prospectus dated 18 Nov 2026 | SOURCED |
| h03c.1 | "Its chief sold shares" (unchanged) | Same three rows | SOURCED |

**The list is not a chart.** The three rows in h00b.0 are equal in length, but they carry no bar or axis, so they do not claim a scale. The next screen draws the comparison to scale.

**The removed captions.** "Sold to the company", "Sold to shareholders" and "Sold when shares went public" named the buyer or occasion. Without them the screen says only that he sold on three dates, which is true. Chapter wording gives the buyers of the first two sales. The chief executive is named on the picture before.

**The diff.** All 12 opening scenes were compared field by field, 92b06148 against HEAD: only h00b, h01, h02, h03b and h03c differ. All 58 scenes in `SCENES.yaml` were compared too: the same five. The remaining edits are timings, sizes, positions and source-line placement (h04c's source line now stands under both its pictures; its words are the same).

Claims made in words: no "first", "record", "never" or "because" was added. Deals: none added or changed. People: no accusation word added. Quotes: none changed.

## Tool runs

- fact_diff: 0 gone, 0 new. Its two reworded Sources lines (c155, c157) are not in the opening.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE are both empty.
- contract_check (script stage): 0 FAIL, 41 WARN. SCREEN-CHANGED is what this review answers; LEDGER-CHANGED passes; own sums worked out again pass. The two CLAIM-WORDS lines are about c4e, not the opening.
- facts_check: no saved data pulls in this video.
- Own quote match: all 301 ledger quotes with a saved file were found in it, 0 missing.

Handoff
1. Done: five changed scenes checked; no other words changed; Facts: PASS.
2. Checks: as listed above.
3. Open doubts: none on the facts.
4. Next stage: re-film, then the fresh opening review. All five findings can wait; a screen or claims change makes this stamp stale.
5. Definition of done met: yes.
6. Suggestion: see the last line.

Suggestion: have contract_check warn when a screen with a percentage carries no period of its own, naming the earlier screen that holds it.
