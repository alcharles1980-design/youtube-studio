Script sha: 2f73a22d3af7
Claims sha: a9c5cd8e9cd6
Revision: 919bbfaf
Claims blob: 8141c51c59fcd5d3a8e2ac817f4f324d99fdcdad
Spoken sha: a030b872033a
Screen sha: c2ce4d59ad16
Scope: changed-lines of 2026-12-31_fact_review_draft9.md

Fact integrity: PASS

No REAL finding. No spoken word, figure, quote or date has changed since the last passing round (round 10, revision 7e7ce04c). Both new source lines are right. None of the 24 changed pictures states a wrong fact; three small points are noted below. Lines unchanged since round 10 were not checked again.

## Findings

1. Safe-but-noted. Scene for paragraph 32, or_p32_06, "more than four times what they were a year before". The new picture shows 14 equal blue books beside one book.
   - The source (c235) says "$455 billion, up 359%", which is about 4.6 times. Counted book by book, the picture shows 14 times.
   - Not REAL: it is an illustration and not a chart, the card on it says "Signed orders: over four times a year before", and seen whole the pile looks about five times as high as the single book. The art-director's handoff 37 says "about five times as tall", which is true of the height on screen but not of the number of books.
   - Optional fix: a pile of four or five books against one.
2. Cosmetic. Paragraph 51, or_p51_02. The note says "no cranes left, all buildings in use"; the picture has two tower cranes behind the dark building. It sits blurred behind a timeline card and no sentence says the cranes are gone. Fix the note, or paint the cranes out.
3. Cosmetic. Paragraph 13, or_p13_05. The note says computer tape; the wide spoked reels look more like cinema film reels. It sits blurred behind "On sale: June 1979", and nothing said or shown names the medium. For the pictures reviewer to weigh.

Findings: 3
REAL: 0

## Items

| Changed item | What I opened | Mark |
|---|---|---|
| Script and ledger | git comparison of 7e7ce04c with 919bbfaf: no difference; the live files equal the frozen copy | Unchanged |
| Screen text | Entry-by-entry comparison of `visuals/SCENES.yaml`: three changes only, the two source lines below and the "1,200 dollars" card moved from bottom left to top right | No words or figures changed |
| Source line g4 (paragraph 28): "Oracle releases and results 8-K, 18 September 2014; Oracle 10-Q, 15 December 2026; Oracle proxy statement, 25 September 2026" | Saved appointment release of 18 September 2014 (c93). Saved results release of the same day (8-K, exhibit 99.1): IaaS revenue $138 million, total revenues 8,596 (c89, c269). 10-Q row: 10,037 (c90). Proxy row: chief executive June 1977 to September 2014 (c95) | SOURCED. Every figure on the screen has its document named. The 8-K carrying the appointment release was filed on 23 September; the line dates the release, so it is right |
| Source line i3 (paragraph 40): the 10-K of 22 June 2026 dropped | 10-Q: shares 29,786 and senior notes 9,951, sum 39.7 billion; 8.65% notes due 2046. SEC company data: buybacks 36.140 + 19.240 + 20.934 + 16.248 = 92.562 billion; sales to May 2021 40.479 billion | SOURCED. No figure on this screen rests on the 2026 10-K, so dropping it is right |
| Counts shown: or_p11_04, or_p17_03, or_p34_03 | Four chairs and four mugs for "Ellison and three other men"; three equal wedges, one pulled away, for "almost a third" (31.1%, c53); five blocks for "five years" | Agree with the words |
| Dates and places: or_p07_05, or_p13_03, or_p22_01, or_p41_02 | No date, name or maker shown; the 1970s and 1991 rooms show nothing that contradicts the words | Nothing asserted |
| The other repainted pictures (paragraphs 24, 28, 29, 30, 34, 36, 39, 40, 41, 42, 48) | Looked at each. No readable company name, logo, number or named place. or_p24_05 shows a closed book and a gavel and adds no charge beyond the spoken line. or_p40_03 is an unnamed row of stone columns | Nothing asserted |
| Picture files | The sha256 of all 24 changed photographs equals `visuals/media_manifest.json` at this revision | Match |
| Recorded sentences | `voice/sentences.json`: all 176 entries are in the script word for word; the old passage 46 lines are gone | Agrees on paper; I did not listen |

Note on the count: the brief to me said about 27 pictures; the manifest shows 24 photographs (18 with a new note, 6 repainted or cropped under the old note) and 18 depth maps.

## Tool runs

- fact_diff: 0 gone, 1 new (the name "Ellison"). It compares with draft 14; round 10 already checked that change, and nothing has moved since.
- contract_check: 0 FAIL, 59 WARN. 102 of 102 spoken numbers and 30 quotations are in the ledger, 265 evidence files match, LEDGER-CHANGED is clean. SCREEN-CHANGED is the reason for this round. CLAIM-WORDS and the two COUNTERPARTY rows (c297, c299) concern unchanged rows; the tool says those two rows FAIL at upload until `counterparty_checked` is filled in.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE are empty.
- facts_check: PASS, 121 SEC rows.

Handoff note:
1. Done: changed-lines fact review of draft 15, round 11: two source lines, 24 changed pictures, and proof that words and figures are unchanged.
2. Result: Facts: PASS. 0 REAL.
3. Open doubts: none that block; finding 1 is the one a sharp viewer could count.
4. For the next stage: fill in `counterparty_checked` on c297 and c299 before upload.
5. Definition of done met: yes, for the changed lines.
6. Suggestion: see the last line.
Suggestion: when a picture illustrates a multiple or a count, have its note state the number of objects wanted ("five books against one"), so the self-check can count them against the ledger row.
