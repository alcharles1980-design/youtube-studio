Script sha: 600673c96685
Claims sha: 7d15f9283162
Revision: a03b360
Claims blob: 2d216e079140adb5488df8e1cea24cb3121e391e
Spoken sha: 405cf30cb30a
Screen sha: ff1b24870e40
Scope: full

# SpaceX filings story: pictures review, draft 3t, round 7

Read: map.md, seams.md, the contract_check render output (six FAILs: stale reviews, an open gate-4 box and the known TIMINGS gap; none is a picture fault), every sheet, and spec.py, page_tmpl.html and source pictures where a still left a question. Charts are to scale and inside the frame (some checked from source images); Musk and Shotwell appear as name cards only.

## Findings

1. P49 S3-S4 (~7 s before the 12:02 break). Terafab's stamp "NO PROJECTS DECIDED (JUN 2026)" (y 700) outlives the cut to the orbit picture and "FURTHER OUT" (y 760) lands half over it (late P49 still); the engine keeps two stamps, so the caveat labels the satellite plan until "SPACEX'S OWN WORDS". P19, P10. **REAL**. Fix: open S3's step with `stamp('', 'ink', 3000, 3000)` before FURTHER OUT, as S2's step does.
2. P24 S1 and P49 S1-S4. `note(' ', big=False)`, used to clear a note, draws an empty box 30 px above the bottom edge (the spec promises 32+); on P49's dark pictures it is a white chip in the corner (late P49; seam_7 at 12:01.0 and 12:01.7). NEW (P23 margin). **REAL**. Fix: page_tmpl.html draws a note only when its text is not blank; re-shoot P24 and P49.
3. Hook 11-15 s, P8, P13, P47. Generic finned rockets carry real names: "ITS FIRST ROCKET" and "FALCON 1 ATTEMPT 1" beside a four-fin retro rocket (Falcon 1 had no fins), a finned Falcon 1 again in P13, and P47's "STARSHIP" one finned steel rocket with no booster. P3. cosmetic. Fix: redraw Falcon 1 slim, two-stage and finless, Starship as the ship on its booster.
4. P30 S1, "It showed a third business." The stamp sits at x 500 under ROCKETS/STARLINK while blocks() always paints the middle block yellow and AI is still landing, so the emphasis points at the wrong block (the same arbitrary yellow in P4 and P40). NEW. cosmetic. Fix: stamp at x ≈1260, frac ≈0.5; a highlight index in blocks().
5. P53. "44 / Q3 2025" is up from S0, and the 35 bar lands at 0.5 of S1, after "35 launches" is said: for ~2 s the only number on screen is not the one spoken. P10. cosmetic. Fix: open on an empty axis; `CV('launches', 1)` at ~0.1 of S1.
6. P31. The merger of 2 February 2026, while SpaceX was still private, is staged in an exchange hall with an opening bell and price board; the hall returns at P35 for the share sale, where it fits. NEW. cosmetic. Fix: a code-drawn 424B4 Note 1 page behind the SPACEX/XAI split.
7. P6 S0 and P4. Bare paper: once the band leaves, P6 S0 is one date card top-left on an empty page (seam_1, +3.0 s); P4, the first body frame, is three word blocks with the top half empty. P12. cosmetic. Fix: show S1's "Corporate information" page from S0 under the DELAWARE card; draw a rocket, dish and chip above P4's blocks.
8. P12, P18, P57. Touching or clipped boxes: the NASA page's red header shows as half-letters above the Shotwell quote; P18's "$396M ... 18 milestones added" note tucks under both split cards and covers the rocket model; P57's last two stamps overlap ~15 px and "PRIVATE MONEY, THEN NASA" touches the kicker. P5, P15, P19. cosmetic. Fix: P12 DROP the page as the quote arrives; P18 the note as a tag at y ≈700; P57 red stamp y 905→935.
9. Hook 0-3 s and P59. Fake lettering: spacex_pad_dawn has scribbles on the rocket and a signature in the bottom-right corner (in frame for about the first half-second); the pinned papers in padlocked_certificates carry squiggle headlines above the lock-up card. P1. cosmetic. Fix: paint them out.
10. Holds. seams.md lists 29 LOW holds of 5.0-7.2 s, the longest in P50 (12:08.6), P52 (12:25.0) and P58 (14:02.6); none reaches 8 s or runs into a break, so R1 and P20 pass. P20. safe-but-noted. Fix: optional, idea 2.
11. Not checked (no still): P35 S0, P49 S2 (new sentence), P19 S2, and each drawn scene's first second, where the pictures' drawn border (y ≈44-50 and 718-722 of 768) sits inside the engine's 40-727 crop and may show at zoom 1.0 (P9). safe-but-noted. Fix: stills 0.2 s into drawn scenes, or crop the borders in the files.

Findings: 11
REAL: 2

## Improvement ideas

1. Thin the phone-hostile text: P49's lease card (keep "UP TO $51.3B"; move 8.28% and 0.6 GW to the source line), P39's contract terms and P57's small mini-chart labels; size the yellow boxes of P15, P52 and P61 to their text.
2. Spend the three 7 s holds on one reveal each: "FIRST TIME" on P50's AI card, tags CEO / CTO / CHAIRMAN on P52 S0 as each is said, the first half of 2027 shaded on P58's calendar.
3. Give the two biggest turns an Analyst reaction (R7): P34 S2 (AI lost more than Starlink made) and P43 S1 (the pile shrinking).

## Verdict

The pictures follow the narration closely: charts to scale, figures matching their sentences, clean chapter seams. Two rendering slips remain, the Terafab stamp left under "FURTHER OUT" and the empty-note chip in P24 and P49, and both need a fix and a re-shoot before the full render.

Pictures review: FIX FIRST

Done: this report; 11 findings, 2 REAL, each with a fix.
Checks run: none of my own; read contract_check render (6 FAIL, none a picture fault) and seams.md (0 HIGH, 0 MEDIUM, 29 LOW).
Open doubts: finding 11's unseen moments; P49 S3-S4 timings are estimates.
For the next stage: finding 2's fix touches the shared engine (page_tmpl.html).
Definition of done met: yes.
Suggestion: have contract_check --stage render replay the engine's keep-limits per step (3 cards, 2 stamps, 1 note) and FAIL on overlapping kept stamps, a stamp outliving a cover change into a new sentence, or a blank note; that catches findings 1 and 2 from spec.py alone (NEW).
