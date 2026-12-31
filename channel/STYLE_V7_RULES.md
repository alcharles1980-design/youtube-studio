# Every number of the v7 style and every rule that covers it (31 Dec 2026)

Made by `python3 pipeline/qa/style_v7_check.py --table` from `channel/style_v7.json`; do not edit by hand. The page that explains the style: `channel/STYLE_V7.md`.
**Where a rule exists, it is the only judge; v7 may miss it and the rule stays.** A band of ours appears only where no rule was found, and it is not in force.
Searched for each row, by words and by numbers: every page in `channel/` and its blueprints, `content/_template/`, the agent cards, the skills, the review prompts and the limits written in the code of `pipeline/qa` and `scripts`. Line numbers are looked up when the page is made.
"Counted as" is how the check reads the words. Where two pages give different values both stand here: v7 misses a rule only when it misses every value still in force. No winner is picked unless a page says which one wins.

102 rows: 81 covered by an existing rule (63 judged by it, 15 judged in another row, 3 settings of the check), 15 with no rule (our proposals), 6 counts and tool settings.

## Rules v7 misses (16)
- 1 Length of the film, minutes: 17.43
- 9 Chapters: 7
- 10 Length of a chapter (middle), minutes: 2.0
- 18 Sentences in a row of nearly one length (most): 6
- 19 Different first words of sentences, %: 54.6
- 21 Spoken paragraphs over 120 words: 1
- 22 Spoken amounts in a chapter (middle): 4
- 34 Scenes longer than 9 s: 41
- 35 Scenes shorter than 5 s: 10
- 37 Scenes with fewer than 2 or more than 3 pictures: 19
- 58 Cards with a figure up under about 2.5 s: 22
- 63 Ways of showing numbers, as labelled in the plan: 3
- 67 Passages with an office or boardroom: 3
- 86 Founder quote pictures without date and setting: 1
- 94 Words in title A: 6
- 97 Words in title B: 7

## Rows where our own pages disagree (18)
- 1 Length of the film, minutes: v7 misses every value
- 4 Words a minute, pauses included: v7 meets one and misses another
- 5 Length of the hook, seconds: v7 meets one and misses another
- 8 The question of the film has been said by, seconds: v7 meets one and misses another
- 9 Chapters: v7 misses every value
- 30 Pictures a paragraph (average): v7 meets them all
- 38 Times one picture is used (most): v7 meets them all
- 43 Visible changes a minute after the hook, on the film: v7 meets them all
- 44 Longest still stretch after the hook, seconds: v7 meets one and misses another
- 45 Hold of a picture (middle), seconds: v7 meets them all
- 46 Hold of a picture (middle), seconds: v7 meets them all
- 49 Shortest hold, seconds: v7 meets them all
- 50 Shortest hold, seconds: v7 meets them all
- 90 Silent last picture, seconds: v7 meets them all
- 91 Words on thumbnail A: v7 meets them all
- 92 Words on thumbnail B: v7 meets them all
- 95 Words in capitals in title A: v7 meets them all
- 98 Words in capitals in title B: v7 meets them all

