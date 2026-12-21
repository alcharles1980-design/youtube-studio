Script sha: f5277baf9362
Claims sha: 463c45bccbc1
Revision: aaaf4513
Claims blob: 5a5b4bb819f2e51f82168c64e258a43f994405b4
Spoken sha: ffa225f5754f
Screen sha: 4e110450d561
Scope: full

Fact integrity: PASS

Fact review, round 44 (draft 4, r15). A short confirmation round on the pictures. Round 43 (r14) passed. The Script sha and Claims sha are the same as r14's; only the Screen sha changed. The git diff from 5e24303e to HEAD in visuals/ touches only `spec.py` (`_speed`: full-frame cutaways of a paragraph's own scenes wherever a gap between strong changes runs over 3.6 s; `weak_pairs.json`), `assign_scenes.py` (three overrides), `scene_plan.json` and six stills (`ch_`/`cv_` hardest_0, starship_4, fromhere_0). No card text or number changed: the redrawn covers carry the same labels.

How I checked: I rebuilt the scene map with the logic of `visuals/scene_map.py`, written to /tmp (the script itself writes into audits/, which this review may not change). `scene_map.py` cannot see the new cutaways, because they are `BG()` covers, not `cv_` covers. So I also diffed `spec.SPEC` with and without `_speed` (`NOSPEED=1`), which lists every cutaway, the sentence it lands in and its place in that sentence. Then I looked at the three new stills, the cutaway scenes and the cards they cover, and checked each scene's `from` year and state (`scenes.SCENE_TAGS`) against `scenes.PARA_YEARS`.

Result: every cutaway is one of its paragraph's own assigned scenes, and all but one (rocket_night_hangar in P28, which replaced rocket_engines through the new starship override) already appeared in that paragraph in the 10:15 scene map. No scene is dated after its paragraph's year. No scene shows an event the words do not describe: no landing, no launch, no exchange shown for a private raise. All three re-scened stills fit:
- hardest_0 (P12, 2007) -> launch_control: a plain office with monitors and a pad seen through the window. Its tag says from 2002, and nothing in it is specific to a later year. The card "SHOTWELL'S HARDEST JOB / FINDING INVESTORS" is unchanged and matches the spoken sentence.
- starship_4 (P28, 2025) -> rocket_night_hangar: a rocket standing in a hangar. This fits "a rocket that had not yet flown a mission that brought in revenue". The card "STARSHIP, SPACEX'S NEXT-GENERATION ROCKET, SpaceX 424B4, rocket business, 2025" is unchanged.
- fromhere_0 (P32, 2026) -> rocket_factory_floor: a hall of rocket stages. It is neutral behind "EVERY FIGURE FOR SPACEX AS A WHOLE INCLUDES XAI AND X", and it makes no claim.

The Shotwell quote card (cv_shotq_0, P12) matches the spoken quote and its Sources line word for word, and it stays in its own sentence (N17). The cutaway cv_attempts_5 in P14 shows "ATTEMPT 4, 28 SEPTEMBER 2008, ORBIT" as the voice says the fourth try on 28 September 2008.

## Findings

No REAL findings. Five are safe-but-noted and one is cosmetic. They are for the pictures review; none is a fact error.

