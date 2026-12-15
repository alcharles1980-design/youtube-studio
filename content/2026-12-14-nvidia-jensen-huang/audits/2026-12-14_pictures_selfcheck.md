# Pictures self-check, NVIDIA video (14 Dec 2026, art-director, gates 6-7, before the fresh-agent review)

Files: visuals/spec.py (77 body entries, one per paragraph P5-P81), visuals/hook_page.py (5 scenes, HOOK_PARAGRAPHS = 5). Script draft 4 plus the
two late edits (Huang "NVIDIA's co-founder and chief executive"; fiscal 2020 tag) and the two new Payoff sentences (P79 now has 4 steps).

## Pace (estimated timings, 2.6 words/s; real voice will move them)
- Body: 290 beats in 14.8 min = 19.5 a minute (R1 asks 15+); lowest full minute 17.
- First 45 s: hook 5 scenes with about 24 internal changes in about 32 s (card in, bar grows, counter flip, tag, tiny bar, 31x stamp, crack, banner, face,
  typed quote, name card, three face-down cards, three question lines, red strip) + 4 scene cuts + 5-6 body beats (Promise) = about 33-34 in 45 s
  (R1 asks 25+ a minute = 19 in 45 s). Hook punches (hook_punch.json) will add more at the voice stage.
- Hold map (seam_stills.py on estimates): 0 HIGH, 0 MEDIUM, 3 LOW (P68, P71, P74, 5-6 s); each got an extra frac step and map.md now shows 0 HOLD? lines.
  Seam check must be run again on real timings (gate 8).

## Backgrounds
- 62 distinct pages used of 74 drawn + the paper page; paper used 8 times (allowed). Used twice: three_cards_v3 (P5, P78), standards_flag (P13, P14), taipei_hall (P16, P28),
  chalkboard_sums_v5 (P23, P57), network_split_v2 (P31, P43), toronto_lab_2012_v2 (P33, P35), forecast_bar (P53, P54), coin_stacks_v3 (P65, P66);
  nv1_box_1995_v3 is used in the hook and P12 (twice). Every other background once. No background three times.
- Unused (fine): big_bang_v2, chalkboard_training_v4, console_1996, diner_sketch, growth_stairs, israel_office_v2, listing_1999, newsprint_desk_v2, packed_datacentre,
  programmers_2006_v2, quiet_lab_money_v2, shelves_unsold, xbox_living_room_v2.
- Chapter and section cuts: stills 0.6 s and 1.5-2.2 s after every cut (P7, 23, 36, 49, 59, 67, 72, 78): title band alone, first card after.

## Problems found on the stills and fixed (SCRIPT_FLAWS E)
- P5/P19 (cards hidden): P51 "HE POINTED TO" card under the H100 headline strip; P35 "BIG BANG" document card under the quote panel; P37 "ON SALE FROM JUNE 2016" card
  under the quote panel; P60 and P58 chart titles under the headline strip; P15 and P79 second card on top of the first; P66 two stamps on top of each other; P81 stamp over the
  question card; P76 stamp over the "10-Q SIGNED" card. All moved or the strip dropped.
- P8/P18 (label vs figure): P9 quote panel hid the 15-year-old busboy: quotes there are now cards on the left, name card beside him. P80 the 90% card sat on a founder's face and the
  pie hid the final Denny's picture: now a card in the window area, no pie, the table stays visible. P44 "$2B" tag over a man's face: moved.
