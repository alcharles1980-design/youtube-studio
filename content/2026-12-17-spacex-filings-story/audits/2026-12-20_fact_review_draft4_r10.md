Script sha: f5277baf9362
Claims sha: 463c45bccbc1
Revision: 424f63da
Claims blob: 5a5b4bb819f2e51f82168c64e258a43f994405b4
Spoken sha: ffa225f5754f
Screen sha: 50d2d0e520c2
Scope: full

# Fact review, draft 4, round 39 (2026-12-17-spacex-filings-story), 20 Dec 2026

Fact integrity: PASS

This is a confirmation round after round 38 (audits/2026-12-20_fact_review_draft4_r9.md, 1 REAL). I read the text files from the frozen copy (/tmp/review/2026-12-17-spacex-filings-story_2026-12-20_fact_4/). script.md and claims.yaml are unchanged (same Script, Spoken and Claims stamps, and the same claims blob). `git diff af3a18c5 424f63da` shows that only scenes.py (5 SCENE_MAP entries and 1 SCENE_TAGS line), spec.py (3 backgrounds) and the redrawn covers changed. panels.py and charts.py did not change, so no card text changed. I did not re-open the sources for numbers that round 38 confirmed (brief). I read the scene map (audits/2026-12-20_art-director_scene_map.md) from top to bottom once, and I viewed the redrawn covers cv_tlsix_0, cv_steady_0, cv_twotwentyfive_0, cv_build_def_0 and cv_pulling_0, plus cv_louisiana_0.

## Findings

1. **safe-but-noted (picture).** P9 (script line 19): cv_tlsix_0 ("MARCH TO AUGUST 2006 / MAR 2006 / FAILED LAUNCH / FALCON 1, ATTEMPT 1") now sits on nasa_table, an office desk with a small toy rocket model and a capsule model. The model has a strap-on side booster, so it is not drawn as Falcon 1. But it is a desk ornament in the room where the P9 agreement was made, not a picture of the launch. The card names the vehicle and the month, and nothing in the picture claims more. Round 38's REAL finding is fixed.
2. **safe-but-noted (picture, carried).** P48 (line 68): cv_louisiana_* sits on louisiana_coast, which shows a finished launch tower with a rocket on it. The card reads "PLAN / A NEW SPACEPORT IN LOUISIANA", and the step tags "FIRST LAUNCH TARGETED: 2029", so the period and the status are on screen (c91). This is the same kind of placement as the spaceport_coast note in round 38 (F3), which was moved to blueprints_desk. A marsh with no tower would match the words better. It is not an overclaim.
3. **cosmetic.** blueprints_desk shows rolled drawings of rockets. It is now behind P5 (sales split), P48 and cv_build_def_0 "BUILDING 1: DATA CENTRES FULL OF AI COMPUTERS" (P41, line 59). It is a neutral desk and the card names its subject. Round 38 F4 (factory_cranes) is resolved because factory_cranes is no longer used anywhere.
4. **safe-but-noted (carried from r38, not re-opened).**
   - dragon_docked is behind cv_cargo_0, 23 Dec 2008 (P17). Dragon first berthed in May 2012 (P19).
   - dish_roof_close is behind P22 (the first Starlink launch, 2019).
   - chip_wafers is behind "TEXAS ANNOUNCED ITS FIRST PHASE" (P49).
   - c170: "main sources of cash" against the 10-Q's "primary sources of liquidity" (THIN).
   - Three spoken months have no year.
   - "date not yet announced" must be checked again on upload day.
   - Broad tag words remain: mission_control 'sales', 'quarter'; milestone_path 'paid', 'first'; sunrise_earth 'good'. Every placement they allow fits its paragraph (r38 F2).

Findings: 4
REAL: 0

## Items