1. Safe-but-noted. P46, sentence 6, "Among its new orders in the third quarter was a contract to land cargo on the Moon with Starship." The cutaway falcon9_pad_day_v2 (tag: "a Falcon 9 on the pad") comes in at 0.55 of the sentence and holds to the end of the paragraph. It hides cv_backlog_4, the card the script's screen note says is "lit as the voice names it", just as the Moon order is spoken. The rocket is drawn as a generic rocket, not a recognisable Falcon 9, and it is not shown landing, so nothing false is shown. But the sourced card disappears at the moment its claim is said. Fix: in `_speed`, never place a cutaway in the last sentence of a paragraph after a card that the script note says is lit with the voice, or use starship_pad there.
2. Safe-but-noted. P46, sentence 2, "Backlog means work customers have signed up for...". The cutaway ground_station_dishes at 0.061 covers the definition card cv_backlog_def_0 while the definition is spoken. (The definition card authored for this sentence was dropped as "the same picture drawn again".)
3. Safe-but-noted. P12, sentence 3 (the Shotwell quote, 7.15 s). The quote card shows from 0.45 to 0.725, about 2 s, and is then replaced by a bare rocket_high_sky_v2 while "struggling and getting through it" is still being spoken. The words are right, but the card is on screen too briefly to read.
4. Safe-but-noted. P40, sentence 3, "So Starlink was the only one of the three paying its running costs." The cutaway is gpu_racks, the AI business's picture. A viewer could take the picture to point at the wrong business. remote_home_dish, which is already in this paragraph, would match the words.
5. Safe-but-noted. P28 (cutaways) and cv_starship_4: the picture under the STARSHIP label is the house style's generic red-nosed rocket, not Starship's shape. The house style draws every rocket this way and nothing on screen claims a likeness. Noted only.
6. Cosmetic (tooling). `visuals/scene_map.py` does not list the `BG()` cutaways that `_speed` adds. It also writes `audits/2026-12-20_art-director_scene_map.md`, so a reviewer cannot run it without changing a file `review.py save` watches.

Findings: 6
REAL: 0

## Items

| Item | Where | Mark |
|---|---|---|
| Spoken script, claims ledger, Sources section | unchanged since r14 (same Script and Claims sha); fact_diff 0 gone; its 2 "new" numbers come from comparing against the 19 Dec pictures-review baseline (draft3z) and were reviewed in r13/r14 | SOURCED (as r14) |
| Card text on hardest_0, starship_4, fromhere_0 | redrawn stills, same labels as before | SOURCED (unchanged) |
| Shotwell quote card, NASA interview 15 Jan 2013 | P12 | SOURCED, word for word |
| Falcon 1 attempts chart, 28 Sep 2008 orbit | P14 cutaway | SOURCED (unchanged chart) |
| 3 re-scened stills: year and state | P12 2007, P28 2025, P32 2026 | fit; no scene dated after its year |
| ~80 cutaways in P5-P61 | each its paragraph's own scene | fit; notes 1-4 above |
| Dates in the viewer's terms vs fiscal year ends | no card or spoken date changed | unchanged, as r14 |

## Tool runs

- ai_tells (round 44): KNOWN-WRONG empty; SAME FACT TWICE empty. MONTH WITHOUT A YEAR lists two lines ("Later that year, on 18 August" and "July to September"), both with the year in the line or the sentence before, as in earlier rounds.
- fact_diff (round 44, against draft3z): 0 gone, 2 new (93.5bn / 6.5bn, row c78), and 3 Sources-line edits (c156, c170). All were in place before r14, which passed on the same Script sha. No on-screen text was left behind; no Sources quote is missing from the script.
- contract_check (round 44): 0 FAIL; quotes 3/3 word for word; 98/98 spoken numbers in the ledger. The one new line is SCREEN-CHANGED against r14, which is what this round answers. The WARNs for amounts written in words ("three", "two" as counts) and for new names are unchanged from round 43.
- facts_check: "no saved pulls in research/data" (as in round 43). The ledger rows rest on research/sources, per contract_check's VALUE line.
- My own checks, read-only: the scene map rebuilt to /tmp; spec with and without `_speed` diffed; stills looked at (cv_hardest_0, cv_starship_4, cv_fromhere_0, launch_control, rocket_night_hangar, rocket_factory_floor, cv_attempts_0/5, cv_shotq_0, falcon9_pad_day_v2 and other cutaway scenes); SCENE_TAGS checked against PARA_YEARS.

Suggestion: have `_speed` (or a check beside it) refuse a cutaway that covers a card the script's screen note marks "lit as the voice names it" or a quote card before its sentence ends, and make `scene_map.py` list `BG()` cutaways and take its output path as an argument.
