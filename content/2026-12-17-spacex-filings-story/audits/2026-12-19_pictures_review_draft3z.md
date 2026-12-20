Script sha: 62aea94c33b0
Claims sha: 0e7131365034
Revision: 5fd5e4c
Claims blob: 44819636cbc71cea6bd67c5aa121d7938529068a
Spoken sha: 825dcd16feef
Screen sha: 1b9ef5ea628c
Scope: full

# Pictures review, draft 3z, round 10 (fresh reviewer, 19 Dec 2026)

Inputs read: map.md (image cards checked from the stills, not from their markup), hook sheet and 0.5 s hook sheets, early_00-09, late_00-09, break_1-8, the render contract check (round 10), channel/SCRIPT_FLAWS.md section E. No `visuals/refs/` folder exists in the frozen copy. No real person is drawn, so P24 does not apply.

## Findings

1. **P15 (break_2, 2:54.6-2:55.7).** The card that carries the paragraph's claim, "PRIVATELY DEVELOPED / BUILT BY A COMPANY, NOT BY A GOVERNMENT", is missing 1.0 s before the chapter 2 cut. It appears by -0.3 s and fades out at the cut, so it is readable for under 1 s. The rest of the paragraph repeats the four-tries tally already shown in P14. P27 / P20. **REAL.** Fix: bring that card in at the start of P15 S0, or show it in place of the repeated tally (cv_tally_0/1), so it holds at least 2.5 s before the break.
2. **P45 late.** The stamp "ALMOST DOUBLED: +97%" sits directly under the "BUILDING SPEND" label, so it reads as building spend almost doubling. Building spend grew about 3.5x; it is sales that rose 97%. P10. **REAL.** Fix: move the stamp under the SALES pair, or change it to "SALES ALMOST DOUBLED: +97%".
3. **P25 early.** The Starlink sales chart shows 2023 ($3.9B) and 2025 ($11.4B) with an empty "2024" slot between them, which reads as zero sales in 2024. P14 / P22. **REAL.** Fix: draw the 2024 bar from the same 424B4 table, or remove the 2024 slot and label.
4. **"MEANS:" stamps at the top edge cover the kickers.** Seen in P28 late ("ROCKET BUSINESS..."), P29 late ("OPERATING RESULT..."), P34 late ("THE AI BUSINESS AND THE GROUP"), P44 late, P53 late, P58 late, and P49's last line (break_7, "...MONEY GOES TO AI"). Each stamp sits about 3 vh from the top and overlaps the top of the kicker letters. P19 / P23. **REAL.** Fix: put MEANS stamps in the lower band, where they sit elsewhere (e.g. P9, P11, P18), or push the kicker down when a top stamp is present.
5. **Stamps on other overlays.** In P26 late, "MORE THAN ALL ROCKET SALES" sits on top of the "MEANS: STARLINK CAN PAY FOR THE REST" strip. In P34 early and late, "THE AI BUSINESS" crosses the border of the DATA DEALS card and later the "WHOLE GROUP LOST MONEY" card. P19. **REAL.** Fix: give each stamp a new x/y clear of the cards and strips, and check the changed stills.
6. **P51 late.** The Analyst face in the lower right covers the right end of the "MEANS: A THIRD OF SALES FROM ONE CUSTOMER" strip and the bottom-right corner of the black card. P15 / P5. **REAL.** Fix: shrink the face or move it left of the strip; keep 3 vh to the bottom edge.
7. **P52 late.** The second line "SHARES" of "A RISK FACTOR = A WARNING THE COMPANY MUST GIVE BUYERS OF ITS SHARES" sits on the pink box's bottom border. P15. **REAL.** Fix: shorten it to "A RISK FACTOR = A WARNING TO SHARE BUYERS", or make the box taller.
8. **P45 opening (break_6 +3.0 s and early_06).** Three seconds into chapter 6, the screen shows only a kicker, a half-faded "JAN-SEP 2026" card and an empty axis line. A third of the way in, it is still a grey, half-transparent card. Twice, a near-blank, muddy frame. P2 / P21. **REAL.** Fix: cut straight from the date card to the chart, with the sales bars drawn while S1 begins, and no long fade-out over an empty axis.
9. **P30 late** is the same picture as P4 late ("SPACEX TODAY: THREE BUSINESSES", identical captions). P13. cosmetic. Fix: change the kicker to "WHAT THE PROSPECTUS SHOWED" and highlight the AI card, so the callback looks deliberate.
10. **Half-empty card frames.** P5, P7, P12 (early), P16-P18 (early), P24 (Starshield), P28 (early), P32, P33 (late), P37 (late), P39 (late), P57 (late) and P60 (early) are a title at the top of a large empty card or page. The chapter 5 opening (break_5) shows only a small date card for 3 s or more. P12. cosmetic. Fix: give the long-held ones a drawn object or a second card.
11. **Hook 15.5 s.** The timer reads "0 SECONDS" with "FAILED" already stamped, then counts to 30. P17. cosmetic. Fix: start the stamp when the count reaches 30.
12. **P48 late.** "NEW SATELLITES (STARLINK V3, A PLAN)" comes right after P47 showed 26 Starlink V3 satellites already flown. P6b. cosmetic. Fix: "NEW SATELLITES (STARLINK V3)"; the "SPACEX EXPECTS" line already marks the 60-a-launch plan.
13. **Duplicate or clashing labels.** P40 late has "SPACEX'S OWN FIGURES" and "OUR ARITHMETIC" side by side. P58 late shows "IS THE PILE STILL SHRINKING?" twice, as a sub-line and as a stamp. cosmetic. Fix: one label in each case.
14. **P35 late.** The "$85.7B IS ABOUT 4.6x..." stamp touches the MEANS strip above it and the source line below it. P15. cosmetic. Fix: shorten it to "$85.7B ≈ 4.6x 2025 SALES: OUR ARITHMETIC".
15. **Cross-fades caught in seven stills:** P7, P8, P20, P23, P44, P45 and P47 (doubled text, ghost cards). Each is transient, but this many hits suggest long fades. P21. safe-but-noted. Fix: check the fade length (about 0.3 s or less) with seam stills at +0.15 s.
16. **P52.** The "ELON MUSK, AT THE SHARE SALE (JUNE 2026) CEO, CHAIRMAN" card sits beside a pie chart; Musk is not drawn. No ref drawing exists. P18. safe-but-noted (a deliberate no-face choice; the card names the role, not a figure).
17. **Not checked (no still):** the Dragon drawing (dragon_b, P19), the FAA document card (cv_p01_faa_0, P15), the "TWICE" card hold in P44 S3, and per-sentence cards between the early and late stills. safe-but-noted.

All numbers I could check matched the narration and were drawn to scale: hook bars, P5, P11, P21, P29, P38, P42-P46, P50, P52 and P53.

Findings: 17
REAL: 8

## Improvement ideas
1. Make one rule for stamp position: MEANS stamps go only in the bottom band, and the renderer fails when a stamp's box overlaps any card, strip, kicker or face (findings 4-6).
2. Have the seam check also capture -1.0 s and -0.3 s before each chapter cut and flag any new card that first appears inside the last 1.5 s (finding 1).
3. Have the chart builder refuse a category label with no bar, and refuse a stamp placed under the wrong group's axis label (findings 2-3).

## Verdict
The numbers on screen match the narration and the charts are to scale. But the FAA claim card is readable for under a second before chapter 2, one stamp sits under the wrong pair of bars, one chart has an empty year, and stamps and a face sit on other overlays in several scenes. All eight are quick fixes; re-shoot the changed scenes and the seam stills.

Pictures review: FIX FIRST

Suggestion: add an overlap test to render_video.py --stills (bounding box of every stamp, face and card per frame) and a "new card in the last 1.5 s before a chapter cut" check to seam_stills.py; between them they would have caught findings 1, 4, 5 and 6 automatically.
