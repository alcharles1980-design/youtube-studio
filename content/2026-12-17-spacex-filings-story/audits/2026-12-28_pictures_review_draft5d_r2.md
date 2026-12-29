Script sha: 2f8a3a0bb954
Claims sha: 5049c0cf0ffa
Revision: 2719b352
Claims blob: 69965f0e1cdbecbd717812407db5dea8823c4113
Spoken sha: 506539708c38
Screen sha: 52c818f275fe
Scope: full

Pictures review, draft 5d, round 15. All 247 pictures were looked at on sheets 00 to 10, with the hook, chapter-break and build-up sheets. Twelve doubtful pictures were opened at full size.

## Findings

1. **P40, p40.2.1 (9:20.5, "Only Starlink was paying its own running costs"). P29 / NEW. REAL.** At full size this is a grey slab bigger than the tower blocks, hovering just above a city's rooftops, with a row of roof solar panels on it. It is meant to be a satellite, but it is not in space and nothing on the picture says what it is. The label reads only "Paying its own running costs". A viewer sees a giant floating roof: an obvious defect, and it shows nothing the voice says.
   Fix: replace `v5u_p47.jpg` with a plain Starlink picture not yet used (a dish on a home or a boat, or a satellite against black space). Label it "Only Starlink paid its own running costs".

2. **P8, p08.1.0 (1:31.0, "Its first rocket was Falcon 1"). P29 / P8. REAL.** The label "Falcon 1" sits on an island with no rocket anywhere on it. Bare labels elsewhere name the thing shown ("Satellites", "Homes", "Airlines"), so this one reads as the island's name, on the very line that introduces the rocket.
   Fix: change the label to "Falcon 1 flew from Kwajalein Atoll" (supported by the FAA rows in claims.yaml). A small white rocket on a pad would be better still.

3. **P16, p16.1.0; P46, p46.1.2; P19, p19.2.0. R6. Safe-but-noted, needs a decision.** These NASA photos show recognisable real people. p16.1.0 is the strongest: two faces fill the right half for 4.7 s beside "Regular work pays wages". The owner's wish is "real people only as painted portraits". If that covers unnamed NASA staff as well as named people, all three break it and must be swapped. If it means named people only, they can stay.
   Fix: settle it before the render. The cheap swap is a NASA photo of hands, backs or cargo.

4. **P44, p44.2.0 and p44.2.1. P10. Cosmetic.** "Rockets: about 91 cents per $1 sold" and "Starlink: about 29 cents per $1 sold" do not say 91 cents of what. With the sound off, they could be read as cost or profit. The voice and the chart 3 to 5 s later make it clear.
   Fix: "Rockets: about 91 cents built per $1 of sales", and the same for Starlink, matching p44.1.1.

5. **P47, p47.1.2 and p47.2.0. NEW. Cosmetic.** Two pictures in a row are both labelled new-generation Starlink satellites, but one is an orange double panel and the other a grey slab with a blue wing. They look like different machines.
   Fix: use one design for both.

6. **P60, p60.2.0. NEW. Cosmetic.** The arrow beside "Mostly new shares" points left, off the edge of the card, so it links to nothing.
   Fix: replace the arrow with the words "paid with", or point it up at "Airwaves".

7. **P49, p49.2.0. P29. Cosmetic.** "Nearly tripled in a year" is about computing capacity, but the picture shows people assembling instruments under huge yellow lamps.
   Fix: use a hall of server racks.

8. **P37, p37.1.0. P29. Cosmetic.** Two bells and a stray pipe carry "Eleven days after the sale". The stock-exchange bell idea is not explained, and the pipe looks like a generation error.
   Fix: crop out the pipe, or use a calendar-style graphic from 15 June to 26 June.

9. **P13, p13.1.0. NEW. Cosmetic.** The rocket has fins at both ends and an open, engineless tail.
   Fix: crop to one end, or regenerate.

10. **P17, p17.1.2. P8. Cosmetic.** The pointer for "Dragon capsule" lands on the outer cylinder that carries the solar panels (the trunk), not on the capsule.
    Fix: move the point down to the capsule body, next to the station.

Findings: 10
REAL: 2

**The open tool lines, judged on the images**
- **TEXTFIT: false reading.** The "?" marks belong to empty cards and are replaced when each card fills. No finished still shows one over text. "T-Mobile" and "Starlink" on the phone (p24.3.0) are separate lines. "Starlink" there is too small to read, but the main label carries the point.
- **FRAME: false reading.** The stills it names that I could match by time are open sky, sea, space or a dark blurred background behind a full graphic. None looks empty to a viewer.
- **MOTION: false reading.** The regions are 0.2 s over the limit, and the half-second hook stills show new text or a new picture throughout.
- **SHOTS: true as a count, not a viewer problem.** The longest wide runs (P17 to P21) are different events and places. p20.1.1 and p20.1.2 are two moments of one landing and read as a sequence.
- **VARIETY, LAYOUT, UNIQUE:** judged on the new limits only. There are about 4 pictures a paragraph (247 over 62), no scene picture appears twice, and the longer holds are graphics that build, the longest 10.9 s.

**Also checked, no finding**
- Bar heights look in proportion to their figures.
- The chart figures I traced to claims.yaml agree: $83 and $69, 44 and 35, -$657m, 0.6 and 1.7 GW, 34.5%, $13.7bn to $27.1bn, $13.8bn to $48.1bn.
- Chapter breaks are clean: the old scene fades down before the new headline appears.
- No flashing is visible on the stills, and headlines, labels and credits are readable.

**Not checked**
- Portraits against approved references: there is no `visuals/refs/` folder for this video. The Musk portraits look like one man throughout, and `memory/DECISIONS.md` records the owner's approval of the Musk style and the Shotwell portraits.
- Real motion and flow: stills only. How graphics begin was seen for the 17 in build_up.jpg and those in the hook.
- `scripts/rules.py` was not run: this reviewer has no command tool. The rule pages were read directly.
- The contract check also says the fact review is out of date for these screens. That is a separate gate and still open.

## Improvement ideas

1. p42.1.1 says "The number we started with" over a pair of gloves. Put "$19.6bn" large on that picture, since it is the call-back to the opening.
2. p48.1.0 shows a swamp under "thousands of flights a year". Adding "Louisiana" to the label would link it to the map that follows.
3. p21.2.1 says "34" three times (headline, card and label). Drop the card and let the booster fill the frame.

## Verdict

The film is vivid, varied and clear, and its charts are its strongest part. Two pictures still need a small fix before the render: the slab over the city (p40.2.1) and the island labelled "Falcon 1" (p08.1.0).

Pictures review: FIX FIRST

Handoff: art-director
1. Swap the picture at p40.2.1 and change its label.
2. Change the label at p08.1.0.
3. Get a decision on recognisable people in NASA photos (p16.1.0, p46.1.2, p19.2.0).
4. Findings 4 to 10 are optional; 4 and 6 are quick text changes.
5. After the fixes, only the changed pictures need another look.
Suggestion: have the picture check list every label that is a bare name (such as "Falcon 1") beside the picture's own description, and flag it when the named thing is not in the description.
