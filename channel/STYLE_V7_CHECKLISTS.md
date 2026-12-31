# v7 style lists, one per agent and stage (31 Dec 2026)

Albert, 31 Dec 2026: "V7 is great". `python3 scripts/rules.py for <agent> <stage>` prints your list with your other rules; `python3 scripts/style.py find "<words>"` prints examples.
Three kinds of line. Each points to its line in `channel/STYLE_V7.md`; the check in brackets is explained in `pipeline/qa/check_modes.json`.
- **RULE**, with a box: a rule that already exists, on the page named. Tick it before you hand off.
- **FACT**, no box: what v7 measured. Aim for it, and note a big difference in your hand-off. It stops nothing.
- **PROPOSAL, NOT IN FORCE**: our idea, awaiting Albert. Do not act on it.

### scout at research
- [ ] RULE v7.84 -> Albert says yes to title A; PACKAGING section 1 (no check)
- FACT v7.6 -> v7 measured: 10 paragraphs with the founder's own dated words. The check asks for 6 (story_check)
- FACT v7.3 -> v7 measured: the film opens on one sourced figure and one early failure (no check)
- FACT v7.84 -> v7 measured: title A is the search phrase, title B the film's own question with the founder's name (no check)
- FACT v7.24 -> v7 measured: 25% of the pictures are free real photographs (style_v7_check)

### source-researcher at research
- [ ] RULE v7.6 -> each quote has exact words, a date and a saved source; STORY_STANDARD point 7 (story_check)
- [ ] RULE v7.9 -> each figure has its date, unit and source; RULES R3 (contract_check)
- FACT v7.6 -> v7 measured: 10 founder-quote paragraphs. The check asks for 6 (story_check)
- FACT v7.7 -> v7 measured: each change of who pays has a stake, a setback, a decision and an outcome (no check)
- FACT v7.9 -> v7 measured: main figures come with one figure to compare them with (no check)
- FACT v7.44 -> v7 measured: 2 documents shown as crops, 2 to 4 of their own short phrases each (no check)
- PROPOSAL, NOT IN FORCE, awaiting Albert: v7.6 -> 10 founder-quote paragraphs for every company story (no check)

### story-editor at outline
- [ ] RULE v7.7 -> the money story hangs on the founder; STORY_STANDARD point 4 (no check)
- [ ] RULE v7.6 -> 6 founder-quote paragraphs, the first within 320 words; STORY_STANDARD (story_check)
- [ ] RULE v7.10 -> each chapter opens with a bridge; SCRIPT_FLAWS M19 (no check)
- [ ] RULE v7.3 -> the hook fits in 30 seconds; RULES R2. The outline sheet allows 40, RULES wins. v7 took 37.6 (style_v7_check)
- [ ] RULE v7.4 -> three chapters of about 3 minutes; STRUCTURE spine. The outline sheet says 3 to 6. v7 has 7 of 2 minutes (style_v7_check)
- [ ] RULE v7.9 -> three spoken figures a chapter; AGENT_STANDARDS story row. v7 has about 4 (style_v7_check)
- FACT v7.3 -> v7 measured: hook of 99 words: the figure, what it exceeds, the first failure, the question (style_v7_check)
- FACT v7.4 -> v7 measured: promise, 7 chapters of 320 words in the middle, payoff, close (style_v7_check)
- FACT v7.6 -> v7 measured: quotes by chapter 5, 3, 1, 1, 0, 3, 1 (no check)
- FACT v7.30 -> v7 measured: one graphic returns 8 times and fills up, empty at 0:30, whole at the payoff (no check)

### scriptwriter at script
- [ ] RULE v7.8 -> say who, when and where around each quote; STORY_STANDARD point 2 (no check)
- [ ] RULE v7.9 -> each figure is followed by what it means; RULES R16 (no check)
- [ ] RULE v7.2 -> about 150 words a minute; STRUCTURE spine. The outline sheet says 150 to 170: our pages disagree. v7 has 162 (style_v7_check)
- [ ] RULE v7.1 -> 12 to 16 minutes, or the blueprint's range; CHECKLIST Body. v7 runs 17.4 (style_v7_check)
- [ ] RULE v7.5 -> most sentences 8 to 25 words, the average 14 or more; SCRIPT_FLAWS F12, F14. v7: 14.5 (style_v7_check)
- [ ] RULE v7.5 -> no five sentences in a row of one length, 60% different first words; SCRIPT_FLAWS F14. v7 misses both (ai_tells, style_v7_check)
- FACT v7.2 -> v7 measured: 2,804 words, 162 a minute (style_v7_check)
- FACT v7.3 -> v7 measured: 99 words in the hook (style_v7_check)
- FACT v7.9 -> v7 measured: a figure in 34% of sentences, 4 in one sentence at most (style_v7_check)
- FACT v7.5 -> v7 measured: sentences of 14 words, paragraphs of 42, in the middle (style_v7_check)
- FACT v7.11 -> v7 measured: the payoff answers the hook payer by payer; the close asks one question (no check)

