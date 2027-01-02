Script sha: c8aafff98fad
Claims sha: 309f5b7415ab
Revision: 110f9bdb
Claims blob: 599e7a990106d516a7a57bf7d45362139c2b53d5
Spoken sha: ba3d22e42b68
Screen sha: faae616bb8f9
Scope: changed-lines of 2027-01-02_fact_review_draft15_r3.md

# Fact review, draft 15, round 12: the changed pictures

Fact integrity: PASS

Facts: PASS. No spoken word, label, number, date, quote or source line changed since round 11. None of the changed pictures states a wrong count, place, date or product.

**What changed since round 11 (revision 62dd277c to 110f9bdb):**
- `script.md`, `claims.yaml`, `spec.py`, `hook_page.py`, `sources.yaml`, the voice files, the research files and the package are identical.
- `SCENES.yaml`: all 91 scenes are equal once the shot tags are left out (framing, place, angle, kind, tone). Those tags are the whole of the Screen sha change.
- 45 picture files differ: the 41 of picture round 8, and 4 from round 6 (p16_05, p26_03, p33_04, p41_01), which were also made after round 11's revision. I looked at all 45 beside their spoken words, label and chart.

## Findings

1. Safe-but-noted. po6, `cr_p46_04`, under `Credo's next results: no date yet`. The paper behind the card shows a line going UP. Nobody knows the direction of those results, and the picture note says "a falling line chart". The picture was the same way round before this change, it is marked as an illustration, and it sits behind a list card (chart layout). Better: a blank sheet, or a calendar with no date ringed; at least correct the note.

2. Safe-but-noted. c2i, `cr_p17_04`, `Sold at listing for $10 a share`, while the voice says the shares started trading on the Nasdaq. The new picture shows a brass bell over a crowded trading hall with confetti. No source row describes a bell or a hall on that day. It carries the ILLUSTRATION credit and replaces another invented trading floor, so it is not read as a record of the event. Better: never label it as Nasdaq or as Credo's listing day.

3. Safe-but-noted. c3b, `cr_p18_06`, `One customer: 52% of sales`. The wrapped block is many times bigger than the few boxes beside it, so the eye reads far more than half. The number on screen is right. The halves in `cr_p27_03` and the equal stacks in `cr_p44_05` show the same idea in the right proportion.

Findings: 3
REAL: 0

Round 11's nine small notes concern words that have not changed. They still stand and are not counted again here. The one to act on by date: re-check `no date yet` (c238) and Marvell's January to March 2027 on upload day.

## Items

| Changed pictures | Claim they stand under | Mark |
|---|---|---|
| p11_10, p47_02 | Six racks | Six counted in each; agrees with the ledger |
| p11_09 | Copper couldn't reach that far | Cable stops short of the server; agrees |
| p12_04 | 400G in 2018, 800G in 2024, both up to 7 metres (c220, c225) | Two coils of the same size; agrees |
| p13_03, p13_04 | 99.9% uptime, a number from xAI, Brennan says (c20) | No figure or name in the picture |
| p16_01, p16_03, p16_05, p16_07 | The bet; the whole cable; friendly rivals | One whole cable with two alike plugs; the bet is a plain stack of discs |
| p17_04 | Shares start trading, $10 (c97) | Finding 2 |
| p18_04, p18_06, p23_01 | At least $200M; 52%; leaning on one buyer | Finding 3; the others claim nothing |
| p19_05, p20_02, p20_03 | Forecast cut; the analysts' call of 1 March 2023 | Blank papers; the falling line fits the fall in sales |
| p26_01, p26_03 | Latest quarter; cables of all lengths, 90%+ | Cable only; agrees |
| p27_03, p44_05 | About half of sales (c05, c26: 51%) | Two halves, two equal stacks; agree |
| p27_04, p28_01 | No name given; our sum | Blank line, blank graph paper; no false document text |
| p29_01, p29_04, p30_01 | Low starting point; six quarters; leaned harder before | Generic; the bars are unchanged |
| p32_03, p32_05, p44_08 | Generally no long-term commitments; in some cases can cancel (c168) | Unsigned and torn blank sheets; the labels keep "generally" and "in some cases" |
| p33_04, p33_05, p36_04 | 7 or 6 metres; Marvell's claim of 12 (c127) | No length readable; Marvell's stands as a grey cable, not Credo's purple |
| p37_02, p40_07 | Pay; no cable named in SpaceX's filing (c131) | No invented document |
| p41_01, p42_01, p42_04, p42_06 | In writing; analyst's question; light to copper; longer links | Agree |
| p43_04, p45_04, p45_05, p46_04 | Praise; more buyers; reach; next results | Finding 1; the others agree |
| p07_06, p08_07, p47_01 | Credo's page; saved point; 7 metres | Laptop text is a blur; no length or logo claimed |

No changed picture shows a readable company name, logo, date or figure. None shows a recognisable person. None passes for the real xAI site or for Credo's real product: all 45 carry ILLUSTRATION.

**Ledger and sources.** All 210 ledger quotes that have a saved file were found in it again, word for word. The other 51 rows are our own sums or have no quote or no saved copy. I read the rows behind the changed pictures (c15, c20, c22, c26, c55, c97, c127, c131, c168, c220, c225, c238) against their labels. The full item list is in round 11; I did not repeat it, because nothing in it changed.

## Tool runs

- contract_check: 0 FAIL, 62 WARN. The same warnings as round 11, apart from the SCREEN-CHANGED line that this review answers. Every own sum worked out again.
- fact_diff: 0 gone, 1 new ("AI" in the hook's last sentence). It compares with draft 14; round 11 already accepted it, and the script has not changed since.
- ai_tells: KNOWN-WRONG and SAME FACT TWICE empty.
- facts_check: PASS, the SEC pull was not edited.

Handoff
Done: compared every text and scene file with round 11's revision; looked at all 45 changed pictures beside their words.
Result: Facts: PASS; 0 REAL, 3 safe-but-noted.
Next: showrunner runs `python3 scripts/review.py save fact content/2026-12-30-credo-cable-elon-musk-ai`.
Watch: finding 1 if that picture is opened again; c238 on upload day.
Not done: no live web check; no finished film seen; picture quality left to the pictures review.
Suggestion: have note_match fail when a note says a line is falling and the picture shows it rising (or the reverse), since a mirrored picture flips the meaning of a chart.
