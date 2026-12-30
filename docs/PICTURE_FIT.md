# Can a machine find the wrong pictures? Measured 29 Dec 2026

Asked: check that each picture shows what is said over it, that no setting is used twice, and catch distorted hands or faces. Measured on SpaceX pictures already judged, one cloud job
($0.008, `research/tools/2026-12-29_picture_fit_job.py`): **used** = the 202 made pictures in the v6 film; **dropped** = 137 that were in an earlier v5 or v6 plan and were taken out;
**never** = 181 made and never placed (spares and rejects; no words of their own, so their paragraph's).

## Words over the picture: DOES NOT SEPARATE, not built
Share of other passages that fit the picture better than its own words. AUC: 0.5 is a coin toss, 1.0 is perfect.

| Model | AUC dropped v used | at "over half fit better": dropped named | used named (false alarms) |
|---|---|---|---|
| SigLIP2 so400m | 0.54 | 38 of 137 (28%) | 44 of 202 (22%) |
| CLIP B/32 | 0.51 | 41 of 137 (30%) | 60 of 202 (30%) |

Picture against its own note: AUC 0.50 (SigLIP2) and 0.52 (CLIP). Never-placed against used: 0.59 to 0.66 on the words, still no use as a gate or a suggestion.
So there is NO score to suggest a version with: the picking sheets (`pipeline/imagery/picks.py`) suggest nothing; the art-director looks.

Limits: "dropped" is not "judged wrong". Many were taken out for timing, or for faults a text score cannot see. Nobody labelled each picture with why.

## One setting used twice: USEFUL AS ADVICE, built
DINOv2 small (already used by R19c), every pair of the v6 film, not only those within 30 s. Above cosine 0.8: **21 pairs, all one subject and setting by eye**; 12 are the painted
portraits of one person (perhaps meant), 9 are others (server racks, satellites over Earth, hourglasses, paper stacks, hands on a circuit board). Above 0.85: 8 pairs. These shipped in v6.
Misses below 0.8 were not looked for, and one person judged the pairs (the builder, on one contact sheet). Against the pictures not in the film, above 0.85: 14 of 318 look like a used one.
`pipeline/qa/scene_similarity.py` names such pairs as a WARN (`film_advise_cosine` in `channel/imagery_targets.json`). Never a FAIL.

## Distorted hands and faces: no detector
No detector was tried: fewer than ten pictures are recorded as rejected for a bent hand or face, too few to prove one. Judge hands and faces at full size (versions make that a choice, not a redo).

## Which pictures are hard
The rule (`gpu_images.hard_of`) marks 44% of the v6 pictures. They were NOT dropped more often than the rest (hard 58 dropped to 88 used; other 67 to 113), so the history does not show
that hard pictures fail more. Three versions of them is a choice to have something to pick from, not a measured fix.
