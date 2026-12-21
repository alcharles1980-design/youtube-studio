Script sha: 06907713904d
Claims sha: 0d177b930cbd
Revision: 93f85c7
Claims blob: 53bf3959520a28f234fbac426e1f52e25e9ff317
Spoken sha: e35209679a5b
Screen sha: 85f78adc9502
Scope: full

## Findings

1. P57 S4 (payoff): bars "$19.6B BUILDING" / "$14.6B TAKEN IN" (sales) under "BUILDING RUNS AHEAD OF CASH IN" show a $5B gap; the voice means operating cash ($9.6B, P42), a $10B gap. The bars' date hides under the kicker. P10, REAL. Fix: draw P42's pair there (CASH FROM THE BUSINESS $9.6B, BUILDING $19.6B, ABOUT $10B GAP, JULY-SEPTEMBER 2026), below the kicker.
2. Breaks 2, 3, 4, 6, 7: at +0.15 s the outgoing paragraph's base picture, not its last frame, fades under the band (three-cross chart, landing booster, Starlink-only bar, P42's gap chart, data centre). Break 8 fades into the payoff's answers (PRIVATE MONEY, NASA are in P57's background) under the question. P21, REAL. Fix: fade from the last frame or hard-cut at breaks (render-engineer); open P57 on an empty staircase.
3. P11 S1-S2, P57 S4: tags placed under a chart cover never show (tags render beneath covers): "53%", "SILICON VALLEY", "NEW MONEY SINCE JUNE 2026". P11's 27-word sentence then holds 9.4 s, and "OUR ARITHMETIC" lands on the sourced $454M. P5, REAL. Fix: draw "53%, OUR ARITHMETIC" into cots stage 1, "SILICON VALLEY" as a stamp; drop P57's tag.
4. P16: the stamp "A PAYSLIP, NO NAME ON IT" is a stage direction, shown over P6's incorporation certificate. NEW, REAL. Fix: delete it; draw the nameless payslip as P16's picture.
5. P50 (seam 49/50): the band "WHAT COULD GO WRONG" and "GOOD NEWS, SAME FILINGS" share the frame. P6, REAL. Fix: band "GOOD NEWS, THEN WHAT COULD GO WRONG", or chapter 7 from P51 (scriptwriter).
6. P15, P20, P57 S3: one picture for 10.6, 10.2 and 9.4 s; P15 ends chapter 1. R1/P20, REAL. Fix: P15 tick at "the fourth try", FAA plate ~0.3 into S1, a late stamp ~0.75; P20 quote card at "a feat"; P57 stamp "BONDS: $25B, 26 JUN 2026" at "its bonds".
7. P42 S0 [your e], P51, P59: text alone on blank paper, with a corner face in P51 and P59 (the P12 example); P51's kicker "A RISK PAGE" names an undrawn page. P12, REAL. Fix: P42 S0 on data_centre_hall (used once); draw P51's risk page and P59's padlocked share certificates, no lettering.
8. P51 [your d, P55]: the red tag "CUSTOMER A / NOT NAMED" beside the Analyst makes our narrator the customer, and repeats the card. P8, REAL. Fix: delete the tag.
9. P60: "ABOUT / $19.6B" (EchoStar's price) is unlabelled and repeats the hook's building figure, which the Sources keep out of the voice. R3/P10, REAL. Fix: show "UP TO $8.5B OF ECHOSTAR DEBT PAID OFF" instead.
10. P21 (seam 21/22): the kicker hides the reuse chart's title, so "ABOUT 650 / OVER 540" carry no unit or date. R3/P5, REAL. Fix: redraw that title below the kicker, or a stamp "LAUNCHES TO 31 MAR 2026".
11. P19 S3, P34 S2 [your a, P38]: "78 CREW MEMBERS FROM 20 COUNTRIES, BY 31 MAR 2026" (45% into a 6-word line) and small-print "AI BUILDING SPEND 2025: $12.7B OF $20.7B" (85% into the last line) are up 1-1.5 s by the plan. P27, REAL. Fix: crew stamp from S3's start, replacing "DRAGON CARRIED PEOPLE TOO"; drop the AI note.
12. P36/P37 (seam 36/37): the same vault either side of the chapter-5 cut, captions "AND GENERAL PURPOSES" then "THE REST: FEES AND GENERAL PURPOSES". P13, REAL. Fix: give P36 its own picture (a drawn prospectus page, cards on it); the vault for P37 only.
13. P55: "COMMITTEE DISSOLVED" touches the card below, which ends about 2 vh from the bottom. P23, REAL. Fix: card y~740, stamp y~600.
14. Rulings; your P31, P32, P38, P54, P55, P59, P60 are our P27, P28, P34, P50, P51, P55, P56. (a) 170 MISSIONS, 26 SATELLITES acceptable: dated, sourced, on their sentence, 4-8 s up (one "V3" on P47's frame is enough). (b) Acceptable: right, to scale, unspoken; $1.8B / $5.2B / $7.6B would add to the hook's $14.6B at a glance. (c) All acceptable: 2.2x is in P46, a second lock-up date would confuse, Terafab is never introduced. (d) The Starship card is acceptable: a chart scene carrying the spoken $3B. P10/P27, safe-but-noted. Fix: none needed.
15. charts.py draws P49's compute plate (Apollo-managed lease up to $51.3B, Terafab), P46's backlog panel and P38's revenue lines; spec.py places none, so the Apollo lease and Terafab appear nowhere. R14, safe-but-noted. Fix: compute in P49 S0, or record the cut.
16. Dragon drawn as a sphere, free-floating under "BERTHED" (P17, P19); finned Falcon 1 (P8, P13); P28/P29 cards blink as the cover lands; P28 "OPERATING RESULT" reads into "GROWING SLOWLY"; P39 "$1.25B A MONTH" sits under Cursor, "90 DAYS NOTICE" lacks its apostrophe; P57 "SHARE AND BOND BUYERS" overruns its box; P30 highlights STARLINK at "a third business". P3/P15/P19, cosmetic. Fix: a cone-shaped Dragon docked to the station; add cards with the cover; move or drop those stamps; a smaller box label; the stamp under AI.
17. P38 fits two charts into about 5 s (P27 edge); 28 LOW holds remain; seams.md gives P50 9.0 s despite a stamp at 55%; SCREEN-CHANGED still needs the fresh fact review. Not checked (no still): P52's pie, P19's last stamps, fades at ordinary paragraph ends. P20/P27, safe-but-noted. Fix: re-measure on the real voice.

Findings: 17
REAL: 13

## Improvement ideas
1. A contract_check lint: FAIL a tag at or after a cover in its paragraph, a kicker over a chart cover, a chapter background already showing later steps, and a number with under 2.5 s left.
2. map.md names each cover and lists its chart's words; fade stills at every paragraph that ends on a cover.
3. A drawn object on every paper page, and the payoff drawn with the numbers the voice uses.

## Verdict
The charts are to scale, dated and sourced, but the payoff draws a gap the voice does not mean, overlays under chart covers never appear, and six chapter cuts flash a stale picture or the answers. Fix the 13 REAL findings, then re-shoot those scenes and all eight breaks.

Pictures review: FIX FIRST

Done: pictures review, draft 3o round 1; this file only.
Checks run: none by me; read contract_check render (2 FAIL: SCREEN-CHANGED, PICTURES-REVIEW), the hold map, the map and every still; spec.py and charts.py read because map.md prints covers as raw HTML.
Open doubts: P50's hold figure; whether ordinary paragraph ends fade the same way.
For the next stage: art-director (1, 3-13), render-engineer (2); finding 5 touches a chapter title in the script.
Definition of done met: yes; every REAL has a fix (no score for a pictures review).
Suggestion: NEW: contract_check --stage render should FAIL a tag placed at or after a COVER in the same paragraph (tags render under covers, so P11's "53%" and "SILICON VALLEY" never show).
