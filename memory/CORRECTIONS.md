# Corrections: what Albert said (setup review, 14-15 Dec 2026; post-mortem N18)

Three parts, so nobody mistakes our words for his. **Part 1 is append-only** (tests/test_append_only.py): his exact words, each with the repo file and line
that quotes them; `python3 scripts/learn.py --verify-corrections` checks every line word for word (whitespace aside). Part 2 is what he said in our words
(his exact words were not saved). Part 3 is anything that did not come from him (an outside AI, another model, an imported retro, a retro that gives no source).
Working lessons (how a tool behaves, a trap, a limit) are NOT kept here: they are in `memory/MEMORY.md`. No line limit; never shorten or reword a line in part 1.
Dates are Albert's day (US Eastern, `scripts/clock.py`). `scripts/learn.py` appends here; `scripts/retro.py --correction-from albert --source PATH:LINE` is the only
way a new line reaches part 1.

## Albert's exact words
- 2026-12-14 · opening test v1 (20:03 ET) · flaw F29, P22, V13 · "The opening repeats the 2 dates, which is not very efficient or useful. Also, the bar runs off the screen. It's not in scale and has no purpose, ends up looking like a banner on the right side. Also, the presentation still feels like sentences being spoken and not joined up in a smooth delivery." · source: content/2026-12-14-nvidia-jensen-huang/status.md line 98 _(retro b65bd4c3f783; same words at 5aeb541, status.md section 8)_
- 2026-12-14 · opening test v2 (20:48 ET), first quote · flaw P26 · "The opening, the graphics, the animation is too less, too slow, not interesting, not captivating. It needs heavy user engagement captivation." · source: content/2026-12-14-nvidia-jensen-huang/status.md line 104 _(retro b65bd4c3f783; the second quote of the same note is the next line)_
- 2026-12-14 · opening test v2 (20:48 ET), second quote, restored 15 Dec 2026 (the first copy here had dropped it) · flaw NEW · "I want you to go over the entire video and make sure you have followed our rules on animation and the graphics and number of images if you haven't already." · source: content/2026-12-14-nvidia-jensen-huang/status.md line 105 _(asks for a check of the whole video against the animation, graphics and number-of-images rules)_
- 2026-12-14 · opening test v3 (21:20 ET) · flaw P27 · "At 7 to 11 seconds the animation is too fast it doesnt let the view process it the rest is good the opening image should also feature the nvida logo too" · source: content/2026-12-14-nvidia-jensen-huang/status.md line 108 _(retro b65bd4c3f783; the logo request is in the same note)_
- 2026-12-14 · on the process, in full as channel/AGENT_STANDARDS.md has it · flaw NEW · "Make sure as we're going along that we're updating all the skills and each independent agent to make sure that they have the right checklist to follow and they know what the standards are and the quality benchmarks and the rules. You're making a lot of mistakes that should not have happened. We've already gone over this already in our repo." · source: channel/AGENT_STANDARDS.md line 3 _(the cut "You're making a lot of mistakes ..." is its last two sentences; PILOT_LESSONS 69)_
- 2026-12-15 · flaw PL69 · "I need a comprehensive review and optimization of our set up to ensure we have everything we need, find what we've missed and hunt out errors bugs and flaws. We want a ai agent team driven structure that is constantly learning and improving its skills and always optimizing to keep improving whilst being ready to connect to another Ai or chat session to continue seamless development. You have missed several things and serious flaws and errors I need multiple agents to review everything from several different perspectives and make sure we have a work class set up built for success" · source: sessions/active/process-setup-review.md line 40 _(retro 9734593af26c, process/setup-review)_
- 2026-12-15 · flaw PL69 · "I also want you to check what other mistakes like this have we made in terms of our process flow and flaws. Think of the things you've missed and not checked, and put the right processes in place so we efficiently do this work." · source: sessions/active/process-setup-review.md line 38 _(retro 9734593af26c, process/setup-review)_
- 2026-12-15 · flaw PL69 · "you're getting much better. Just make sure that we have all of our elements in terms of processes, rules and standards at each level, with the agents following them, checking them and self-improving, and also recommending suggestions. I need you to really make sure that the whole repo and the whole structure and the processes all joined up coherently and efficiently." · source: sessions/active/process-setup-review.md line 39 _(retro 9734593af26c, process/setup-review)_
- 2026-12-15 · flaw PL69 · "I need you to add this to our flaws list and rules and checklists for every time we're making a video. This was already picked up before, that we need a smooth presentation, documentary style delivery that is natural and not AI. Look over everything else for these bugs and flaws and errors." · source: sessions/active/process-setup-review.md line 37 _(retro 9734593af26c, process/setup-review)_
- 2026-12-17 · flaw PL69 · "Are you self learning and updating our rules and checklists as we make these mistakes ??" · source: sessions/active/video-nvidia-jensen-huang.md line 45 _(retro d8a97caa968b, video/nvidia-jensen-huang)_
- 2026-12-17 · full video v1, chat 17 Dec 2026 00:38 ET (his nine notes, one per line in the source, joined here) · flaw V14, PL76, PL77 · "2 mins 46 second - 22nd jan said as twenty two 3 mins 3 seconds - 5th march is said as five march 5 mins 50 seconds - 5th april said as five april 7 mins - 8th feb said as eight feb 7 mins 49 seconds - 22nd feb said as twenty two 8 mins 32 seconds - 23rd aug said as twenty three 10 mins approx a voice slip up error incomplete word 11 mins 52 seconds - 9th dec said as nine dec 12 mins 50 seconds - 31st jan said as thrity one" · source: content/2026-12-14-nvidia-jensen-huang/status.md line 134
- 2026-12-18 · flaw NEW · "Lets make a standing rule of 5 review rounds without my additional approval" · source: memory/DECISIONS.md line 100 _(retro 18144ef586b2, rule/five-review-rounds)_
- 2026-12-18 · flaw NEW · "Change the rule you can do 7 rounds without my go ahead automatically" · source: memory/DECISIONS.md line 103 _(retro a103dc87aa77, rule/seven-review-rounds)_
- 2026-12-18 · flaw NEW · "Note an updated rule i also want the content to cover all the ways the businesses make money currently and future plans and options" · source: memory/DECISIONS.md line 103 _(retro 3bd05b44291c, rule/r14-money-plans-deals)_

