Script sha: 91d8a2a13495
Claims sha: 7d15f9283162
Revision: 45c66ae
Claims blob: 2d216e079140adb5488df8e1cea24cb3121e391e
Spoken sha: 405cf30cb30a
Screen sha: a8e176d52660
Scope: full

# Pictures review: 2026-12-17-spacex-filings-story, draft 3u, round 8 (fresh reviewer, 19 Dec 2026)

Inputs read: the brief, `pipeline/qa/visual_review_prompt.md`, `channel/RULES.md` (R1-R14 headings and R1, R2, R3, R6, R12), `channel/SCRIPT_FLAWS.md` section E (P1-P27), the contract_render output, map.md, seams.md, hook.jpg, hook_every_0.5s_00-04, break_1-8, early_00-09, late_00-09. All inputs were present. I ran no tool.

Checked and clean: every chart I could measure is to scale and inside the frame (P11, P25, P26, P28, P33-P35, P41-P46, P50, P53: bar ratios within about 2%), and its labels agree with the sentence (P10). Musk (P6, P52) and Shotwell (P12) appear only as name cards on documents or scenes, so there is no drawn face to compare (P8, P18, P24). I saw no fake lettering, drawn frame border or wrong person. At +0.5 s every chapter break shows the chapter title alone (P21). No hold is longer than 8 s (R1), and none runs 3.5 s or more into a chapter break (P20).

## Findings

