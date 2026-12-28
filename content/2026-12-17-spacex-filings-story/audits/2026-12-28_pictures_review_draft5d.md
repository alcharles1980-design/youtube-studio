Script sha: 07742634aeae
Claims sha: 9561087a9618
Revision: d85b17dc
Claims blob: 10e77e74f0e5e2d54858ce85708d3117cbd3e75a
Spoken sha: 506539708c38
Screen sha: d60f32a94bcb
Scope: full

Read: all 12 sheets (273 pictures), the 3 hook sheets, both break sheets, map.tsv, the tool output, graphics.yaml, build_scenes.py, V5_NOTES.md, and 7 source pictures at full size.

## Findings

1. **p04, p57, p61: our own script labels are on screen.** The line above the headline reads "Promise", "Payoff" and "Close" (sheets 0, 10, 11; both break sheets). `build_scenes.py` prints the script's section name as the kicker. NEW, REAL. Fix: no kicker for those three sections; keep "Chapter N: ...".

2. **Charts leave before they can be read.** In the opening, the $19.6bn against $14.6bn chart is complete for only about 1.5 s (still growing at 12.0 s, full 12.5 to 13.5, gone at 14.0). The "about 30 seconds" timeline (p01.1.2) is similar. The builder allows a chart to start 2.2 s, and a figure tag 1.6 s, before its picture ends. Pictures of 2.6 to 2.9 s with a chart: p00.3.0, p01.1.2, p05.2.0, p24.1.2, p26.2.0, p27.1.1, p34.2.1, p38.1.2, p42.4.1, p44.2.2, p47.1.2, p51.2.1, p52.2.0. P27, REAL. Fix: hold every chart at least 2.5 s after it is fully drawn; give these pictures about 3.5 s, or keep the chart up across the next picture.

3. **p24.2, p24.3, p47: labels sit on the wrong words.** HOMES shows while the voice says "airlines, shipping firms"; AIRLINES on "other businesses and governments"; SHIPPING FIRMS on "ordinary phones"; T-MOBILE runs into "a secure version". In p47, STILL NEW shows on "Starship reached orbit", and STARSHIP LAUNCH, NOVEMBER 2024 sits under FIRST ORBIT: Q3 2026, two competing dates. P6, REAL. Fix: start each picture on its own noun; put "Reached orbit" on p47.1.0; relabel p47.1.1 "An earlier Starship test".

4. **The same settings keep coming back.** His note 14: each setting in one passage only. P28, REAL.
   - Server aisles in seven passages: p00.3.0, p04.1.2, p05.2.1, p05.3.0, p38.1.1, p38.1.2, p40.2.0, p41.2.0, p45.1.0, p50.1.2, p51 (four in a row), p56.1.0.
   - Dragon head-on, nose open: p18.1.0 and p19.2.1 (20 s apart), p56.1.1 and p57.3.2.
   - Reams of white paper: p30.1.1, p35.1.0, p50.2.0, p52.1.1.
   - Pen on paper: p07.1.1, p11.1.1, p17.1.0, p46.1.1.
   - Hourglass: p37.2.1, p43.1.0. Round satellite stack: p27.1.0, p40.1.0.
   
   Fix: keep one or two of each; replace the rest with the thing named.

5. **Pictures that show none of the spoken words.** P29, REAL. Fix: replace each.
   - p00.3.1, in the hook: a blank blue book for "some had to come from elsewhere". Use investors or a share certificate.
   - p12.1.0: empty concrete pad for "had to raise money".
   - p39.1.0: three yellow valves for "three main reasons".
   - p40.1.1, p40.1.2, p42.4.0, p43.1.2: Dragon capsules for profit, arithmetic and "three months".
   - p56.1.1, p57.3.2: Dragon for how money is split and who pays.
   - p58.1.0: a lighthouse for quarterly results.
   - p59.1.2: a launch for "money would go to him, not SpaceX".
   - p52.2.0: one white ball among many red suggests a tiny minority, beside 82%.