### art-director at pictures
- [ ] RULE v7.21 -> scenes of 5 to 9 s, 2 or 3 pictures each; RULES R1. v7: 41 of 123 run longer (style_v7_check)
- [ ] RULE v7.28 -> 6 or more ways to show numbers; SCRIPT_FLAWS P28. v7 labels 3 (shot_kind)
- [ ] RULE v7.22 -> no picture used twice; RULES R18a (unique_images)
- [ ] RULE v7.27 -> no setting comes back; SCRIPT_FLAWS P28; at most 2 office passages; imagery_targets.json r19 (shot_kind)
- [ ] RULE v7.20 -> 3 or more pictures a paragraph on average; imagery_targets.json scene_video (scene_limits)
- [ ] RULE v7.31 -> a photograph up to 6 s, a building chart up to 12; imagery_targets.json scene_video (scene_limits)
- [ ] RULE v7.35 -> nothing still over 5 s, but 6 on one picture and 12 on a building chart; RULES R1, R18d (pace_check)
- [ ] RULE v7.23 -> each picture shows what the words name; RULES R1 (no check)
- [ ] RULE v7.50 -> text on every picture; SCRIPT_FLAWS P30 (scene_check)
- [ ] RULE v7.40 -> no photograph of a real person; a new person is drawn in ink until Albert answers; RULES R6 (no check)
- [ ] RULE v7.43 -> name, date and setting under every founder quote; STORY_STANDARD point 6. v7 misses one (style_v7_check)
- [ ] RULE v7.55 -> a source line for every chart and figure; RULES R3 (no check)
- [ ] RULE v7.34 -> no 3D, no flashing; STYLE, look and flow (scene_drawn)
- FACT v7.21 -> v7 measured: a new headline every 8.1 s, 2.2 pictures under it (style_v7_check)
- FACT v7.20 -> v7 measured: 15.4 pictures a minute, 4.3 a paragraph (style_v7_check)
- FACT v7.24 -> v7 measured: 72% made, 25% real photographs, 8 portraits (style_v7_check)
- FACT v7.25 -> v7 measured: made pictures look like vivid documentary photographs, one big subject (no check)
- FACT v7.26 -> v7 measured: 42% wide, 38% medium, 21% close; 59% outside; 52% warm (style_v7_check)
- FACT v7.28 -> v7 measured: 22% full-screen graphics in 8 kinds (style_v7_check)
- FACT v7.29 -> v7 measured: graphics lie over the moment's own blurred photograph (no check)
- FACT v7.42 -> v7 measured: 10 of 11 founder quotes stand across an empty scene of that moment (no check)
- FACT v7.44 -> v7 measured: a document is a dark blue sheet, its own phrases on yellow strips (no check)
- FACT v7.52 -> v7 measured: one card a picture, 5 words in the middle, 10 at most (style_v7_check)
- FACT v7.53 -> v7 measured: card colour by kind: cyan label, yellow figure, orange date, lime name (no check)
- PROPOSAL, NOT IN FORCE, awaiting Albert: v7.40 -> painted portraits for every real person (no check)

### voice-producer at voice
- [ ] RULE v7.60 -> the raw take, no processing; SCRIPT_FLAWS V16 (no check)
- [ ] RULE v7.61 -> varied pitch, pace and tone; SCRIPT_FLAWS V15 (monotony_gate)
- [ ] RULE v7.65 -> no scrap of voice at the start or a join; SCRIPT_FLAWS V18 (scrap_check)
- FACT v7.61 -> v7 measured: five tones, at most three paragraphs alike in a row (no check)
- FACT v7.62 -> v7 measured: whole passages, about six tries each, picked as passages (no check)
- FACT v7.63 -> v7 measured: 0.4 s between sentences, 0.76 s between chapters (no check)

