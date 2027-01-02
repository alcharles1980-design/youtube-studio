# New video template (copy this folder; do not edit it in place)

**Start a new video (once Albert has said which topic is next):** `python3 scripts/engine.py start <topic #>` (the # in `content/topics/`). It copies this folder to
`content/<yyyy-mm-dd-slug>/`, fills in the title, drops this top section and marks the topic's row. Then run the research
gate (`yt-video-research` skill; it writes `research/` in the new folder). By hand, for a topic not in the list yet: add its
row first, or `cp -rn content/_template/. content/<yyyy-mm-dd-slug>/` and delete this top section from the copy.
Work through `status.md` top to bottom: every box is a gate, ticked only when run. `python3 scripts/engine.py next` names
the next box across all videos (`channel/ENGINE.md`).

## The rules every video follows (read in this order before the first word; they live in channel/, one copy each)
| # | Document | What it gives you |
|---|---|---|
| 1 | `channel/QUALITY_STANDARD.md` | the minimum standard and the gates, in order |
| 2 | `channel/PRODUCTION_PROCESS.md` | every step from idea to published video: who, which tool, done when |
| 3 | `channel/BENCHMARK.md` | the bar: the pilot v6 for numbers, SpaceX v6 for story and quotes; a first cut meets or beats it row by row |
| 4 | `channel/FIRST_CUT.md` | how to pass every gate first time |
| 5 | `channel/RULES.md` (R1-R13) | the channel rules (pictures a minute, hook, sources, fairness, drawn real people, voice) |
| 6 | `channel/SCRIPT_FLAWS.md` | every script flaw found so far, with its fix |
| 7 | `channel/PILOT_LESSONS.md` | every mistake from the pilot's v1 to v6 and the guard that now stops it |
| 8 | `channel/CHECKLIST.md` | the long checklist behind status.md |
| 9 | `channel/STYLE.md`, `channel/CONTENT_GUIDE.md`, `channel/PACKAGING.md` | the look; what to make; title, thumbnails A/B, description, tags |
| 10 | `channel/TEAM.md`, `evals/README.md` | who is first to handle each stage and what it hands on; how the agents are trained (on trial) |
| 11 | `channel/POLICY.md`, `channel/GROWTH.md`, `channel/ENGINE.md` | what can cost the channel its income (gate 11b); the target in numbers and the last 20 seconds; how agents run the process |
The worked example for every file here is the pilot, `content/2026-12-12-buffett-real-engine/`. Folder layout and copying a
finished video to other storage: `content/README.md`.

## Starter files in this folder (edit them, keep the paths: the tools read them)
- `brief.md`, `outline.md` (gate 1b, before the script), `script.md`, `packaging.md`, `metadata.json`, `UPLOAD.md`, `media.json`
- `visuals/spec.py`: the picture plan after the hook; every overlay kind is shown with its fields
- `visuals/hook_page.py`: the hook; edit its SCENES list (seven scene types, listed in its header)
- `visuals/background_prompts.py`: the background prompts and the maker (draws every missing one)
- `thumbnail/make_thumbnail.py` and `thumbnail/make_thumbnail_b.py`: they still draw the old look (layout 6, caricature); since 30 Dec 2026 thumbnails take the film's own look, `channel/PACKAGING.md` section 2
- `research/data/` : every pull of our own data, each with its manifest (`pipeline/facts/facts.py`; never edit a pull)
- a `study.md` in `research/` : only if the video carries research of our own (copy `templates/video_study.md`; question and method before the result; the result is kept with `facts.py keep`)
- `claims.yaml` (on trial): the claims ledger, filled BEFORE the outline and kept current to the final draft; its header is the field guide
- `handoff/_note.md` (on trial): copy it for each handoff between stages (five lines; six from 15 Dec 2026)
  (Dated line, 15 Dec 2026 ET: the note has six lines; "15 Dec 2026" is 14 Dec 2026 US Eastern.)
- `research/`, `voice/`, `audits/`, `drafts/`, `visuals/backgrounds/`: empty until their gate
Opening test (gate 9): `python3 pipeline/render/engine/render_video.py content/<folder> WORK --opening`.
Before the package goes to Albert (gate 11b): `python3 pipeline/publish/publish_prep.py content/<folder>` (captions and
the upload-day extras) and `python3 pipeline/qa/safety_check.py content/<folder>`.

---

# Video: <title>

<one line: format, length>. **Read status.md first** (what is done, what is open, checklist).

Everything needed to change and rebuild this video is in this folder or in `pipeline/`. Big media files are on Hugging Face
(private dataset `Greattests/youtube-studio-media`, folder `videos/<this folder>/`, listed in `media.json`).
Rules that apply to every video: `channel/QUALITY_STANDARD.md` first, then `channel/RULES.md` (R1-R13), `channel/STYLE.md`, the brand skill
`.claude/skills/capital-unwrapped-brand/`.

## Files
| Path | What it is | Edit it when |
|---|---|---|
| `status.md` | checklist and current state | after every change |
| `brief.md` | why this video, angle, budget | the angle changes |
| `script.md` | the script: `## section` headings, one paragraph per line as `[visual note] spoken words`, sources at the end | wording changes |
| `voice/lines.json` | the script split into sentences, with the exact spoken form (`say`) | rebuilt from script.md |
| `voice/sentences.json`, `voice/hook_durs.json` | timing of every sentence in the finished narration | rebuilt by the voice step |
| `visuals/spec.py` | the picture plan for everything after the hook: one entry per script paragraph, one step per sentence (background, camera, cards, stamps, charts, Analyst face) | pictures or on-screen text change |
| `visuals/hook_page.py` | the hook's scenes, one per hook paragraph (the opening ~30-45 s) | the hook changes |
| `research/` | the research gate's notes: research.md, winners.csv, thumbnails.jpg | never after the outline |
| `outline.md`, `packaging.md` | the story plan (before the script); title, thumbnail and description work | the story or packaging changes |
| `visuals/backgrounds/*.jpg` | the drawn backgrounds ; prompts and the maker in `visuals/background_prompts.py` | a picture is wrong |
| `thumbnail/make_thumbnail.py`, `make_thumbnail_b.py` | rebuild `thumbnail.png` (A) and `thumbnail-b.png` (B); both draw the old look, see PACKAGING section 2 | thumbnail words change |
| `metadata.json`, `UPLOAD.md` | title, description, chapters, tags, upload settings | packaging changes; chapters after any re-time |
| `voice/hook_gaps.json`, `hook_punch.json`, `hook_sfx.json` | the hook's gaps between lines, key-word punches, sound effects (none for now: a file holding `[]`, Albert 1 Jan 2027) | the hook's timing or effects change |
| `media.json` | where the big files are on Hugging Face | after every upload |
| `captions.srt` | the captions file for YouTube, made from the voice timings by `pipeline/publish/publish_prep.py` | rebuilt after any re-voice |
| `audits/` | every review and check: scorecards, fact diffs, listen-backs, seam check, final check, QA report | record of checks |
| `drafts/` | earlier script drafts and beat lists | never (history) |

## How to change things (commands run from the repo root)

**A word or sentence in the script**
1. Edit `script.md`. Keep `[visual note] spoken text` on one line per paragraph. Adding or removing a sentence or paragraph
   changes the picture plan: update `visuals/spec.py` (one entry per paragraph after the hook, one step per sentence; the
   build stops with a clear message if the counts don't match).
2. `python pipeline/qa/ai_tells.py content/<this folder>/script.md` and
   `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check content/<this folder>/script.md`
3. Re-voice (next section), then re-render.

**The voice** (Chatterbox "voice D" at the R13 settings, four takes a line, ~$1.40; the full steps are `pipeline/voice/README.md`)
1. `python pipeline/voice/prep_lines.py content/<this folder>/script.md content/<this folder>/voice/lines.json`
2. `python pipeline/voice/launch_job.py <prefix> content/<this folder>/voice/lines.json` (dry run prints the cost), then `--go`;
   four jobs, one take each: `<prefix>`, `<prefix>s2000 --seeds 2000`, `<prefix>s3000 --seeds 3000`, `<prefix>s4000 --seeds 4000`.
   A new version re-voices only the changed lines in one job (`launch_job.py PREFIX changed.json --seeds 2000,3000,4000,5000`).
3. `python pipeline/voice/pick_takes.py content/<this folder>/voice/lines.json PICK_DIR TAKE_DIR1 TAKE_DIR2 TAKE_DIR3 TAKE_DIR4`
   (takes picked together), write `voice/hook_gaps.json`, then
   `python pipeline/voice/assemble.py content/<this folder>/voice/lines.json PICK_DIR/wav OUT N` (N = hook paragraphs) -> copy `sentences.json`,
   `hook_sentences.json`, `body_sentences.json`, `hook_durs.json` into `voice/`; upload `hook.wav`, `body.wav` to the media dataset.
4. `python pipeline/qa/listen_check.py OUT/hook.wav OUT/hook_sentences.json content/<this folder>/audits/<date>_listen_hook.md` and the same
   for body (each also writes a .json; 0 NUMBER? lines); then `voice/hook_punch.json` and
   `python pipeline/audio/sfx.py content/<this folder>/voice/hook_sfx.json OUT/hook.wav content/<this folder>/voice/hook_mix.wav` for the hook's punches and effects.
   R13 -> no sound effects for now: `sfx.py` gets a file holding `[]` (Albert, 1 Jan 2027); an opening he approved is never re-mixed

**A picture**
- Wrong background: change its prompt in `visuals/background_prompts.py` and run `python content/<this folder>/visuals/background_prompts.py NAME`
  (redraws it; no lettering anywhere, full-bleed frame). Look at it before using it.
- Card, stamp, chart or face: edit that paragraph's entry in `visuals/spec.py` (x/y are pixels on a 1920x1080 frame; keep cards
  clear of the headline strip at y 110-230 and the name card at bottom-left).

**Re-render**
1. `python pipeline/render/engine/render_video.py content/<this folder> /tmp/work --stills` and LOOK at the stills.
2. `python pipeline/qa/seam_stills.py /tmp/work` (gate 7b, ~9 min): hold map 0 HIGH; look at every seam sheet.
3. Copy `voice/hook_mix.wav` over `/tmp/work/voice/hook.wav` (the levelled mix), then
   `python pipeline/render/engine/render_video.py content/<this folder> /tmp/work --chunks` -> `master-1080p.mp4`,
   `upload-1080p.mp4` (under 400 MB), `phone-720p.mp4`, and `final_check.md`. A new version of an old video: seed the
   cache first (`chunks.py seed`, engine README) so only changed paragraphs are filmed (~80 min for all, minutes for a few).
   (Dated correction, 15 Dec 2026 ET (final fixes): no copying is needed any more: the render picks the narration itself, `voice/hook_mix.wav` first. Step 3 above is the old text, kept.)
4. Copy `/tmp/work/final_check.md` and `.json` into `audits/<date>_final_check_<v>.*`; then
   `python pipeline/qa/qa_report.py content/<this folder>/audits/<date>_qa_report_<v> --final /tmp/work/final_check.json
   --listen content/<this folder>/audits/<date>_listen_hook.json@0 --listen content/<this folder>/audits/<date>_listen_body.json@<hook seconds>`:
   0 CRITICAL, 0 HIGH; answer every MEDIUM in status.md.
5. Upload the files to the media dataset and update media.json. If timings changed: recompute chapter times (hook length
   + first sentence of each section; `/tmp/work/chapters.json` has them in seconds) in `metadata.json` and `UPLOAD.md`.

## Decisions for this video
- (date, who, what)

## Hook length: one number in three places
Choose N = the number of hook paragraphs (the pilot used 9). Set `HOOK_PARAGRAPHS = N` in `visuals/spec.py`, pass the
same N as the 4th argument to `pipeline/voice/assemble.py`, and give `visuals/hook_page.py` one scene per hook paragraph.
If these disagree, hook lines play over body pictures.
