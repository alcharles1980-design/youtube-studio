Script sha: 2f8a3a0bb954
Claims sha: 3d82466a47a2
Revision: 2b32ecb6
Claims blob: 0c21f28b62b3c51f46da1058c59bb1fa22374506
Spoken sha: 506539708c38
Screen sha: ad68e1ce9563
Scope: changed-lines of 2026-12-28_fact_review_draft5b.md

Fact integrity: FAIL

One on-screen headline is false as written (finding 1). Every chart, sum and map figure on screen matches its source, and the spoken words are unchanged. Fix first.

## Findings

1. **REAL (N19, i088), scene p28.3 in `visuals/SCENES.yaml`, both pictures, 5:46 to 5:51.** The headline is "2025: no paid mission" and the tag is "No revenue flight in 2025", then "Model: none in 2025". Neither picture names Starship.
   - As written, the screen says SpaceX flew no paid mission in 2025. The prospectus says it completed 170 missions that year (424B4 lines 4532 and 7857, row c20), and its rocket business had $4.1bn of sales (c27).
   - The voice says "It had not yet flown a single mission that brought in revenue", where "it" is Starship. The screen dropped that scope word.
   - Rewrite: headline "Starship: no paid mission yet"; first tag "Starship: no revenue flight by end of 2025"; second tag "Starship (model)".
2. **Safe-but-noted, p57.3.1:** "Building costs more than the cash coming in". The voice says "the cash the business itself produces". Over nine months the share and bond money also came in, about $110bn against $48.1bn of building. Rewrite: "Building costs more than the business's own cash".
3. **Safe-but-noted, p34.1.1:** the list title "What the AI business sells" is in the present tense, but the four items describe 2025 (voice: "that year"). By the third quarter of 2026, renting out computing power was a main driver (c140, and p39.1 on screen). Rewrite: "What the AI business sold in 2025".
4. **Safe-but-noted, p39.3.2:** "After three months, either side may walk away". The agreements need 90 days' notice (c141). The draft 5b review counted that notice as shown on screen; the v5 pictures no longer show it. Rewrite: "After three months, either side may leave on 90 days' notice".
5. **Safe-but-noted, p61.1.0:** "Every figure: a dated source", with the voice adding "shown on screen". The documents are dated, but 32 scenes print a source line with no date: 24 say only "SpaceX 424B4" plus a section (p20, p23, p24, p26 to p29, p31 to p34, p36, p52, p59) and 8 say "NASA SP-2014-617" plus a chapter. Add "11 Jun 2026" and "2014" to those lines.
6. **Safe-but-noted, p21.2.1:** "One reflown 34 times by March 2026" sits on a June 2024 photo from the GOES-U launch (`sources.yaml`). Nothing we hold says this is the record booster. Give it the p20 treatment, for example "Photo: NASA, another booster landing, June 2024".
7. **Safe-but-noted, p47.2 headline:** "A first paying mission". The release says "first revenue-generating Starship mission", and the load was SpaceX's own Starlink satellites, so "paying" can suggest an outside customer. The second tag has it right. Rewrite: "First mission with revenue, SpaceX says".
8. **Safe-but-noted, thin rows (N15):**
   - c204's quote is only the row label; the $83 is in the table under it (release lines 395 onward) and is right.
   - c205's `says` holds the 2029 target, but its quote does not; the saved excerpt does ("as soon as 2029").
   - c206's note says "-$4.5bn" is shown; the picture draws "minus $4.5bn". The sum is right as drawn.
9. **Cosmetic, source lines that miss a document:**
   - p28.3 needs the Q3 release (c87); p13.1 the 2006 FAA report; p54.1 the 424B4 (c175).
   - p06.1 and p07.2 panels show 2006 events, which need the FAA report or NASA SP-2014-617.

Findings: 9
REAL: 1

## Items

**Changed ledger rows, each opened in its saved file**

