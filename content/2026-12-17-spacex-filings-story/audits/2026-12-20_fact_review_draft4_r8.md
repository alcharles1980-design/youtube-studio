Script sha: f5277baf9362
Claims sha: 463c45bccbc1
Revision: 48f2ffb9
Claims blob: 5a5b4bb819f2e51f82168c64e258a43f994405b4
Spoken sha: ffa225f5754f
Screen sha: 099fd5375f67
Scope: full

# Fact review, draft 4, round 37 (2026-12-17-spacex-filings-story), 20 Dec 2026

Fact integrity: FAIL

I read the text files from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-20_fact_4/). script.md and claims.yaml are unchanged since round 36 (same Script, Spoken and Claims stamps). Between 5d60956d and c68fbdae the video changed only scenes.py and spec.py:
- NEUTRAL went from 30 scenes to 18;
- 12 scenes are now tagged as events, car_factory among them;
- 11 SCENE_MAP primaries changed (perdollar, cents, salestwo, opdef, customers, revsub, aisank, bondsheld, founders, starlink_profit, use_of);
- 3 spec backgrounds changed (P7 deal_table, P45 datacentre_dusk, P55 boardroom_empty);
- the covers were redrawn.

The round 36 fix holds. car_factory, phone_valley, piggy_bank_table and ship_dish_sea appear on no step, and no file references them. I listed every scene on every step (scene_events.shown on the frozen SPEC, 509 uses) and read each one against its paragraph's spoken words. I also viewed the rendered covers for every neutral scene placed before 2019.

The redraw made two new problems. Shrinking the pool re-hashed every alternate pick, so two "neutral" scenes now land in years when the thing they show did not exist.

## Findings

1. **REAL (OVERCLAIM, in a picture).** `sky_satellites` is in NEUTRAL (scenes.py calls it "generic sky"). It is not generic: it shows a dense constellation of flat-panel satellites around the Earth, the video's own Starlink picture (P23-P25). It now sits behind:
   - cv_regd_2 (P7, script line ~13): "AUGUST 2002 / SPACEX TOLD THE SEC / IT WAS RAISING MONEY PRIVATELY";
   - cv_trytwo_1 (P13): "FALCON 1, ATTEMPT 2 / MARCH 2007 / CLIMBED TO ABOUT 300 KM", full colour.

   Together they say SpaceX had a satellite constellation in 2002 and 2007, and that the 2007 rocket was carrying one. The spoken words say the reverse (P22): "SpaceX began launching cargo of its own in 2019, the first Starlink satellites." The FAA 2Q 2007 report (line 94) describes a demonstration flight.

   The same scene also sits behind the AI-computing cards:
   - cv_rentout_2, "SPACEX'S DATA CENTRES ... RENTED ... TO OTHER AI COMPANIES SUCH AS ANTHROPIC";
   - cv_three_reasons_1 and _8, and cv_yearly_1 (P39);
   - cv_gw_1, "BUILDING FOR AI ... 1.7 GW" (P49).

   Behind those cards it implies the computing already sits in orbit. P49 says that is a plan: "Further out, SpaceX wants to put AI computers on satellites."

   Fix:
   - take sky_satellites out of NEUTRAL;
   - tag it `_ev('a satellite constellation (Starlink)', 'starlink', 'satellite', 'satellites', 'constellation')`;
   - redraw the affected covers.
2. **REAL (OVERCLAIM, in a picture).** `gpu_racks` and `datacentre_dusk` are in NEUTRAL. They are the video's picture of the AI business: the AI data centres of P34, P39, P42 and P49. That business came with xAI on 2 February 2026 (P31). They now sit behind the 2006-2012 history:
   - ch_attempts_1, the P15 chart picture itself ("FALCON 1: FOUR TRIES", March 2006 to 28 Sep 2008), and cv_attempts_1 (P14);
   - cv_wages_1, "LATE 2008 / ONE ORBIT IS NOT A BUSINESS" (P16);
   - cv_two_veh_2, "FALCON 9 / DRAGON / BOTH CAME GOOD" (P19);
   - cv_cots_1, the 2006 COTS chart (P11), and cv_trytwo_2, "MARCH 2007" (P13), both on datacentre_dusk;
   - cv_words_1, the "2006 deal" quote (P61).

   The pictures say SpaceX ran AI data centres in 2006-2008. No source says so.

   Also, cv_louisiana_1 puts "A NEW SPACEPORT IN LOUISIANA / PLAN" on the data-centre building, which implies a data centre in Louisiana.

   Fix:
   - take gpu_racks, datacentre_dusk and data_centre_hall out of NEUTRAL;
   - tag them `_ev('AI data centres', 'ai', 'computing', 'data', 'centres', 'gpus', 'xai', 'grok', 'chips', 'gigawatts')`;
   - keep NEUTRAL to the offices, documents and money scenes;
   - redraw.
