# The v7 style: SpaceX v7, measured (31 Dec 2026)

Albert, 31 Dec 2026 02:42 ET: "Remember we need to follow our latest video spcx v7 style in every sense and aspect". So this is the style we follow for new videos.
Your list: `channel/STYLE_V7_CHECKLISTS.md`. Examples: `python3 scripts/style.py find "<words>"`. Compare a video: `python3 pipeline/qa/style_v7_check.py content/<folder>` (a report, it stops nothing). Numbers: `channel/style_v7.json`; saved runs: `channel/style_v7_measured/`.

**What wins.** `channel/RULES.md`, `channel/QUALITY_STANDARD.md` and `channel/POLICY.md` stay in force and win wherever they are stricter or differ. This page adds no rule. It wins only over older look lines in `channel/STYLE.md`. Where v7 itself misses a rule, the rule stands: see "Where v7 does not meet our own rules".

**Albert, 31 Dec 2026 02:56 ET: "V7 is great"** (chat, relayed by the main chat), answering whether anything in v7 should not be copied. He named nothing to leave out: v7 as delivered is the model. It is not a yes to upload it.

**How to read it.** Each line has a number, what v7 does, the file it was measured from, and what it rests on.
- What v7 does rests on "V7 is great" as a whole. "Albert" with a quote = he also spoke of that very thing. "Ours" = he did not name it: the number, the wording or the choice is our reading of the film.
- **Is there a rule for a number? `channel/STYLE_V7_RULES.md`** has one row for every number here that the check measures: every value our pages, cards, skills, prompts and tools give for it, with page and line, and whether v7 meets it. A rule always judges; our bands stand only where there is none.
- Anything beyond what v7 does is marked PROPOSAL, NOT IN FORCE, awaiting Albert. All of them stand together at the end, under "Albert decides".
- He watched v7 all the way through: asked that and for any notes, he said "yes, no notes" (31 Dec 2026 02:56 ET; `memory/DECISIONS.md` on branch `video/spacex-v7-prep`). A later note of his wins over this page.

## Script (`voice/lines.json`, `script.md` draft 6e)
| Line | What v7 does | Measured from | Rests on |
|---|---|---|---|
| v7.1 | 17:25 long: 17:17 of voice and 8 s of silent last picture | audits/2026-12-30_final_check_v7.md, SCENES.yaml `end` | ours |
| v7.2 | 2,804 words; 162 a minute over the whole film, pauses included | voice/lines.json | ours |
| v7.3 | Hook: 99 words, 37.6 s, 4 paragraphs: the big number, what it exceeds, the first failure, the question | voice/lines.json, hook_mix.wav | ours |
| v7.4 | Promise (2 paragraphs), 7 chapters, Payoff, Close. A chapter is 320 words and 119 s in the middle; shortest 246 words and 91 s, longest 443 words and 163 s | voice/lines.json, metadata.json chapters | ours |
| v7.5 | 62 paragraphs, 42 words in the middle, longest 146. Sentences: 14 words in the middle, 14.5 on average, none of 30 or more | voice/lines.json | ours |
| v7.6 | Real quotes in 12 paragraphs, 10 of them with the founder's own words; the first at word 238 (1:28). 14 quotes by chapter: 5, 3, 1, 1, 0, 3, 1 | voice/lines.json | Albert, 29 Dec: "the story telling approach made all the difference and so did the quotes"; the counts are ours |
| v7.7 | Each change of who pays is a moment in the founder's life: what was at stake, what went wrong, what he decided, what came of it (p6, p8, p14, p17, p20, p22, p35) | script.md | Albert, same words; the shape is ours |
| v7.8 | A quote is led in by when and to whom ("Two years later, he told the US Senate"); a look back gives its later year | script.md p6, p14, p17 | ours |
| v7.9 | A figure is in 34% of sentences, at most 4 in one. It comes with its period, then a comparison the ear can hold ("about one dollar in every eight", "2 dollars and 18 cents" per dollar of sales) | voice/lines.json p5, p44 | ours |
| v7.10 | A chapter's first sentence picks up the last one's thought ("A rocket that can fly that often still needs something to carry.") | voice/lines.json | ours |
| v7.11 | The payoff asks the hook's question again and answers it payer by payer, says what is our reading, then what is still to come. The close says where the figures come from, "not investment advice", and asks the viewer one question | voice/lines.json p57 to p61 | ours |