| Item | Checked against | Mark |
|---|---|---|
| r38 F1: tlsix on rocket_engines | SCENE_MAP 'tlsix' -> 'nasa_table'; cv_tlsix_0 viewed | FIXED |
| rocket_engines tag | `_ev('Starship booster engines', 'starship')`; the scene map shows it only at P47 (Starship) | FIXED |
| P4 background | spec.py bg 'rocket_engines' -> 'filings_desk' (neutral) | FIXED |
| P5 / P48 backgrounds | 'spaceport_coast' -> 'blueprints_desk'; spaceport_coast is used nowhere now | FIXED |
| steady (P18, "HOW THE 2008 CONTRACT PAID") | 'dragon_docked' -> 'deal_table'; cv_steady_0 viewed | FIXED |
| build_def (P41) | 'factory_cranes' -> 'blueprints_desk'; viewed | FIXED (F3 cosmetic) |
| pulling (P45, $13.7B -> $27.1B) | 'factory_cranes' -> 'ledger_stack'; viewed; card text unchanged | FIXED |
| twotwentyfive chart (2025 operating result) | 'rocket_engines' -> 'cash_stacks'; viewed; chart text unchanged | FIXED |
| Event scenes before their year (scene map re-scan) | P4-P61: launch, landing, Dragon, Starlink, AI, Starship, IPO, bond, lock-up and airwaves scenes each sit on their own paragraph | no overclaim (F2 and F4 noted) |
| Card and chart text | panels.py and charts.py unchanged since r38, all confirmed there | unchanged |
| Spoken text, quotes, Sources | Script sha unchanged; 3 quotes word for word (contract_check) | unchanged |
| Dates in the viewer's terms | calendar fiscal year; Q3 = July-September | correct |
| N19 / N17 / N20 | no wording changed | pass |

## Tool runs

- **ai_tells** (..._ai_tells_fact_draft4_round39.txt): KNOWN-WRONG, SAME FACT TWICE and TIME RUNS BACKWARDS are empty. MONTH WITHOUT A YEAR lists the same 3 lines as before (F4). The rest is style and unchanged.
- **fact_diff** (..._fact_diff_fact_draft4_round39.txt): it compares against the 19 Dec pictures review and shows the same 2 new figures, 93.5bn and 6.5bn, and the same c156 / c170 Sources edits that round 38 confirmed. No on-screen text was left behind.
- **contract_check** (..._contract_check_fact_draft4_round39.txt): 0 FAIL, 3 WARN. 98 of 98 spoken numbers are in the ledger, the calc rows are re-worked, and the quotes are word for word. LEDGER-CHANGED: none. SCREEN-CHANGED is expected; this round answers it. My card says to run contract_check myself; the brief says to use the launcher's output, so I used that output.
- **facts_check** (..._facts_check_fact_draft4_round39.txt): "no saved pulls". This video uses research/sources/ only.
- I read the commit diff with git and viewed the covers as images. I changed no file apart from this report.

Handoff (six lines):
1. Stage: fact review (gate 4), draft 4, round 39 (confirmation). Verdict: Fact integrity: PASS.
2. Round 38's REAL finding is fixed: the Falcon 1 card is on nasa_table, and rocket_engines is tagged "starship" only and appears only at P47.
3. The moves to neutral scenes hold: P4 filings_desk, P5 / P48 blueprints_desk, steady deal_table, build_def blueprints_desk, pulling ledger_stack, twotwentyfive cash_stacks. No card text changed.
4. REAL 0. Noted: the louisiana_coast cover shows a built tower behind a card labelled PLAN (status on screen), and earlier picture notes are carried.
5. Next: the showrunner runs `python3 scripts/review.py save fact content/2026-12-17-spacex-filings-story`, then `engine.py next` (the opening stage 4b).
Suggestion: have scene_map.py also print, for each event scene, the first year the paragraph or card states next to the scene's first possible year (Starship 2023, Dragon at the station 2012, Starlink service 2020, Louisiana built: not yet), so a scene from the wrong period shows as a mismatch without a reviewer having to view every cover.
