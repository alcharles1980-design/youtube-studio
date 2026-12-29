Script sha: 903679a63023
Claims sha: ad69574d66e2
Revision: dd5f3e36
Claims blob: a7dbab45f85a1beb5406563ccb0e0a7102263432
Spoken sha: 59e1f6b2a239
Screen sha: 1cff4ae87c5a
Scope: full

Fact integrity: PASS

No REAL finding is left. The four REAL screen findings of the last round are fixed, and the fixes brought in no new error. The spoken script and the ledger are unchanged since that round. I also did that round, so this is a second look by the same reviewer.

## Findings

1. **Safe-but-noted. p47.3, the two catch pictures (left as they were on purpose).** The booster hangs between two towers; the source (c236) has one launch tower. The ship stands beside the tower, not held by the arms, under a night-blue sky with floodlights; the source times that catch at 1:46 pm local time. The voice and labels are true, and the catches did happen, so this is not a false claim. But "22 December: the ship" dates a scene that did not look like this, and a space fan may say so. Better when pictures are next made: one tower, the ship in the arms, daylight.
2. **Safe-but-noted. p13.1, third picture (`v5p_p13_01.jpg`), "AUGUST 2008: THIRD TRY FAILED".** Thin burnt rods lie in shallow water. The picture was made as scorched metal on a coral beach; no saved source puts wreckage there. It is an old picture that I did not raise last round. Unlike the removed p8 wreck, it shows nothing recognisable as a rocket, and its label dates the failure, not the scene. A plain sea or sky would remove the doubt.
3. **Safe-but-noted. c236, "21 and 22 December".** The row and the script's picture note still give 21 December for the booster, and the saved excerpt still does not hold that date. The screen no longer shows it. Add the site's sentence to the saved file.

Findings: 3
REAL: 0

### The nine findings of the last round

| Finding | Now | Result |
|---|---|---|
| 1 REAL, p13.2 photo-like man under Musk's name | an empty workshop, then an empty desk with a blank laptop; nobody in either | Fixed |
| 2 REAL, p08.2 invented wreck, "Kwajalein, the next morning" | light on water, "The morning after"; no wreck, no place name | Fixed |
| 3 REAL, p22.1 "Satellites to pay for Mars" | "Satellites to help fund Mars" | Fixed; matches c216 |
| 4 REAL, p06.3 "A warning from friends" | "What some friends thought" | Fixed; matches c218 |
| 5, p47.3 "21 December: the booster" | "December 2026: the booster" | Fixed on screen; see note 3 |
| 6, p47.3 catch pictures | unchanged on purpose | Note 1 |
| 7, end line "Some pictures" | "Most pictures in this video are illustrations made with AI." | Fixed; 200 of 277 are illustrations, plus 8 painted portraits |
| 8, p35.1 "would SpaceX sell shares?" | "would SpaceX go public?" | Fixed; matches c211 |
| 9, p17.2 snow at the window | window cropped away; the old dial phone stays | Fixed enough; the card claims nothing about the phone |

## Items

All ten Musk quote cards match their saved sources word for word, with the right name, date and setting: SOURCED.

| Card | Row |
|---|---|
| p6, Senate committee, 5 May 2004 | c218 |
| p8, statement, 25 March 2006 | c210 |
| p13, staff note, 2 August 2008 | c209 |
| p14, CBS, 30 March 2014, "Looking back" | c207 |
| p17, two cards, CBS 2014, "he recalled" | c208 |
| p20, to reporters, December 2015 | c213 |
| p22, Seattle, 16 January 2015 | c216 |
| p35, Seattle, 16 January 2015; the headline carries "not public" | c211 |
| p47, X, 22 December 2026, "On reusability" | c237 |

Other screens in the ten paragraphs:

| Screen | Mark |
|---|---|
| p6 greenhouse, US rockets too costly, Russian missiles, 14 March 2002 | SOURCED (c228; founding date passed in the last review) |
| p8 "FAA thought: a fuel leak" | SOURCED (c03) |
| p13 and p14 timelines: 2006, 2007, August 2008, 28 September 2008 | SOURCED |
| p14 "His own money: about $100 million" | SOURCED (c230); the voice adds "by his own estimate" |
| p17 $1.6 billion, 12 flights, 23 December 2008 | SOURCED (c13); his "$1.5 billion" is not shown |
| p20 "June 2015: a NASA cargo flight lost" | SOURCED (c231). The invented sky picture claims no more than the source, which puts the failure 2 minutes after lift-off |
| p20 "many deemed impossible" | exact in the 424B4 and given as SpaceX's words; the quote-ground warning is a false alarm caused by the "SpaceX:" prefix |
| p20 NASA landing photos | credited "a later Falcon 9 landing, September 2024" |
| p20 landing at night, sonic boom, still standing | SOURCED (c213) |
| p26 $4.4bn against $4.1bn; "Meant to help pay", "Could help pay" | SOURCED; "help" is kept |
| p35 11 and 15 June 2026, $85.7bn, $18.7bn, 4.6 years | SOURCED |
| p47 first orbit Q3 2026, 26 satellites, first revenue mission | SOURCED (c87); the old photo is labelled "An earlier Starship launch" |

The other 52 paragraphs: against the v5 plan, seven pictures were swapped (p2, p4, p5, p36, p39, p41, p42) and no headline, label, chart figure or source line changed. I read their labels against the voice last round and found no error; nothing there has changed since. For their sources I rely on the review of 28 December (draft 5d, r7). `graphics.yaml` and `hook_page.py` are unchanged since the last round.

## Tool runs

- ai_tells: same as last round; KNOWN-WRONG and SAME FACT TWICE are empty.
- fact_diff (against 6b): 1 gone, 2 new, all intended.
- contract_check: 0 FAIL, 16 WARN; the `own` sums match. No row's wording or quote changed. Its SCREEN-CHANGED warning is what this review answers.
- facts_check: no saved data pulls, so nothing to compare.
- Frames read: new_story_fix this round; new_story_1 to 5 and late_00 to 09 last round. I did not watch the film in motion, so the longer quote holds in `build_scenes.py` are not judged here. I read the end line in SCENES.yaml, not on a new frame.

**Facts: PASS**

1. Done: full fact review of draft 6c and its corrected screens; this file only.
2. Checks run: four attached outputs read; every changed line of SCENES.yaml read against its source; ten corrected frames looked at.
3. Open doubts: none that make a claim false; notes 1 to 3.
4. For the next stage: re-check c236 on upload day, as its note says.
5. Definition of done met: yes.
6. Suggestion: below.

Suggestion: have scene_check list every ILLUSTRATION picture whose label holds a day or month, so the reviewer compares the scene with the source (weather, light, place) in one pass (NEW).