6. **Fake lettering, readable full screen.** p33.3.0 (large gibberish such as "Addrtctor Lee"), p46.1.1 (garbled form), p02.1.2 (garbled chart labels, in the hook), p33.2.1 (nonsense logo on a vest), p07.1.1, p39.2.1 (garbled code). P1, REAL. Fix: replace p33.3.0, p46.1.1 and p02.1.2; blur the lettering in the rest.

7. **Screens and pages that look unfinished.** p24.3.0 is a phone with a plain chroma-key green screen; p39.2.0 purple; p60.1.2 orange; p34.1.1 blank billboards for "Ads on X". Blank paper stands for a document in p09.1.0, p33.3.1, p36.1.0. R15 (no blank pages), NEW, REAL. Fix: put a simple built screen on the phones (signal bars, a chat line) and the real document title or figure on the pages.

8. **Starlink hardware is drawn wrong.** "Starlink internet service" and most subscriber scenes show big round parabolic dishes (p04.1.1, p23.1.0, p24, p25.1.0, p26, p53.2). Labelled Starlink satellites are generic craft with two or four wings (p22.1.1, p41.2.2, p47.1.2). Starlink's usual home dish is a small flat panel, as the film itself shows in p44.2.1. NEW, REAL. Fix: flat panels at least in p04.1.1, p23.1.0 and p53.2.0; flat single-wing satellites in p22.1.1 and p47.1.2.

9. **Tall photos leave much of the frame as blurred bars.** p09.2.0, p09.3.1, p19.1.0, p26.2.1, p42.4.1, p43.1.2, p46.1.2, p53.1.0 fill about 40% of the width, with hard edges. R17, P2, REAL. Fix: crop in to fill, or use a wide photo, or a split screen with the chart on the free side.

10. **p01.1.0: "a Pacific atoll" shows steep, hilly islands.** An atoll is a low ring, which p01.1.2 shows correctly six seconds later. P29, REAL. Fix: a low, ring-shaped reef island from another angle.

11. **p33.2.1: an impossible scene.** Rows of desks and monitors stand outdoors on a bare steel frame, for "running the business". NEW, REAL. Fix: a working factory floor or launch crew.

12. **Labels cover the subject.** p57.1.0 and p39.3.0 cover the man's head; p17.1.1's card covers the cargo craft; p47.1.2's label covers a satellite. P5, cosmetic. Fix: move each to the empty side.

13. **Another rocket dominates.** In p53.1.1 (launches: 35) the big rocket is NASA's, with the Falcon small behind it. P8, cosmetic. Fix: crop to the Falcon.

14. **Opening transitions.** Between scenes the picture wipes or slides with a hard edge (6.5, 11.5, 32.5 s); he asked for soft dissolves and matched moves. Safe-but-noted: a sheet cannot show how it feels in motion. Fix: soften the edge or use the dissolve.

Findings: 14
REAL: 11

**Checked and fine:** chapter breaks dip cleanly, with no old and new text mixed (P21); every picture has a headline, a text element and a credit; charts sit inside the frame with bars to scale. Shotwell matches approved portrait 5. The Musk portraits agree with p06.1.2, though no refs folder exists to compare with.

**Not checked:** motion, the second framing on pictures over 5.5 s, and measured pace (no pack was made).

## Improvement ideas

1. Add a real map: Kwajalein, Florida, Texas and Louisiana. The film names places but never locates them.
2. Keep one "who pays" graphic that gains a payer each chapter, so p57 lands as a completed picture.
3. For money sentences, let the chart fill the frame instead of sitting small over an unrelated photo.

## Verdict

The structure now works: steady headlines, text on every picture, clean chapter breaks and many strong real photos. It is not ready to render, because production labels show on screen, key charts vanish too soon, some labels miss their words, and settings repeat against his standing note.

Pictures review: FIX FIRST

Suggestion: have build_scenes.py fail when a chart is fully drawn for under 2.5 s, when a label's own noun is not spoken during its picture, or when a kicker is not a "Chapter N" title.
