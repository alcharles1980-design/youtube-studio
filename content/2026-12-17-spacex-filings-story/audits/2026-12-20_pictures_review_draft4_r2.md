Script sha: f5277baf9362
Claims sha: 463c45bccbc1
Revision: 5139fcb8
Claims blob: 5a5b4bb819f2e51f82168c64e258a43f994405b4
Spoken sha: ffa225f5754f
Screen sha: 0c7894756911
Scope: full

# Pictures review, SpaceX filings story, draft 4 (pictures_v3), cold reviewer

Inputs read: the contract check (render), map.md, frame_fill.txt, seams.md, hook.jpg, the six hook_every_0.5s sheets, early_00-09, late_00-09, break_1-8; channel/RULES.md (incl. R17), SCRIPT_FLAWS.md section E, Albert's v2 notes. There are no drawn real people, and `visuals/refs/` does not exist, so P24 does not apply. The map quotes most cards as raw HTML, so every screen was judged from the stills.

## Findings

1. **All body paragraphs: the same office in about 80% of the stills, and the same props, layout and motion throughout (R17, P13; REAL).** By my count 46 of 58 early stills and about 48 of 58 late stills sit on the same drawn office or boardroom: a window with a city skyline, a bookshelf and a desk. Props repeat too: the brass scale with coins and a toy rocket (P4, P5, P22, P28-30, P33, P40, P61), the hourglass of coins (P11, P42, P43, P45, P55-57) and the stepping stones over a river (P13, P23, P34, P52). The white-yellow-black three-box chain with red arrows carries about 16 paragraphs (P4, P9, P16-18, P22, P26, P27, P30, P31, P35, P37, P39, P47, P48, P55). Nearly every change is the same cross-dissolve. This is the "same cards, same animation" pattern Albert named at 03:55 and 03:58. The VARIETY check passes only because it counts layout ids, not settings or props. **Fix:** give each chapter its own setting, and use the office in no more than a quarter of the screens. Keep each prop to two uses at most. Replace half the three-box chains with other forms: a map, a document close-up, a timeline, a full-frame scene with one caption. Mix in hard cuts, pushes and pans.
2. **P47-P49, P24, P39: the story's own subjects are never shown (R17 documentary imagery; NEW; REAL).** Starship's first orbital flight (P47) plays over a boardroom table. The Louisiana spaceport (P48 early), data centres "full of chips", Terafab and the Texas plant (P49), and the customer kinds in P24 S1 (airlines, ships, phones) all appear as cards over the office. Only P48 late (satellites) and P49 late (orbital compute) show the thing named. **Fix:** draw a full-frame scene for each, captioned with the existing card: Starship lifting off with satellites, a Gulf-coast launch site, a data-centre hall, a chip fab, and a plane, ship and phone with a dish.
3. **Charts on a washed-out office (R17 "never on a bare background"; PL109/PL110; REAL).** P11, P14, P15, P25, P28, P29, P38, P43-P46, P53 and P58 put the chart on the office faded to roughly 70% white. On a phone it reads as a blank pale page, which is v2's bare grid in a new colour (frame_fill gives 10 WARNs at 30-41% bare). **Fix:** place each chart on a relevant, full-strength picture, with a semi-opaque panel behind the chart only, as P27's world map and P50's Earth already do.
4. **P57 S0 (15:21.9-15:23.4): the answer shows before the question, on a near-empty frame (P6, PL110; REAL).** While the voice asks "So who has paid for SpaceX?", the only thing on screen is one small "PRIVATE MONEY FROM 2002" card at the bottom left of a faded office. The question card arrives about 1.5 s later. **Fix:** show the question card alone on S0 and move `cv_payers_0` to S1 ("First it was its founder and private investors").
5. **P11 and P29 (5:49.7): the tallest bar's label runs into the chart subtitle (P15, P19; the same class as Albert's 03:45 note; REAL).** "53%, OUR ARITHMETIC" touches "drawn to the same scale", and "+$4.4B" touches "Starlink against the rocket business". **Fix:** give the top of the chart headroom, so the tallest label ends at least 2 vh below the subtitle. Lowering the bars' maximum height or the plot area would do it.
6. **P28 (late): the stamp covers the axis labels (P19; REAL).** "$3B IS ABOUT 74% OF $4.1B ROCKET SALES: OUR ARITHMETIC" sits over the 2023, 2024 and 2025 labels and over "2025 RESULT". **Fix:** move the stamp above the bars or into the empty upper right; never put it on the x-axis band.
7. **P58 (early): a blank calendar (P25 placeholder; REAL).** An empty month grid with a blank red header carries no date and no words. **Fix:** put the three watch items on it (next results: "date TBA", 12 June 2027 lock-up, 2027 airwaves deals), or replace it.
8. **P14/P15, P4/P30, P41/P49 end: the same frames reused (P13; cosmetic).** The four-tries board ends both P14 and P15. P30 repeats P4's three-business card on the same scale. The building table closes P41 and again ends P49 before the chapter break. **Fix:** change the second use: a zoomed or moved version, or a new picture.
9. **Card-to-card dissolves leave ghosted double text (cosmetic).** It shows in the early stills of P4, P13, P24, P28, P33, P34, P40, P57 and P61. **Fix:** shorten the dissolves to about 0.2 s, or use cuts and pushes (see 1).
10. **Every chapter break (P21; safe-but-noted).** At +0.15 s the old scene, the new picture and the chapter strip dissolve together. From +1.5 s the first card shares the screen with the strip. The title does get a clean moment alone at +0.5 s, and nothing overlaps.
11. **Chapter 6, "What SpaceX says it is building", opens on P45-P46 (sales growth, backlog; safe-but-noted).** The building content starts at P47. Consider moving the break.
12. **P60 (late): the card reads "WHO IS PAYING FOR SPACEX / NEXT", with S1's shares line as its subtitle (cosmetic).** Split it into two cards.
13. **P61: the end card's right half is empty (safe-but-noted).** This is acceptable if the space is kept for YouTube's end-screen tiles.
14. **Not checked from stills:** the contract's HOLDS warnings (10:57.5-11:04.6 at 7.1 s, and 13:17.7-13:24.2 at 6.4 s, the last line before chapter 7). The PACE check measured at most 4.8 s, so the two tools disagree. The late P49 still shows S9 and not S10's "MEANS" stamp. Confirm on the render (safe-but-noted).
15. **Hook (3-12 s): the bar values count up from 0 ("$6.4", "$17.1" mid-count) (P17/P25; safe-but-noted).** The final numbers are right and hold for more than 2.5 s.

Findings: 15
REAL: 7

## Improvement ideas

1. Write a setting plan per chapter before drawing: one setting for each of the 8 chapters, with the office reserved for "our arithmetic" moments only. Then add a check that counts background families and props (not layout ids) against the quarter rule.
2. Build a scene library for the nouns of the story (Starship, Falcon 9 landing, Starlink dish on a roof, data-centre hall, chip fab, launch site, SEC filing close-up) and caption them, so the cards become captions on documentary pictures.
3. Give charts a fixed headroom zone and a no-go band for stamps, so labels and stamps can never collide with subtitles or axis labels.

## Verdict

Draft 4 fixed v2's black grid and pace, and the numbers, sources and timings read clean. But it swapped one repeated backdrop for another: about 80% of the frames are the same office, with the same props, the same three-box cards and the same dissolve. That is the repetitive, presentation-style look Albert rejected under R17. There are also three overlaps or placement errors and one blank placeholder. Score: 58/100.

Pictures review: FIX FIRST

Suggestion: extend pipeline/qa/variety_check.py to cluster the stills by background image family and recurring prop (perceptual hash on the bg layer), and extend the OVERLAP check to cover chart axis labels and chart subtitles, not only stamps and boxes.