### render-engineer at opening
- [ ] RULE v7.70 -> 25 or more visible changes a minute, no still stretch over 4 s; RULES R1 (pace_check)
- [ ] RULE v7.71 -> the big number made concrete by 0:10; RULES R2 (style_v7_check)
- [ ] RULE v7.73 -> the question said out loud by 0:30; RULES R2. v7 starts it at 0:30.2 (style_v7_check)
- [ ] RULE v7.74 -> a picture with a figure holds about 2.5 s; SCRIPT_FLAWS P27 (opening_check)
- FACT v7.70 -> v7 measured: 32 changes and 20 new pictures a minute in the first 45 s (style_v7_check)
- FACT v7.74 -> v7 measured: dissolves only in the hook (no check)

### render-engineer at render
- [ ] RULE v7.35 -> 30 or more changes a minute; nothing still over 5 s, but 6 on one picture and 12 on a building chart; RULES R1, R18d (pace_check)
- [ ] RULE v7.64 -> -17 to -12 LUFS, peak at or under -1 dBTP; BENCHMARK numbers table (final_check)
- [ ] RULE v7.56 -> no label on made pictures, one AI line at the end; SCRIPT_FLAWS P32 (no check)
- FACT v7.32 -> v7 measured: 0.45 s dissolves inside a scene, 0.6 s moves between scenes, fades at chapters (style_v7_check)
- FACT v7.33 -> v7 measured: a slow drift, 6% of zoom (no check)
- FACT v7.51 -> v7 measured: headline chip top left for the whole scene, Anton on yellow (no check)
- FACT v7.31 -> compare the film: `style_v7_check.py content/<folder> --work WORK --pace FILE`, FILE from `pace_probe.py finished` (style_v7_check)

### packager at package
- [ ] RULE v7.82 -> 2 to 4 words with the founder's name on both thumbnails; PACKAGING section 2 (package_check)
- [ ] RULE v7.80 -> thumbnails match the film's own images and style; PACKAGING section 2, Albert, 30 Dec 2026 (no check)
- [ ] RULE v7.84 -> a title of about 10 words; CHECKLIST Title. v7 has 6 and 7 (style_v7_check)
- [ ] RULE v7.85 -> 3 hashtags, 8 to 15 tags, the fixed lines; PACKAGING sections 3 to 5 (package_check)
- FACT v7.80 -> v7 measured: one real scene of the film, close, in its own light (no check)
- FACT v7.81 -> v7 measured: the founder finely painted on the right, over half the width, looking to the words (no check)
- FACT v7.82 -> v7 measured: 3 words, the name small in white, the rest huge in yellow, on the left (style_v7_check)
- FACT v7.83 -> v7 measured: no Analyst, logo, chart, arrow or white ground (no check)

### cold-reviewer at cold-review
- [ ] RULE v7.7 -> every turn told through the founder; STORY_STANDARD point 3 (no check)
- [ ] RULE v7.10 -> each chapter grows out of the last; SCRIPT_FLAWS M19 (no check)
- FACT v7.3 -> v7 measured: the hook gives the figure, the failure and the question in 99 words (style_v7_check)
- FACT v7.9 -> v7 measured: big figures come as something the ear can picture (no check)

### fact-checker at script
- [ ] RULE v7.8 -> each quote's date and setting are right, a look back says so; STORY_STANDARD point 2 (no check)
- [ ] RULE v7.9 -> each comparison is true for the same period; RULES R3 (no check)

### qc-inspector at render
- [ ] RULE v7.23 -> each picture shows what is being said; RULES R1 (no check)
- [ ] RULE v7.35 -> nothing still over 5 s, but 6 on one picture and 12 on a building chart; RULES R1, R18d (pace_check)
- [ ] RULE v7.34 -> no broken hands or objects, no fake lettering; SCRIPT_FLAWS P1, P31 (no check)
- FACT v7.54 -> v7 measured: cards in four places; 28 pointers to the thing named (no check)
- [ ] RULE v7.59 -> a card with a number under about 2.5 s is a finding; SCRIPT_FLAWS P27. v7 has 22 of 31 (style_v7_check)
- FACT v7.59 -> v7 measured: half of all cards are up for 1.6 s (no check)
- PROPOSAL, NOT IN FORCE, awaiting Albert: v7.59 -> every other card stays 2 s or more (no check)

### compliance-officer at package
- [ ] RULE v7.56 -> the altered-content answer matches the pictures; RULES R18i (ai_disclosure)
- [ ] RULE v7.40 -> no photograph of a real person on the thumbnail; RULES R6 (no check)