## What Albert said, in our words (his exact words were not saved)
- 2026-12-10 · too much information every response; answer the simple question asked _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-13 · Albert: narration sounded robotic (stacked statements, headline fragments); wants natural flowing speech and a known-flaws list for reviewers _(review-flaws, unknown)_
- 2026-12-13 · Albert: check slides and imagery match the updated script and have a reviewer look for flaws; then record the flaws, rules, checklist and skill _(qa-visuals, unknown)_
- 2026-12-13 · Albert: opening monotone and slow; then first punchy test didn't flow naturally; wants this standard enforced for every video _(punchy-hook, unknown)_
- 2026-12-13 · Albert: everything learned must be the minimum standard for every video and any content, readable by any new chat or AI _(quality-standard, unknown)_
- 2026-12-13 · Albert: re-check the repo before planning updates (found the canonical 30-topic list; plan rebuilt around it) _(content-guide-2026-12-13, claude-opus-5-5)_
- 2026-12-14 · Albert: the person's name on both thumbnails; preferred the researched title as A _(titles-and-process, unknown)_
- 2026-12-14 · Albert: we need a process to delete older versions no longer needed after each update; the system review missed it _(media-prune, claude-fable-5-2)_
- 2026-12-13 · Albert found 8 issues our checks missed _(watch-notes-v5, unknown)_
- 2026-12-14 · Albert on NVIDIA openings v1-v3 (his words in content/2026-12-14-nvidia-jensen-huang/status.md and learning/retros), one pointer per opening:
  - v1: F29, P22, V13 -> a date said twice, a bar off screen, not joined up (pre_albert)
  - v2: P26 -> too slow, not captivating (pre_albert)
  - v3: P27 -> too fast at 7 to 11 s, and the logo (opening_check)
- 2026-12-17 · V14, PL77 -> dates said as a bare number, and an incomplete word near 10:00 (listen_check)
  _(retro says Albert; not filed as his exact words: these words are not in content/2026-12-14-nvidia-jensen-huang/status.md (checked word for word; whitespace aside))_ _(retro 0b6f48f25cae, video/nvidia-jensen-huang)_
