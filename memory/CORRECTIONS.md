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
- 2026-12-14 · Albert on NVIDIA openings v1-v3 (14 Dec 2026, his words in content/2026-12-14-nvidia-jensen-huang/status.md and learning/retros): v1 repeated a date, bar off screen, not joined up (F29, P22, V13); v2 "too less, too slow, not interesting, not captivating" (P26); v3 "At 7 to 11 seconds the animation is too fast" plus the logo (P27).

## Not from Albert
- 2026-12-14 · Showrunner launched a cold review without the ai_tells and fact_diff outputs the prompt requires (coach inbox i002) _(video/nvidia-jensen-huang, claude-opus-5-5)_
