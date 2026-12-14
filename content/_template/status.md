# Status and checklist: <title>

**Now:** <stage>. **Waiting on:** <who / what>.
Tick a box only when the check has actually been run; write the date and what was found.

## 1. Idea and research
- [ ] Research gate run (`yt-video-research` skill, `pipeline/research/prevideo.py`): research/research.md filled (demand, winning titles, thumbnails, structure, our version); Albert said yes to the topic, title and angle
- [ ] Brief written (brief.md): the one question, the angle, competitor gap, budget
- [ ] Top 1-2 competing videos watched (Gemini watch tool or transcripts); at least 2 of their gaps fixed (rule R4)
- [ ] Every number sourced and dated (script.md Sources); VERIFY items resolved
- [ ] Packaging started (`packaging.md`, channel/PACKAGING.md): rival titles and thumbnails logged; 10 title candidates linted; title A (Albert approved) and title B picked; thumbnail A and B words (2-4, the person's name on both, nothing else repeated from the paired title; lint PASS); the three searches the video should win

## 2. Script (outline.md, then script.md)
- [ ] Story outline filled in (outline.md) and read by a fresh agent before any sentence is written
- [ ] Hook: biggest number first by 0:10, twist and question by 0:30 (rule R2)
- [ ] Fairness on contested claims: the source's own counterpoint and any author conflict of interest disclosed (rule R5)
- [ ] `python pipeline/qa/ai_tells.py script.md`: AI phrases removed, rhythm varied
- [ ] Channel's own perspective present ("our arithmetic", "our view") - YouTube inauthentic-content policy
- [ ] R10 natural speech: ai_tells.py "R10 FRAGMENTS" list empty; numbers read naturally in voice/lines.json
- [ ] Checked against channel/SCRIPT_FLAWS.md; cold review by a fresh agent (pipeline/qa/cold_review_prompt.md) saved in audits/: scorecard 85+ and fact integrity PASS; all REAL findings fixed; max 3 rounds (rule R11)
- [ ] After every rewrite: `python pipeline/qa/fact_diff.py git:<rev>:content/<folder>/script.md content/<folder>/script.md` (paths from the repo root) shows only intended changes (N11)
- [ ] On-screen words still match the script after edits (spec.py, hook_page.py); no overlay step lost
- [ ] No advice; ends "Educational only. Not investment advice."

## 3. Pictures (visuals/), gates 6-7b
- [ ] Backgrounds made (Cloudflare FLUX.2 klein 4B with style references; prompts in visuals/background_prompts.py)
- [ ] Background audit: no fake lettering, no empty halves, no wrong-era objects (15 redrawn 12 Dec)
- [ ] Check stills looked at before the full render (`render_video.py --stills`)
- [ ] Overlap check: no card or stamp hidden behind a headline or name card
- [ ] Captions, cards, chart labels and sources match the current script, sentence by sentence (rule R12)
- [ ] Every named person drawn, labelled beside the right figure, right era and age (P3, P8)
- [ ] Visual cold review by a fresh agent (pipeline/qa/visual_review_prompt.md) saved in audits/; REAL findings fixed and re-shot
- [ ] At least 15 picture changes a minute (rule R1)
- [ ] Each chapter: bridge line in, a late step (`frac` ~0.6) on its last line, its first cards after the cut (`frac` ~0.15)
- [ ] Seam and hold check (gate 7b, `python pipeline/qa/seam_stills.py WORK` after `--stills`): hold map 0 HIGH, MEDIUMs answered, seam sheets looked at

## 4. Voice (voice/), gate 8
- [ ] `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check script.md` read-back list reviewed (years, names)
- [ ] Voiced with Chatterbox voice D at the R13 settings (exaggeration 0.65, cfg 0.35), four takes a line (pipeline/voice/README.md)
- [ ] Takes picked together with pick_takes.py: one performance, small pitch jumps between lines, statements end falling (V6, V7)
- [ ] Hook gaps follow the meaning (voice/hook_gaps.json), not one fixed gap; speed-up at most 4% (V8, V9)
- [ ] Listen-back check (listen_check.py on hook and body, saved in audits/): 0 NUMBER? lines (V10); every UNCLEAR?, RUSHED END? and ENDS RISING/FLAT? line listened to and its take swapped where it sounds wrong (V11, V12); fewer flags than the benchmark (49)
- [ ] Hook punches and effects: key words land with a punch; at most 2-3 slammed phrases; effects sparse, none over serious lines (R13)
- [ ] Pauses vary by sentence / paragraph / chapter; mastered to -16 LUFS
- [ ] Seam and hold check run again on pages built from the real voice timings (seam_stills.py)
- [ ] Opening watched by Albert as a 45-second test before the full render (gate 9; `voice/hook_mix.wav` copied over WORK/voice/hook.wav)

## 5. Render (gates 10-10d)
- [ ] Rendered (pipeline/render/engine/render_video.py --chunks; a new version re-films only changed paragraphs)
- [ ] Final-file check (WORK/final_check.md): no CRITICAL; every HIGH fixed; each MEDIUM fixed or answered here
- [ ] QA report (pipeline/qa/qa_report.py) saved in audits/ with no open CRITICAL or HIGH; sent to Albert with the video
- [ ] Compared with channel/BENCHMARK.md row by row (meets or beats the pilot's v6, or the reason here)
- [ ] Watched by Claude at key points; sound in sync
- [ ] Watched in full by Albert

## 6. Package (gate 11, channel/PACKAGING.md)
- [ ] Thumbnail A, layout 6 (thumbnail/make_thumbnail.py) and thumbnail B, drawn scene with a caricature of the real person (thumb_b.py; drawn, never a photo, R6); both 1280x720 under 2 MB; checked at phone size; no fake lettering
- [ ] Title A and B in metadata.json and UPLOAD.md (title.py 85+); every number in them in script.md Sources
- [ ] Description: first two lines carry the three searches; chapters, Sources, the education-only and synthetic-voice lines
- [ ] Tags: 8-15, under 500 characters; hashtags: exactly 3 on the description's last line (person, company or event, subject)
- [ ] Chapters from the render's timings (WORK/chapters.json): 0:00 first, 3+, 10 s+ each
- [ ] Pinned comment written; A/B test plan in UPLOAD.md (two title-and-thumbnail pairs, metadata.json ab_test; each thumbnail with the title it does not repeat)
- [ ] `python3 pipeline/qa/package_check.py content/<folder>`: 0 FAIL; Albert approves the title, both thumbnails and the description
- [ ] Thumbnails uploaded to Hugging Face (final/thumbnail.png, final/thumbnail-b.png) and listed in media.json

## 7. Publish and learn (PRODUCTION_PROCESS.md phases 6-7)
- [ ] Stored: files on Hugging Face, media.json updated; `python3 scripts/export_video.py index` shows nothing missing; branch merged
- [ ] Albert approved the package and uploaded it (YouTube Studio: upload file, title A, description, tags, thumbnail A, Education, not made for kids, altered/synthetic label as UPLOAD.md says, playlist, end screen) - video id:
- [ ] A/B test started the day the video goes public ("Title and thumbnail", the two pairs in metadata.json ab_test)
- [ ] First 48 hours: comment replies drafted (/yt-comment); pinned comment posted
- [ ] A/B result (Winner / Performed Same / Inconclusive, watch-time shares) logged in packaging.md and the tally in CONTENT_GUIDE.md section 4
- [ ] 7-day review (/yt-retention) - [ ] 28-day review; saved in audits/
- [ ] Lessons written back: PILOT_LESSONS.md, SCRIPT_FLAWS.md, known_wrong.tsv, DECISIONS.md; retro and learn.py run

## Where the big files are
Hugging Face dataset `Greattests/youtube-studio-media` (private), folder `videos/<this folder name>/`; list in media.json.

## Spend
$ (also logged in sessions/costs.csv)