- 2026-12-19 · SpaceX full video v1 delivered (chat, 16:58 ET) · flaw NEW · "Ok I will watch and review whilst I do this ensure all learnings, optimizations and improvements are incorporated and our processes are optimized for faster working / You missed several things already and worked inefficiently"
- 2026-12-19 · SpaceX full video v1 watch notes (chat, 17:52 ET; times mapped in content/2026-12-17-spacex-filings-story/audits/2026-12-19_albert_notes_v1_map.md) · flaw NEW · "Notes spac x video / 20 seconds in "nasa" is being prounced as nasa's / 1 min 20 seconds failed rocket no date is mentioned and it says months later in aug 2006... / But just before this it mentioned incorporated in 2002 so ifs not very clear months later from what date ? / Animation feels a bit slow at 1 min 57 to 2 mins 3 seconds / We need the video to keep high user intention / We need our videos more in line with the nvida style / The animations are images in some cases blank text pages example at 2 mins 14 / We need inforgraphic content always where the user has something to read whilst listening too / Same at 2 mins 19 seconds / Overall the animation pace is slow, insignificant images that dont contain insightful content / The nvida video presentation style was much better / 9 minz 23 seconds / This next part gets a little confusing due to the way its presented it needs more context given / And it describes "building" but building what? / And investments into what? / We need go present our content for users who have no finance knowledge or background understanding so everything needs context and broken down better and systematically explained / Make sure things are coherently explained it felt like a lot of different numbers being presented but they weren't given clear context and why they are important to know and didnt feel coherent / And that the screen images always contain insightful images and informative information / The pace felt slow and boring it lacked user retention / Nvida video was very good / You need to learn from this and put learnings in place as rules and checks make sure this never happens again / Go ahead and make a new better version"
- 2026-12-19 · standing rule for all videos (chat, 18:01 ET) · flaw NEW · "We need to always summarize when explaining financial numbers / What this means and why its important - explained / Make this a standing rule for all videos"
- 2026-12-20 · SpaceX v2 notes, standing rule for all videos (chat, 03:55 ET) · flaw NEW · "Okay, so I've watched the video. The pace is definitely much better, but the problem is that we're using the same cards, the same kind of animation, the same motion. Its repetitive and gets boring we need more variety and diverse imagery, photos and animations / Empty spaces should be filled with relevant imagery there should be no spare space we need to have the imagery , photos, animation like a documentary style and not a boring presentation slide style approach / Add in these new rules for our videos and also add in these checks / I dont like"
- 2026-12-19 · SpaceX v2 timing (chat, 20:10 ET) · flaw NEW · "Why so long"
- 2026-12-20 · render killed in the background (chat, 02:10 ET) · flaw NEW · "Okay, I understand you filed it as a lesson, but there's a process been put in place to ensure this is implemented."
- 2026-12-20 · written-only rules (chat, 05:06 ET) · flaw NEW · "Okay, so why can't you build them in as checks also?"

- 2026-12-20 · open-source tools proof test, after seeing current_v2_hook beside versions A, B, C · flaw NEW · "current_v2_hook: what we have now. Keep it i like it the most"

- 2026-12-20 · speed-up plan (preview before render, checks before reviews, 720p drafts, disk cleanup, standing yes for fresh reviews and re-renders after his notes) · flaw NEW · "Yes to: Speed-up plan: may I build items 1, 2, 3 and 6, and do you agree to the standing yes in item 7"

- 2026-12-20 · notes on SpaceX v3 · flaw NEW · "My notes are that the improvement is better. We still use somewhat generic imagery with the same kind of settings repeatedly. I wish for more diverse images and animation and backgrounds that are changing because it's more engaging. It's something new to look at. We have some instances where there is text overlapping, so we need to expand the way that we create the images and the content and the backgrounds. We also need to do it faster. So before you go ahead and do this, let's talk about how this can be done, approaches and so on. And also I'm open to using the Hugging Face GPU in order to speed up the process."
- 2026-12-20 · imagery plan chosen (archive, many AI images on GPU, motion, layouts, text fit, cloud render, a few AI clips) · flaw NEW · "And I want this all set up as rules and strict checks accordingly"

