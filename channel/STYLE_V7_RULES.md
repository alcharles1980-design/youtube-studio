# Every number of the v7 style and the rule that covers it (31 Dec 2026)

Made by `python3 pipeline/qa/style_v7_check.py --table` from `channel/style_v7.json`; do not edit by hand. The page that explains the style: `channel/STYLE_V7.md`.
**Where a rule exists, it is the only judge; v7 may miss it and the rule stays.** A band of ours appears only where no rule was found, and it is not in force.
Read end to end for this table, besides the look-up: RULES, SCRIPT_FLAWS, QUALITY_STANDARD, STORY_STANDARD, BENCHMARK, STYLE, PACKAGING, CHECKLIST, STRUCTURE, FIRST_CUT, voice and the company blueprint. Line numbers are looked up when the page is made.

87 rows: 65 covered by an existing rule (48 judged by it, 14 judged in another row, 3 settings of the check), 16 with no rule (our proposals), 6 counts and tool settings.

| # | What is measured | Rule, page and line | What the rule says | v7 | Meets it |
|---|---|---|---|---|---|
| 1 | Length of the film, minutes (film) | channel/CHECKLIST.md:103, channel/CONTENT_GUIDE.md:128 | 12 to 16 (his saved decision of 12 Dec 2026); other pages say 11 to 17; open question to him | 17.43 | NO |
| 2 | Minutes of voice and pictures | - | a count, not judged: the length without the silent end; judged by the length of the film | 17.3 | - |
| 3 | Spoken words | channel/STRUCTURE.md:11 | follows from length and pace: 12 to 16 minutes at about 150 a minute is 1,800 to 2,400; judged by "Words a minute, pauses included" | 2804 | - |
| 4 | Words a minute, pauses included | channel/STRUCTURE.md:11, channel/BENCHMARK.md:34 | about 150 (we read "about" as within 10) | 162.1 | no, near |
| 5 | Length of the hook, seconds | channel/STRUCTURE.md:15, channel/RULES.md:31 | 30 | 37.6 | NO |
| 6 | Words in the hook | channel/STRUCTURE.md:15 | 30 seconds, about 75 words at 150 a minute; judged by "Length of the hook, seconds" | 99 | - |
| 7 | Chapters | channel/STRUCTURE.md:18, channel/blueprints/1-company-stories.md:60 | three (a starting point, not a proven formula, says the same page) | 7 | no, near |
| 8 | Length of a chapter (middle), minutes | channel/STRUCTURE.md:18 | about 3 (we read "about" as within half a minute) | 2.0 | no, near |
| 9 | Words in a chapter (middle) | channel/STRUCTURE.md:18 | about 3 minutes, about 450 words; judged by "Length of a chapter (middle), minutes" | 320 | - |
| 10 | Words in the longest chapter | channel/STRUCTURE.md:18 | about 3 minutes, about 450 words; judged by "Length of a chapter (middle), minutes" | 443 | - |
| 11 | Sentences of 8 to 25 words, % | channel/SCRIPT_FLAWS.md:24 | most | 79.9 | yes |
| 12 | Words in a sentence (middle) | channel/SCRIPT_FLAWS.md:24 | most sentences 8 to 25 words; judged by "Sentences of 8 to 25 words, %" | 14.0 | - |
| 13 | Spoken amounts in a chapter (middle) | channel/AGENT_STANDARDS.md:27, channel/SCRIPT_FLAWS.md:39 | three (our count takes sums, shares and sizes, not dates) | 4 | no, near |
| 14 | Sentences with a figure, % | channel/AGENT_STANDARDS.md:27 | three spoken figures a chapter; judged by "Spoken amounts in a chapter (middle)" | 34.0 | - |
| 15 | Most figures in one sentence | - | none found: no number; a run of figures needs a sentence that ties it together (RULES, every number lands with context). Our band, PROPOSAL, NOT IN FORCE: 4 or fewer | 4 | - |
| 16 | Paragraphs with a spoken quote | channel/RULES.md:276, channel/STORY_STANDARD.md:36 | 6 of the lead person (this count takes every speaker; the story check counts the lead alone) | 12 | yes |
| 17 | Words before the first quote | channel/RULES.md:276, channel/STORY_STANDARD.md:37 | 320 | 238 | yes |
| 18 | Pictures | - | a count, not judged: a total; the rate is judged | 267 | - |
| 19 | Pictures a minute | channel/RULES.md:14 | 15 beats in the plan (every picture is a beat) | 15.4 | yes |
| 20 | Pictures a paragraph | channel/RULES.md:205 | 3 on average | 4.3 | yes |
| 21 | Scenes (headlines) | - | a count, not judged: a total; the length of a scene is judged | 123 | - |
| 22 | Scenes (new headlines) a minute | channel/RULES.md:9 | a scene of 5 to 9 s is 6.7 to 12 a minute; judged by "Length of a scene (middle), seconds" | 7.1 | - |
| 23 | Length of a scene (middle), seconds | channel/RULES.md:9 | 5 to 9 | 8.1 | yes |
| 24 | Scenes longer than 9 s | channel/RULES.md:9 | none allowed | 41 | NO |
| 25 | Scenes shorter than 5 s | channel/RULES.md:9 | none allowed | 10 | NO |
| 26 | Pictures a scene (average) | channel/RULES.md:9, channel/SCRIPT_FLAWS.md:155 | 2 or 3 | 2.2 | yes |
| 27 | Scenes with fewer than 2 or more than 3 pictures | channel/RULES.md:9 | none allowed | 19 | NO |
| 28 | Pictures used twice | channel/RULES.md:196, channel/SCRIPT_FLAWS.md:153 | none allowed | 0 | yes |
| 29 | Visible changes a minute in the first 45 s, on the film | channel/RULES.md:21 | 25 | 32.0 | yes |
| 30 | Longest still stretch in the first 45 s, seconds | channel/RULES.md:21 | 4 | 4.0 | yes |
| 31 | Pictures a minute in the first 45 s | channel/RULES.md:9 | 25 visible changes a minute, text counted: measured on the film; judged by "Visible changes a minute in the first 45 s, on the film" | 20.0 | - |
| 32 | Visible changes a minute after the hook, on the film | channel/RULES.md:29 | 30 | 31.2 | yes |
| 33 | Longest still stretch after the hook, seconds | channel/RULES.md:29, channel/RULES.md:205, channel/RULES.md:206 | 5; a stretch inside one picture up to 6, inside a chart still building up to 12 | 5.0 | yes |
| 34 | Hold of a picture (middle), seconds (film) | channel/RULES.md:9, channel/RULES.md:224 | about 3 to 4 | 3.5 | yes |
| 35 | Hold of a picture (middle), seconds (plan) | channel/RULES.md:9, channel/RULES.md:224 | about 3 to 4 | 3.5 | yes |
| 36 | Hold of a picture (average), seconds (film) | channel/RULES.md:10 | 4 or less | 3.89 | yes |
| 37 | Hold of a picture (average), seconds (plan) | channel/RULES.md:10 | 4 or less | 3.89 | yes |
| 38 | Shortest hold, seconds (film) | channel/RULES.md:223, channel/RULES.md:224 | 2.5 (a later line narrows it to pictures with a number) | 2.5 | yes |
| 39 | Shortest hold, seconds (plan) | channel/RULES.md:223, channel/RULES.md:224 | 2.5 (a later line narrows it to pictures with a number) | 2.5 | yes |
| 40 | Longest hold of a photograph, seconds (film) | channel/RULES.md:205 | 6 | 5.9 | yes |
| 41 | Longest hold of a photograph, seconds (plan) | channel/RULES.md:205 | 6 | 5.9 | yes |
| 42 | Hold of a graphic (middle), seconds (film) | channel/RULES.md:27, channel/RULES.md:205 | 2.5 at least, 12 at most; judged by "Longest hold of a graphic, seconds" | 4.8 | - |
| 43 | Hold of a graphic (middle), seconds (plan) | channel/RULES.md:27, channel/RULES.md:205 | 2.5 at least, 12 at most; judged by "Longest hold of a graphic, seconds" | 4.8 | - |
| 44 | Longest hold of a graphic, seconds (film) | channel/RULES.md:205 | 12, with a new part every 6 | 10.7 | yes |
| 45 | Longest hold of a graphic, seconds (plan) | channel/RULES.md:205 | 12, with a new part every 6 | 10.7 | yes |
| 46 | Pictures with a figure up under about 2.5 s | channel/RULES.md:27 | none allowed | 0 | yes |
| 47 | Cards with a figure up under about 2.5 s | channel/SCRIPT_FLAWS.md:152 | none allowed | 22 | NO |
| 48 | Cards with a figure | - | a count, not judged: cards typed as a figure or a sum, or holding money, a share or a size; dates and numbered labels are not counted | 31 | - |
| 49 | Seconds a text card is up (middle) | - | a count, not judged: no rule for a card without a number (the reading times in pipeline/qa/picture_targets.json are proposals) | 1.58 | - |
| 50 | Full-screen graphics, % of pictures | channel/RULES.md:205 | no limit on their number | 22.5 | - |
| 51 | Kinds of graphic | - | none found: the six layout types of R18d do not apply to scene films; ways to show numbers are judged in their own row. Our band, PROPOSAL, NOT IN FORCE: 6 or more | 8 | - |
| 52 | Ways of showing numbers, as labelled in the plan | channel/SCRIPT_FLAWS.md:153, channel/RULES.md:231 | 6 | 3 | NO |
| 53 | Made pictures, % | - | none found: no share is set. Our band, PROPOSAL, NOT IN FORCE: 60 to 85 | 71.9 | - |
| 54 | Real photographs, % | - | none found: no share is set; a chapter about a real thing needs 1 archive picture (RULES, real archive), judged by archive_sources.py. Our band, PROPOSAL, NOT IN FORCE: 10 to 40 | 25.1 | - |
| 55 | Painted portraits | - | none found: no number is set; how people may be shown is the open question style-v7-portraits. Our band, PROPOSAL, NOT IN FORCE: 5 to 10 | 8 | - |
| 56 | Passages with an office or boardroom | channel/RULES.md:231 | 2 | 3 | NO |
| 57 | Pictures with a shot label, % | channel/RULES.md:229 | all (advice only for scene films) | 100.0 | yes |
| 58 | Wide shots, % | - | none found: no share is set; rotation and 3 framings a chapter are judged by shot_kind.py. Our band, PROPOSAL, NOT IN FORCE: 30 to 50 | 41.6 | - |
| 59 | Medium shots, % | - | none found: no share is set; rotation and 3 framings a chapter are judged by shot_kind.py. Our band, PROPOSAL, NOT IN FORCE: 28 to 48 | 37.8 | - |
| 60 | Close shots, % | - | none found: no share is set; rotation and 3 framings a chapter are judged by shot_kind.py. Our band, PROPOSAL, NOT IN FORCE: 13 to 35 | 20.6 | - |
| 61 | Outside, % | - | none found: no share is set; rotation and 3 framings a chapter are judged by shot_kind.py. Our band, PROPOSAL, NOT IN FORCE: 45 to 70 | 59.2 | - |
| 62 | From the air, % | - | none found: no share is set; rotation and 3 framings a chapter are judged by shot_kind.py. Our band, PROPOSAL, NOT IN FORCE: 8 to 25 | 16.9 | - |
| 63 | Warm light, % | - | none found: no share is set; rotation and 3 framings a chapter are judged by shot_kind.py. Our band, PROPOSAL, NOT IN FORCE: 38 to 65 | 51.7 | - |
| 64 | Hard cuts a minute | channel/RULES.md:9, pipeline/qa/scene_check.py:24 | a rare accent; the film check warns above 6 | 0.1 | yes |
| 65 | Hard cuts after the first picture | channel/RULES.md:9 | a rare accent; judged by "Hard cuts a minute" | 2 | - |
| 66 | Cross-dissolves, % of joins | - | none found: soft dissolves and matched moves are asked for, no share is set. Our band, PROPOSAL, NOT IN FORCE: 45 to 75 | 55.8 | - |
| 67 | Pictures with no text | channel/RULES.md:9, channel/SCRIPT_FLAWS.md:155 | none allowed | 0 | yes |
| 68 | Scenes with no headline | channel/RULES.md:9 | none allowed | 0 | yes |
| 69 | Text cards a minute | channel/FIRST_CUT.md:40, channel/STRUCTURE.md:27 | something new at least every 4 s, so 15 | 15.4 | yes |
| 70 | Words on a card (middle) | - | none found: no number for a card on a picture; it must fit its box and be readable aloud. Our band, PROPOSAL, NOT IN FORCE: 3 to 6 | 5.0 | - |
| 71 | Most words on a card | - | none found: no number for a card on a picture. Our band, PROPOSAL, NOT IN FORCE: 10 or fewer | 10 | - |
| 72 | Words in a headline (middle) | - | none found: no number is set. Our band, PROPOSAL, NOT IN FORCE: 3 to 5 | 4 | - |
| 73 | Quote pictures | channel/RULES.md:272, channel/STORY_STANDARD.md:15 | 6: each spoken quote is also on screen | 17 | yes |
| 74 | Most words in one quote picture | - | none found: "short" and "split long quotes" (SCRIPT_FLAWS, the overlay held too long) give no number; open question quote-limit. Our band, PROPOSAL, NOT IN FORCE: 14 or fewer | 12 | - |
| 75 | Founder quote pictures without date and setting | channel/STORY_STANDARD.md:24, channel/RULES.md:272 | none allowed | 1 | NO |
| 76 | Quote pictures of any speaker with name, date and setting, % | channel/STORY_STANDARD.md:24 | asked for the lead person; judged by "Founder quote pictures without date and setting" | 58.8 | - |
| 77 | Scenes that show a figure and no source line | channel/RULES.md:41 | none allowed | 0 | yes |
| 78 | Scenes with a source line, % | channel/RULES.md:41 | asked for every chart and figure; judged by "Scenes that show a figure and no source line" | 97.6 | - |
| 79 | Silent last picture, seconds | channel/PILOT_LESSONS.md:310, channel/GROWTH.md:62 | 8 (YouTube allows 5 to 20; 15 to 20 is proposed, not in force) | 8.0 | yes |
| 80 | Words on thumbnail A | channel/PACKAGING.md:47 | 2 to 4 | 3 | yes |
| 81 | Words on thumbnail B | channel/PACKAGING.md:47 | 2 to 4 | 3 | yes |
| 82 | Characters in title A | channel/PACKAGING.md:15 | about 60 show in search; 100 at most | 30 | yes |
| 83 | Characters in title B | channel/PACKAGING.md:15 | about 60 show in search; 100 at most | 39 | yes |
| 84 | In the check itself, OPENING_S: The opening, seconds | channel/RULES.md:17 | the first 45 seconds | uses 45.0 | - |
| 85 | In the check itself, SCENE_S: A scene of one thought, seconds | channel/RULES.md:9 | 5 to 9 | uses [5.0, 9.0] | - |
| 86 | In the check itself, CARD_S: Shortest time for a figure, seconds | channel/SCRIPT_FLAWS.md:152 | about 2.5, less the two frames a card leaves before its picture | uses 2.45 | - |
| 87 | In the check itself, LABELLED: Share of pictures that must carry a shot label before framing shares are printed | - | none: a setting of the tool | uses 0.9 | - |
