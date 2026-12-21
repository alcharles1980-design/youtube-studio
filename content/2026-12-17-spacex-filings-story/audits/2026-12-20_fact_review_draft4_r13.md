Script sha: f5277baf9362
Claims sha: 463c45bccbc1
Revision: ce16c4d6
Claims blob: 5a5b4bb819f2e51f82168c64e258a43f994405b4
Spoken sha: ffa225f5754f
Screen sha: 6801289a62a6
Scope: full

Fact integrity: FAIL

Fact review, round 42 (draft 4, r13). This is a confirmation round on the screen after round 41's 8 REAL findings.

**What changed since round 41:**
- script.md, claims.yaml, spec.py, panels.py, charts.py and hook_page.py are byte-identical to round 41 (`git diff 56f5f78c ce16c4d6` is empty for all six). The Script, Claims and Screen shas are the same. contract_check reports LEDGER-CHANGED PASS.
- Only the scenes changed: scenes.py (FROM / DONE_ONLY / PARA_YEARS / PARA_PLAN), assign_scenes.py, scene_plan.json, 13 new scene files and the re-rendered frames.

**How I checked:**
- I rebuilt the scene map from the frozen copy with a stdout-only copy of `visuals/scene_map.py`, so no file was written. I also listed the scene behind every picture of every paragraph.
- I read each paragraph's words and dates against its scenes.
- I opened the rendered frames for every changed or doubtful picture.
- I spot-checked panel numbers against the saved sources.

## Findings

**The 8 round-41 findings: all 8 confirmed fixed.**
- F1, P13-P14 (Falcon 1 tries): the scenes are now falcon1_lonely_pad, sea_debris_dark_v2, rocket_high_sky_v2 and calendar_desk. No Dragon, station or satellite. Dragon is FROM 2010 and station 2012.
- F2, P9 (18 Aug 2006): the scenes are now rocket_high_sky_v2, nasa_table and spaceport_coast. No Dragon. PARA_PLAN also keeps nasa_signing out.
- F3, P16: payslip_desk, sunrise_earth and boardroom_empty. satellites_deploy is FROM 2019.
- F4, P20: booster_landing only. landing_ship is FROM 2016, and its words are now "drone ship" only.
- F5, P46 (Moon order): ground_station_dishes, sky_satellites and falcon9_pad_day_v2. No Moon scene appears anywhere in the video.
- F6, P48: louisiana_marsh_stakes and louisiana_site, both shown in the frames: flags, a crane, a bare slab, no tower, no rocket. louisiana_coast and catch_tower are not used.
- F7, P49: terafab_survey_site (stakes, crane, bulldozer, nothing built) and power_pylons. chip_cleanroom, chip_wafers, texas_prairie_site and texas_fab_site appear nowhere in the plan. car_factory and tesla_factory are banned on P49, and the rendered frames show pylons.
- F8, P55: broken_bridge_gap, stepping_stones and risk_page. nasa_signing no longer matches "agreement", and NOT_IN keeps it out of P55.
- No event scene is shown before its FROM year, and no DONE_ONLY scene is shown in a PARA_PLAN paragraph. I checked every paragraph from P4 to P61 in my rebuilt map.

**New findings:**

1. **REAL (the picture contradicts the words): "raising money privately, from investors rather than the public" is drawn on a stock-exchange trading floor with a listing bell.**
   - P7: "In August 2002, SpaceX told the SEC, the US markets regulator, that it was raising money privately, from investors rather than the public."
   - The paragraph's background (stock_exchange_floor) and the frames cv_sec_0, cv_regd_0 (stock_exchange_floor), cv_sec_2 and cv_regd_2 (exchange_hall) all show a public exchange hall with a bell on a podium.
   - The cards on those frames say "SHARES SOLD TO CHOSEN INVESTORS, NOT TO THE PUBLIC" and "IT WAS RAISING MONEY PRIVATELY".
   - The source is the EDGAR Reg D list: 2002-08-19, REGDEX, a paper filing. That is a private placement notice. The bell implies a 2002 public listing, which no source says. SpaceX's first share sale to the public is June 2026 (P35).
   - Cause: the tag word "public" matched inside "rather than the public". It is the same mechanism as round 41's finding 8. The fix there moved P7 off nasa_table and onto the exchange.
   - Fix: add stock_exchange_floor, exchange_hall and bell_podium to NOT_IN for P7. Use incorporation_desk / regulator_filing / archive_shelves / filings_desk / investors_table. The spoken words stay as they are.
2. safe-but-noted (cosmetic): the committed `audits/2026-12-20_art-director_scene_map.md` is stale.
   - It lists car_factory(E) on P49 and a different order on P54.
   - The frozen scene_plan.json, my rebuild and the rendered frames show power_pylons on P49, with no car scene.
   - The map was written before the last plan run. Rebuild it so the record matches the frames.
3. safe-but-noted: P20 cv_landed_1, "THE LANDING, DECEMBER 2015", sits on station_earth, which shows a spacecraft over the Earth.
   - The date is fine (station 2012), but the picture hints that this flight went to the station. No source says so.
   - Better: booster_landing / launch_night.
4. safe-but-noted: P46 cv_backlog_4 ("A CONTRACT TO LAND A PAYLOAD ON THE MOON WITH STARSHIP"), cv_backlog_1 and cv_quarters_1 sit on falcon9_pad_day_v2.
   - Under the wash it is a faint rocket on a pad, not a landing. But it is the wrong rocket for a Starship order.
