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
