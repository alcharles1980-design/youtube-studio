Script sha: f5277baf9362
Claims sha: 463c45bccbc1
Revision: af3a18c5
Claims blob: 5a5b4bb819f2e51f82168c64e258a43f994405b4
Spoken sha: ffa225f5754f
Screen sha: 27337636038b
Scope: full

# Fact review, draft 4, round 38 (2026-12-17-spacex-filings-story), 20 Dec 2026

Fact integrity: FAIL

I read the text files from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-20_fact_4/). script.md and claims.yaml are unchanged since round 37 (same Script, Spoken and Claims stamps). Between 48f2ffb9 and af3a18c5 only scenes.py, spec.py and scene_map.py changed, and the covers were redrawn. NEUTRAL is now 13 scenes, sky_satellites, gpu_racks, datacentre_dusk, data_centre_hall and dish_roof_close are tagged as events, the alternate pick is a stable rendezvous hash, and 9 spec backgrounds moved to neutral desks. panels.py and charts.py did not change, so no card text changed.

I read the scene map (audits/2026-12-20_art-director_scene_map.md) top to bottom. I also listed every scene on every step (scene_events.shown on the frozen SPEC, 509 uses; /tmp/sx_fc9/shown.txt) and viewed contact sheets of all 13 neutral scenes, every event scene and 32 covers.

The round 37 fixes hold. The 13 neutral scenes are offices, desks, documents, coins and a scale; none shows a product. The pre-2019 covers that r37 named (cv_regd_2, cv_trytwo_1/2, cv_attempts_1, cv_wages_1, cv_two_veh_2, cv_words_1) now sit on desks or a scale. cv_louisiana_1, cv_rentout_2, cv_gw_1 and cv_appol_1 are on neutral rooms, and no product scene falls before its year through a hashed alternate. One event scene is still wrong for its card.

## Findings

1. **REAL (OVERCLAIM, in a picture).** P9 (script line 19), step 3, cover cv_tlsix_0 reads "MARCH TO AUGUST 2006 / MAR 2006 / FAILED LAUNCH / FALCON 1, ATTEMPT 1". It sits on `rocket_engines`, a giant booster seen from below in a gantry, with a cluster of about 19 engine bells. That is the video's Starship picture: cv_three_builds_0 (P47) puts "ROCKETS: STARSHIP, THE ROCKET WHOSE RESEARCH COST SO MUCH IN 2025" on the same scene.
   - The sources describe a different rocket. FAA 2Q 2006 (l.122-124) gives Falcon 1 one first-stage engine: "a fuel leak near the first stage engine ... around the top of the main engine ... shutting down the engine". The 424B4 says Super Heavy is "powered by 33 Raptor" engines (l.528) and that Starship was "first launched in 2023" (l.812). The video's own atoll picture (P8) draws a slim single rocket.
   - Effect: a viewer is told that the rocket that failed in March 2006 was this large multi-engine booster.
   - scene_events PASS cannot see it. rocket_engines is tagged with the generic words 'rocket' and 'rockets', and P9 says "NASA's money would help pay for SpaceX's next rockets". tlsix is the scene's primary in SCENE_MAP, not a hashed alternate, so it has been on screen in earlier rounds too.
   - Fix: change SCENE_MAP 'tlsix' to nasa_table (the P9 event) or to a neutral desk, and redraw cv_tlsix_*. Re-tag rocket_engines as `_ev('a Starship-class engine cluster', 'starship', 'raptor', 'engines')`, or give it a first year of 2023. P4 (SpaceX today), P29 (2025) and P47 (Starship) stay correct either way. No spoken word changes.
2. **safe-but-noted (tool).** Some event tags use words too common to mark an event, so scene_events checks a word but not the period:
   - mission_control: 'sales', 'quarter';
   - milestone_path: 'paid', 'first';
   - sunrise_earth: 'good';
   - rocket_engines: 'rocket' (finding 1).

   I read every placement these words allow: mission_control at P5, P38 and P53; milestone_path at P10, P18 and P57; sunrise_earth at P50. Each fits its paragraph. Only finding 1 misleads.
3. **safe-but-noted (pictures; each card names its subject and period, so none is an overclaim).**
   - dragon_docked sits behind cv_cargo_0, "23 DECEMBER 2008 ... $1.6 BILLION" (P17, line 29). Dragon first berthed on 25 May 2012 (P19). Carried from r36/r37.
   - dish_roof_close is the background of P22 (line 36), "FIRST STARLINK LAUNCH, 2019 ... BEAMS INTERNET DOWN". Customer service began in 2020 (P23).
   - spaceport_coast, a finished spaceport, is the background of the Louisiana PLAN (P48, line 68).
   - chip_wafers (cv_tx_0) shows a working fab behind "TEXAS ANNOUNCED ITS FIRST PHASE". The Texas release l.321 says SpaceX "will construct" the plant. texas_fab_site, a site under cranes, matches that.
4. **cosmetic.** factory_cranes is a rocket-body factory. It sits behind cv_build_def_0, "BUILDING 1: DATA CENTRES FULL OF AI COMPUTERS" (P41, line 59), and cv_pulling_0, sales of $13.7B to $27.1B (P45, line 65). The cards name their subject. A neutral or AI scene would match the words better.
5. **safe-but-noted (tool).** The scene map leaves out the hook. That is fine: hook_page.py is drawn and uses no scene files. It also misses dragon_b on P19, step 2, because dragon_b is used by name and not through a cover. That placement is correct (Dragon is named). The full list from scene_events.shown is 509 uses.
6. **safe-but-noted (carried).**
   - c170: the 10-Q says "primary sources of liquidity" (l.1701); the script and screen say "main sources of cash". The scope is kept, but the row's quote does not hold those words (THIN).
   - "one dollar in every eight" is attributed to c65 (1,767 / 14,575 = 12.1%, correct).
   - "date not yet announced" must be checked again on upload day.
   - Three spoken months have no year (ai_tells).
   - The pfaa plate spells "LIQUID-FUELLED", the FAA's word in British spelling.

