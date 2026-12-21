Script sha: f5277baf9362
Claims sha: 463c45bccbc1
Revision: 26fa448d
Claims blob: 5a5b4bb819f2e51f82168c64e258a43f994405b4
Spoken sha: ffa225f5754f
Screen sha: 4e110450d561
Scope: full

# Pictures review, 2026-12-17-spacex-filings-story, draft 4, round 13 (cold, fresh context)

Inputs read: map.md, frame_fill.txt, the render contract check, hook/early/late/break stills, and the cut stills every 0.5 s (sheets 00-168). Times below are cut times (phone-720p.mp4).

## Findings

1. **P53 S1 (launches, 863.5-872 s).** The chart panel is blank for 2.5 s (863.5-865.5, axis only). At 866.0 only the "35 / Q3 2026" bar shows, and the picture cuts away at 866.5. The "44 / Q3 2025" bar only shows ghosted inside the cross-fade (868.5-869.0). The 872 card says "35 LAUNCHES" alone, so the voice's "down from 44" is never readable. **P22 / P27, REAL.** Fix: draw both bars from the chart's first frame (44 on the left, 35 on the right), hold for 2.5 s or more on S1, and remove the empty-panel step.
2. **P53 S2 (Starlink revenue per subscriber, 873.5-880 s).** Only the "$83 Q3 2025" bar shows (873.5-876.5). The later bars ($66, $69) only show in the cross-fade at 877.0, then the conference room takes over. The "paid less" comparison never shows clearly, and the second and third bars carry no period. **P22 / P27, REAL.** Fix: show all the bars, each with its quarter, before the MEANS stamp, and hold for 2.5 s or more. (Findings 1 and 2 look like one cause: the chart's later steps are timed after the scene change.)
3. **Big-number cards: the subtitle prints over the headline.** "$13.7B TO $27.1B" over "ALMOST DOUBLE..." (P45, 657.5-659). "HAVE SIGNED UP FOR" over "SOME OF IT ALREADY PAID FOR..." (P46, 672-675). "SPACEX'S SALES" over "JULY TO SEPTEMBER 2026" (P51, 838.5-839.5). **P15 / P5, REAL.** Fix: add a line gap under the headline in that card layout, or shrink the headline, then reshoot all three.
4. **Kickers run into the card edge.** "NEW SATELLITES (STARLINK V3, A PLAN" loses its closing bracket (P48, 731-738). The last digit of "NAMEPLATE COMPUTE, 30 SEP 2026" sits on the border (P49, 756-757.5). "A CHIP PLAN WITH TESLA AND INTEL" and "AUGUST 2026: TEXAS ANNOUNCED ITS" touch the right edge (P49, 785-786.5). **P23 / P15, REAL.** Fix: size each card to its kicker, or shorten the kicker (for example "STARLINK V3 (PLAN)").
5. **Repeated backgrounds.** The brass scales with coins and a rocket appear in about nine stretches between 742 and 807 s, and again at 943-945. The archive aisle appears at 703-720, 810, 814-822 and 831. The crane field appears at least six times (721-792). The stormy launch pad appears at 613-625 and 840-844. The world map appears at 5:50 and 847-862. **P13 (at most twice), REAL.** Fix: give P49 (gigawatts, the Apollo lease, Terafab, orbital compute), P50 and P52 their own backgrounds.
6. **Card blink.** Between steps, the built cards fade out to the bare background for 1.5-2.5 s, then come back with one more card. Examples: 715-716.5, 719.5-721, 729-730.5, 734-736, 739.5-741.5, 744.5-747, 749.5-751, 758.5-760, 763-765, 768-769.5, 778-779, 782.5-784.5, 787-788.5, 795.5-797.5. A number card is taken away before it can be read: "0.6 GW" is up only 747.5-749.0. The blinks also lift the pace count without adding anything new to look at. **P27 / NEW, REAL.** Fix: keep the cards up and change the picture underneath them, or cut to a new picture that carries its own text.
7. **Half-empty paper panels.** "ONE OF THE RISKS THE PROSPECTUS LISTS" (P52, 858-859.5) has a small quote in one corner and about 70% of the panel blank. "NASA'S HISTORY OF THE 2006 DEAL" (P61 S0, 993-995.5) is about 75% blank. "BUILDING THE COMPUTING" (P49, 756-757.5) is blank on its right half. The frame-fill check counts these panels as filled. **P12, REAL.** Fix: use the centred document-card layout that the 860 s card uses, or enlarge and centre the quote.
8. **Chapter breaks.** At each break the label shows alone at +0.5 s. The new scene's first card arrives at about +1.0-1.5 s, while the label is still up (break stills 1-5; 650.5, 811, 921). No three-layer fade. **P21, safe-but-noted.**
9. **The Apollo wording differs from card to card.** "AN APOLLO-LINKED INVESTOR" (760, 941) against "AN APOLLO-MANAGED ENTITY" (756, 770-777). The voice says "an investment vehicle linked to ... Apollo". **P10, cosmetic.** Fix: use "APOLLO-LINKED" on every card.
10. **P54, Tesla committee (880-893).** The factory is full of generic sedans with radiator grilles, which reads as a petrol carmaker, not Tesla. **P8, cosmetic.** Fix: draw grille-less electric cars.
11. **P52, the 82.3% pie** sits on a world map with flight arcs. The map has no link to shareholder votes, and it is the same map used at 5:50. **P13, cosmetic.** Fixed by finding 5.
12. **P40 S1 waterfall (547-549).** The bars are to scale (+5.2, -1.2, -3.3), but no closing bar or label shows the +$705M result the voice states. The next picture is the table. **NEW, safe-but-noted.** Fix: add a "+$0.7B" end bar.
13. **map.md prints raw HTML** (`card </div><div style=...`) for every picture card instead of its words. About four in five cards cannot be checked from the map for P6 / P10, so I checked them against the stills. **NEW, safe-but-noted (tooling).**
14. **Not checked.** I read sheets 00-100 (0-605 s) in full, but my notes from that pass were lost when the images were cleared. I rechecked only a sample (sheets 00, 02, 04, 47, 62, 78, 91 and break stills 1-5), so the first ten minutes are checked less thoroughly than the rest. I made no side-by-side face check against `visuals/refs/` (P24), because the brief lists no approved references. The end-screen logo near the top edge (1002-1009) is hidden by the sheet labels. **safe-but-noted.**

Findings: 14
REAL: 7

## Improvement ideas

1. Add a chart-completion check: for every chart scene, take a still 0.3 s before the scene's cut and FAIL if any bar or label the plan defines is not fully drawn. This would have caught findings 1 and 2.
2. Teach frame_fill to measure the bare area inside a white document panel, not only the background. This would have caught finding 7.
3. Add an overlap test inside each card (the subtitle box must not intersect the headline's ink) and a kicker-width test against the card width. These would have caught findings 3 and 4.

## Verdict

The cut is fast, well sourced and mostly clean. But two charts never show the comparison the voice makes, three big cards print text over text, kickers clip, and the same backgrounds recur well past the limit. These are visible on a phone and should be fixed before Albert watches.

Pictures review: FIX FIRST

Suggestion: run a "last frame of every chart scene" still check (every planned bar and label drawn and held for 2.5 s before the cut), and make map.md print card text instead of the raw HTML.