## Pictures (the film folder's SCENES.yaml and shots.json, and the built pages)
| Line | What v7 does | Measured from | Rests on |
|---|---|---|---|
| v7.20 | 267 pictures: 15.4 a minute, 4.3 a paragraph | SCENES.yaml | Albert, 28 Dec 19:52: yes to at least 3 a paragraph; the count is ours |
| v7.21 | 123 scenes: 7.1 a minute, 8.1 s each in the middle, 2.2 pictures a scene. One scene = one thought = one headline. The rule is 5 to 9 s and 2 or 3 pictures (`RULES.md` line 9); 41 scenes run longer | SCENES.yaml | ours |
| v7.22 | No picture is used twice | SCENES.yaml | Albert, 27 Dec: "completely use of different images as unique" |
| v7.23 | Each picture shows the thing the words name at that moment, and is cut on those words | SCENES.yaml `from_words` | Albert, 28 Dec: "they need to have links to whats being said" |
| v7.24 | 72% made pictures, 25% real NASA photographs, 8 painted portraits (3%) | SCENES.yaml `credit` | ours |
| v7.25 | Made pictures look like full-frame documentary photographs: natural texture, one clear light, one big subject, vivid. Middle saturation 35%, brightness 58% (the NASA photographs: 26% and 46%); the page adds 10% saturation and 4% contrast | visuals/imagery.json, picture files (average of each picture, then the middle picture), v5/page2.html | Albert, 27 Dec: "a more realistic video and not cartoony"; the numbers are ours |
| v7.26 | Framing: 42% wide, 38% medium, 21% close. 59% outside, 17% from the air. Light: 52% warm, 48% cool | visuals/shots.json, imagery_plan.json | ours |
| v7.27 | A setting belongs to one passage and does not come back. Three passages use an office (p12, p17, p54) | visuals/imagery_plan.json, shots.json | Albert, 27 Dec: "no going back to reusing the same setting and style of image" |
| v7.28 | 60 full-screen graphics (22% of pictures) in 8 kinds: bars 16, lists 10, sums 12, who-has-paid cards 8, rings 5, maps 4, timelines 3, documents 2. Another 21 photographs carry a small chart panel | SCENES.yaml `graphic`, built pages | Albert, 28 Dec 19:52: no limit on full-screen pictures; the mix is ours |
| v7.29 | A graphic sits over that moment's own photograph, blurred and darkened; none is on white. Its parts arrive on their spoken words; bars and shares are drawn to scale | v5/page2.html, v5/build_scenes.py | ours |
| v7.30 | One graphic returns and fills up: six "who has paid" cards, all question marks at 0:30, lit one by one, whole at the payoff | SCENES.yaml `who_paid` (8 times) | ours |
| v7.31 | Holds: 3.5 s in the middle, none under 2.5 s. Longest photograph 5.9 s; graphics 4.8 s in the middle, longest 10.7 s | built pages | Albert, 28 Dec 19:52: a picture up to 6 s, a building chart up to 12; the rest is ours |
| v7.32 | Soft joins: inside a scene a 0.45 s cross-dissolve (56% of all joins); a new scene slides, wipes or rises for 0.6 s (40%); a chapter fades through dark for 0.6 s. Two hard cuts in the whole film (0:38 and 11:06) | built pages, v5/page2.html | Albert, 28 Dec: "relevance and smooth transitions"; the lengths are ours |
| v7.35 | On the finished film: 31 visible changes a minute after the hook, 32 in the first 45 s, where nothing stands still over 4.0 s. Later 24 building charts stand still for longer than 5 s, the longest 10.4 s, and 2 single pictures, the longest 5.4 s. All are inside today's limit for scene films: 5 s in general, 6 s on one picture, 12 s on a chart still building | style_v7_measured/pace_body.txt, pace_opening.txt | Albert, 20 Dec 04:46 and 28 Dec 19:52 (`RULES.md` lines 29, 205, 206) |
| v7.33 | A slow drift only: 6% of zoom and 24 pixels sideways across the whole hold | v5/page2.html | Albert, 28 Dec: "the constant motion is not a substitute for punch"; the amount is ours |
| v7.34 | Not in v7: 3D depth or parallax, flashing (0 measured), cartoon or ink drawing, a white card, a number on a white box. Kept out by the picture plan, not counted on the film: fake lettering, logos in made pictures, cut or melted hands and objects | v5/page2.html, cuts_and_flashes.txt, V5_LOOK.md | Albert, 27-28 Dec: "not cartoony", "i dont need just pictures flashing", the "half chopped folder"; no 3D: STYLE.md; logos and lettering are ours |

