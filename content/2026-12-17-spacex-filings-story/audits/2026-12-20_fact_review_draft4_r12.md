Script sha: f5277baf9362
Claims sha: 463c45bccbc1
Revision: 56f5f78c
Claims blob: 5a5b4bb819f2e51f82168c64e258a43f994405b4
Spoken sha: ffa225f5754f
Screen sha: 6801289a62a6
Scope: full

Fact integrity: FAIL

Fact review, round 41 (draft 4, r12 picture rebuild). The spoken script and claims.yaml are byte-identical to round 40 (same Script sha, Claims sha and claims blob; contract_check LEDGER-CHANGED PASS). So this round is about the screen: 24 new subject scenes, the scene plan, the darker chart scenes and the new bignum / split / timeline panels. I recomputed the scene behind every picture from the frozen spec.py, scenes.py and scene_plan.json, and it matches `audits/2026-12-20_art-director_scene_map.md`. I opened every event scene, and the rendered frame for each picture flagged below. Evidence: only the Sources section and the saved sources in research/sources/.

Main cause: `scenes.SCENE_TAGS` picks a scene when any of its keywords appears in the paragraph ("orbit", "space", "agreement", "moon", "terafab"). Nothing checks the paragraph's date, or whether a plan is shown as done. `assign_scenes.NOT_IN` keeps the Dragon scenes out of P20 onwards but not out of the earlier paragraphs.

## Findings

1. **REAL (anachronism / overclaim): Falcon 1's failures (2007-08) are drawn on a Dragon capsule beside a space station.**
   - P13: "A second try, in March 2007, climbed to about 300 kilometres but still missed orbit, and a third, in August 2008, failed too."
   - P14: "Only on the fourth try, on 28 September 2008, did Falcon 1 reach orbit."
   - The frames: ch_attempts_0 (the FOUR TRIES chart, background of both paragraphs), cv_trytwo_1 and cv_trythree_1 sit on dragon_capsule_orbit; cv_trytwo_2 sits on station_earth.
   - cv_trytwo_0 and cv_trythree_0 sit on orbit_satellite_v2, a working satellite in orbit, while the voice says "missed orbit".
   - The script's own Sources date Falcon 9's first flight to 4 June 2010 and Dragon's berthing to 25 May 2012 (NASA SP-2014-617; 424B4). No source puts a capsule or a station on Falcon 1.
   - Fix: use Falcon 1 / atoll / rocket_high_sky_v2 / neutral scenes only. Ban the Dragon, station and satellite-in-orbit scenes before P17.
2. **REAL (anachronism): the 18 Aug 2006 agreement is drawn as Dragon in orbit and docked at the station.**
   - P9: "Later that year, on 18 August, NASA signed an agreement ... This was meant to help SpaceX develop a commercial way of carrying cargo into orbit."
   - cv_nasasix_1, cv_purpose_1 and cv_tlsix_1 use dragon_capsule_orbit. cv_nasasix_2 uses dragon_docked.
   - In 2006 the agreement was to develop the craft. The docking came in 2012, by the script's own Sources.
   - Fix: nasa_signing / nasa_table / milestone_path / rocket_high_sky_v2.
3. **REAL (anachronism): "Late 2008" is drawn on a Starlink-style stack of satellites spilling from a fairing.**
   - P16: "Reaching orbit once doesn't pay anyone's wages, though..."; panel cv_wages_2 (satellites_deploy).
   - The Sources date the first Starlink launch to 2019 (424B4).
   - Fix: payslip_desk or nasa_signing.
4. **REAL (unsupported detail): the December 2015 landing is drawn on a drone ship.**
   - P20: "In December 2015, SpaceX launched a rocket to space and landed its first stage back on Earth."
   - The paragraph's background (landing_ship), ch_landing_0 and cv_landed_0 show a booster on a ship at sea with tugs.
   - No source says a ship. The script's own note asks for "a booster drawn landing upright on a pad", and booster_landing already shows that.
   - Fix: booster_landing for P20. landing_ship may stay in P21 (reuse in general).