3. **safe-but-noted (pictures).** `dish_roof_close` (a Starlink-style dish) is also a product scene left in NEUTRAL. It lands on no pre-2019 panel today, but it sits behind:
   - cv_appol_1, "AN APOLLO-LINKED INVESTOR BUYS THE EQUIPMENT" for AI computers, where it could read as the equipment being dishes;
   - cv_aifirst_2, the AI segment's +$431M;
   - cv_lockup_1 and cv_bondsheld_1.

   The cards name their subject, so this is not an overclaim today. Tag it as a Starlink event with findings 1-2, so the next re-hash cannot put it into 2002-2008.
4. **safe-but-noted (tool; r36 F4 carried).** SCENE_TAGS still defaults every untagged background to neutral. 14 untagged scenes are shown. I read each placement, and each is supported by its paragraph:
   - airliner_clouds, P26 (airlines are named in P24);
   - dish_rooftops_v2, P24;
   - dragon_a, P17 and dragon_b, P19 (Dragon named);
   - exchange_hall, P35 and P57 (the share sale);
   - field_camp_dish, the Starshield card;
   - milestone_path and nasa_table, the NASA paragraphs;
   - radio_tower_field, P60 (airwaves);
   - spaceport_coast, P5 and P48. It is a finished coastal spaceport behind the 2029 Louisiana plan; the cards say PLAN;
   - mission_control, sunrise_earth and world_map_arcs.

   scene_events PASS cannot see findings 1-2, because the tags call those scenes neutral.