## People, quotes and documents on screen
| Line | What v7 does | Measured from | Rests on |
|---|---|---|---|
| v7.40 | A real person shown as a likeness is a realistic oil painting: visible brush strokes and canvas, bright, head and shoulders, one strong two-colour painted ground, no invented scene around them | visuals/imagery.json `portrait_style`, image_notes.yaml | Albert, 27 Dec 23:41: "Yes for both" (the painted Musk style, for this film) and 28 Dec: "All are good of her" (Shotwell). Whether everyone is painted from now on: "Albert decides" |
| v7.41 | 8 portraits in the film, about one every two minutes, each a new painting with a new ground colour (jade, violet and amber, crimson and gold, lemon and cobalt, copper and teal) | SCENES.yaml, image_notes.yaml | ours |
| v7.42 | 10 of the 11 founder quote pictures stand across an empty scene of that moment (a hearing room, a beach at dawn, a black telephone), with no likeness there. The 11th, scene p49.4, stands on a painted portrait. In the 10, all words are dim from the start and each lights as the voice says it | SCENES.yaml `who`, v5/page2.html `O.say` | Albert, 29 Dec (quotes); the design is ours |
| v7.43 | The 10 come in four designs: big centred, half-frame side, note card, low band; name in cyan, date in yellow, setting in small white. The 11th (p49.4, "the most epic chip-building effort") has the name "Musk:" only, no date and no setting. The other 6 quote pictures (company, staff, partner) are words on a plain dark card. At most 12 words; a quote stays 1.3 s or more after its last word begins | SCENES.yaml `design`, page2.html, build_scenes.py | ours |
| v7.44 | A document is a dark blue sheet, tilted a little, over its blurred photograph. The document's name on top, then 2 to 4 of its own short phrases, each on a yellow highlighter strip as it is spoken; grey bars stand for the rest | SCENES.yaml p36.1, p51.2, page2.html `gdoc` | ours |
| v7.45 | A map is dark with thin cyan coastlines, one yellow pin and name, and moves in once over about 1.4 s | SCENES.yaml `places`, build_scenes.py | ours |

## Text on screen (1920 x 1080)
| Line | What v7 does | Measured from | Rests on |
|---|---|---|---|
| v7.50 | Every picture has text tied to what is said | SCENES.yaml: 0 of 267 without | Albert, 28 Dec: "there isn't enough text on the screen", "we need text on them" |
| v7.51 | A headline chip stays top left for the whole scene: black capitals on yellow #FFD21F, Anton 74 px, 4 words in the middle, 44 characters at most; 7.9 s on screen in the middle | SCENES.yaml, page2.html `O.head` | ours |
| v7.52 | One card a picture: 5 words in the middle, 10 at most, 15.4 a minute. White Anton capitals, 50 to 86 px (68 most often), on near-black with a coloured edge. It arrives on its own spoken word | SCENES.yaml, built pages | ours |
| v7.53 | The edge colour says what it is: cyan a label or phrase, yellow a figure, orange a date, lime a name | build_scenes.py `text_el` | ours |
| v7.54 | Cards sit in four places: bottom left (71), top right (64), bottom right (38), low centre under a graphic (18). The plan places them clear of the subject (not counted on the film); a pointer line touches the object when the card names one (28 times) | built pages | ours |
| v7.55 | 98% of scenes end with a small source line, bottom right (left when the card is right): "Facts: ..." and the document with its date, Inter 26 px. 55 of the 68 photographs carry "Photo: NASA, month year", top right; 13 do not, most of them blurred behind a graphic | SCENES.yaml `source_line`, built pages, package check of 30 Dec | ours |
| v7.56 | No label on made pictures. One line at the end: "Most pictures in this video are illustrations made with AI." | SCENES.yaml `end` | Albert, 28 Dec 23:23: "I think we can just have one at the end" |
| v7.57 | A chapter opens with its name in small yellow letters above the first headline, as the picture fades up | page2.html `kick` | ours |
| v7.58 | Headlines, figures and quotes in Anton; everything else in Inter, both from our own font files | page2.html | ours |
| v7.59 | A card arrives on its word and leaves with its picture. Half the cards are up for only 1.6 s. Of the 31 cards with a figure (typed as one, or holding money, a share or a size), 22 are up for under 2.5 s, the shortest 1.6 s; every picture that carries one holds 2.5 s or more | built pages, numbers_film.json | ours |