Findings: 6
REAL: 1

## Items

| Item | Source checked | Mark |
|---|---|---|
| r37 F1 sky_satellites | tagged Starlink event; used P23, P25, P48 only (2020 on) | FIXED |
| r37 F2 gpu_racks / datacentre_dusk / data_centre_hall | tagged AI events; used P34, P39, P44, P49, P50 only (2025-26) | FIXED |
| r37 F3 dish_roof_close | tagged; P22-P26, P40, P53, P57 | FIXED (P22 noted, F3) |
| NEUTRAL (13) | contact sheet: desks, documents, coins, scale, stepping stones | subjectless |
| cv_tlsix_0 Falcon 1 on engine cluster | FAA 2Q 2006 l.122-124; 424B4 l.528, l.812 | OVERCLAIM (F1) |
| Hook $19.6B / $14.6B | Q3 release l.178 "$19,593", l.85 "$14,575" | SOURCED |
| P5 12% / 36% / 52% | 1,767 / 5,248 / 7,560 of 14,575 (my sums) | SOURCED |
| P55 pile $93.5B + $6.5B = ~$100B | Q2 10-Q l.175-176 "93,522", "6,487" | SOURCED |
| P55 "main sources of cash" | Q2 10-Q l.1701 "primary sources of liquidity" | THIN (F6) |
| P49 up to $51.3B, about 5 years, 8.28% | 8-K 4 Dec l.50-51 | SOURCED |
| P49 1.7 GW, 0.6 GW | Q3 release l.19, l.661 | SOURCED |
| P49 Texas >$16.8B first phase | Texas Governor l.321 | SOURCED |
| P50 AI +$431M | Q3 release l.659 | SOURCED |
| P51 Customer B 34.5%, AI segment | Q3 10-Q l.593, l.597 "relates to the SI segment" | SOURCED |
| P52 82.3% / 17.7% | 424B4 l.24, l.1203 | SOURCED |
| P53 35 vs 44 launches; $83 / $66 / $69 | Q3 release l.220-223, l.396-398 | SOURCED |
| P55 dissolution quote | 8-K 7 Dec l.50, word for word | SOURCED |
| P59 12 June 2027 | 424B4 l.12733 | SOURCED |
| Spoken text, quotes, Sources | unchanged (same Script sha); 3 quotes word for word (contract_check) | unchanged |
| Dates in the viewer's terms | calendar fiscal year; Q3 = July-September | correct |
| N19 / N17 / N20 | no wording changed; "first" claims keep their scope ("in the figures SpaceX has published") | pass |

## Tool runs

- **ai_tells** (..._ai_tells_fact_draft4_round38.txt): KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. MONTH WITHOUT A YEAR lists the same 3 lines (F6). The rest is style.
- **fact_diff** (..._fact_diff_fact_draft4_round38.txt): it compares against the 19 Dec pictures review. It shows 2 new figures, 93.5bn and 6.5bn (re-checked, SOURCED), and the earlier c156 / c170 Sources edits. No on-screen text was left behind.
- **contract_check** (..._contract_check_fact_draft4_round38.txt): 0 FAIL, 3 WARN. 98 of 98 spoken numbers are in the ledger, and every calc row is re-worked. SCREEN-CHANGED is expected; this round answers it. LEDGER-CHANGED: none. My card says to run contract_check myself; the brief says not to run the launcher's tools, so I used the launcher's output.
- **facts_check** (..._facts_check_fact_draft4_round38.txt): "no saved pulls". This video uses research/sources/ only.
- I listed the scenes by importing scene_events.shown read-only, with bytecode off, on the frozen copy (/tmp/sx_fc9/list.py, a copy of r37's helper). I made contact sheets in /tmp/sx_fc9. No repo file changed apart from this report.

Handoff (six lines):
1. Stage: fact review (gate 4), draft 4, round 38. Verdict: Fact integrity: FAIL (Fix first).
2. The round 37 fixes hold: NEUTRAL is 13 subjectless scenes, and no product scene appears before its year through an alternate. Every on-screen number I re-opened matches its source.
3. REAL 1: cv_tlsix_0 puts "MAR 2006 FAILED LAUNCH / FALCON 1, ATTEMPT 1" on rocket_engines, the multi-engine booster the video labels STARSHIP (P47). The FAA gives Falcon 1 one main engine.
4. Fix: SCENE_MAP 'tlsix' -> nasa_table or a neutral desk, and redraw cv_tlsix_*. Re-tag rocket_engines to Starship words or a first year of 2023. No script change.
5. Next: the art-director fixes it, then a short confirmation fact round. The showrunner runs `python3 scripts/review.py save fact content/2026-12-17-spacex-filings-story`.
Suggestion: give every event tag a first year (Starlink 2019, Starship 2023, AI 2026, Dragon at the station 2012) and have scene_events check it against the year on each card or paragraph, since tag words like 'rocket', 'sales' or 'first' let a scene from the wrong period pass.
