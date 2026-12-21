JOINED into visuals/spec.py on 2026-12-19 by scripts/spec_join.py (59 entries): edit spec.py from now on; the notes below are history.

# visuals/parts: the body's picture plan, built by four art-directors in parallel (19 Dec 2026)

`visuals/spec.py` (header, helpers, `SPEC = build_spec()`) joins the four files `parts/NN_name.py` in file-name order. Each part file holds:
```python
RANGE = (0, 17)   # first and last body index of this part (checked and used by scripts/spec_join.py); NO import line
# one comment line per paragraph naming its script paragraph and sentences
ENTRIES = [
 dict(bg=..., cam=..., steps=[[...], [...]]),   # index 0
 ...
]
```
Helpers (`COVER, CV, CH, BG, IMG, DROP, kin, src, note, stamp, card, tag, quote, name, face, blocks, split2, pie, bars, NOCAM, SLOW, SRC_*`) are injected: no import needed. Parts must not edit spec.py, charts.py or another part. Need a new chart or background? Add it to `visuals/charts.py` ONLY via a new function at the END (name your part's number in the function name, e.g. `ch3_xxx`) and register it in `CH.update(...)`; tell the lead.

## Ranges (index = script paragraph after the hook, 0 = Promise's first paragraph; one entry per paragraph; steps = number of sentences)
| Part | File | Indexes | Script paragraphs |
|---|---|---|---|
| 1 | 01_promise_ch1_ch2.py | 0-17 | Promise (0-1), Chapter 1 (2-11), Chapter 2 (12-17) |
| 2 | 02_ch3_ch4.py | 18-32 | Chapter 3 (18-25), Chapter 4 (26-32) |
| 3 | 03_ch5_ch6.py | 33-45 | Chapter 5 (33-40), Chapter 6 (41-45) |
| 4 | 04_ch7_payoff_close.py | 46-58 | Chapter 7 (46-52), Payoff (53-57), Close (58) |
Sentence counts per index (from voice/lines.json): 0:1 1:2 2:2 3:2 4:1 5:2 6:3 7:3 8:4 9:3 10:2 11:2 | 12:2 13:1 14:1 15:4 16:2 17:3 | 18:2 19:2 20:2 21:2 22:2 23:1 24:3 25:3 26:2 27:1 28:3 29:2 30:3 31:3 32:2 | 33:2 34:1 35:2 36:2 37:2 38:2 39:2 40:2 41:3 42:4 43:3 44:1 45:3 | 46:3 47:2 48:3 49:3 50:1 51:2 52:2 53:5 54:3 55:1 56:1 57:2 58:3. The step count must equal the sentence count (build.py stops otherwise; a step may be `[]`).

## Backgrounds (visuals/backgrounds/*.jpg; "no background more than twice", the paper page excepted; the hook already used spacex_pad_dawn x2, atoll_rocket_dusk_v3 x1, sea_debris_dark_v2 x1, filings_desk x2, dish_rooftops_v2 x1)
- Part 1: incorporation_desk x2 (idx 2, 12), piggy_bank_table, atoll_rocket_dusk_v3 (1 left), nasa_table (idx 5, 14), stepping_stones (1 left; idx 6; part 4 uses the other), open_book_desk (idx 8; part 2 may use the other), rocket_high_sky, stages_separate, dragon_capsule_orbit (idx 13, 15), falcon9_pad_day_v2, booster_landing x2 (idx 16, 17), charts ch_cots_*, ch_attempts_*, ch_reuse_*.
- Part 2: satellites_deploy, sky_satellites, dish_rooftops_v2 (1 left), world_map_arcs, open_book_desk (1 left; prospectus), data_centre_hall (1 left), exchange_hall x2, vault_door (1 left), charts ch_starlink_sales/starlink_profit/rocket_sales/two2025/group_sales/ai_vs_starlink/ipo.
- Part 3: vault_door (1 left; idx 33), factory_cranes (idx 41), spaceport_coast, starship_launch, data_centre_hall (1 left), orbit_satellite, charts q3, q3seg, reasons, ops9, gap, cash, perdollar, nine, backlog, compute.
- Part 4: boardroom_empty x2, stepping_stones (1 left; payoff), calendar_desk x2, radio_tower_field, exchange_hall (leave to part 2), charts good, launches, revsub, payers, words.
`cv_*` files are the same pictures as `ch_*` for use as covers; stages are cumulative (stage 1 = stage 0 plus more). Leave unused ones: the lead prunes at the end.

## House rules (from Albert's notes and the opening reviews; each failure was seen)
1. No empty or unlabelled chart: every bar carries its value or label; a chart is to scale from zero, inside the frame, and exists to make the comparison the voice makes (P22). Never draw a bar for a number that is not in the script note or claims.yaml.
2. Numbers appear as they are said (use `frac` or a cover per sentence) and each number picture holds about 2.5 s or more (P25, P27); no number that changes colour or counts up as a placeholder.
3. Every label at least ~36 px at 1080p for what must be read (title, values, names); small print only for caveats. Engine tags/cards are fine. The 24 px source line is house style.
4. Every overlay starts and stays at least 32 px (3 vh) inside every edge; nothing slides in from beyond the frame except the engine's own animations (P23). Chapter band covers y 910-1080 for the first 3 s of a chapter's first paragraph: nothing essential there.
5. Drawn people only from approved drawings (none in this video): real people appear only as a NAME CARD, never a face, photo or likeness (P24). No company logos; names in our lettering.
6. Every on-screen number, label and name comes from the script's `[...]` note for that paragraph or a claims.yaml row (R12); source line = the note's Source. Quotes are the source's exact words.
7. Chapter first paragraph: `chapter=(n, CH_TITLES[n])` and its first overlay at `frac` ~0.15; chapter last paragraph: a late step `frac` ~0.6 on its last sentence. Paragraphs with 5+ s sentences get a second change (`frac`) inside them (R1, 15+ changes a minute).
8. Cards (3 kept) and stamps (2 kept) are limited by the engine: plan around it (see the spec.py header). Check stills of every entry before you hand in (`render_video.py ... --stills`).
