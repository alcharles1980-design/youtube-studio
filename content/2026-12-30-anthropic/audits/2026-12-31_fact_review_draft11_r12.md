Script sha: 544645ae1875
Claims sha: 1df9d2976f18
Revision: 6b509777
Claims blob: 87283c30a7656bfba2c5457ba0283457786932be
Spoken sha: e220eef4f669
Screen sha: 134bb20f4622
Scope: changed-lines of 2026-12-31_fact_review_draft11_r9.md

Fact integrity: PASS

Facts: PASS. The one fault from round 21 is fixed, and the fix brought in no new error.

**What changed since d1e534e4.** The git diff on `visuals/`, `script.md` and `claims.yaml` shows one wording change: the tag on h01.0, "Money going out" to "Promised spending". It appears in two files, `visuals/parts/00_hook.yaml` and `visuals/SCENES.yaml`, and both now agree. Script and ledger are unchanged. The frozen copy has the same text files as the worktree.

**What was looked at.** h01.0, h01.1 and h01.2 in full, each against row c81, the saved prospectus and a still. The words of all 25 opening screens were re-read once on fresh stills of the built page (`WORK/art9/film/hook.html`). The page now in the v9 film folder is the same file, byte for byte. The finished v9 film was not seen: it was still being made. Body screens were not re-read.

## Findings

1. **Safe but noted. h01.2 (20.4 to 22.3 s), "Nearly all for computers" under "Now, the spending" (carried over).** No word on this screen says the money is promised. A viewer has just read "Promised spending" and "About $900bn, promised spending", and the voice is still in the same sentence, so it is understood correctly in the film. As a still on its own it could read as money already spent. Do not use this frame alone in a Short or a thumbnail.

2. **Safe but noted. h01.1 (17.2 to 20.3 s), "About $900bn", has no source line on its own screen.** The line "Facts: Anthropic final prospectus (424B4), 18 Nov 2026." comes up on the next screen, h01.2, at 20.4 s. The figure and the source are right; only the timing is late. At the next edit, show it with the figure, as was done for h00b.0.

3. **Safe but noted. h04b.0 (47.5 to 50.3 s), "A trillion dollars a year of computers" (carried over).** "Supposed" is in the headline on the same screen, and the voice opens with "Suppose". Keep tag and headline together.

4. **Safe but noted. h03b.1, "26%", has no period on its own screen (carried over).** The screen before it, under the same headline, says January to September 2026, and so does the voice.

5. **Cosmetic. Visual note, `script.md` line 7 (carried over).** It still asks for the small print "COMMITTED SPEND, THE PROSPECTUS CALLS IT". The film says "promised spending", which matches the voice.

Findings: 5
REAL: 0

## Items

| Scene | On screen | Row and source opened | Mark |
|---|---|---|---|
| h01.0 | "Promised spending"; headline "Now, the spending" | c81; prospectus: "aggregate committed spend of approximately $900.9 billion" | SOURCED: "promised" is a plain word for "committed"; the tag corrects the headline on the same screen |
| h01.1 | "About $900bn"; "promised spending" | c81; $900.9bn. The filing's parts add up: 319,993 + 17,400 + 451,200 + 105,700 + 6,600 = $900.9bn | SOURCED (finding 2) |
| h01.2 | "Nearly all for computers" | c81: "substantially all of which is related to compute and infrastructure" | SOURCED (finding 1) |
| h00 | $17bn of sales in three months; July, August, September; "Sales, not profit" | c48: $16,956m | SOURCED |
| h00b | $41m, $386m, $4.6bn; the three together against $17bn | c43, c44, c45: 41 + 386 + 4,585 = $5,012m, under $16,956m | SOURCED |
| h02 | "Money goes in"; "Follow the money"; the question | none needed | no claim |
| h03 | "The computer bill and the share sales" | names the next two facts | no claim |
| h03b | January to September; "Our sum"; 26% at most | c230 / c71: 4,812 / 18,808 = 25.6% | SOURCED (finding 4) |
| h03c | Amodei, chief executive; June 2025, April 2026, November 2026 | c227, c265: named as a seller in both tender offers; c112: 3,378,378 shares on his own line of the table | SOURCED |
| h04 | "The computers could sink him"; "The danger: buying too many"; podcast, February 2026 | c28, saved transcript | SOURCED |
| h04b | a trillion dollars a year; $800bn of sales; "supposed" | c28: "$1 trillion a year"; "if it's even $800 billion" | SOURCED (finding 3) |
| h04c | the bankruptcy quote; "Supposed case" | c28, word for word | SOURCED |
| h05 | "The risk of going bankrupt" | c28 and the same interview: "I can't buy $1 trillion a year of compute in 2027" | SOURCED |
| h05b | "We're buying a lot. We're buying a hell of a lot." | c30, word for word | SOURCED |

What a viewer takes from h01: Anthropic has promised to spend about $900bn, nearly all on computers. That is what the filing says. "Promised" does not say the money has gone out, or that every dollar is locked in; the filing says about $186.2bn of it can be ended or depends on conditions.

Claims made in words: no "first", "record", "never" or "because" was added. Quotes, people and deals: none changed.

## Tool runs

- ai_tells: KNOWN-WRONG and SAME FACT TWICE are both empty. Nothing new, because the spoken words did not change.
- fact_diff: 0 gone, 0 new. Its reworded Sources lines (c155, c157) are not in the opening.
- contract_check: 0 FAIL, 41 WARN. SCREEN-CHANGED is what this review answers. LEDGER-CHANGED passes.
- facts_check: no saved data pulls in this video.
- By hand: the git diff above, and 27 stills of the 25 opening screens, saved outside the repo.
- Seen while reading: `sessions/costs.csv` gained the film helper's cost lines. This review did not touch it.

Handoff
1. Done: the h01.0 fix checked, its neighbours checked in full, the other opening screens re-read. Facts: PASS (0 REAL).
2. Checks: as listed under Tool runs.
3. Open doubts: none on the facts. The finished v9 film has not been seen by this review.
4. Next stage: save this review, then the opening review on the v9 film. A change to any screen word makes this stamp out of date.
5. Definition of done met: yes, for the changed tag and the opening's words.
6. Suggestion: see the last line.

Suggestion: NEW: have contract_check warn when a screen that shows a ledger figure has no source line on that same screen (h01.1 shows $900bn about 3 seconds before its source appears).