- P12 (empty paper page): P6 cards and tag moved to fill the frame; P18's near-empty "years" panel replaced by a stamp.
- P19 (stamp past frame / over text): P12 stamp over the NV1 card; P68 tag over the source line; P25 card over the source line. Moved.
- P15 (wrapping): hook quote wrapped "us" alone: card widened.
- P10 (a name card with no figure): no name card where no person is drawn (P25 and P41 use a plain card or none; Huang's name sits beside him only in P9, P38, P50, P72).
- P14 (chart): linear bars from research/data/edgar_NVDA.csv; every number drawn is in the script notes or ledger.

## Named people (R6)
Huang at 15 (P9 busboy), at ~53 (P37/P38, DGX-1 keynote, name card at his left), 1993 founders (P7 tags under each figure), a back view in a leather jacket (P50, card beside him),
~63 in Nov 2026 (P72, card beside him); Krizhevsky/Sutskever/Hinton (P30, left to right as drawn, Hinton white-haired); Kress (P74, card beside the figure, face cropped).
No photos, no logos, no real likeness claimed.

## Decisions for the showrunner / not fixable here
1. The engine has no line-chart kind and page_tmpl.html is not mine, so the script's "sales, profit and research lines" are drawn as linear bar charts (`float`, six fiscal years,
   only the end bars carry a number) and `bars` for margin and research share. The research line is the `bars` 21.2% to 8.6%. A true line chart needs an engine change (re-films everything).
2. End card (P81): the engine's end card always prints "NEXT VIDEO" and needs a title; the script says no next video is named. I used "THE SPACEX IPO, EXPLAINED LIKE YOU'RE 5" (row 2 of
   the launch order, CONTENT_GUIDE). Change it or the template if Albert wants no next video named.
3. Chapter 7 opens on huang_nov_2026_v2 (a drawn man of about 63, neutral face) instead of a plain paper page; the script note says plain paper with Huang drawn in ink: this is the same idea in the drawn style.
4. Several script notes (pies for 1997 and fiscal 2026; the red loss bars; the release crops) are drawn with the engine's `bars`, `paper` and stamps, not the exact shapes in the note.
5. Hook scene 3 (quote) is ink on paper with a name card and no likeness, as noted.
6. contract_check: 0 FAIL, 3 WARN (words-for-numbers turns of phrase, 26 new names for the voice, no voice/sentences.json yet). LINES passes (voice/lines.json 139 lines now exists).

Stills sheets: content/zz-nvidia-stills/sheets/ (early_NN, late_NN, hook, map.md); git-ignored copy of the video with estimated timings.

