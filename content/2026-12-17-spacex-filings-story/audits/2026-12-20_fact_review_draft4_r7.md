Script sha: f5277baf9362
Claims sha: 463c45bccbc1
Revision: 5b2ce4f
Claims blob: 5a5b4bb819f2e51f82168c64e258a43f994405b4
Spoken sha: ffa225f5754f
Screen sha: 797427104b1f
Scope: full

# Fact review, draft 4, round 36 (2026-12-17-spacex-filings-story), 20 Dec 2026

Fact integrity: FAIL

I read the text files from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-20_fact_4/). script.md is unchanged (same Script and Spoken stamps as round 35). Between 21f2e8f and 5b2ce4f, the video's own changes are: scenes.py (a NEUTRAL list for the second and third scenes, SCENE_TAGS), spec.py (CV('attempts') dropped from P18 and P19, P25's source line, P53's background changed from station_earth to mission_control), claims row c183 and 1,318 redrawn backgrounds. I listed every scene that every step shows (scene_events.shown on the frozen SPEC, pace swaps included, 52 swapped-in covers), read each event scene against its paragraph's spoken words, and looked at the rendered covers.

## Findings

1. **REAL (OVERCLAIM, in a picture).** `car_factory` is a clearly drawn car assembly line: rows of cars on lifts under orange robot arms. It is tagged neutral and is in the NEUTRAL pool. It is also the primary scene for `perdollar` (SCENE_MAP). It now sits behind cards about what SpaceX builds and sells:
   - cv_build_def_2 / _6, "WHAT 'BUILDING' MEANS: DATA CENTRES / ROCKETS AND LAUNCH SITES / STARLINK SATELLITES" (P41, script line 59);
   - cv_cagr_1, group sales 2023-2025 (P33);
   - cv_salestwo_0, Jan-Sep sales (P45);
   - cv_backlog_2 (P46);
   - cv_cash_1 (P43);
   - cv_perdollar_0 and cv_cents_0 (P44);
   - cv_buyers_1, "SINCE JUNE 2026: BUYERS OF THE SHARES / OF ITS BONDS" (P57).

   Put together, the picture says SpaceX builds or sells cars. No source says so. The spoken words name Tesla only in P49 (Terafab) and in P54-55, where the combination was dropped ("carry on as a separate company"). This is the same class as round 35 finding 1: the backup scenes moved to a NEUTRAL list, but one scene on that list is not neutral. Round 35 finding 4 noted car_factory behind three cards; the new pool spreads it to about ten. scene_events.py cannot see this, because the art-director's tag calls it neutral.

   Fix:
   - take car_factory out of NEUTRAL;
   - tag it `_ev('a car factory (Tesla)', 'tesla', 'car', 'cars', 'electric-car')`;
   - give `perdollar` a neutral primary scene (e.g. gpu_racks or ledger_stack);
   - redraw the affected covers.

   The P55 background (committee dissolved, Tesla) may keep it.
2. **safe-but-noted (pictures).** `bond_certificates` and `padlocked_certificates` are in the NEUTRAL pool. They sit behind the 2002 and 2006-2008 panels: start_1, nasasix_1, tlsix_1, steps_1, two_veh_1 / two_veh_8 ("BOTH CAME GOOD"), and steady_2 (chained, padlocked papers behind "STEADY INCOME"). Rendered, the bond picture reads as framed certificates on a desk, not as bonds. The chains read as "locked". Neither says an event, but the lock-up and the bonds both belong to 2026. Consider pairing them only with the bonds and lock-up paragraphs.
3. **safe-but-noted (pictures).** `dragon_docked` sits behind the 23 Dec 2008 contract (cv_cargo_0) and behind "HOW THE 2008 CONTRACT PAID" (cv_steady_0). Dragon first berthed in May 2012 (the script says so at P19). The cards read "A CONTRACT FOR WORK DONE" and "FLIGHTS HAPPEN", which is the contract's subject, so this is acceptable. The scene_events tag allows it through 'cargo' and 'deliveries'.
4. **safe-but-noted (tool).** SCENE_TAGS defaults every background not listed to neutral. Its event words are broad: 'rocket', 'launch', 'shares', 'tower'. So a scene that shows a topic (cars, a fab site, a lock-up) passes unseen, and a launch scene passes in any paragraph that says "rockets". scene_events PASS is consistent with my listing: every event scene's paragraph holds one of its words.
5. **cosmetic.** Some labels do not match the picture under them. cv_two_veh_0 puts "THE ROCKET: FALCON 9" over a capsule-in-orbit picture. cv_starship_4 puts "NAME: STARSHIP" over a phone on a hillside (phone_valley). Neither implies an event. bell_podium's garbled "EM.BUE" lettering is carried from round 35.
6. **safe-but-noted (carried, unchanged).** These are carried from round 35:
   - In Sources, "one dollar in every eight" (rockets) is attributed to c65, which is AI's share (c54 / c51 = 0.5187). The figure itself is right: 1,767 / 14,575 = 0.121, my sum. The on-screen source (Q3 release) holds both numbers. A calc row would make the attribution right.
   - c170 is THIN.
   - "Date not yet announced" needs a re-check on the upload day.
   - Three lines give a month without a year (ai_tells).
   - pfaa spells "LIQUID-FUELLED", not in quotation marks.