5. **cosmetic.** Some covers show one business's picture behind another business's figures, with the card naming its subject:
   - cv_starlink_sales_1 and cv_opdef_2 (Starlink figures on a server hall);
   - cv_vote_pie_2 (82.3% votes on servers);
   - cv_committee_1 and cv_founders_1 (Tesla committee and "founder and private investors" on the rocket-body factory, which is SpaceX's own work, so no overclaim).
6. **safe-but-noted (carried from r36 F2, F3, F6).** These are unchanged:
   - dragon_docked sits behind the 23 Dec 2008 contract;
   - "one dollar in every eight" is attributed to c65 in Sources (the figure is right: 1,767 / 14,575 = 0.121);
   - c170 is THIN;
   - "date not yet announced" needs a re-check on upload day;
   - three spoken months have no year (ai_tells);
   - the pfaa card spells "LIQUID-FUELLED".

Findings: 6
REAL: 2

## Items

| Item | Source checked | Mark |
|---|---|---|
| r36 F1 car_factory | out of NEUTRAL, tagged Tesla event; perdollar now ledger_stack, cents hourglass_coins, P55 bg boardroom_empty; shown on 0 steps; no reference in spec/panels/charts/hook | FIXED |
| NEUTRAL audit (18 kept) | contact sheets of all 18 + 14 untagged | 15 neutral; sky_satellites, gpu_racks, datacentre_dusk are products (F1, F2); dish_roof_close (F3) |
| 12 retagged events | each placement vs paragraph words: bond_certificates P37, vault_door P37/P43, padlocked P59, payslip P12/P16, power_pylons P49, texas_fab/chip_wafers P49, incorporation_desk P6 | correct |
| 3 spec bg changes | P7 deal_table, P45 datacentre_dusk (AI building, P45 is 2026 spending), P55 boardroom_empty | correct |
| cv_aifirst_2 +$431M AI operating profit | Q3 release l.659 "SI income from operations was $431 million" | SOURCED |
| cv_alone_2 / vote_pie 82.3% | 424B4 l.1203 "82.4% ... (or 82.3% if ...)"; c-row note: option exercised | SOURCED |
| cv_appol_1 up to $51.3B | 8-K 4 Dec 2026 l.50 "up to approximately $51.3 billion" | SOURCED |
| cv_gw_1 0.6 GW / 1.7 GW | Q3 release l.661 | SOURCED |
| cv_cots_1 $278M + $118M = $396M; SpaceX $454M; 53% | NASA SP-2014-617 l.5946-5951; 454/850 = 53.4% (my sum) | SOURCED |
| cv_trytwo_1 March 2007, about 300 km | FAA 2Q 2007 l.94 | SOURCED |
| cv_regd_2 August 2002 | EDGAR list l.11: 2002-08-19 REGDEX | SOURCED |
| cv_founded_2 14 March 2002 quote | 424B4 l.14936 | SOURCED |
| cv_lockup_1 12 June 2027 | 424B4 l.12733 | SOURCED |
| cv_committee_1 20 Oct 2026, source line "10-Q Q3 2026, MD&A" | 10-Q l.1429 | SOURCED |
| cv_yearly_1 $1.25B a month, end after 3 months | 424B4 l.1190 | SOURCED |
| cv_bondsheld_1 $51.3B cash, $38.5B government bonds | 10-Q l.1821 cash 51,294; Note 7 l.704 govt securities 38,508 / fair value 38,487 | SOURCED |
| fact_diff 93.5bn / 6.5bn | Q2 10-Q l.1701: 93,522 and 6,487 | SOURCED |
| Spoken text, quotes, Sources | unchanged (same Script sha as r36); 3 quotes word for word (contract_check) | unchanged |
| Dates in the viewer's terms | calendar fiscal year; Q3 = July-September | correct |
| N19 / N17 / N20 | no wording changed; "first" claims keep their scope ("in the figures SpaceX has published") | pass |

## Tool runs

- **ai_tells** (..._ai_tells_fact_draft4_round37.txt): KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. MONTH WITHOUT A YEAR lists the same 3 lines (F6). The rest is style.
- **fact_diff** (..._fact_diff_fact_draft4_round37.txt): it compares against the 19 Dec pictures review. It shows 2 new figures, 93.5bn and 6.5bn (re-checked, SOURCED), plus earlier c156 / c170 Sources edits. No on-screen text was left behind.
- **contract_check** (..._contract_check_fact_draft4_round37.txt): 0 FAIL, 3 WARN. 98 of 98 spoken numbers are in the ledger, and every calc row is re-worked. SCREEN-CHANGED is expected; this round answers it. LEDGER-CHANGED: none.
- **facts_check** (..._facts_check_fact_draft4_round37.txt): "no saved pulls". This video uses research/sources/ only, and every figure I checked was there.
- I listed the scenes by importing scene_events.shown read-only, with bytecode off, on the frozen copy (/tmp/sx_fc8/list.py). I made contact sheets in /tmp/sx_fc8. I did not re-run the launcher's tools. No repo file changed apart from this report.

Handoff (six lines):
1. Stage: fact review (gate 4), draft 4, round 37. Verdict: Fact integrity: FAIL (Fix first).
2. The round 36 fix is confirmed: car_factory is a Tesla event, off NEUTRAL and off perdollar, and shown on no step. Every on-screen number and source line I re-opened matches its source.
3. REAL 1: sky_satellites (the Starlink constellation) is "neutral". It sits behind the Aug 2002 SEC card, the Mar 2007 Falcon 1 attempt, and the AI-computing cards (implying orbital computing now).
4. REAL 2: gpu_racks / datacentre_dusk (the AI data centres) are "neutral". They sit behind the 2006-2008 Falcon 1, COTS, wages and Falcon 9 / Dragon panels, and behind the Louisiana spaceport plan.
5. Next: the art-director tags sky_satellites, gpu_racks, datacentre_dusk, data_centre_hall (and dish_roof_close) as events and keeps NEUTRAL to offices, documents and money. Redraw, then a short confirmation fact round. The showrunner runs `python3 scripts/review.py save fact content/2026-12-17-spacex-filings-story`.
Suggestion: have scene_events.py also check that NEUTRAL holds no scene of a company product (satellites, dishes, data centres, rockets), and give each paragraph a year so a product scene cannot appear before its first-year tag (e.g. Starlink 2019, AI 2026); re-run it after every pool change, since shrinking the pool re-hashes every alternate pick.