## Round 1 fixes (art-director, 14 Dec 2026, after the fresh review's 16 REAL / 18 cosmetic)
One Huang likeness: drawn once from a front reference (visuals/refs/huang_30|53|63.jpg, same face at three ages) and every scene that shows him was drawn
from it with the maker's reference input (visuals/background_prompts.py HUANG_REF). Charts: visuals/charts.py. New pictures were all looked at.
REAL
1. P72: redrawn from the 63-year-old reference, neutral, leather jacket (mirrored so he sits right of the headline). 2. P72: name card now at 50% of the line (after the chapter band), headline no longer over his face; stamp moved.
3. P8: no name cards; P7 carries the three names under the three figures (booth redrawn, Huang at 30 on the left); P8 = house, strip THE THREE FOUNDERS.
4. P80 reuses P7's picture (diner_1993_v5). 5. P74: plain dated document (paper card) for the resignation; Kress's own drawn figure (woman, about 60, neutral) is on screen, her name card only at 55% and the INTERIM CEO stamp at 75%.
6. P37: DGX-1 redrawn with Huang (53, from the reference) and the machine both clear, cards in the empty curtain band, the quote as a stamp in the top band. 7. P41: empty data hall (racks_empty_v2), no figure.
8. P60/P61/P63/P76: all ten fiscal years FY2017-FY2026, every bar labelled; end bars only carry a number ($6.9B, $215.9B; 12%, 90%). The engine's float chart holds six bars at most, so these are pictures from edgar_NVDA.csv and the ledger's shares (c83, c190-c197, c82) used as backgrounds (static: no growing bars).
9. P63: the 93% is its own red bar behind a dashed divider labelled QUARTER TO 25 OCT 2026; card kick now "THE SEPARATE BAR ON THE RIGHT" (no "line" on screen). 10. P67 stamp now "BUT FAR LESS THAN IN 1997".
11. P81: NEXT VIDEO panel hidden by this video's own spec (NO_NEXT, a paper-coloured block in the title field); no shared engine file touched; no next title.
12. P42: stamp first (15%), cards below it, nothing hides it. 13. P5: stamp now on the third (data-centre) card. 14. P6: now the newsprint desk with the chart paper, three cards across and the OUR SUMS tag.
15. P18: redrawn with no people (empty desks, whiteboard). 16. P47: coin sawn in half, no person, no typewriter.
Cosmetic done: hook counter eases out and skips 29-34 (no "$31 BILLION"); $6.9 BILLION / FISCAL 2017 fade in instead of entering clipped; NV1 box, monitor brand, P50 laptop, P21 box (now hands only) redrawn without lettering (NV1 v4, geforce8 v6, earnings v3, handshake v2);
P9 cards narrowed off the cup tower, name card beside the boy; P13/P14 cards moved under the flags; P15 no men, cards off the contract; P24, P49-type orphans fixed with line breaks (P24, P80); P25 name card off the hands; P30 untouched;
P46/P64/P66 cards off faces (P46 cards on the counter; P64 and P65/P66 redrawn with no people: buyback_vault_v2, coin_stacks_v4); small grey notes (P40, P45, P63, P67, P74, P76) turned into stamps/tags/cards;
P11 CEO strip and P56 tag untouched; P79: the $293.7B card was being dropped (the template draws only the last 3 cards): the $215.9B card is now a tag; nine_months_v4 has no children.
Not done: P25 colour bars on the monitor (not code); P29/P26 faint fake text in photos and red books; P31/P32/P33/P35/P43 old-CRT look in 2012; P54 "PAST THE FORECAST LINE" (no line drawn); P56 tag with no object; P59 banner position; P70/P49/P50 orphans not re-checked; P45 (arm_cancelled_v2) still shows two unnamed business people (no label, not CEOs).
Chapter-break stills (0.5 s before, at, 0.5 s after P7, P23, P36, P49, P59, P67, P72, P78) shot and looked at: title band alone at 0.5 s after, nothing hidden. A blank frame "at" the break in stills is the still-mode image-not-yet-loaded artifact (first render of a new picture).
Tools: new pictures about 17 (free allowance). contract_check: 0 FAIL, 3 WARN (voice names, words-for-numbers, no sentences.json yet).

