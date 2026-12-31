Script sha: 544645ae1875
Claims sha: 6ac139fb99b2
Revision: 1fe1d93b
Claims blob: ec45ae5eecad0c5b903fd2a4e43a7cd72d591fd1
Spoken sha: e220eef4f669
Screen sha: add03758b4c5
Scope: full

# Opening review, draft 11, round 2 (film: WORK/anthropic/opening-test-v3.mp4, 69.8 s)

How I looked: my own stills cut from the film (every 0.5 s, 140 frames; every 0.1 s around quote cards 1 and 3; close-ups), read in order; they cover the same moments as the launcher's sheets, which I did not open one by one. The voice was checked against the script, the beat plan and the silent gaps in the film's sound, not by ear. Read: contract_voice (source warnings only), pace_opening (PASS).

## Findings

1. **REAL, 24.4 to 26.8 s (P2, "who ends up with it?"). The THREE DOORS card is three empty dashed boxes with a grey "?" each.** No door is named (the plan has Front door, Side door, Back door; none is drawn), and the door photo behind is blurred until no door can be seen. On a phone it reads as a card that did not load. Flaw: P29/P30 (picture shows no word of the sentence). Fix: show the three doors sharp, print FRONT DOOR, SIDE DOOR, BACK DOOR on them, keep one "?" under each.
2. **REAL, 66.6 to 69.8 s (P5, closing quote). "A HELL OF A LOT." is fully lit for about 0.4 s.** Last word lights at 69.1 s, the voice ends at 69.37 s, the card is fading by 69.5 s and the film ends at 69.77 s. A viewer can read along, but the punchline of the whole opening gets no hold. Flaw: P27. Fix: keep the full card up at least 1.2 s after the last word, before any fade or cut to chapter 1.
3. **REAL, 55.8 to 59.1 s (P4, quote card 1). The small print cannot be read.** Eighteen words in the smallest type on screen ("Dwarkesh Podcast. Supposed: $1 trillion of computers, $800bn of sales. Hedge: protection if a bet goes wrong") share a 3.4 s card with the quote, which itself is fully lit only 58.2 to 58.9 s. The meaning of "hedge" is the part a newcomer needs, and it is lost. Then the room is bare from 59.1 to 59.3 s. Flaw: P27. Fix: cut the "Supposed" sentence (the chart at 52.9 s has just shown it), give "Hedge: protection if a bet goes wrong" its own larger line, and cross-fade card 1 into card 2 with no bare gap.
4. **cosmetic, 42.5 to 44.3 s (P4).** The headline and the tag say the same words, "THE COMPUTERS COULD SINK HIM", both on screen at once. Flaw: NEW. Fix: change the tag to "Amodei's own warning" or drop it.
5. **cosmetic, 20.0, 29.3, 36.1, 47.2 and 50.1 s.** Five server-room pictures in 70 s; 29.3 s and 47.2 s are near twins (a row of black cabinets on a pale floor, mirrored). No picture is used twice. Flaw: R19b/R19d, borderline. Fix: replace 47.2 s with a different kind of picture for "a trillion dollars a year" (an order form, a stack of invoices).
6. **cosmetic, 2.4, 12.0, 17.0, 32.0 and 39.0 s.** Each chart and big number enters through a dashed box, some with a "?", for 0.2 to 0.4 s. Together with finding 1 it looks like a placeholder flashing. Flaw: NEW. Fix: drop the dashed box from the entry.
7. **cosmetic, 5.5 to 8.0 s (P0).** An autumn tree in a shop window for "the three months to September 2026" is a weak link, and the date tag holds 1.8 s. Flaw: P29, mild. Fix: a wall calendar turned to September, tag up 2.5 s.
8. **cosmetic, 12.1 and 52.9 s (charts).** The sales chart shows "$41M + $386M + $4.6BN" but not the total (about $5.0bn), so the viewer must add it in 2.7 s. The second chart writes "A TRILLION" with no dollar sign beside "$800BN". Bars are to scale and inside the frame. Flaw: NEW. Fix: add "= $5.0bn"; write "$1 TRILLION".
9. **safe-but-noted, 50.1 to 52.9 s.** One NASA photograph is in this cut, not two. "Shown: NASA's Discover supercomputer, 2010" is under it the whole time and "Photo: NASA, May 2010" is top right; it cannot be read as the company's machine. The made-up server halls (20.0, 29.3, 47.2 s) carry no such line; under "WHERE THE COMPUTER BILL WENT" a viewer could take 29.3 s for the company's own hall.
10. **safe-but-noted, 36.1 to 38.7 s.** The one real person is a portrait with visible brushwork, labelled PAINTED PORTRAIT (small) and named; it reads as art. visuals/refs holds only dario_2026.md, no reference picture, so the face match is NOT CHECKED.
11. **safe-but-noted, quote cards.** Card 2 (59.3 to 63.1 s) is fine: fully lit about 61.3 to 62.9 s. The word lighting runs 0.3 to 0.5 s ahead of the voice on all three cards, and "that could stop me from" is spoken while card 1 fades.

Findings: 11
REAL: 3

Checked and clean: no flash or hard cut (all dissolves); no fake lettering; no cut-off or overlapping text; a headline on every picture; charts to scale; the look is realistic and modern, not cartoon, no fake depth.

## Improvement ideas

1. Make the three doors the strongest picture of the opening: they are the video's structure, and today they are its weakest two seconds.
2. Give every quote card a fixed hold of 1.2 s after its last word, set in the builder, so no card depends on the voice gap.
3. Put each definition (compute, hedge) on its own tag at tag size, never in a card's small print.

## Verdict

The opening is quick, clear and good-looking, and the numbers, labels and portrait are handled carefully. Three things a first-time viewer on a phone would notice stand in the way: the empty three-doors card, the closing quote with no hold, and the unreadable small print on the first quote card.

Opening review: FIX FIRST

Suggestion: add a check that fails when a quote card's full text is lit for under 1.2 s, when small print exceeds about 8 words on a card under 5 s, or when a card's items are all in the "empty" state for its whole time on screen.