## Voice
| Line | What v7 does | Measured from | Rests on |
|---|---|---|---|
| v7.60 | Chatterbox on our Fenrir reference clip, version A settings, as the engine made it: takes joined, one gain, no equaliser, compressor, echo, stretch or pitch change | voice/v5_settings.json `chain` | Albert, 28 Dec: "Much better i prefer 5 voice A raw take.mp3" |
| v7.61 | The tone changes by paragraph: curious 16, energy 13, warm 12, grave 11, brisk 10, at most three alike in a row. Expression 0.45 to 0.75, guidance 0.33 to 0.45 | voice/v5_settings.json | Albert, 27 Dec: "We need varied pitch, pace, and tonality"; the settings are ours |
| v7.62 | Whole passages are read in one take (87 takes for 62 paragraphs), about six tries each. The pick is by words right first, then clear sound, level, and no breath or lifted ending; not sentence by sentence | voice/takes_directed.json, directed_A_job*.json | ours |
| v7.63 | Pauses: 0.4 s between sentences, about 0.3 s between paragraphs, 0.76 s between chapters (0.57 to 0.97) | voice/narration_words.json, monotony report | ours |
| v7.64 | -16.6 LUFS, highest peak -3.0 dBTP, no music, no added sound in the body | final_check_v7.md | ours |
| v7.65 | No scrap of voice before a first word or at a join: 0 in 87 takes | audits/2026-12-30_v7_scrap_check.md | Albert, 28 Dec 23:23: "a voice being cut off or spoken word being cut off" |
| v7.66 | Our own monotony report still calls v7 FLAT (6 of its limits missed, 2 flat stretches: 3:12 and 15:51 of the body). He called v5 and v6 very good and excellent after that voice. Its limits are provisional and ours | audits/2026-12-30_monotony_body.md | ours |

## The opening
| Line | What v7 does | Measured from | Rests on |
|---|---|---|---|
| v7.70 | 15 pictures start in the first 45 s: 20 a minute, 6 scenes in the hook | built pages | ours |
| v7.71 | The figure is on screen from 0:00.2 in the headline ("SpaceX spent $19.6bn on building") and spoken by 0:05 | built hook page | ours |
| v7.72 | The first two pictures are real rocket photographs; the first graphic comes at 0:09 | SCENES.yaml p00.1 to p00.3 | ours |
| v7.73 | The question is on screen at 0:30 over six empty question-mark cards; the voice asks it from 0:30.2 to 0:36.6 | SCENES.yaml p03.1 | ours |
| v7.74 | Dissolves only in the hook, no slides or wipes; each listed figure stays 2.5 s or more | build_scenes.py, hook_page.py | ours |

## The package
| Line | What v7 does | Measured from | Rests on |
|---|---|---|---|
| v7.80 | Thumbnail, concept 3: one real scene of the film fills the frame, close and at night, lit by its own colour (a satellite over blue Earth; dark server racks with red lights) | thumbnail/make_concepts.py | Albert, 30 Dec 21:55: "1.for spcx v3"; 20:58: "Make it more real and modern" |
| v7.81 | The founder is a finely finished painting on the right, cut out, taking a little over half the width: the head nearly the full height, cropped at the hair and shoulder, eyes looking to the words, the scene's light on the far edge of hair and neck | same | Albert, same words; the placing is ours |
| v7.82 | 3 words on each: the name small in white, the other two very large in yellow #FFD91A, stacked on the left, Anton, soft shadow, no outline, no box | same | ours |
| v7.83 | No Analyst, no logo, no chart, no arrow, no white ground, no loose oil-paint look | thumbnail.png, thumbnail-b.png | Albert, 30 Dec 20:43: "No need thumbnail to match video images and style"; the list is ours |
| v7.84 | Title A is the search phrase ("How SpaceX Makes Money in 2026", 30 characters); title B is the film's own question with the founder's name (39). Neither repeats its thumbnail | metadata.json | Albert approved both, 29 Dec; the forms are ours |
| v7.85 | Description, 4,973 characters: two search lines, the founder's story with his dated words, chapters, every source with its date, what is our arithmetic, credits, the education line, how voice and pictures are made, 3 hashtags | metadata.json | ours; not put to him in words |