- 2026-12-20 · standing approvals and the overnight engine explained · flaw NEW · "Okay, switch on the overnight engine and increase the spend limit to $7.50."

- 2026-12-20 · image count and variety (option B, minimum 8 a paragraph, visibly different images) · flaw NEW · "Okay, let's go with B, and let's increase the rule to 8 as a minimum also in our system. Got it? I will wait to see how this video comes out, and we implement the above from every video we create going forward, including if we choose to recreate a new version of the SpaceX one. Got it? So go ahead and implement this rule everywhere now and ensure it's forced, along with everything else we discussed in terms of the quality controls, etc."

- 2026-12-21 · Hugging Face build, budget question (an approval answered on the question card, ~00:44 ET; source /home/claude/hf_approvals.md) (00:44 ET) · flaw NEW · "Up to $10"

- 2026-12-21 · Hugging Face build, key question (an approval answered on the question card, ~00:44 ET; source /home/claude/hf_approvals.md) · flaw NEW · "Yes, use it for now (Recommended)"

- 2026-12-21 · Hugging Face build, run limit question (an approval answered on the question card, ~00:44 ET; source /home/claude/hf_approvals.md) · flaw NEW · "Estimated cost (Recommended)"

- 2026-12-21 · Hugging Face build, offline scope question (an approval answered on the question card, ~00:44 ET; source /home/claude/hf_approvals.md) · flaw NEW · "Phase 1 + pilot + full SpaceX cloud re-render test, Phase 2 parts needing nothing from you, Private ready-made image (Phase 2)"

- 2026-12-21 · Hugging Face build, disk clean question (an approval answered on the question card, ~00:44 ET; source /home/claude/hf_approvals.md) · flaw NEW · "Yes, verified-on-HF only (Recommended)"

- 2026-12-21 · Hugging Face build, keep-going question (an approval answered on the question card, ~00:44 ET; source /home/claude/hf_approvals.md) (only this one selected; automatic cloud-to-local fallback not selected) · flaw NEW · "Hourly wake-ups (Recommended)"

- 2026-12-21 · Hugging Face build, Whisper question (an approval answered on the question card, ~00:44 ET; source /home/claude/hf_approvals.md) · flaw NEW · "Yes (Recommended)"

- 2026-12-21 · container repos switched on (00:52 ET) · flaw NEW · "I have turned on container repos. Can you check?"

- 2026-12-21 · Tesseract OCR for the anti-hallucination image check (02:44 ET) · flaw NEW · "Yes to tesseract"
- 2026-12-20 · SpaceX v4 R18 trial preview and spend question · flaw NEW · "I like this look, it's much better and yes you can spend more and keep the rocket motif"
- 2026-12-21 · Hugging Face build and speed-up: keep going, agreed order (21:27 ET) · flaw NEW · "Yes and keep going and working round the clock to get this perfectly set up and working so all new videos and content projects can be delivered as quickly as possible at the highest quality" · source: memory/DECISIONS.md line 128

- 2026-12-21 · SpaceX v4, pictures review rounds · flaw NEW · "No let me see it first" (asked whether to run one more pictures review round; meaning: no extra round now, render v4 for his review)
- 2026-12-21 · disk, /tmp test folders left by test_cloud_states (about 24 GB) · flaw NEW · "Yes" (asked whether to delete them; deleted 21:23 ET, 8,842 folders)
- 2026-12-21 · SpaceX v4 hook, 0:17 atoll still stretch 4.2 s against the 4 s opening limit · flaw NEW · "Keep it for now"

## Not from Albert
- 2026-12-14 · Showrunner launched a cold review without the ai_tells and fact_diff outputs the prompt requires (coach inbox i002) _(video/nvidia-jensen-huang, claude-opus-5-5)_
- 2026-12-22 · flaw NEW · a check on uncalibrated proposal thresholds stays WARN; a new FAIL gate is Albert's rule to set _(from reviewer)_ _(retro a7aa3594309d, ops/picture-checks)_
- 2026-12-22 · flaw NEW · every finding a check can FAIL on needs a reviewed-exception path, and a test of it _(from reviewer)_ _(retro a7aa3594309d, ops/picture-checks)_
