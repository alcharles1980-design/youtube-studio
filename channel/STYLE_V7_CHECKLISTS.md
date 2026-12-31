# v7 style checklists, one per agent and stage (31 Dec 2026)

Albert, 31 Dec 2026: "V7 is great". Tick your list before you hand off. Each line points to its line in `channel/STYLE_V7.md`; the check that measures it is in brackets.
`python3 scripts/rules.py for <agent> <stage>` prints your list with your other rules. Examples: `python3 scripts/style.py find "<words>"`.
Lines describe what v7 does. A line marked "ours, awaiting Albert" goes further and is not a rule. The facts, the rules and his notes on the video in hand come first.

### scout at research
- [ ] v7.6 -> the topic has a founder with at least 10 dated quotes we can show (no check)
- [ ] v7.3 -> one big sourced figure and one early failure can open the film (no check)
- [ ] v7.84 -> title A is the search phrase; title B the film's own question with the founder's name (style_v7_check)
- [ ] v7.24 -> free real photographs of the subject exist for about a quarter of the pictures (no check)

### source-researcher at research
- [ ] v7.6 -> 10 or more founder quotes, each with exact words, date, place and saved source (contract_check)
- [ ] v7.7 -> each change of who pays has its stake, setback, decision and outcome sourced (no check)
- [ ] v7.9 -> every main figure has its period and one figure to compare it with (no check)
- [ ] v7.55 -> each source has a short name and date that fits a "Facts:" line (no check)
- [ ] v7.44 -> save 2 or more short exact phrases from the key documents, to show as crops (no check)

### story-editor at outline
- [ ] v7.3 -> hook: the figure, what it exceeds, the first failure, the question, in about 100 words (style_v7_check)
- [ ] v7.4 -> promise, 6 to 8 chapters of about 320 words, payoff, close (style_v7_check)
- [ ] v7.7 -> each turn is a moment in the founder's life (no check)
- [ ] v7.6 -> quotes thickest in the early chapters; the first within about 240 words (style_v7_check)
- [ ] v7.10 -> each chapter's first line picks up the last one's thought (no check)
- [ ] v7.30 -> choose the one graphic that returns and fills up, shown empty in the hook (no check)

### scriptwriter at script
- [ ] v7.2 -> 2,300 to 3,100 words, about 162 a minute (style_v7_check)
- [ ] v7.3 -> the hook is about 100 words (style_v7_check)
- [ ] v7.8 -> say when and to whom before each quote (no check)
- [ ] v7.9 -> at most 4 figures in a sentence, each with its period and a comparison (style_v7_check)
- [ ] v7.5 -> sentences of about 14 words, paragraphs of about 42 (style_v7_check)
- [ ] v7.11 -> the payoff answers the hook's question payer by payer; the close asks one question (no check)

### art-director at pictures
- [ ] v7.21 -> a new headline about every 8 seconds, with 2 or 3 pictures under it (style_v7_check)
- [ ] v7.20 -> about 15 pictures a minute and 4 a paragraph (style_v7_check)
- [ ] v7.23 -> each picture shows what those very words name (no check)
- [ ] v7.22 -> no picture used twice (style_v7_check, unique_images)
- [ ] v7.27 -> a setting serves one passage and never comes back (shot_kind)
- [ ] v7.24 -> about a quarter real photographs; the rest made, plus about 8 portraits (style_v7_check)
- [ ] v7.25 -> made pictures look like vivid documentary photographs, one big subject (no check)
- [ ] v7.26 -> framings mixed, more than half outside, warm and cool light about even (style_v7_check)
- [ ] v7.28 -> 15 to 30% full-screen graphics, 6 or more kinds (style_v7_check)
- [ ] v7.29 -> a graphic lies over the moment's own blurred photograph, never on white (no check)
- [ ] v7.31 -> photographs hold 2.5 to 6 s, building graphics up to 12 (style_v7_check, scene_limits)
- [ ] v7.34 -> none of the never-list: no 3D, flashing, cartoon, fake lettering, broken hands (scene_drawn)
- [ ] v7.40 -> real people only as painted portraits, a new ground colour each time (scene_check)
- [ ] v7.42 -> quotes across an empty scene of that moment, name, date and setting shown (no check)
- [ ] v7.44 -> a document is a dark blue sheet with its own phrases on yellow strips (no check)
- [ ] v7.52 -> one card a picture, about 5 words, 10 at most (style_v7_check)
- [ ] v7.53 -> card colour by kind: cyan label, yellow figure, orange date, lime name (no check)
- [ ] v7.55 -> every scene ends with its "Facts:" line; photographs carry their credit (style_v7_check)