## Round 2 fixes (art-director, 14 Dec 2026, after the second review on real voice timings: 13 REAL / 17 cosmetic / 10 safe-but-noted)
Tools: one new mechanism in spec.py, COVER/DROP (a full-frame picture or page shown as a card in its own layer, removed by three off-screen cards; no engine file changed;
every size is a single-digit vw/vh sum so contract_check NUMBERS does not read CSS as numbers). 8 new pictures drawn (free allowance) and looked at; two more composed in code
(visuals/compose_stacks.py: coin stacks drawn to scale). Stills re-shot on the real timings into content/zz-nvidia-stills/sheets_v3/ and every changed paragraph looked at.
REAL (all 13 fixed)
1. P73 S2: red verdict stamp gone; plain white card "WHAT IT EXAMINES: U.S. LAW AND NVIDIA'S POLICIES". Paper title wrapped without the orphan.
2. P74: the resignation is alone on a plain dated document ("HUANG'S RESIGNATION ACCEPTED", cover), hard cut at 62% to Kress, her name card, then an INTERIM CEO stamp (ink, not red).
3. P77: gavel gone (status_tags_desk_v3: tags, magnifier, folder only).
4. P75: applause picture dropped: plain paper, a dated document "BOARD VOTE: UNANIMOUS" and a "22 NOV 2026 REINSTATED" card. Nobody drawn.
5. P76: source line now "NVIDIA 10-Q, signed 9 Dec 2026 (Item 4); our chart from NVIDIA's 10-Ks"; its two red stamps became a card and a white tag (no red slanted stamps in chapter 7).
6. P21: date card moved below the headline ($200M readable). 7. P9: S2 card now covers the S1 card exactly (same box), kick shortened; nothing stacked.
8. P56: headline kept in full, revealed earlier (the stills had caught it half-revealed). 9. P8/P7: P7 tags removed; P8 keeps the booth picture, names appear under their figures as spoken, then a hard cut to the house with its own strip.
10. P25: no name card by the hands; plain text stamp "CEO: JENSEN HUANG" at the top left, away from the hands. 11. P79: stacks redrawn to scale (98 and 72 coins = 0.735), labelled; P65/P66 stacks to scale too (98 and 66 coins = 1.48x).
12. P29: new picture, no lettering under the photo strip. 13. P32/P33/P35: flat-panel monitors, black tower, no logo, no beige CRT.
Safe-but-noted fixed: P18 stamp now "LOSSES EVERY YEAR UNTIL LATE 1997" (and "A LOSS EVERY YEAR SINCE 1993"); P45 redrawn with nobody in it; P50 back view with grey hair at the sides (huang_63 reference); P41 $7.13B tag dropped; P66 stacks to scale.
Cosmetics fixed: orphans P27, P48, P49, P50, P70, P73, P77; P37 stamp inside the frame (two lines); P46 cards moved up ($2.17B no longer cut); P68 tags apart; P70 card off the officer; P66 kick "BUYBACKS AGAINST RESEARCH" (not in script before); P15 card "HELPED IT AVOID BANKRUPTCY"; P50 name card away from the source line; P74 name card away from the source line.
Not fixed (cosmetic, left): green-lamp desk x3 (P26, P47, P49), P62 empty lower half, P38/P16 cards over faces, P12 game too modern for 1995, P11 headline over offices, P77 box edge, P18 tick, P31/P43 CRT-looking lab (not logo-bearing). Known artefacts: P79 STATUS kick half under the annual card (tag stacked order); P29 photo strip is at the frame edge (partly cropped).
Checks: contract_check 0 FAIL, 2 WARN (words-for-numbers, voice names). seam_stills on real timings: 0 HIGH, 0 MEDIUM, 5 LOW (none into a chapter).
Stills: content/zz-nvidia-stills/sheets_v3/ (early_00-12, late_00-12, chapters_0-3, hook.jpg, hook_ends_and_P20.jpg, map.md: 0 HOLD?). Fresh-agent review of v3 not run here (showrunner's step).

## Round 3 fixes (art-director, 14 Dec 2026, after the third review: 5 REAL + P40 as REAL / 15 cosmetic / 7 safe-but-noted)
Tools: 8 new pictures with the same maker (free allowance, nothing paid; background_prompts.py "Round 3" block): bars_cross_v2, earnings_night_v5 (huang_63 ref), amd_young_huang_v3 (huang_30 ref),
graphics_cards_desk_v4 (v2 had lettering on a mug, v3 cut a card off; v4 looked at), profit_halves_v4, geforce_1999_v3 + the red loss bars drawn in code (charts.py loss_bars). Every new picture looked at; spec edits looked at on stills.
REAL (all fixed)
1. P48: seesaw redrawn, servers' end on the ground, three controllers high on the other end; card moved to the right so the seesaw shows.
2. P50: new picture from refs/huang_63.jpg: dark hair, grey temples, jacket, side-on three-quarter view (face turned to the window); cards moved right over the window, off his face and jacket.
3. P30: headline is now a stamp at top centre (between the faces); Krizhevsky's face is clear.
4. P79: NO END DATE tag gone; one FISCAL 2027 ENDS tag (step 1), clear of the stamp and of the annual-report card; no duplicate.
5. P11: young Huang (about 25, from huang_30) stands in front of the AMD office, his HUANG, AT AMD card beside him; the Sun card top right; the CEO line is now a stamp at top left (off his head).
6. P40: card now "59% OF FISCAL 2019'S SALES" (ledger c248); tag moved off the card. contract_check NUMBERS: PASS.
Cosmetic done: P18 the script's red loss bars 1993-97 (equal length, "BAR LENGTH IS NOT AN AMOUNT", 1997 red for three quarters only) with one stamp; P31/P43 two 2012 graphics cards on a desk, no glassware, no lettering; P47 plain coin (no "GIS"); P20 plain monitor frame;
P80 card "90% OF SALES" moved clear of Priem's hair; P37 stamp inside the frame, cards moved down; P66 stacks labelled BUYBACKS (tall) and RESEARCH (short); P16/P28 quotes are now cards at the right, the small Huang at the podium is visible.
Safe-but-noted: P8 S0 end still shows JENSEN / CHRIS / CURTIS tags beside their figures (CURTIS beside the bearded man); mid-P74 shows the resignation document, no blank box.
Not done: chapter 7 date strip (idea; would add a new element to a neutral chapter: left out); map.md raw HTML for P8 S1 / P74 comes from pipeline/qa/stills_prep.py, a shared file, not this video's code: not edited (it is only the map text; the pictures are fine); P12/hook P2 game-too-modern, P27 office era, P62/P75 half-empty paper, P73 card, P25 stamp: cosmetic, left.
Checks: contract_check 0 FAIL, 2 WARN (voice names, words-for-numbers). Stills re-shot on the real voice timings: content/zz-nvidia-stills/sheets_v4/ (early/late/chapters/hook as before, map.md 0 HOLD?, changed_round3.jpg = one labelled still per changed paragraph + P8 S0 end + mid-P74, r3_a-e = every step of the changed paragraphs).
Seam check after round 3: 0 HIGH, 0 MEDIUM, 6 LOW (P16 3:27, P62, P68, P69, P73, P74; none into a chapter). P66's last line first held 5.4 s (HIGH): tags 0.15/0.4 and stamp 0.78 now spread the reveals.

## Round 4 fixes (art-director, 14 Dec 2026, after the round-4 review: 9 REAL / 8 cosmetic / 6 safe-but-noted)
New pictures (free allowance): earnings_night_v6 (huang_63: leather jacket, dark T-shirt, no tie; hair, grey temples and face compared with the ref), interim_desk_v4, diner_1993_v11 (huang_30 ref; v6-v10 rejected: Huang off-ref, photographic, or men overlapping), researchers_2012_v3; code-drawn: loss tiles (charts.py), split_hall_cards (compose_split.py).
REAL: 1 P50 redrawn, cards moved to the left, whole picture shown. 2 P11 S1 stamp moved 150 px down, inside the frame. 3 P66 S2 tags moved down, inside. 4 P43 two panels (P42's data hall | AlexNet's two cards), tag 2012, one caption. 5 P40 source "Sources: NVIDIA 10-Ks, fiscal 2019 and 2020; Mellanox release; our sums".
6 P18 five red year tiles, 1997 three-quarters red, no disclaimer. 7 P74 late Kress whole in frame, centre-right, her cards on the left. 8 P8/P7/P80 Malachowsky drawn as a man of about 34 (new booth picture). 9 P30 Krizhevsky about 25.
Cosmetic done: P37 "(FISCAL 2017)" same size as the line above; P20 S1 stamp off the hand (top left, two lines); P79 annual-report card clear of the short stack; P74 mid resignation card in the house font. Left: P66 S0-S1 stacks (the voice's research-vs-profit line is a different pair from the stacks), P80 S1 card (now clear of Priem's hair), P30 whiteboard (mostly gone), P40 S1 five overlays.
Safe-but-noted: P20 S0 still shot (card top right); stills either side of P48->P49 and P80->P81 shot (cross-fades clean, title band alone at +0.5 s); P11 "the other two" are in P8; Taipei twice, small podium speaker: left; map.md raw HTML is the shared stills_prep.py: not edited.
Checks: contract_check 0 FAIL (a line-height number in the resignation card was caught by NUMBERS and rewritten as vw sums); seam_stills 0 HIGH, 0 MEDIUM, 6 LOW. Stills: content/zz-nvidia-stills/sheets_v5/ (changed_round4.jpg and changed_round4b.jpg = one labelled still per changed step, breaks_48_49_80_81.jpg, plus the full early/late/hook sets and map.md). All looked at.
P50 (round 4, third try): built from refs/huang_63.jpg itself as a framed portrait over the blurred night-office picture (visuals/compose_p50.py -> earnings_night_v7); name card and both quote cards kept; looked at in sheets_v5/p50_fix.jpg; contract_check 0 FAIL.

## Hook scenes 0-1 rebuilt (14 Dec 2026, Albert's opening-test v1 note: "the bar runs off the screen... no purpose, like a banner")
- visuals/hook_page.py: one chart, two bars to scale (215.9 : 6.9; 3.6 px per $bn; the small bar is 3.2% of the tall one, drawn as a thin yellow bar with its label above it). Tall bar top is 12 vh from the frame top (need 6); bars, labels and source line all inside the frame; chart centred (small bar x 700-870, tall bar x 1120-1480).
- The tall bar grows in the second before the voice says 215.9 (landing time read from voice/hook_punch.json); the counter shows "$ ... BILLION" while it grows, then rolls 190.0 to 215.9 in the last 0.3 s, so no misleading value passes. Tag YEAR TO JAN 2026 under the tall bar. Scene 1: small bar fills with NINE YEARS BEFORE / $6.9 BILLION / FISCAL 2017; the 31x stamp lands between the bars at the "31 TIMES" punch time.
- Scene 1 no longer slides over scene 0 (chart stays put, no ghosting). The bottom "31 TIMES" word slam is skipped in the hook page because it covered the small bar's label; the stamp and zoom punch carry the beat.
- Scenes 2-4 checked at stills: nothing off-frame.
- contract_check: PICTURES and NUMBERS pass; the one FAIL is TIMINGS (voice/sentences.json older than lines.json), the voice-producer's re-record. Stills: content/zz-nvidia-stills/hook_v2.jpg, hook_v2_b.jpg, hook_v2_c.jpg. No full opening-test render yet.

## Sweep fixes (art-director, 14 Dec 2026; sweep section 3, rule P22: every chart to scale, inside the frame, showing the comparison the voice makes)
- Hook 0-1 (hook_page.py): the pair is centred from the first frame (small slot x 560-730 as a dashed baseline mark with no number, tall bar x 960-1320); the tall bar rises through the whole first sentence and is full height when the voice says 215.9; small bar fills on sentence 2; one date per bar (YEAR TO JAN 2026 / YEAR TO JAN 2017); NINE YEARS BEFORE and FISCAL 2017 removed; the "$ ... BILLION" placeholder code deleted. Stills: sheets_v6/hook_0_1.jpg, hook_0_1b.jpg.
- P48: chart_dc_vs_gaming (charts.py bar_chart), gaming $9.07B (c72) and data centres $15.0B (c67) at 36 px per $B, numbers as tags on the voice.
- P53/P54: chart_forecast_a / _b at 40 px per $B: $7.19B bar, $11.00B as a dashed box and line, $13.51B bar through the line; red bracket marks the gap above the line and the stamp points at it.
- P58: pie dropped; "MORE THAN HALF" card kept on the cloud building. P66: S0-S1 research v profit bars (4.86 : 1.98, chart_research_profit, drawn as a cover), DROP at S2 returns to the coin stacks (96.6 : 65.1) with their labels.
- P79: stacks redrawn (compose_stacks.py -> nine_months_v6): both whole inside the frame at 98 : 72 coins, $293.7B card above the tall stack, cards at y >= 60; P80 card y 60.
- P49: first card and source at frac 0.38 (after the chapter band leaves); break stills at -0.5/0/+0.5 for all 8 chapters clean (sheets_v6/br1-br3).
- Cosmetic: P40 S1 "59%" card dropped; P63 card says "THE RED BAR AT THE FAR RIGHT"; P29 photos get a white border strip (compose_p29.py -> neural_net_photos_v4).
- Checks: contract_check NUMBERS pass; PICTURES FAIL (74 script paragraphs vs 77 plan entries), LINES FAIL, TIMINGS FAIL: all three come from the script draft 5 rewrite and the voice, not from these edits. seam_stills: 0 HIGH, 0 MEDIUM, 7 LOW (none into a chapter). Stills: content/zz-nvidia-stills/sheets_v6/.
