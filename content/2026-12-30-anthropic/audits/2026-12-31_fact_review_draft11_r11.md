Script sha: 544645ae1875
Claims sha: 1df9d2976f18
Revision: cd96f21f
Claims blob: 87283c30a7656bfba2c5457ba0283457786932be
Spoken sha: e220eef4f669
Screen sha: 58e744370e7d
Scope: changed-lines of 2026-12-31_fact_review_draft11_r9.md

Fact integrity: FAIL

Facts: Fix first. One tag, on h01.0. Every figure on every opening screen is right.

Checked: all 12 opening scenes (h00, h00b, h01, h02, h03, h03b, h03c, h04, h04b, h04c, h05, h05b), 24 pictures, in the plan (`visuals/parts/00_hook.yaml`, `SCENES.yaml`), the built page (`WORK/art9/film/hook.html`, 22:16 ET) and stills of it. The v9 cloud film does not exist yet. Body rows were not re-read: script and ledger are unchanged since the last PASS.

Words that changed since 38498623: h01.0 (headline and tag), h01.1 (title and small print), h01.2 (headline only), h04b.0 (tag), h00b.0 (source line now shown). h02.0 changed its picture, so the drawn "ANTHROPIC" and "$" are gone. No other scene in the film changed a word.

## Findings

1. **REAL. h01.0 (15.2 to 17.2 s), tag "Money going out", under the headline "Now, the spending".** The voice says "It has also promised to spend about 900 billion" and the tag comes up with those words. It calls a promise an outflow. Row c81 and the prospectus say "aggregate committed spend of approximately $900.9 billion"; the row's own note says the word is "committed". The prospectus puts about $70.7 billion of it due in the 12 months after 30 September 2026, and nearly half between 2031 and 2045. The old tag ("A promise to spend") and headline ("A $900bn promise") were right. Both changed together, so no word on this screen now says promise.
   **Fix:** tag "Promised spending". It matches the next screen's small print, so there is still one wording for the promise, and the headline can stay.

2. **Safe but noted. h01.2 (20.4 to 22.3 s), "Nearly all for computers" under "Now, the spending".** The old headline kept "promise" here too. The screen has no amount, it follows straight on from "About $900bn, promised spending", and the voice is still in the same sentence. "Nearly all" is the filing's "substantially all". Alone, as a still, it would read as money already spent. The headline "Now, the promised spending" would cover all three h01 screens, if it fits.

3. **Safe but noted. h04b.0 (47.5 to 50.3 s), "A trillion dollars a year of computers".** The tag lost "Supposed case", but the qualifier is not lost from the screen: the headline "A supposed trillion-dollar order" stands over the tag for its whole stay (0.08 s behind it) and the voice opens with "Suppose he ordered". The next screens repeat "supposed". Do not crop this tag without its headline.

4. **Safe but noted. Visual note, `script.md` line 7.** It still asks for the small print "COMMITTED SPEND, THE PROSPECTUS CALLS IT". The screen says "promised spending", which matches the voice. Align the note at the next script edit.

5. **Safe but noted. h03b.1, "26%" has no period on its own screen (carried over).** The screen before, under the same headline, gives January to September 2026.

Findings: 5
REAL: 1

## Items

| Scene | On screen | Row and source opened | Mark |
|---|---|---|---|
| h00 | $17bn of sales in three months; July, August, September 2026; "Sales, not profit" | c48: revenue $16,956m, third quarter | SOURCED |
| h00b.0 | 2023 $41m; 2024 $386m; 2025 $4.6bn; source line | c43, c44, c45: revenue row, $41m, $386m, $4,585m; the source line names the right document and date | SOURCED |
| h00b.1 | the three years together against $17bn; "One quarter beat three years" | 41 + 386 + 4,585 = $5,012m against $16,956m; bars drawn to scale | SOURCED |
| h01.0 | "Money going out" | c81: committed, not paid out | OVERCLAIM (finding 1) |
| h01.1 | "About $900bn"; "promised spending" | c81: "aggregate committed spend of approximately $900.9 billion" | SOURCED: "about" and "promised" both kept |
| h01.2 | "Nearly all for computers" | c81: "substantially all of which is related to compute and infrastructure" | SOURCED (finding 2) |
| h02 | "Money goes in"; "Follow the money"; "Who ends up with the money?" | the spoken question; no amount, payer or receiver shown | no claim |
| h03 | "The computer bill and the share sales" | names the two facts that follow | no claim |
| h03b | January to September 2026; "Our sum"; 26% "at most, to serve paying customers" | c255: $4,812m / $18,808m = 25.6%; note (1), "Substantially all" of that cost is computers | SOURCED (finding 5) |
| h03c | "Dario Amodei, chief executive"; June 2025, April 2026, November 2026 | c227, c265: he sold in both tender offers; c112: 3,378,378 shares on his own line of the sellers' table | SOURCED |
| h04 | "The computers could sink him"; "The danger: buying too many"; podcast, February 2026 | c28, transcript of 13 Feb 2026 | SOURCED |
| h04b.0 | "A trillion dollars a year of computers" | c28: "it would be $1 trillion a year for five years" | SOURCED (finding 3) |
| h04b.1, .2 | compute gloss; "A supposed case"; a trillion dollars against $800bn | c28: "if it's even $800 billion" | SOURCED |
| h04c | the bankruptcy quote, with "Supposed case" | c28, word for word; capital T only | SOURCED |
| h05 | "Why he wouldn't buy that much"; "The risk of going bankrupt" | c28 and the same answer: "I can't buy $1 trillion a year of compute in 2027" | SOURCED |
| h05b | "We're buying a lot. We're buying a hell of a lot." | c30, word for word | SOURCED |

Claims made in words: no "first", "record", "never" or "because" added. Deals: none added or changed in the opening. People: no accusation word. Quotes: none changed.

## Tool runs

- fact_diff: 0 gone, 0 new. Its reworded Sources lines (c155, c157) are not in the opening.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE are both empty.
- contract_check: 0 FAIL, 41 WARN. SCREEN-CHANGED is what this review answers; LEDGER-CHANGED passes. It did not flag h01.0.
- facts_check: no saved data pulls in this video.
- By hand: a field-by-field comparison of all 58 scenes in `SCENES.yaml` with 38498623 (only h01, h02, h04b differ; the h00b source line comes from `v5/graphics.yaml`), and stills of the built page, saved outside the repo.

Handoff
1. Done: every changed and unchanged opening screen checked; Facts: Fix first (1 REAL, h01.0).
2. Checks: as listed above.
3. Open doubts: none on the figures.
4. Next stage: art-director changes the one tag before v9 is filmed in the cloud; then a short fact recheck of h01, because the screen stamp changes.
5. Definition of done met: yes.
6. Suggestion: see the last line.

Suggestion: NEW: have contract_check fail when a label tied to a promise row (committed, planned, up to, supposed) shows neither that word nor a plain equal of it in any text on the same screen, headline included.