## Every row
| # | What is measured | What our pages say, and where | v7 | Meets it |
|---|---|---|---|---|
| 1 | Length of the film, minutes (film) | (a) 12 to 16 for a company story; founders 12 to 18, markets 9 to 16, economy 12 to 15 [counted as 12 to 16] (misses it): channel/CHECKLIST.md:103, channel/STRUCTURE.md:11, channel/voice.md:33, channel/blueprints/1-company-stories.md:25, channel/blueprints/README.md:9, channel/blueprints/2-famous-investors.md:15, channel/blueprints/3-markets-investing-explained.md:13, channel/blueprints/4-economy-news.md:15, channel/blueprints/6-money-disasters.md:5; (b) 11 to 17 [counted as 11 to 17] (misses it): channel/CONTENT_GUIDE.md:19, channel/CONTENT_GUIDE.md:128, channel/STRUCTURE.md:101, channel/CHANNEL.md:11, channel/BENCHMARK.md:33, channel/EVIDENCE.md:34, content/_template/brief.md:4, .claude/skills/yt-video-research/SKILL.md:122, .claude/skills/capital-unwrapped-brand/SKILL.md:45. OUR PAGES DISAGREE. CONTENT_GUIDE and CHECKLIST both let the blueprint give its own range, so a company story is 12 to 16; one range for all is an open question to him (video-length-range) | 17.43 | NO |
| 2 | Minutes of voice and pictures | a count, not judged: the length without the silent end; judged by the length of the film | 17.3 | - |
| 3 | Spoken words | follows from length and pace: 12 to 16 minutes at 150 to 170 a minute is 1,800 to 2,720; judged by "Words a minute, pauses included": channel/STRUCTURE.md:11, content/_template/outline.md:71 | 2804 | - |
| 4 | Words a minute, pauses included | (a) about 150 [counted as 140 to 160] (misses it): channel/STRUCTURE.md:11, channel/BENCHMARK.md:34, channel/PRODUCTION_PROCESS.md:58, .claude/agents/scriptwriter.md:23, .claude/skills/yt-script/SKILL.md:56, .claude/skills/capital-unwrapped-brand/SKILL.md:134; (b) 150 to 170, a punchy explainer pace [counted as 150 to 170] (meets it): content/_template/outline.md:71. OUR PAGES DISAGREE. No page says which wins. The tools estimate with 156 to 162 (stills_prep.py, story_check.py, early_look.py): estimates, not limits | 162.1 | some: our pages disagree |
| 5 | Length of the hook, seconds | (a) 30 [counted as 30 or fewer] (misses it): channel/STRUCTURE.md:15, channel/RULES.md:31; (b) up to 40: the last beat of the opening is 20 to 40 s [counted as 40 or fewer] (meets it): content/_template/outline.md:28; (c) about 30 to 45 [counted as 45 or fewer] (meets it): content/_template/README.md:63, channel/PRODUCTION_PROCESS.md:69. OUR PAGES DISAGREE. RULES says at its top that it wins where its number is stricter (AGENT_STANDARDS section 5 reads that for every page), so 30 stands | 37.6 | some: our pages disagree |
| 6 | Words in the hook | 30 seconds, about 75 words at 150 a minute; judged by "Length of the hook, seconds": channel/STRUCTURE.md:15 | 99 | - |
| 7 | The first big number has been said by, seconds | 10 [counted as 10 or fewer]: channel/RULES.md:32, channel/CHECKLIST.md:41, channel/CHECKLIST.md:76, channel/STRUCTURE.md:75, content/_template/status.md:47. Counted to the end of its sentence (v7 says the figure itself by 5 s). The outline sheet gives 0 to 5 s to "a concrete number or image": a picture may carry it, so it is not judged here | 9.2 | yes |
| 8 | The question of the film has been said by, seconds | (a) 30 [counted as 30 or fewer] (misses it): channel/RULES.md:35, channel/CHECKLIST.md:41, channel/CHECKLIST.md:76, channel/STRUCTURE.md:75, channel/FIRST_CUT.md:18, channel/PRODUCTION_PROCESS.md:51, channel/BENCHMARK.md:55, content/_template/status.md:47, content/_template/script.md:6, .claude/agents/story-editor.md:11; (b) 40 [counted as 40 or fewer] (meets it): content/_template/outline.md:28. OUR PAGES DISAGREE. RULES says at its top that it wins where its number is stricter (AGENT_STANDARDS section 5 reads that for every page), so 30 stands. Counted to the end of the pause after the question. The outline sheet also wants the viewer to wonder by 0:03: not measured. EVIDENCE notes 0:20 as a lead to test, no rule | 37.6 | some: our pages disagree |
| 9 | Chapters | (a) three [counted as 3] (misses it): channel/STRUCTURE.md:18, channel/blueprints/1-company-stories.md:60, channel/blueprints/2-famous-investors.md:50, channel/blueprints/3-markets-investing-explained.md:48, channel/blueprints/6-money-disasters.md:60, content/_template/script.md:23, content/_template/visuals/spec.py:29; (b) 3 to 6 [counted as 3 to 6] (misses it): content/_template/outline.md:30. OUR PAGES DISAGREE. STRUCTURE calls its three a starting point, not a proven formula. The "at least 3" of PACKAGING and UPLOAD is YouTube's minimum of chapter marks, another thing. EVIDENCE notes winners with about 6: a lead to test, no rule | 7 | NO |
| 10 | Length of a chapter (middle), minutes | about 3 [counted as 2.5 to 3.5]: channel/STRUCTURE.md:18, channel/blueprints/1-company-stories.md:58, channel/EVIDENCE.md:32 | 2.0 | NO ("about" or advice) |
| 11 | Words in a chapter (middle) | about 3 minutes, about 450 words; judged by "Length of a chapter (middle), minutes": channel/STRUCTURE.md:18 | 320 | - |
| 12 | Words in the longest chapter | about 3 minutes, about 450 words; judged by "Length of a chapter (middle), minutes": channel/STRUCTURE.md:18 | 443 | - |
| 13 | Words in a sentence (average) | under about 14 is too choppy [counted as 14 or more]: channel/SCRIPT_FLAWS.md:37 | 14.5 | yes |
| 14 | Sentences of 8 to 25 words, % | most [counted as 50 or more]: channel/SCRIPT_FLAWS.md:24, pipeline/qa/cold_review_prompt.md:49 | 79.9 | yes |
| 15 | Words in a sentence (middle) | most sentences 8 to 25 words; judged by "Sentences of 8 to 25 words, %": channel/SCRIPT_FLAWS.md:24 | 14.0 | - |
| 16 | Sentences of 30 words or more | none: split them [counted as none]: channel/SCRIPT_FLAWS.md:23 | 0 | yes |
| 17 | Variation of sentence length | under 0.35 is flat [counted as 0.35 or more]: channel/SCRIPT_FLAWS.md:24, pipeline/qa/cold_review_prompt.md:49, pipeline/qa/ai_tells.py:84 | 0.43 | yes |
| 18 | Sentences in a row of nearly one length (most) | 5 or more is flat [counted as 4 or fewer]: channel/SCRIPT_FLAWS.md:24, pipeline/qa/ai_tells.py:88 | 6 | NO ("about" or advice) |
| 19 | Different first words of sentences, % | under 60 is monotonous [counted as 60 or more]: channel/SCRIPT_FLAWS.md:24, pipeline/qa/ai_tells.py:91 | 54.6 | NO ("about" or advice) |
| 20 | Paragraphs that end on a sentence of 4 words or fewer, % | 60 or more is a habit [counted as 59.9 or fewer]: channel/SCRIPT_FLAWS.md:27, pipeline/qa/ai_tells.py:125 | 0.0 | yes |
| 21 | Spoken paragraphs over 120 words | none: split it, or give a rest [counted as none]: pipeline/qa/ai_tells.py:93 | 1 | NO ("about" or advice) |
| 22 | Spoken amounts in a chapter (middle) | three [counted as 3 or fewer]: channel/AGENT_STANDARDS.md:27, channel/SCRIPT_FLAWS.md:39, channel/PILOT_LESSONS.md:110, .claude/agents/source-researcher.md:13. Our count takes sums, shares and sizes, not dates. STRUCTURE asks for one worked number or chart in each chapter as well | 4 | NO ("about" or advice) |
| 23 | Sentences with a figure, % | three spoken figures a chapter; judged by "Spoken amounts in a chapter (middle)": channel/AGENT_STANDARDS.md:27 | 34.0 | - |
| 24 | Most figures in one sentence | none found: no number; each number must land with its context. Our band, PROPOSAL, NOT IN FORCE: 4 or fewer | 4 | - |
| 25 | Paragraphs with a spoken quote | 6 of the lead person [counted as 6 or more]: channel/RULES.md:276, channel/STORY_STANDARD.md:36, pipeline/qa/story_check.py:27. This count takes every speaker; story_check.py counts the lead alone (10 in v7) | 12 | yes |
| 26 | Words before the first quote | 320 [counted as 320 or fewer]: channel/RULES.md:276, channel/STORY_STANDARD.md:37, pipeline/qa/story_check.py:28 | 238 | yes |
| 27 | Longest stretch without a quote, words | 900 [counted as 900 or fewer]: channel/RULES.md:276, channel/STORY_STANDARD.md:38, pipeline/qa/story_check.py:29. Every speaker counted, from paragraph to paragraph | 651 | yes |
| 28 | Pictures | a count, not judged: a total; the rate is judged | 267 | - |
| 29 | Pictures a minute in the plan | 15 beats [counted as 15 or more]: channel/RULES.md:14, channel/CHECKLIST.md:40, content/_template/status.md:99 | 15.4 | yes |
| 30 | Pictures a paragraph (average) | (a) 3 [counted as 3 or more] (meets it): channel/RULES.md:205, channel/imagery_targets.json:12, pipeline/qa/scene_limits.py:4; (b) 4 [counted as 4 or more] (replaced for films made from a scene file, not judged): channel/RULES.md:196, channel/CHECKLIST.md:207, channel/FIRST_CUT.md:93, content/_template/status.md:114, .claude/agents/art-director.md:54; (c) 8, aim 16 [counted as 8 or more] (replaced for films made from a scene file, not judged): channel/RULES.md:222, channel/CHECKLIST.md:219, channel/FIRST_CUT.md:108, channel/AGENT_STANDARDS.md:104, channel/PRODUCTION_PROCESS.md:169, content/_template/status.md:122, .claude/agents/art-director.md:65, .claude/agents/qc-inspector.md:37, pipeline/qa/visual_review_prompt.md:69. OUR PAGES DISAGREE. RULES says so in its dated lines of 28 Dec 2026 ("the count of R19a is replaced"); the other pages do not mention it | 4.3 | yes |
| 31 | Scenes (headlines) | a count, not judged: a total; the length of a scene is judged | 123 | - |
| 32 | Scenes (new headlines) a minute | a scene of 5 to 9 s is 6.7 to 12 a minute; judged by "Length of a scene (middle), seconds": channel/RULES.md:9 | 7.1 | - |
| 33 | Length of a scene (middle), seconds | 5 to 9 [counted as 5 to 9]: channel/RULES.md:9 | 8.1 | yes |
| 34 | Scenes longer than 9 s | none allowed [counted as none]: channel/RULES.md:9 | 41 | NO |
| 35 | Scenes shorter than 5 s | none allowed [counted as none]: channel/RULES.md:9 | 10 | NO |
| 36 | Pictures a scene (average) | 2 or 3 [counted as 2 to 3]: channel/RULES.md:9, channel/SCRIPT_FLAWS.md:155 | 2.2 | yes |
| 37 | Scenes with fewer than 2 or more than 3 pictures | none allowed [counted as none]: channel/RULES.md:9, channel/SCRIPT_FLAWS.md:155 | 19 | NO |
| 38 | Times one picture is used (most) | (a) once [counted as 1 or fewer] (meets it): channel/RULES.md:196, channel/RULES.md:205, channel/SCRIPT_FLAWS.md:153, channel/CHECKLIST.md:207, channel/FIRST_CUT.md:93, content/_template/status.md:114, .claude/agents/art-director.md:54, channel/imagery_targets.json:18; (b) twice at most [counted as 2 or fewer] (meets it): channel/QUALITY_STANDARD.md:46, channel/SCRIPT_FLAWS.md:137, channel/FIRST_CUT.md:44, content/_template/status.md:98, channel/POLICY.md:143, channel/PILOT_LESSONS.md:59; (c) three times at most [counted as 3 or fewer] (meets it): content/_template/status.md:210, pipeline/qa/variety_check.py:27. OUR PAGES DISAGREE. RULES says at its top that it wins where its number is stricter (AGENT_STANDARDS section 5 reads that for every page), so once stands | 1 | yes |
| 39 | Pictures used twice | every picture once; judged by "Times one picture is used (most)": channel/RULES.md:196 | 0 | - |
| 40 | Visible changes a minute in the first 45 s, on the film | 25 [counted as 25 or more]: channel/RULES.md:17, channel/RULES.md:21, channel/QUALITY_STANDARD.md:47, channel/CHECKLIST.md:40, channel/CHECKLIST.md:74, channel/AGENT_STANDARDS.md:75, channel/AGENT_STANDARDS.md:87, channel/BENCHMARK.md:35, channel/GROWTH.md:38, content/_template/status.md:99, pipeline/qa/visual_review_prompt.md:49, pipeline/qa/pace_targets.json:7 | 32.0 | yes |
| 41 | Longest still stretch in the first 45 s, seconds | 4 [counted as 4 or fewer]: channel/RULES.md:21, channel/QUALITY_STANDARD.md:49, channel/CHECKLIST.md:74, channel/AGENT_STANDARDS.md:87, pipeline/qa/pace_targets.json:8 | 4.0 | yes |
| 42 | Pictures a minute in the first 45 s | 25 visible changes a minute, text counted: measured on the film; judged by "Visible changes a minute in the first 45 s, on the film": channel/RULES.md:9 | 20.0 | - |
| 43 | Visible changes a minute after the hook, on the film | (a) 30 [counted as 30 or more] (meets it): channel/RULES.md:29, channel/FIRST_CUT.md:86, .claude/agents/art-director.md:47, pipeline/qa/pace_targets.json:11; (b) 15 [counted as 15 or more] (meets it): channel/RULES.md:21, channel/QUALITY_STANDARD.md:47, channel/AGENT_STANDARDS.md:75, channel/AGENT_STANDARDS.md:86, channel/BENCHMARK.md:35, content/_template/status.md:174, pipeline/qa/pace_check.py:14; (c) about 26, the NVIDIA film [counted as 26 or more] (meets it): channel/RULES.md:162. OUR PAGES DISAGREE. He raised it to 30 on 20 Dec 2026 (RULES, dated addition), so 30 stands; the older pages still say 15 | 31.2 | yes |
| 44 | Longest still stretch after the hook, seconds | (a) 5; up to 6 inside one picture and 12 inside a chart still building [counted as 5 or fewer] (meets it): channel/RULES.md:29, channel/RULES.md:205, channel/RULES.md:206, channel/FIRST_CUT.md:86, .claude/agents/art-director.md:47, pipeline/qa/pace_targets.json:12; (b) about 4: the flaw a reviewer looks for on the stills [counted as 4 or fewer] (misses it): channel/SCRIPT_FLAWS.md:145, channel/AGENT_STANDARDS.md:68, channel/FIRST_CUT.md:40, pipeline/qa/visual_review_prompt.md:41; (c) 8 [counted as 8 or fewer] (replaced for the body by RULES, dated addition of 20 Dec 2026, not judged): channel/RULES.md:11, channel/RULES.md:22, channel/QUALITY_STANDARD.md:47, channel/CHECKLIST.md:40, channel/AGENT_STANDARDS.md:67, channel/AGENT_STANDARDS.md:86, channel/AGENT_STANDARDS.md:75, pipeline/qa/visual_review_prompt.md:21, pipeline/qa/pace_check.py:15. OUR PAGES DISAGREE. AGENT_STANDARDS section 3a says these numbers measure different things and none replaces another. The figure leaves out one long picture and the charts still building (24, the longest 10.4 s), which the 6 and 12 allow | 5.0 | some: our pages disagree |
| 45 | Hold of a picture (middle), seconds (film) | (a) about 3 to 4 [counted as 3 to 4] (meets it): channel/RULES.md:9, channel/RULES.md:224; (b) 2 to 4 [counted as 2 to 4] (meets it): channel/RULES.md:8, channel/STRUCTURE.md:27, channel/GROWTH.md:39, channel/blueprints/README.md:18, .claude/skills/capital-unwrapped-brand/SKILL.md:143. OUR PAGES DISAGREE. RULES says its line of 28 Dec 2026 (3 to 4) wins over the older ones | 3.5 | yes |
| 46 | Hold of a picture (middle), seconds (plan) | (a) about 3 to 4 [counted as 3 to 4] (meets it): channel/RULES.md:9, channel/RULES.md:224; (b) 2 to 4 [counted as 2 to 4] (meets it): channel/RULES.md:8, channel/STRUCTURE.md:27, channel/GROWTH.md:39, channel/blueprints/README.md:18, .claude/skills/capital-unwrapped-brand/SKILL.md:143. OUR PAGES DISAGREE. RULES says its line of 28 Dec 2026 (3 to 4) wins over the older ones | 3.5 | yes |
| 47 | Hold of a picture (average), seconds (film) | 4 or less [counted as 4 or fewer]: channel/RULES.md:10 | 3.89 | yes |
| 48 | Hold of a picture (average), seconds (plan) | 4 or less [counted as 4 or fewer]: channel/RULES.md:10 | 3.89 | yes |
| 49 | Shortest hold, seconds (film) | (a) 1.5 to 2 in a quick run of pictures [counted as 1.5 or more] (meets it): channel/RULES.md:10; (b) 2.5 for every picture [counted as 2.5 or more] (narrowed to pictures with a number by RULES, 28 Dec 2026, not judged): channel/RULES.md:223, channel/FIRST_CUT.md:108, .claude/agents/art-director.md:65, .claude/agents/render-engineer.md:50, pipeline/qa/visual_review_prompt.md:69. OUR PAGES DISAGREE. Pictures with a number have their own row. The planner scene_plan.py spaces pictures 2.6 s apart: a setting | 2.5 | yes |
| 50 | Shortest hold, seconds (plan) | (a) 1.5 to 2 in a quick run of pictures [counted as 1.5 or more] (meets it): channel/RULES.md:10; (b) 2.5 for every picture [counted as 2.5 or more] (narrowed to pictures with a number by RULES, 28 Dec 2026, not judged): channel/RULES.md:223, channel/FIRST_CUT.md:108, .claude/agents/art-director.md:65, .claude/agents/render-engineer.md:50, pipeline/qa/visual_review_prompt.md:69. OUR PAGES DISAGREE. Pictures with a number have their own row. The planner scene_plan.py spaces pictures 2.6 s apart: a setting | 2.5 | yes |
| 51 | Longest hold of a photograph, seconds (film) | 6 [counted as 6 or fewer]: channel/RULES.md:205, channel/imagery_targets.json:13, pipeline/qa/visual_review_prompt.md:61 | 5.9 | yes |
| 52 | Longest hold of a photograph, seconds (plan) | 6 [counted as 6 or fewer]: channel/RULES.md:205, channel/imagery_targets.json:13, pipeline/qa/visual_review_prompt.md:61 | 5.9 | yes |
| 53 | Hold of a graphic (middle), seconds (film) | 2.5 at least with a number, 12 at most; judged by "Longest hold of a graphic, seconds": channel/RULES.md:27, channel/RULES.md:205 | 4.8 | - |
| 54 | Hold of a graphic (middle), seconds (plan) | 2.5 at least with a number, 12 at most; judged by "Longest hold of a graphic, seconds": channel/RULES.md:27, channel/RULES.md:205 | 4.8 | - |
| 55 | Longest hold of a graphic, seconds (film) | 12, with a new part every 6 [counted as 12 or fewer]: channel/RULES.md:205, channel/imagery_targets.json:14 | 10.7 | yes |
| 56 | Longest hold of a graphic, seconds (plan) | 12, with a new part every 6 [counted as 12 or fewer]: channel/RULES.md:205, channel/imagery_targets.json:14 | 10.7 | yes |
| 57 | Pictures with a figure up under about 2.5 s | none allowed [counted as none]: channel/RULES.md:27, channel/RULES.md:9, channel/SCRIPT_FLAWS.md:152, channel/CHECKLIST.md:72, channel/AGENT_STANDARDS.md:89, channel/BENCHMARK.md:38, content/_template/status.md:76, .claude/agents/art-director.md:19, .claude/agents/render-engineer.md:15, pipeline/qa/visual_review_prompt.md:51, pipeline/qa/pace_targets.json:14, pipeline/qa/chart_complete.py:16 | 0 | yes |
| 58 | Cards with a figure up under about 2.5 s | none allowed [counted as none]: channel/SCRIPT_FLAWS.md:152, .claude/agents/qc-inspector.md:16. The other pages ask it of the picture, the row above | 22 | NO |
| 59 | Cards with a figure | a count, not judged: cards typed as a figure or a sum, or holding money, a share or a size; dates and numbered labels are not counted | 31 | - |
| 60 | Seconds a text card is up (middle) | a count, not judged: no rule in force for a card without a number; legibility.py only warns, with a proposal: 2 s, or 0.3 s a word if longer (pipeline/qa/picture_targets.json:12, pipeline/qa/picture_targets.json:13) | 1.58 | - |
| 61 | Full-screen graphics, % of pictures | no limit on their number: channel/RULES.md:205 | 22.5 | - |
| 62 | Kinds of graphic | none found: the six layout types of RULES, the status sheet and FIRST_CUT do not apply to scene films (RULES, 28 Dec 2026); ways to show numbers are judged in their own row. Our band, PROPOSAL, NOT IN FORCE: 6 or more | 8 | - |
| 63 | Ways of showing numbers, as labelled in the plan | 6 [counted as 6 or more]: channel/SCRIPT_FLAWS.md:153, channel/RULES.md:231, channel/imagery_targets.json:238. ANIMATION_IDEAS proposes three in any two minutes: not a rule | 3 | NO |
| 64 | Made pictures, % | none found: no share is set. Our band, PROPOSAL, NOT IN FORCE: 60 to 85 | 71.9 | - |
| 65 | Real photographs, % | none found: no share is set; a chapter about a real thing needs 1 archive picture, listed below the table. Our band, PROPOSAL, NOT IN FORCE: 10 to 40 | 25.1 | - |
| 66 | Painted portraits | none found: no number is set; how people may be shown is the open question style-v7-portraits. Our band, PROPOSAL, NOT IN FORCE: 5 to 10 | 8 | - |
| 67 | Passages with an office or boardroom | 2 [counted as 2 or fewer]: channel/RULES.md:231, channel/SOURCES_YAML.md:46, channel/imagery_targets.json:238 | 3 | NO |
| 68 | Pictures with a shot label, % | all [counted as 100 or more]: channel/RULES.md:229, channel/FIRST_CUT.md:111, content/_template/status.md:124. Advice only for scene films (RULES, 29 Dec 2026) | 100.0 | yes |
| 69 | Wide shots, % | none found: no share is set; how often a kind of shot may repeat is listed below the table. Our band, PROPOSAL, NOT IN FORCE: 30 to 50 | 41.6 | - |
| 70 | Medium shots, % | none found: no share is set; how often a kind of shot may repeat is listed below the table. Our band, PROPOSAL, NOT IN FORCE: 28 to 48 | 37.8 | - |
| 71 | Close shots, % | none found: no share is set; how often a kind of shot may repeat is listed below the table. Our band, PROPOSAL, NOT IN FORCE: 13 to 35 | 20.6 | - |
| 72 | Outside, % | none found: no share is set; how often a kind of shot may repeat is listed below the table. Our band, PROPOSAL, NOT IN FORCE: 45 to 70 | 59.2 | - |
| 73 | From the air, % | none found: no share is set; how often a kind of shot may repeat is listed below the table. Our band, PROPOSAL, NOT IN FORCE: 8 to 25 | 16.9 | - |
| 74 | Warm light, % | none found: no share is set; how often a kind of shot may repeat is listed below the table. Our band, PROPOSAL, NOT IN FORCE: 38 to 65 | 51.7 | - |
| 75 | Hard cuts a minute | a rare accent; the film check warns above 6 [counted as 6 or fewer]: channel/RULES.md:9, pipeline/qa/scene_check.py:24 | 0.1 | yes |
| 76 | Hard cuts after the first picture | a rare accent; judged by "Hard cuts a minute": channel/RULES.md:9 | 2 | - |
| 77 | Cross-dissolves, % of joins | none found: soft dissolves and matched moves are asked for, no share is set. Our band, PROPOSAL, NOT IN FORCE: 45 to 75 | 55.8 | - |
| 78 | Pictures with no text | none allowed [counted as none]: channel/RULES.md:9, channel/SCRIPT_FLAWS.md:155, content/_template/status.md:186, pipeline/qa/scene_check.py:8 | 0 | yes |
| 79 | Scenes with no headline | none allowed [counted as none]: channel/RULES.md:9, channel/SCRIPT_FLAWS.md:155, pipeline/qa/scene_check.py:8 | 0 | yes |
| 80 | Text cards a minute | something new at least every 4 s, so 15 [counted as 15 or more]: channel/FIRST_CUT.md:40, channel/STRUCTURE.md:27 | 15.4 | yes |
| 81 | Words on a card (middle) | none found: no number for the usual card; it must fit its box and be readable aloud. Our band, PROPOSAL, NOT IN FORCE: 3 to 6 | 5.0 | - |
| 82 | Most words on a card | 30; and at most 5 words a second on a card of 12 or more [counted as 30 or fewer]: pipeline/qa/card_sweep.py:18. A list for a reader, no gate | 10 | yes |
| 83 | Words in a headline (middle) | none found: no number is set. Our band, PROPOSAL, NOT IN FORCE: 3 to 5 | 4 | - |
| 84 | Quote pictures | 6: each spoken quote is also on screen [counted as 6 or more]: channel/RULES.md:272, channel/STORY_STANDARD.md:15 | 17 | yes |
| 85 | Most words in one quote picture | none found: "short" and "split long quotes" give no number (the example of a flaw is a 30-word card held 15 s); open question quote-limit. Our band, PROPOSAL, NOT IN FORCE: 14 or fewer (channel/SCRIPT_FLAWS.md:135, channel/RULES.md:272) | 12 | - |
| 86 | Founder quote pictures without date and setting | none allowed [counted as none]: channel/STORY_STANDARD.md:24, channel/RULES.md:272, .claude/agents/art-director.md:34 | 1 | NO |
| 87 | Quote pictures of any speaker with name, date and setting, % | asked for the lead person; judged by "Founder quote pictures without date and setting": channel/STORY_STANDARD.md:24 | 58.8 | - |
| 88 | Scenes that show a figure and no source line | none allowed [counted as none]: channel/RULES.md:41, channel/CHECKLIST.md:42 | 0 | yes |
| 89 | Scenes with a source line, % | asked for every chart and figure; judged by "Scenes that show a figure and no source line": channel/RULES.md:41 | 97.6 | - |
| 90 | Silent last picture, seconds | (a) about 8 [counted as 8 to 20] (meets it): channel/PILOT_LESSONS.md:310, channel/CHECKLIST.md:254, content/_template/status.md:95; (b) at least 5, at most 20 (YouTube) [counted as 5 to 20] (meets it): channel/POLICY.md:101, pipeline/qa/scene_check.py:17; (c) 15 to 20 [counted as 15 to 20] (proposed 13 Dec 2026, not in force, not judged): channel/GROWTH.md:62, channel/GROWTH.md:40, channel/CHECKLIST.md:65, content/_template/status.md:223, content/_template/script.md:34, content/_template/visuals/spec.py:57, channel/PILOT_LESSONS.md:84. OUR PAGES DISAGREE. 8 is inside what YouTube allows, so it stands | 8.0 | yes |
| 91 | Words on thumbnail A | (a) 2 to 4 [counted as 2 to 4] (meets it): channel/PACKAGING.md:47, channel/CONTENT_GUIDE.md:99, channel/CONTENT_GUIDE.md:114, channel/CHECKLIST.md:58, content/_template/packaging.md:21, channel/blueprints/6-money-disasters.md:41, .claude/skills/yt-video-research/SKILL.md:68; (b) 5 or fewer, three is better [counted as 5 or fewer] (meets it): channel/CHECKLIST.md:28, channel/STYLE.md:81, channel/STYLE.md:21; (c) 3 at most [counted as 3 or fewer] (a skill; every agent card says the channel pages win over a skill, not judged): .claude/skills/yt-package/SKILL.md:40, .claude/skills/yt-package/title.py:55. OUR PAGES DISAGREE. AGENTS.md sends thumbnails to PACKAGING, so 2 to 4 stands. The markets blueprint asks for three or fewer in its own type | 3 | yes |
| 92 | Words on thumbnail B | (a) 2 to 4 [counted as 2 to 4] (meets it): channel/PACKAGING.md:47, channel/CONTENT_GUIDE.md:99, channel/CONTENT_GUIDE.md:114, channel/CHECKLIST.md:58, content/_template/packaging.md:21, channel/blueprints/6-money-disasters.md:41, .claude/skills/yt-video-research/SKILL.md:68; (b) 5 or fewer, three is better [counted as 5 or fewer] (meets it): channel/CHECKLIST.md:28, channel/STYLE.md:81, channel/STYLE.md:21; (c) 3 at most [counted as 3 or fewer] (a skill; every agent card says the channel pages win over a skill, not judged): .claude/skills/yt-package/SKILL.md:40, .claude/skills/yt-package/title.py:55. OUR PAGES DISAGREE. AGENTS.md sends thumbnails to PACKAGING, so 2 to 4 stands. The markets blueprint asks for three or fewer in its own type | 3 | yes |
| 93 | Characters in title A | (a) about 60 show in search [counted as 60 or fewer] (meets it): channel/PACKAGING.md:15, .claude/skills/yt-package/SKILL.md:36, .claude/skills/yt-package/title.py:30, .claude/skills/yt-video-research/SKILL.md:125, pipeline/qa/package_check.py:58; (b) about 40 show on a phone [counted as 40 or fewer] (meets it): channel/PACKAGING.md:15, .claude/skills/yt-package/SKILL.md:36; (c) 100 at most [counted as 100 or fewer] (meets it): channel/PACKAGING.md:15 | 30 | yes |
| 94 | Words in title A | about 10 [counted as 8 to 12]: channel/CHECKLIST.md:21 | 6 | NO ("about" or advice) |
| 95 | Words in capitals in title A | (a) 1 at most [counted as 1 or fewer] (meets it): channel/CHECKLIST.md:22; (b) 2 at most [counted as 2 or fewer] (a skill; every agent card says the channel pages win over a skill, not judged): .claude/skills/yt-package/SKILL.md:42, .claude/skills/yt-package/title.py:36. OUR PAGES DISAGREE. | 0 | yes |
| 96 | Characters in title B | (a) about 60 show in search [counted as 60 or fewer] (meets it): channel/PACKAGING.md:15, .claude/skills/yt-package/SKILL.md:36, .claude/skills/yt-package/title.py:30, .claude/skills/yt-video-research/SKILL.md:125, pipeline/qa/package_check.py:58; (b) about 40 show on a phone [counted as 40 or fewer] (meets it): channel/PACKAGING.md:15, .claude/skills/yt-package/SKILL.md:36; (c) 100 at most [counted as 100 or fewer] (meets it): channel/PACKAGING.md:15 | 39 | yes |
| 97 | Words in title B | about 10 [counted as 8 to 12]: channel/CHECKLIST.md:21 | 7 | NO ("about" or advice) |
| 98 | Words in capitals in title B | (a) 1 at most [counted as 1 or fewer] (meets it): channel/CHECKLIST.md:22; (b) 2 at most [counted as 2 or fewer] (a skill; every agent card says the channel pages win over a skill, not judged): .claude/skills/yt-package/SKILL.md:42, .claude/skills/yt-package/title.py:36. OUR PAGES DISAGREE. | 0 | yes |
| 99 | In the check itself, OPENING_S: The opening, seconds | the first 45 seconds: channel/RULES.md:17 | uses 45.0 | - |
| 100 | In the check itself, SCENE_S: A scene of one thought, seconds | 5 to 9: channel/RULES.md:9 | uses [5.0, 9.0] | - |
| 101 | In the check itself, CARD_S: Shortest time for a figure, seconds | about 2.5, less the two frames a card leaves before its picture: channel/SCRIPT_FLAWS.md:152 | uses 2.45 | - |
| 102 | In the check itself, LABELLED: Share of pictures that must carry a shot label before framing shares are printed | none: a setting of the tool | uses 0.9 | - |