Findings: 6
REAL: 1

## Items

| Item | Source checked | Mark |
|---|---|---|
| r35 F1: sea_debris_dark_v2 out of the backup pool | scenes.py: pool = NEUTRAL - {k}; sea_debris only via SCENE_MAP attempts/tally; shown only at P13 (failures) and P14 stage 0 (attempts 1-3 crossed); attempts stage 1 (attempt 4 ticked) is on a neutral desk (cv_attempts_1 viewed) | FIXED |
| r35 F1: CV('attempts') in P18 and P19 | removed from both (spec.py diff) | FIXED (also r35 F3) |
| r35 F1: starship_4, two_veh_8, nine_1, backlog_2 | now phone_valley, bond_certificates, neutral desks; no crash scene behind them | FIXED |
| r35 F2: P25 source line | "Source: SpaceX 424B4 (11 Jun 2026); our sum", the same as the script note line 39 | FIXED |
| c183 Starlink 2024 sales $7.6B | 424B4 saved l.6138-6155: "Revenue $11,387 $7,599 $3,788 49.8%", word for word; l.6589 $7,599 (2024 vs 2023); URL is the same as the other 52 424B4 rows | SOURCED |
| starlink_sales chart $3.9B / $7.6B / $11.4B | 3,869 / 7,599 / 11,387 (c30, c183, c29) | SOURCED |
| P53 bg mission_control (was station_earth) | an empty office of desks; no event | correct |
| Event scenes by paragraph | rocket_engines P4/P9/P29; atoll P8; sea_debris P13-14; rocket_high_sky P13/P15; stages_separate P13; dragon_docked P17-18; falcon9_pad, dragon_capsule_orbit, station_earth P19; booster_landing P20-21; satellites_deploy P22; starship_launch, catch_tower (no catch drawn: rocket beside a tower) P47; louisiana P48 (cards say PLAN); orbit_satellite P49 (dashed, PLAN); bell_podium P52; launch_night P53 | each matches its paragraph (F3 noted) |
| Neutral-tagged scenes with a topic | car_factory | OVERCLAIM (F1) |
| Spoken numbers spot-checked again | 19,593, 14,575, 1,767, 5,248, 7,560 (Q3 release); Customer B 34.5% (Q3 10-Q l.593); backlog $62,959m, about 67% within a year (Q3 10-Q l.584); c56 Connectivity 2,367 vs 1,190 | SOURCED |
| Spoken text, quotes, Sources section | unchanged since rounds 34-35 (same Script sha); 3 quotes word for word (contract_check) | unchanged |
| Dates in the viewer's terms | calendar fiscal year; Q3 = July-September; nine months to 30 Sep 2026 | correct |
| N19 / N17 / N20 | no wording changed; "first" claims (AI's first operating profit "in the figures SpaceX has published", Dragon "by SpaceX's count") keep their scope | pass |

## Tool runs

- ai_tells (..._ai_tells_fact_draft4_round36.txt): KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. MONTH WITHOUT A YEAR lists the same 3 lines (F6). The rest is style; the script is unchanged.
- fact_diff (..._fact_diff_fact_draft4_round36.txt): it compares against the 19 Dec pictures review. It lists 93.5bn and 6.5bn (Q2 10-Q, passed in rounds 31-35) and the c156 / c170 Sources edits from earlier rounds. It finds no on-screen text left behind.
- contract_check (..._contract_check_fact_draft4_round36.txt): 0 FAIL, 4 WARN. 98 of 98 spoken numbers are in the ledger and every calc row is re-worked. LEDGER-CHANGED names c183, which I re-opened (Items). REVIEWED-VERSION is the expected one after the new row.
- facts_check (..._facts_check_fact_draft4_round36.txt): "no saved pulls". This video uses research/sources/ only, and every figure checked was found there.
- To list the scenes, I imported scene_events.shown read-only, with bytecode off, on the frozen copy (/tmp/sx_fc7/list.py), and made contact sheets in /tmp/sx_fc7. I did not re-run the launcher's four tools. No repo file changed apart from this report.

Handoff (six lines):
1. Stage: fact review (gate 4), draft 4, round 36. Verdict: Fact integrity: FAIL (Fix first).
2. Both round 35 fixes are confirmed: the wreck scene is out of the backup pool, P18 and P19 no longer carry the attempts cover, and P25's source line matches the script.
3. c183 (Starlink 2024 sales, 7,599m) matches the saved 424B4 word for word.
4. REAL 1: car_factory (a car assembly line) is tagged neutral. It sits behind "what building means", group sales, backlog, cash and the payoff's buyers, which implies SpaceX makes cars.
5. Next: the art-director re-tags car_factory as a Tesla event scene, takes it out of NEUTRAL and off perdollar, and redraws the covers. Then a short confirmation fact round. The showrunner runs `python3 scripts/review.py save fact content/2026-12-17-spacex-filings-story`.
Suggestion: have scene_events.py require an explicit tag for every scene in NEUTRAL (no default-to-neutral) and print a contact sheet of each NEUTRAL scene, so a reviewer signs off that each one shows no topic (cars, bonds, a lock-up) before it can be used as wallpaper.