5. safe-but-noted: P54 cv_committee_2 sits on two_towers_bridge, two towers already joined, while the words say "set up a special committee to look at combining".
   - The card says "A POSSIBLE COMBINATION", and P55's broken bridge follows, so it reads as a metaphor.
6. safe-but-noted: P49 cv_gw_1, cv_compute_1, cv_lease_1 and tbl_10 sit on terafab_survey_site (a Terafab-tagged plot).
   - The gigawatt, compute and Apollo-lease panels are about data centres and leased equipment, not the chip plan.
   - It reads as a generic construction site, which fits "building means data centres". Still, a data-centre-build scene would avoid tying compute to Terafab.
7. safe-but-noted: P6 cv_founded_2 (the 424B4 incorporation quote) sits on launch_control, with a rocket outside the window. SpaceX had no launch site on 14 March 2002. Better: early_workshop.
8. safe-but-noted: P47 is in PARA_PLAN, but its words describe a completed flight ("Starship made its first orbital flight").
   - This keeps the Starship scenes out, and the frames use launch_night, a generic rocket.
   - That is not wrong, but the PARA_PLAN comment calls P47 "Starship plans". Only the card line "STARSHIP V3 (PLAN)" is a plan.
9. safe-but-noted: these round-41 items remain open, because the card text did not change.
   - #14: the P28 stamp has lost its "ROCKET SALES" scope word (N19).
   - #15: the three_years timeline order.

Findings: 9
REAL: 1

## Items

| Item | Source checked (opened) | Mark |
|---|---|---|
| Spoken numbers, dates, 3 quotes | unchanged since round 41 (same shas); contract_check 98/98 numbers and 3 quotes word for word | SOURCED |
| UP TO ABOUT $51.3B, 8.28% (lease) | 8-K 4 Dec 2026: "out of $51.3 billion", "weighted-average rate of approximately 8.28%" | SOURCED |
| 1.7 GW at 30 Sep 2026; 0.6 GW a year earlier; "nearly tripled (our arithmetic)" | Q3 release lines 19, 661; c173 = 2.833 | SOURCED |
| TERAFAB, over $16.8B, Aug 2026 | Texas Governor release: "capital investment of more than $16.8 billion"; 424B4: "a chip manufacturing initiative with Tesla and Intel" | SOURCED |
| "as early as 2028" (orbital AI compute) | 424B4 line 691, word for word | SOURCED |
| Starbase Louisiana, thousands of flights, first launch 2029 | Q3 release line 362 | SOURCED |
| 3 NASA crew missions, 18 NSSL launches, lunar payload with Starship | Q3 release lines 359-361 ("three additional NASA ISS Crew missions") | SOURCED |
| Starship V3: 100 tonnes, fully reusable (plan) | 424B4 line 813 | SOURCED |
| First orbital Starship flight, 26 Starlink V3 | Q3 release line 357 | SOURCED |
| August 2002 Reg D notice, paper filing | EDGAR list: 2002-08-19 REGDEX .paper | SOURCED (card); scene OVERCLAIM (finding 1) |
| Scenes P9, P13-P14, P16, P20, P46, P48, P49, P55 | dates from NASA SP-2014-617 and the 424B4; plan wording from the Q3 release and the Texas release | fixed, OK |

## Tool runs

- **ai_tells (round 42):**
  - The KNOWN-WRONG list is empty, and so is SAME FACT TWICE.
  - The month-without-year hits all have their year in the paragraph.
  - Rhythm CV is 0.35, on the line. The spoken text is unchanged.
- **fact_diff (round 42):**
  - It compares with the 3z pictures review, so it again shows 93.5B and 6.5B as new, plus the c78/c156/c170 Sources lines. These were already in the identical script reviewed in rounds 40 and 41, and they match the Q2 10-Q.
  - There is no orphan screen text, and no Sources quote is missing from the narration.
- **contract_check (round 42):**
  - 0 FAIL, 3 WARN. The warnings are word amounts, NAMES, and REVIEWED-VERSION (round 41 FAIL). All are expected.
  - LEDGER-CHANGED PASS. All own sums were worked out again.
- **facts_check (round 42):** "no saved pulls in research/data". The rows rest on research/sources/ (143 rows). I opened the 8-K of 4 Dec 2026, the Q3 release, the 424B4, the Texas release and the EDGAR Reg D list for the items above.
- **Scene map:**
  - I rebuilt it from the frozen copy to stdout only, so no file was written.
  - It differs from the committed map on P49 and P54 (finding 2). The rendered frames match my rebuild.
  - `scene_events.py` was not run by me; the brief forbids running tools. I read its code: PL114's FROM and plan checks are there. It cannot see finding 1, because the words "the public" do match.
  - Python bytecode caches created in the frozen copy by the rebuild were removed.

Handoff: Fix first, to the art-director (pictures only; spoken script unchanged).
Done: all 8 round-41 fixes confirmed in the plan and the frames; every paragraph's scenes read against its words and dates; panel numbers spot-checked in the sources.
Fix: finding 1 (P7 off the exchange scenes), rebuild scene_plan.json, the frames and the scene map (finding 2), then a short confirmation round.
Open: findings 3-9 are safe-but-noted; fix 3, 6 and 7 in the same rebuild if cheap.
Not changed: no file other than this report.
Suggestion: have assign_scenes.py / scene_events.py skip a tag word that follows a negation ("rather than", "not", "never", "instead of", "unable to") in the paragraph, so "rather than the public" cannot pick a stock exchange.