## Where it was measured
- The film's folder: `content/2026-12-17-spacex-filings-story/`, version v7, commit 42e1c909 for the film and the thumbnails of 30 Dec 2026 21:07 ET (branch `video/spacex-v7-prep`; not on main on 31 Dec 2026, so main's copy of the folder is older). Built pages: that film's work folder. The film: `previews/full-v7-phone-720p.mp4` on the private store (media.json).
- **Measured on the film file:** length, loudness, changes and still stretches, hard cuts, flashes (v7.1, 7.35, 7.64 and the cut and flash counts).
- **Measured on the pages that were filmed,** so they are the film's own times: every rate, hold, join, headline time and card time (v7.20, 7.21, 7.31, 7.32, 7.51 to 7.55, 7.59, 7.70, 7.71; `style_v7_check.py --numbers --work`, saved as numbers_film.json).
- **From the plan, counts and labels only, no times:** picture kinds, credits, words, framing, settings, colours of cards.
- **Planned times** are used nowhere on this page. The check uses them only when a new video has no pages yet, and says so. Colour: the average of each picture, then the middle picture.
- Not measured: anything by ear, and the film watched whole by a fresh reviewer.
- How the new look is made today: only by that film's own `make_concepts.py` in its thumbnail folder, on the branch. The two makers in our template still draw the old look.

## Where v7 does not meet our own rules
These are facts about the film: the misses in look, voice and length that our saved checks and measurements show, not a fresh audit of every rule. Two saved FAILs are left out because they measured nothing: whether archive pictures stand at the right words, and the notes against the screen (it reads the old plan format). None of them becomes the standard: each rule stays in force for the next video.
| Where in v7 | Measured | The rule it misses |
|---|---|---|
| 41 of the 123 scenes, the longest 14.6 s (3:53, p17.1); 10 more scenes | over 9 s; under 5 s | `RULES.md` line 9: a scene of 5 to 9 s. The middle scene, 8.1 s, meets it |
| 19 of the 123 scenes | 17 have one picture, 2 have four | `RULES.md` line 9: 2 or 3 pictures a scene |
| 22 of the 31 cards with a figure, first at 0:04 (p00.1), 5:47 (p24.1) and 6:22 (p26.1) | the card is up for 1.6 to under 2.5 s; its picture holds 2.5 s or more | `SCRIPT_FLAWS.md` line 152: a card with a number under about 2.5 s is a finding. `RULES.md` lines 26 and 27 ask it of the picture, which v7 meets |
| The chapters | 7, of 2.0 minutes in the middle | `STRUCTURE.md` line 18: three, about 3 minutes each (a starting point, says that page). The outline sheet, line 30: 3 to 6 |
| The voice, p1 to p3 and p26 to p28 | up to 6 sentences in a row of nearly one length; 55% different first words | `SCRIPT_FLAWS.md` line 24: 5 in a row, or under 60%, is flat |
| p49, on the AI bill | a paragraph of 146 words | `ai_tells.py`: over 120, split it or give the listener a rest |
| Titles A and B | 6 and 7 words (he approved both) | `CHECKLIST.md` line 21: about 10 |
| The chapters | 4 spoken amounts in the middle one, by our count | `AGENT_STANDARDS.md` line 27: three spoken figures a chapter |
| Each chapter start | fades through dark; the chapter name stands over the first headline | `SCRIPT_FLAWS.md` line 146: a clean cut, the title alone. `RULES.md` line 9, later, asks for soft joins |
| 17:25 | 17.4 minutes | `CHECKLIST.md` line 103: 12 to 16; `CONTENT_GUIDE.md` line 128: 11 to 17 (which one is already asked). v7 misses both |
| p12, p17, p54 | 3 office passages | `imagery_targets.json`: at most 2. He accepted it for this film only (30 Dec 2026 03:23 ET) |
| 13:51, scene p49.4, picture 2 | a founder quote with no date or setting, on a portrait | `STORY_STANDARD.md`, point 6, which says not to copy its earlier version (p49) |
| 0:16, scene p01.1 | the map stands whole for 2.43 s | `chart_complete.py`: 2.5 s for a picture with a number |
| 12 places, first p3 to p4 | neighbouring passages with the same framing and light | `shot_kind.py` (the 27 Dec 2026 limits) |
| 73 picture steps with a number | no number style written; 3 styles used | `shot_kind.py`: a style on each, at least 6 in a film, no two neighbours alike (9 are) |
| 13 photographs, first p19.1 | no "Photo:" mark on screen | `package_check.py` warns; the description covers them |
| All 8 portraits | painted in oils | `RULES.md` R6 still says drawn simply in our ink style; he approved these paintings |
| The whole look | dark graphics over photographs, no Analyst | `RULES.md` R7: newsprint charts and the Analyst; written before his notes of 27 Dec 2026 |
| Body voice, 3:12 and 15:51 | the monotony report says FLAT, 6 of its limits missed | our own provisional limits, a report |

