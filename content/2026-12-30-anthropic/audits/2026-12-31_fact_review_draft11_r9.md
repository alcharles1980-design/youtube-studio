Script sha: 544645ae1875
Claims sha: 1df9d2976f18
Revision: 54b75d7b
Claims blob: 87283c30a7656bfba2c5457ba0283457786932be
Spoken sha: e220eef4f669
Screen sha: ec0f480b9c9c
Scope: full

Fact integrity: PASS

Facts: PASS. Both changed labels (h03b, h04b) are supported by their rows and saved sources. No other opening scene's words changed.

What was opened and what was not: h03b and h04b word by word, in the plan (`visuals/parts/00_hook.yaml`, `SCENES.yaml`), in the built page (`WORK/art57/hook.html`) and on stills I took of that page at 35.5, 51.8 and 55.5 s; also stills of h00, h04c and h05b. The spoken script was read in full. By throwaway script: all 301 ledger quotes matched to their saved files (0 not found), all 49 own sums worked out again (0 off). The body rows were not each re-read by hand in this round. The local film predates the last bar label, so the label was checked on the built page, not on a film.

## Findings

None is REAL.

1. **Safe but noted. h03b, "(grey: the rest)".** Supported: the chart is titled "Computer bill, Jan to Sep 2026 (our sum)", so the rest is the rest of that bill, c256 (at least 74.4%). Only the yellow part carries "at most", so the grey part is really "at least" that large. No figure is printed on it, so nobody is told a false one. c256's `used_in` lists only the script; add "screen h03b ring", since the grey part now rests on it.
2. **Safe but noted. h04b, bars.** "A trillion dollars" stands over "Computers bought a year", but the other bar says only "Sales". c28 compares a year of each. Title and headline both say "supposed". Optional: "Sales a year".
3. **Safe but noted. `visuals/media_manifest.json`** gives the drawn calendar (dr_p00_quarter) the source "GPU job: Z-Image-Turbo", but `visuals/drawn_hook.py` draws it. Same slip as dr_p03_months and dr_p03_till in the last review. Not on screen.
4. **Safe but noted (THIN, carried over). h04c, "Hedge: protection if a bet goes wrong" (c350).** Unchanged words. The gloss is right but ours, and it has no line in the script's Sources section.

Findings: 4
REAL: 0

## Items

| Scene | On screen | Row and source opened | Mark |
|---|---|---|---|
| h03b | "Where the computer bill went" | c71, c230: 424B4 | SOURCED |
| h03b | "Nine months of 2026: January, September" | c71: the 2026 nine-month column, to 30 Sep 2026 | SOURCED |
| h03b | "Computer bill, Jan to Sep 2026 (our sum)"; "26%"; "at most, on serving paying customers" | c255: $4,812m / $18,808m = 25.6%, drawn as 0.256. Both inputs found in the filing. Its note (1): "Substantially all of cost of revenue consists of compute and infrastructure costs associated with customer-serving workloads", hence "at most". Free users' computers are in sales and marketing, note (3), hence "paying" | SOURCED (our sum, said on screen) |
| h03b | **"(grey: the rest)"** (new) | c256: 100 - 25.6 = 74.4%, same bill, same nine months | SOURCED (finding 1) |
| h03b | "Facts: Anthropic final prospectus (424B4), 18 Nov 2026; our sum." | document and date match the rows | SOURCED |
| h04b | "A supposed trillion-dollar order"; "Supposed case: a trillion dollars a year of computers" | c28: "it would be $1 trillion a year for five years"; dollars; his own supposed case | SOURCED |
| h04b | "Compute: the computers that run AI" | plain-word gloss, spoken in the script | SOURCED |
| h04b | **"A trillion dollars"**, "Computers bought a year" (new) | c28: "$1 trillion a year". Unit, currency and period right; "A supposed case" stands over it. Clears the last review's finding 1 | SOURCED |
| h04b | "$800bn", "Sales" | c28: "if it's even $800 billion"; bars drawn 1,000 to 800, to scale | SOURCED (finding 2) |
| h04b | "Facts: Dwarkesh Podcast transcript, 13 Feb 2026." | c28 | SOURCED |
| h00 | Words unchanged. New background: three month pages | c48, quarter to 30 Sep 2026. Code sets July, August and September 2026 to start on Wednesday, Saturday and Tuesday, with 31, 31 and 30 days: all right | SOURCED |
| h04c | Quote card, words unchanged | c28, word for word in the saved transcript; name, date, podcast and "Supposed case" on the card | SOURCED |
| h05b | Quote card, words unchanged | c30, word for word; both sentences together; same interview | SOURCED |
| h00b, h01, h02, h03, h03c, h04, h05 | no word changed | compared field by field, before and after 13a53612 | unchanged since the last PASS |

**The diff.** Headline, source line, card text, chart words and quote fields were compared for all 12 opening scenes before and after 13a53612. Two differ: the h03b ring label and the h04b bar label. `SCENES.yaml` otherwise changed only in timings, one picture file (h00) and where the spoken words split between h05 and h05b. The body's screen words did not change. `page2.html` changed only the brightness of quotation words.

Claims made in words: "most" holds at 74.4%. No "first", "record" or "never" claim was added. Deals (rule 7): none added or changed. People: no accusation word added.

## Tool runs

- fact_diff: 0 gone, 0 new. Two Sources lines follow reworded sentences (c155, c157); neither is in the opening.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE are both empty.
- contract_check (script stage): 0 FAIL, 41 WARN. SCREEN-CHANGED is what this review answers; LEDGER-CHANGED passes. The two CLAIM-WORDS lines are about chapter 4 (c4e), not the opening.
- facts_check: no saved data pulls in this video, so nothing to compare.

Handoff
1. Done: h03b and h04b checked; no other opening words changed; Facts: PASS.
2. Checks: as listed above.
3. Open doubts: none on the facts.
4. Next stage: re-film, then the fresh opening review. Findings 1 (the row), 2, 3 and 4 can wait; a screen or claims change makes this stamp stale.
5. Definition of done met: yes.
6. Suggestion: see the last line.

Suggestion: have card_sources.py list each ledger row a scene cites whose `used_in` does not name that scene, so a new label's row is on record before the fact review.