5. **REAL (overclaim): the Moon order is drawn as landers already on the Moon.**
   - P46 (backlog): "Among its new orders in the third quarter was a contract to land cargo on the Moon with Starship."
   - The paragraph's background and cv_backlog_0/3/14, backlog_def_0, grew_0 and quarters_0 sit on moon_surface_lander. cv_backlog_1/4 and quarters_1 sit on moon_lander (a rover on the Moon).
   - The Q3 release says only "a contract to deliver a payload to the lunar surface with Starship". The script's own note says "an order, never drawn as a landing".
   - Fix: starship_launch_v2 / deal_table / ledger_stack. No scene on the Moon.
6. **REAL (overclaim): Louisiana looks built and working.**
   - P48: "SpaceX also plans a new spaceport in Louisiana ... with the first launch targeted for 2029."
   - cv_louisiana_1 and cv_vthree_1 sit on louisiana_coast: a finished launch tower with a rocket standing on its pad, on the Louisiana marsh. This is under the cards "A NEW SPACEPORT IN LOUISIANA" and "STARLINK V3 (A PLAN)".
   - cv_louisiana_2 and cv_vthree_4 sit on catch_tower: a tower holding a booster, beside "FIRST LAUNCH TARGETED 2029".
   - The Q3 release says "Announced the planned development of Starbase, Louisiana".
   - Fix: louisiana_site (construction, which is correct) or a plain marsh with no tower or rocket.
7. **REAL (overclaim): Terafab looks finished and making chips.**
   - P49: "Separately, SpaceX has a plan, called Terafab ... Texas announced its first phase, a project of more than 16.8 billion dollars".
   - cv_terafab_1 puts TERAFAB / OVER $16.8 BILLION on chip_cleanroom: a working clean room with a robot arm moving a wafer.
   - cv_terafab_4 and cv_tx_2 sit on texas_prairie_site, which reads as a finished, running plant with a water tower. Its prompt says "under construction", but the drawing does not show it.
   - The Texas Governor's release says SpaceX "will construct" the plant.
   - chip_cleanroom is also behind the gigawatt panel (cv_gw_1, compute_1), the Apollo lease (cv_lease_1) and the recap (tbl_10). That suggests SpaceX's computing comes from its own chip plant, which no source says.
   - Fix: a site with cranes or survey stakes (as louisiana_site), or the Texas map. Use data-centre scenes behind the compute and lease panels.
8. **REAL (picture contradicts the words): "unable to reach agreement" is shown on a signing table.**
   - P55: "But on 7 December 2026, SpaceX said the two sides were "unable to reach agreement on price and other terms"."
   - The paragraph's background, cv_dissq_0 and cv_dissolved_0 sit on nasa_signing: a signed agreement with pens, a model rocket and a model capsule.
   - The keyword "agreement" chose the scene. The picture shows a deal concluded, with props that suggest NASA, for a deal that failed.
   - Fix: risk_page / boardroom_empty / stepping_stones.
9. safe-but-noted: P6 founding (14 March 2002). cv_founded_2 sits on station_earth, chosen by the word "Space" in the company's name. The station hints at a link that SpaceX did not have in 2002. Better: early_workshop / incorporation_desk.
10. safe-but-noted: P7, "Before any NASA money ...". The paragraph's background and cv_sec_0 / regd_0 use nasa_table, which is tagged "a NASA agreement" and has rocket and capsule models. It has no NASA marking, but it works against the sentence.
11. safe-but-noted: P59 lock-up. cv_lockup_1 uses nasa_signing, whose rocket and capsule props have nothing to do with Musk's lock-up.
12. safe-but-noted: P22 (2019). Dishes on homes (dish_rooftops_v2, remote_home_dish) appear a year before "Service for customers was switched on in 2020". They read as an illustration of "beam internet down".
13. safe-but-noted: P12 (Shotwell, 2006-08). spaceport_coast (two towers under construction) and P17/P18 dragon_docked show the subject of the 2008 contract. Neither claims a date.
14. safe-but-noted: P28 starship stamp now reads "$3B IS ABOUT 74% OF $4.1B: OUR ARITHMETIC". "ROCKET SALES" was dropped. The $4.1B bar beside it is labelled, but the stamp alone has lost its scope word (N19).
15. safe-but-noted: the panel 'three_years' is now a timeline (solved technical, then production, then largest). The dots suggest an order that the 424B4 does not give. The panel says "SpaceX says".