**Where our own pages disagree.** v7 meets one value and misses another, so these are not counted as misses:
| What | v7 | Our pages |
|---|---|---|
| Speech | 162 words a minute | about 150 (`STRUCTURE.md` line 11 and five more places) or 150 to 170 (outline sheet, line 71). No page says which wins |
| The hook | 37.6 s; the question is spoken from 0:30.2 to 0:36.6 | 30 s and by 0:30 (`RULES.md` lines 31 and 35), up to 40 (outline sheet, line 28), about 30 to 45 (template README, line 63). RULES says it wins where stricter |
| Still screen after the hook | 5.0 s, charts still building left out | 5 s (`RULES.md` line 29) or about 4 (`SCRIPT_FLAWS.md` line 145) |
The table lists the others (length and chapters, where v7 misses both values; and the rows v7 meets either way).

Sources: the check outputs saved for v7 on 30 Dec 2026 and `style_v7_measured/`. The send check (pre_albert) of 30 Dec ended FAIL because its pace step never ran. Open paperwork (three ledger rows, a fresh pictures review) is on the film's own status page.

## Albert decides
Everything here is a PROPOSAL, NOT IN FORCE. Until he answers, the last column holds.
| Question | Options | What v7 did | Until he answers |
|---|---|---|---|
| 1. Our own bands in `channel/style_v7.json`. They stand only where the full read found no rule: 15 of the 102 rows of `channel/STYLE_V7_RULES.md` (picture mix, framing, words on a card or headline) | a) keep them as a report only; b) a WARN to answer at the pictures stage; c) no bands, only v7's numbers beside ours | inside all of them, because they were drawn around it | a report only |
| 2. How long a text card stays. Today: about 2.5 s for a number (`RULES.md` lines 26 and 27, `SCRIPT_FLAWS.md` line 152); no rule for other cards (`legibility.py` only warns: a proposed 2 s) | a) keep 2.5 s for numbers, other cards as in v7; b) 2.5 s for numbers and 2 s or more for every other card; c) all as in v7 | 22 of 31 number cards under 2.5 s; half of all cards up for 1.6 s | a |
| 3. Founder quotes in a company story. Today: at least 6 paragraphs, one in the first 320 words, no 900 words without (`RULES.md` line 276, `STORY_STANDARD.md`) | a) keep 6; b) 10; c) 6, with 10 as an aim | 10 paragraphs, 11 quote pictures | a |
| 4. How long the screen may stand still. Today: 4 s in the opening (`RULES.md` lines 20 and 21). After it 5 s; in films made from a scene file, 6 s on one picture and 12 s on a chart while it is drawn, with a new part every 6 s (`RULES.md` lines 29, 205, 206). `SCRIPT_FLAWS.md` line 145 calls about 4 s a flaw | a) keep that; b) 5 s for everything after the opening, which stays at 4 | meets a; would miss b 26 times | a |
| 5. How a new real person is shown. Today: drawn in our ink style, or not shown (a name card, a quote card or a document instead) (`RULES.md` lines 62 and 63, `POLICY.md` line 192), but `POLICY.md` line 225 says painted portraits only. His recorded yes covers Musk and Shotwell in SpaceX, and Amodei on the Anthropic thumbnail | a) a painted portrait for everyone, the first of each new person shown to him; b) painted only for people he has approved, ink drawing or a card for the rest | 8 paintings of two people he approved | b |
| 6. The rules v7 misses: the 16 rows listed at the top of `channel/STYLE_V7_RULES.md`. The other rows of the table above (chapter fades, framing, number styles on each step, archive marks, paint, the look, the voice report) are not asked: they keep their rule | for each: a) keep the rule; b) set it to what v7 did. And which value holds where our pages disagree | misses 16 of the 58 rules the check judges on a film, and 4 more in part where our pages disagree | a, for every one |
