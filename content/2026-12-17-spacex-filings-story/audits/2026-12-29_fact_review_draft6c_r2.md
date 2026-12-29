Script sha: 903679a63023
Claims sha: ad69574d66e2
Revision: 657d3729
Claims blob: a7dbab45f85a1beb5406563ccb0e0a7102263432
Spoken sha: 59e1f6b2a239
Screen sha: 9a2aa780ba80
Scope: full

Fact integrity: FAIL

The spoken script and all ten Musk quote cards are right. Four things on screen are not: two headlines say more than their sources, and two invented scenes read as real events. Each is a small change to a label or picture; no voice line changes.

## Findings

1. **REAL. p13.2, both pictures (`v6_p13_letter.jpg`, `v6_p13_night.jpg`).** Under "HIS NOTE TO THE STAFF", "THAT SAME DAY, TO HIS STAFF" and the card "2 AUGUST 2008 / ELON MUSK", the film shows a photo-like man typing at night, his face partly visible. A viewer will take him for Musk that evening. Nothing on these frames says they are invented, and the man changes clothes and office between the two pictures. The source (c209) holds only the note's text. The script's picture note says "No drawn person (R6)"; POLICY section D bars a photo-like picture of a real person. Fix: the empty workshop with one lit screen that the script asks for, in both pictures.
2. **REAL. p08.2, first picture (`v6_p08_debris.jpg`), label "KWAJALEIN, THE NEXT MORNING".** The label gives a place and time to an invented photo-like wreck on a beach. The saved statement (c210) mentions "debris" to be analysed; neither it nor c03 says wreckage lay on a beach that morning. Fix: move the label to the palm-tree picture. If the wreck stays, label it with a sourced fact that has no place or time, such as "The rocket was lost" (the blog post's words), and change the headline over it.
3. **REAL. p22.1 headline "SATELLITES TO PAY FOR MARS".** The source (c216) says "help fund a city on Mars", and the voice says "help fund". The headline drops "help", the same error fixed in p26 after draft 6b. It stays up for all three pictures, including the quote card. Fix: "Satellites to help fund Mars".
4. **REAL. p06.3 headline "A WARNING FROM FRIENDS".** The record (c218) says "some of my friends still think the real goal was turn a large fortune into a small one". That is what friends thought, told as a joke; it is not a warning. Fix: "What some friends thought".
5. **Safe-but-noted (THIN). p47.3 label "21 DECEMBER: THE BOOSTER".** Row c236 states the date, but the saved excerpt does not hold it; it only times the ship's catch on 22 December. The draft 6b review records that AP and Engadget confirm both dates. Add the site's sentence dating the booster catch to the saved file and the row, or use "First, the booster".
6. **Safe-but-noted. p47.3 pictures.** The booster hangs between two towers; the source has one launch tower. The ship stands beside the tower, not held by the arms, under a night-blue sky with floodlights; the source puts the catch at 1:46 pm local time. With exact dates on them, these can be picked apart. Better: one tower, the ship held by the arms, daylight.
7. **Safe-but-noted. End line "Some pictures in this video are illustrations made with AI."** By the credits in SCENES.yaml, 200 of 277 pictures are illustrations, plus 8 painted portraits; 69 are NASA photos. "Some" is true but understates it, and it is now the only general notice. Better: "Most pictures in this video are illustrations made with AI. NASA photos are credited."
8. **Safe-but-noted. p35.1 label "SEATTLE, 2015: WOULD SPACEX SELL SHARES?"** The question was about going public. The film has already said SpaceX raised private money from investors in 2002. Better: "Seattle, 2015: would SpaceX go public?"
9. **Cosmetic. p17.2 first picture.** Snow at the window and an old dial phone sit beside "On the call, Christmas week 2008". No source says where he took the call. A plain desk phone without snow is safer.

Findings: 9
REAL: 4

## Items

All ten Musk quote cards match their saved sources word for word, with the right name, date and setting: SOURCED.

| Card | Row |
|---|---|
| p6, Senate committee, 5 May 2004 (headline: finding 4) | c218 |
| p8, statement, 25 March 2006 | c210 |
| p13, staff note, 2 August 2008 (pictures: finding 1) | c209 |
| p14, CBS, 30 March 2014, "Looking back" | c207 |
| p17, two cards, CBS 2014, "he recalled" | c208 |
| p20, to reporters, December 2015 | c213 |
| p22, Seattle, 16 January 2015 (headline: finding 3) | c216 |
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

The other 52 paragraphs: a comparison with the v5 plan shows seven swapped pictures (p2, p4, p5, p36, p39, p41, p42) and no changed headline, label, chart figure or source line. I read all their labels against the voice and found no new error. For their sources I rely on the review of 28 December (draft 5d, r7). `graphics.yaml` moved four timelines and dropped one. `hook_page.py` figures match the script.

## Tool runs

- ai_tells: KNOWN-WRONG and SAME FACT TWICE are both empty.
- fact_diff (against 6b): 1 gone, 2 new, all intended.
- contract_check: 0 FAIL, 16 WARN; every `own` sum it lists was worked out again and matches. No row's wording or quote changed since the last review.
- facts_check: no saved data pulls, so nothing to compare.
- Frames read: new_story_1 to 5 and late_00 to 09. I did not watch the film in motion.

**Facts: Fix first**

1. Done: full fact review of draft 6c and its screens; this file only.
2. Checks run: four attached outputs read; ten quote cards matched to their saved sources; every scene label read.
3. Open doubts: the saved file does not hold the booster's catch date (finding 5).
4. For the next stage: fix findings 1 to 4 in SCENES.yaml and the pictures, then review those four scenes again. Findings 5 to 9 can go in the same pass.
5. Definition of done met: yes for the review; the draft is not ready.
6. Suggestion: below.

Suggestion: have scene_check fail when a picture marked `people: true` shares a scene with a card that has a `who` name, and list every scene headline that drops a scope word ("help", "some", "about") found in its own quote (NEW).