| Row | Check | Mark |
|---|---|---|
| c202 | Quote word for word in the hearing excerpt; speaker and date shown on the p07.1.1 card | SOURCED |
| c203 | NASA SP-2014-617, printed page 50, lines 4979-4982, word for word; now in the Sources line for p7 | SOURCED |
| c204 | Release table: $69, $66, $83, so Q3 2025 is $83 | SOURCED; quote thin (8) |
| c205 | Louisiana release, 25 Aug 2026: Vermilion Parish, Pecan Island dateline, 2029. The pin is marked approximate in the ledger | SOURCED; quote thin (8) |
| c206 | 1,211 + 3,295 = 4,506; 5,211 - 4,506 = 705 | SOURCED, own sum |

**On-screen words and graphics**

| Scenes | Checked | Mark |
|---|---|---|
| p00, p05, p38, p42 to p45 | $19.6bn, $14.6bn, $5.6bn, 12%, 36%, 52%, 75%, $9.6bn, about $10bn, $100bn to $90bn, $2.18, 91c, 29c, $13.7bn to $27.1bn, $13.8bn to $48.1bn; the hook's split bar (49/51) matches 9.631 of 19.593 | SOURCED |
| p11, p17, p25 to p29, p33 to p35 | $396m, $454m, $1.6bn and 12 flights, $3.9bn, $11.4bn, $4.4bn, $4.1bn, $3bn, -$657m, $10.4/14.0/18.7bn, $2.6bn, $4.9bn, -$6.4bn, $85.7bn | SOURCED |
| p28.3 | Scope word missing | OVERCLAIM (1) |
| p37, p39, p40, p46, p49, p50 | $25bn, $93.5bn, $6.5bn, $1.25bn x 12, +$5.2bn, -$1.2bn, -$3.3bn, $705m, $28.4bn to $63bn, 2/3, 0.6 to 1.7 GW, $51.3bn, $16.8bn, $1.2bn to $2.4bn, $431m | SOURCED |
| p51 to p53 | 34.5%, about 82%, 44 to 35 launches, $83 to $69 | SOURCED |
| "Who has paid" cards | 2002, August 2002, August 2006, 2020, June 2026 (c203, c129, c09, c18, c37, c45) | SOURCED |
| Maps; p36 list | Four places; four Use of Proceeds phrases, in order (424B4 lines 4011-4014) | SOURCED |
| Quotes on screen | Rohrabacher, Shotwell, "many deemed impossible", "the largest LEO constellation in existence", the Musk, orbital and Tesla quotes, "Customer B" | SOURCED, word for word |
| NASA photo credits | Every NASA photo's month matches its `sources.yaml` record; models and earlier flights are labelled, except finding 6 | SOURCED |

- **First / largest (N20):** p15, p19.2, p23 and p47.2.1 name who claims it. p50.2 keeps "in SpaceX's published figures".
- **People:** no accusation words; living people are shown as labelled painted portraits.
- **Disclosure:** p39 names Anthropic, whose model wrote this review.

## Tool runs

I read the four attached outputs and did not re-run them. I also ran read-only scripts of my own: all 160 quotes with a saved file were found in it (spacing and table marks ignored). I viewed all eleven picture sheets.

- **contract_check:** 0 FAIL, 6 WARN; own sums agree. LEDGER-CHANGED names c203 to c206, all opened above.
- **fact_diff:** 0 gone, 0 new; three Sources lines changed, each now naming the right rows.
- **ai_tells:** KNOWN-WRONG and SAME FACT TWICE are empty.
- **facts_check:** no saved data pulls, so nothing to compare.
- **Not done:** no web links opened (the prompt bars it); c202 and c205 rest on saved excerpts.

Handoff:
1. Done: fact review of the v5 on-screen words and rows c202 to c206; this file only.
2. Checks run: see Tool runs.
3. Open doubts: none on the spoken facts.
4. For the next stage: fix finding 1, then re-render that scene; findings 2 to 5 are short wording edits worth making in the same pass.
5. Definition of done met: yes.

Suggestion: have the screen-words check fail when a scene's spoken line starts from a pronoun ("It had not yet...") and neither the headline nor a tag names the subject.