## Rules with a number that this check does not measure
Named here so that nobody reads their absence as "no rule". The last column says what does look at them.
| Rule | What it says, and where | Looked at by |
|---|---|---|
| Loudness and peak | full film -17 to -12 LUFS, aim -16; peak at or under -1 dBTP: channel/AGENT_STANDARDS.md:90, channel/CHECKLIST.md:90 | final_check.py, pre_albert.py |
| A picture held into a chapter break | fails at 4.5 s, warns at 3.5; elsewhere warns at 8: channel/AGENT_STANDARDS.md:70 | plan_holds.py, final_check.py |
| Kinds of scene | at least 12, none over 15% of the pictures; no near-copy within 30 s: channel/RULES.md:228, content/_template/status.md:123, channel/imagery_targets.json:231 | scene_similarity.py, near_copy.py |
| Change of framing | at least 3 framings and 3 kinds a chapter, at most 2 alike in a row; advice for scene films: channel/RULES.md:230, pipeline/qa/visual_review_prompt.md:70 | shot_kind.py |
| A setting | one passage only, never again: channel/SCRIPT_FLAWS.md:153, channel/SOURCES_YAML.md:46 | shot_kind.py |
| Real archive pictures | at least 1 in each chapter about a real thing: channel/RULES.md:200, channel/imagery_targets.json:49 | archive_sources.py |
| Made video clips | at most 10: channel/RULES.md:208, content/_template/status.md:115 | clips_check.py |
| Loose metaphors in pictures | about 10 a film at most: channel/RULES.md:9 | no check; the pictures review |
| A chart that builds | a new part at least every 6 s: channel/RULES.md:205, channel/imagery_targets.json:15 | scene_limits.py |
| Flashes | warns above 1 a minute (v7: 0): pipeline/qa/scene_check.py:27 | scene_check.py film |
| Zoom, and an empty graphic | at most 1.25 times; at most 1 s empty: pipeline/qa/scene_drawn.py:19 | scene_drawn.py |
| Size of text on a phone | proposals, warn only: pipeline/qa/picture_targets.json:9 | legibility.py |
| A re-hook | about every 60 to 90 s: channel/STRUCTURE.md:28, channel/STRUCTURE.md:81 | no check; the cold review |
| The twist | about 6:30, near the middle: channel/STRUCTURE.md:19, channel/blueprints/1-company-stories.md:59 | no check; the outline review |
| Light jokes | one or two: channel/STRUCTURE.md:28, channel/CHECKLIST.md:101 | no check |
| Short questions the voice answers itself, and fake suspense | one of each at most: channel/SCRIPT_FLAWS.md:25, channel/SCRIPT_FLAWS.md:26 | ai_tells.py |
| Speeding the voice up | 4% at most: channel/QUALITY_STANDARD.md:51, channel/AGENT_STANDARDS.md:91, content/_template/status.md:136 | no check |
| Slammed phrases in the hook | 2 to 3 at most: content/_template/status.md:153 | no check |
| Score of a title, title candidates | 85 or more; 10 candidates: channel/PACKAGING.md:36, channel/PACKAGING.md:33 | title.py |
| Tags, hashtags, chapter marks | 8 to 15 tags, exactly 3 hashtags, at least 3 marks of 10 s or more: channel/PACKAGING.md:87, channel/PACKAGING.md:93, channel/PACKAGING.md:101 | package_check.py |