### voice-producer at voice
- [ ] v7.60 -> raw takes joined with one gain, nothing else done to them (no check)
- [ ] v7.61 -> each paragraph has a tone; no more than three alike in a row (no check)
- [ ] v7.62 -> whole passages, about six tries each, picked as passages (no check)
- [ ] v7.63 -> pauses 0.4 s between sentences, about 0.76 s between chapters (no check)
- [ ] v7.65 -> no scrap of voice at the start or a join (scrap_check)

### render-engineer at opening
- [ ] v7.71 -> the figure is on screen from the first frame's headline (no check)
- [ ] v7.70 -> about 20 picture starts a minute in the first 45 s (style_v7_check)
- [ ] v7.73 -> the question is on screen and spoken by 0:30 (no check)
- [ ] v7.74 -> dissolves only in the hook; each number stays 2.5 s (opening_check)

### render-engineer at render
- [ ] v7.32 -> 0.45 s dissolves inside a scene, 0.6 s moves between scenes, fades at chapters (style_v7_check)
- [ ] v7.33 -> only a slow drift, 6% at most (scene_drawn)
- [ ] v7.51 -> headline chip top left for the whole scene, Anton on yellow (no check)
- [ ] v7.56 -> no label on made pictures; the one AI line at the end (no check)
- [ ] v7.64 -> near -16.6 LUFS, no music (final_check)
- [ ] v7.31 -> run `python3 pipeline/qa/style_v7_check.py content/<folder> --work WORK`, answer every WARN and FAIL (style_v7_check)

### packager at package
- [ ] v7.80 -> background: one real scene of this film, close, in its own light (no check)
- [ ] v7.81 -> the founder finely painted on the right, over half the width, looking to the words (no check)
- [ ] v7.82 -> 3 or 4 words on the left: name small in white, the rest huge in yellow (style_v7_check)
- [ ] v7.83 -> no Analyst, logo, chart, arrow, white ground or loose oil paint (no check)
- [ ] v7.85 -> description in v7's order, from the two search lines to 3 hashtags (package_check)

### cold-reviewer at cold-review
- [ ] v7.3 -> does the hook give the figure, the failure and the question in about 100 words? (style_v7_check)
- [ ] v7.7 -> is every turn told through the founder, with stake, decision and outcome? (no check)
- [ ] v7.10 -> does each chapter grow out of the last? (no check)
- [ ] v7.9 -> can a listener picture every figure? (no check)

### fact-checker at script
- [ ] v7.8 -> each quote's date and setting are right, and a look back says so (no check)
- [ ] v7.9 -> each comparison is true for the same period (no check)

### qc-inspector at render
- [ ] v7.23 -> on the stills, each picture shows what is being said (no check)
- [ ] v7.34 -> look for broken hands and objects, fake lettering, repeats (no check)
- [ ] v7.54 -> no card covers its subject; pointers touch the thing named (no check)
- [ ] v7.35 -> on the film, 31 changes a minute; nothing still over 4 s before 0:52 (pace_check)
- [ ] v7.59 -> a card stays 2 s or more: ours, awaiting Albert (no check)

### compliance-officer at package
- [ ] v7.56 -> the AI line stands at the end and the altered-content answer matches the pictures (safety_check)
- [ ] v7.40 -> no real person appears in a made scene or as a photograph on the thumbnail (no check)