Findings: 15
REAL: 8

## Items

| Item (screen) | Source | Mark |
|---|---|---|
| Panels re-laid as bignum/split/timeline (nasasix, carry, three_years, reading, prosp_flow, shares, aisank, bonds, bridge, backlog_def, lease, appol, custb, salestwo, cashin): $278M, 2019, $6.4B, $25B, $20B, $93.5B/$6.5B, $51.3B, 8.28%, 34.5%, $13.7B to $27.1B, $9.6B | wording unchanged since r40; $51.3B and 8.28% re-read in 8-K 4 Dec 2026 | SOURCED |
| STARBASE, LOUISIANA (PLAN), THOUSANDS OF FLIGHTS, FIRST LAUNCH 2029 | Q3 2026 release, re-read | SOURCED (card); scene OVERCLAIM (6) |
| TERAFAB, OVER $16.8B, AUG 2026 | Texas Governor, 6 Aug 2026, re-read | SOURCED (card); scene OVERCLAIM (7) |
| Moon contract | Q3 release, "deliver a payload to the lunar surface" | SOURCED (card); scene OVERCLAIM (5) |
| NEXT QUARTERLY RESULTS: DATE NOT YET ANNOUNCED | Q3 release | SOURCED |
| $3B / 74% / $4.1B stamp | c-row arithmetic (r40) | SOURCED; scope word dropped (14) |
| Scenes P9, P13-P14, P16, P20 | NASA SP-2014-617, 424B4 dates | OVERCLAIM (1-4) |
| Scene P55 | 8-K 7 Dec 2026 | OVERCLAIM (8) |
| Starship before 2023 | none: Starship scenes appear only in P28 (2025), P46-P48 (2026) | OK |
| Spoken numbers, quotes (3), dates | unchanged; contract_check 98/98, quotes word for word | SOURCED (as r40) |

## Tool runs

- ai_tells (round41): no KNOWN-WRONG lines. SAME FACT TWICE is empty. Month-without-year hits all have their year in the paragraph. Rhythm CV is 0.35, on the line (spoken text unchanged).
- fact_diff (round41): compared with the pictures review's script (3z), not with r40. It shows 2 new numbers (93.5B, 6.5B) and the c78/c156/c170 Sources lines. Both are already in r40's identical script and match the 10-Q Q2 ("Cash and cash equivalents $ 93,522 ... Marketable securities 6,487"). No orphan screen text.
- contract_check (round41): 0 FAIL, 3 WARN. The word-amount, NAMES and SCREEN-CHANGED warnings are expected. SCREEN-CHANGED is the reason for this round. LEDGER-CHANGED PASS. All own sums worked out again.
- facts_check (round41): "no saved pulls in research/data". The rows rest on research/sources/ (143 rows). I re-opened the Q3 release, 8-K 4 Dec 2026, the Texas release and 10-Q Q2 for the lines above.
- Scene map recomputed from the frozen files (stdout only): it matches audits/2026-12-20_art-director_scene_map.md.

Handoff: Fix first, to the scriptwriter / art-director (pictures only; spoken script unchanged).
Done: every scene, rendered frame, re-laid panel and changed stamp checked against its paragraph and the sources.
Fix: findings 1-8 in assign_scenes.py / SCENE_TAGS, then rebuild scene_plan.json and the frames, then a short confirmation round on the screen.
Not changed: no file other than this report.
Open: 9-15 are safe-but-noted. Fix them in the same rebuild if cheap.
Suggestion: give every event scene in SCENE_TAGS a "from" date and a "shows: done | plan" flag, and have assign_scenes.py refuse a scene dated after the paragraph's newest date, or a "done" scene for a paragraph that says plan / will / targeted / order.
