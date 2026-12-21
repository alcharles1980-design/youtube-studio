Script sha: 2ccc99de7334
Claims sha: 638cf80cad2f
Revision: e7c14fa
Claims blob: e13aa18f1b8d03558377adee3b7e2e11a25da24c
Spoken sha: 9694db7bab27
Screen sha: 1038e785b8d0
Scope: full

# Pictures review, draft 3y, round 9 (fresh reviewer, 19 Dec 2026)

Inputs read: map.md, hook.jpg, hook_every_0.5s_00-04, early_00-09, late_00-09, break_1-8, the render contract check (round 9), channel/RULES.md, channel/SCRIPT_FLAWS.md section E. I judged every screen by the stills; spec.py and script.md (frozen copy) were read only to confirm a cause.

## Findings

1. **P14** - The screen says the opposite of the voice. The voice says "Only on the fourth try... did Falcon 1 reach orbit". For the whole paragraph the screen shows tags FALCON 1 / ATTEMPT 3 and A THIRD TRY / AUGUST 2008, and cards A THIRD FAILURE / THE SPENT FIRST STAGE STRUCK THE SECOND. The script's own note for this line asks for the FOUR TRIES chart. P6 / P10. **REAL**. Fix: put the four-tries chart (CV('attempts', 1)) with the ORBIT tick on P14, and move the attempt-3 drawing to the second half of P13 S1, as the script note says.
2. **P61** - The card YOUR TURN: WHICH TURN SURPRISED YOU MOST? is on screen while the voice asks "Who do you think will pay for SpaceX's next step?". The script note carries the same mismatch. P6. **REAL**. Fix: change the card to YOUR TURN / WHO PAYS FOR SPACEX'S NEXT STEP? in spec.py and in the note.
3. **P28, P29, P34, P44, P49 (S10), P53, P58** - The top MEANS stamps (M() at y 32) are cut off at the top edge and sit on the scene title, which can't be read ("...NG RESULT, 2025, DOLLARS BILLION"). Break 4 holds this into the chapter cut. P19 / P23. **REAL**. Fix: move M() at least 60 px down and push the chart kicker down to make room, or put the MEANS line in the panel's means bar, as the newer panels do.
4. **P49** - The stamp SPACEX'S OWN WORDS (1250, 930) covers the "2028" label of the orbit_plan strip (1700, 950), so the timeline reads "2026 ... AS EARLY AS" with no year. The stamp NOT ALL PAID AT ONCE, left over from the Apollo lease, is still up. P19. **REAL**. Fix: drop the old stamps at S8 and move OWN WORDS to x 130.
5. **Chapter breaks 1-6** (0:55, 2:51, 3:56, 5:47, 7:35, 10:56) - At +0.15 s the old scene, the new first card and the chapter label fade together. At +0.5 s the new card is already up beside the label. Breaks 7 and 8 do it right: the label alone on a blank page, then the first card. P21. **REAL**. Fix: give breaks 1-6 the same opening as breaks 7 and 8.
6. **P12** - The stamp IN HER OWN WORDS is drawn on top of NASA INTERVIEW, 15 JAN 2013 at the same spot, so "JAN 2013" pokes out beside it. P19. **REAL**. Fix: drop the first stamp at S2, or move the second to x 1250.
7. **P52** - The ELON MUSK name card covers the bottom of the risk-factor card, and its plain-words line "...BUYERS OF ITS SHARES" is cut off. P5 / P15. **REAL**. Fix: move the name card right (x), or remove it when PN('alone') arrives.
8. **P55** - The quote card sits on the three committee cards for the rest of the paragraph. Their titles show only as fragments ("U", "A", "O", "T", "THE TWO SIDES WERE", "SPACEX SAYS"), and the S1 card (carries on as a separate company) is hidden. P5. **REAL**. Fix: remove the quote card when the cards arrive, or place the cards below it.
9. **P46** (end) - The NEW ORDERS IN Q3 2026 card and the stamps MUCH OF NEXT YEAR'S SALES ALREADY SIGNED / OUR ARITHMETIC cover the bars' date labels (31 DEC 2025, 30 SEP 2026). P5 / P19. **REAL**. Fix: give the orders card its own step without the chart, or move the stamps clear of the axis.
10. **P45** (end) - ABOUT 3.5X stands alone beside SALES ALMOST DOUBLED, so it reads as if sales grew 3.5 times. The note says it is building spend ($13.8B to $48.1B). P10. **REAL**. Fix: change the stamp to BUILDING SPEND: ABOUT 3.5X and keep the building bars up to the paragraph end.
11. **P21** - The bars ALL ABOUT 650 / REUSED OVER 540 have no unit and no as-of date. The script note asks for ORBITAL LAUNCHES and LAUNCHES TO 31 MARCH 2026. R3 / P10. **REAL**. Fix: add the unit and the kin from the note.
12. **P57** (end) - The stamp OUR READING: THE SHARE SALE PAYS THE DIFFERENCE covers the start of the source line. P16 / P19. **REAL**. Fix: raise the stamp to about y 880, or shorten it.
13. **Hook** 3.5-5.0 s and 8.2-8.9 s - The counters show in-between values ($12.7, $19.0, $11.4, $14.5). A paused frame shows $14.5 where the true figure is $14.6. P17 / P25. cosmetic. Fix: land on the final number as the voice says it, or count in under 0.3 s.
14. **P5, P39, P49** - Stamps stay up after their card has gone: ONE DOLLAR IN EVERY EIGHT beside WHICH PAYS FOR THE OTHERS?, and OUR ARITHMETIC beside the DATA CENTRES card. P6. cosmetic. Fix: DROP() each stamp with its card.
15. **P5, P7, P24, P26, P32, P40, P42, P43, P45** (late stills) - Big black panels with text in the top third and the rest empty. P12. cosmetic. Fix: size each panel to its text, or add a drawn object.
16. **P30 / P4; P40 / P41 / P49** - The three-business cards repeat word for word, and the side-by-side table appears three times. P13. cosmetic. Fix: let P49 S10 show only the AI column highlighted, or a new picture.
17. **Early stills P4, P7, P8, P45, P47** - The stills catch re-layout moments where text is doubled or ghosted (worst: P7, where the SEC document is drawn over PRIVATE MONEY and the tag). How long these last can't be measured from the stills. NEW. safe-but-noted; not checked.
18. **P35, P43** - The end stamps touch the source line. P15. cosmetic.
19. The contract check FAILs REVIEWED-VERSION: there is no fact review of draft 3y. This is outside the pictures review. safe-but-noted.
20. There is no visuals/refs folder. No real person is drawn: Musk has a name card and Shotwell a document card (R6 allows both), so the P24 face check does not apply. safe-but-noted.

Findings: 20
REAL: 12

## Improvement ideas

1. Add a collision check for each step's end frame: the bounding box of every stamp, name card and quote card against all other drawn text (chart labels, kickers, source line) and the 3 vh edge. Findings 3, 4, 6-9 and 12 are all this one fault.
2. Use one chapter-opening template, the one breaks 7 and 8 use, for every chapter.
3. Make stamps belong to their card: when the card is replaced, the stamp goes too. Size panels to their text.

## Verdict

The pacing, chart scales and numbers check out: every chart I measured is drawn to scale, and every figure matches the voice. But P14 contradicts the voice, the closing question doesn't match the spoken one, and overlaps cut off or hide text in about a dozen places. Fix the 12 REAL findings and re-shoot the changed steps before render.

Pictures review: FIX FIRST

Suggestion: run an automatic overlap and edge check on the end state of every step (stamps, name and quote cards against chart labels, kickers and the source line) inside render_stills, and fail on any hit.