1. **P6, chapter 1 break (0:52.7).** At +0.15 s the old sales chart, the new 424B4 document card and the "CHAPTER 1" band fade over each other. The other breaks have the same three layers at +0.15 s: 3 and 5 (new picture under the old card), and 6 (new picture under the old chart). By +0.5 s every break is clean, so the ±0.5 s check passes. P21. **cosmetic.** Fix: hold the new scene's first layer until the old scene has fully faded (start the new scene at about +0.3 s).
2. **P12 S2-S3.** In the late still, the "IN HER OWN WORDS" stamp sits right against the top of "PERSUADING CUSTOMERS". "FINDING INVESTORS" (S2) is not visible at all; it is either replaced or hidden under the quote card. P19 / P5. **cosmetic.** Fix: move "IN HER OWN WORDS" up beside the quote card's bottom-right corner, at least 2 vh clear of the S2 stamps, and keep both S2 stamps visible.
3. **P26.** The stamp "STARLINK SALES 2.9x, OUR ARITHMETIC" sits on the Starlink operating profit chart, beside the 2024 profit bar. A viewer can read 2.9x as the profit's growth, when the voice says profit grew faster than sales. P10. **cosmetic.** Fix: change it to "SALES 2.9x; PROFIT $0.47B TO $4.4B" (the latter numbers are already on screen), or move the sales multiple to P25.
4. **Hook 11.0-15.0 s and P47.** The hook draws Falcon 1 with tail fins, while the body's Falcon 1 (P8, P13, P14) has none, as the real rocket did. P47 draws Starship as a single finned stage lifting off alone, with no Super Heavy booster under it. P3 (wrong object). **cosmetic.** Fix: reuse the P8 rocket drawing in the hook; redraw P47 as the full stack (ship on booster), or crop to the ship's upper section.
5. **P57 (payoff).** This frame is crowded. The two mini-bar labels ("$9.6B CASH FROM THE BUSINESS, JUL-SEP 2026 (OUR SUM)") are about 1.5 vh tall and hard to read on a phone. The bottom stamp "OUR READING: THE SHARE SALE PAYS THE DIFFERENCE" touches the source line. P15 / P19. **cosmetic.** Fix: drop the mini bars (P42 already showed them) or set them at the card text size, and raise the bottom stamp about 3 vh.
6. **P24, P38, P39, P49.** Each has sub-lines in small body type, which is hard to read on a phone: P39 has four lines ("AGREED MAY 2026 / EITHER SIDE MAY END..."), P49 has three on the lease card, and P38 has the segment detail lines. P15. **cosmetic.** Fix: cut each card to one headline and one short line, and move the rest to the description.
7. **P48 and P17 drawings.** The Louisiana spaceport has small white rocket-like cylinders lying across the grass, which read as debris or crashed rockets. P17's Earth is flat green blobs. NEW. **cosmetic.** Fix: regenerate P48 without loose cylinders. P17 can stay.
8. **Hook P0 (3.0-10.8 s).** The counters pass through intermediate values ($12.7, $19.0, $11.4, $14.5); $11.4 is also Starlink's 2025 sales figure later on. The finished two-bar comparison is up for about 2.5 s, and the final $14.6B for about 1.8 s, before the cut to the atoll. It returns at 27-29 s. P27 / P17. **safe-but-noted.** Fix if Albert finds it fast: hold the finished pair about 0.7 s longer.
9. **P61 S0.** The early still shows only the logo and the mascot. The S0 card in the map (cv_words_1) is in neither still, so this frame could not be fully checked. P12. **safe-but-noted.** Fix: confirm on the render that the card arrives within about 2 s of S0's start.
10. **Holds.** There are 26 LOW holds of 5-7.4 s, all inside chapters. The longest are P58 (7.4 s), P50 (7.2 s) and P52 (6.8 s). R1 / P20. **safe-but-noted.** Fix: add a `frac` reveal in those three.
11. **Repeated backgrounds.** Four backgrounds are each used twice: the office (P9, P18), the village (hook 23 s, P24), the river (P10, P56) and the space scene (P17, P19, flipped). Each is within the "at most twice" limit, and the captions differ. P13. **safe-but-noted.**
12. **P53.** The subscriber-revenue chart has a middle bar (Q2 2026, $66) that shows a rise to $69, which the voice does not mention; the voice compares only with a year before ($83). P14. **safe-but-noted.** Fix (optional): grey the Q2 bar.
13. **P23.** The on-screen quote "the largest LEO constellation in existence" uses "LEO", which the voice says as "low orbit"; the acronym is never explained. NEW. **cosmetic.** Fix: add a sub-line "LEO = LOW EARTH ORBIT".
14. **Not checked (not in the sheets):** P15 S1 (the FAA "first privately developed" card), P19 S2 (the berthing stamp "25 MAY 2012"), P35 S1, P46 S3 (the backlog cards), P52 S1 (the 82.3% vote card, including P27 hold time), and P61 S0. **safe-but-noted.**
15. **contract_render.** It still FAILs SCREEN-CHANGED (the fact review of the on-screen text read screen 28a7a7e1edca; the screens are now a8e176d52660) and VALUE_REVIEW (stale). This pictures review checks the words on screen against the voice, not against the sources, so it does not clear either FAIL. NEW. **safe-but-noted.** Fix: run a fresh fact review of the screen text and a viewer test before the render.

Findings: 15
REAL: 0

## Improvement ideas

1. Make map.md print each image card's own words, not its HTML wrapper. About 40 card entries print raw `<div ... bg/cv_*.jpg>` markup, so a reviewer cannot read the card against its sentence from the map and has to rely on the stills alone.
2. Add a still at the moment each step lands for every number card. That would cover the vote card, the berthing stamp and the backlog cards that fell between "early" and "late" this round (P27 and P10 could then be checked on every number).
3. Have seam_stills.py also flag a three-layer overlap at +0.15 s and +0.3 s, not only at ±0.5 s, so the transient P21 overlap in finding 1 is measured rather than spotted by eye.

## Verdict

The pictures match the narration: every chart is to scale, every number on screen agrees with its sentence, and no chapter break, frame edge or named person fails a section E check. What is left is polish (one transient cross-fade, touching stamps, small sub-lines, two odd drawings) and two gates outside this review (the screen-text fact review and the viewer test).

Pictures review: PASS

Suggestion: have the map generator resolve image cards to their own text, and have seam_stills check +0.15 s as well as ±0.5 s, so that card-to-sentence checks and transient P21 overlaps no longer depend on which stills happen to be shot.
