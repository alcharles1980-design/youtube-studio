# New video template (copy this folder; do not edit it in place)

**Start a new video:** run the research gate first (`yt-video-research` skill; it writes `content/<yyyy-mm-dd-slug>/research/`),
then copy this folder into that same new folder: `cp -rn content/_template/. content/<yyyy-mm-dd-slug>/`. Delete this top section from the
copy and fill in the title below. Work through `status.md` top to bottom: every box is a gate, ticked only when run.

## The rules every video follows (read in this order before the first word; they live in channel/, one copy each)
| # | Document | What it gives you |
|---|---|---|
| 1 | `channel/QUALITY_STANDARD.md` | the minimum standard and the gates, in order |
| 2 | `channel/PRODUCTION_PROCESS.md` | every step from idea to published video: who, which tool, done when |
| 3 | `channel/BENCHMARK.md` | the bar: the pilot v6; a first cut meets or beats it row by row |
| 4 | `channel/FIRST_CUT.md` | how to pass every gate first time |
| 5 | `channel/RULES.md` (R1-R13) | the channel rules (pictures a minute, hook, sources, fairness, drawn real people, voice) |
| 6 | `channel/SCRIPT_FLAWS.md` | every script flaw found so far, with its fix |
| 7 | `channel/PILOT_LESSONS.md` | every mistake from the pilot's v1 to v6 and the guard that now stops it |
| 8 | `channel/CHECKLIST.md` | the long checklist behind status.md |
| 9 | `channel/STYLE.md`, `channel/CONTENT_GUIDE.md`, `channel/PACKAGING.md` | the look; what to make; title, thumbnails A/B, description, tags |
The worked example for every file here is the pilot, `content/2026-12-12-buffett-real-engine/`. Folder layout and copying a
finished video to other storage: `content/README.md`.

## Starter files in this folder (edit them, keep the paths: the tools read them)
- `brief.md`, `outline.md` (gate 1b, before the script), `script.md`, `packaging.md`, `metadata.json`, `UPLOAD.md`, `media.json`
- `visuals/spec.py`: the picture plan after the hook; every overlay kind is shown with its fields
- `visuals/hook_page.py`: the hook; edit its SCENES list (seven scene types, listed in its header)
- `visuals/background_prompts.py`: the background prompts and the maker (draws every missing one)
- `thumbnail/make_thumbnail.py` (A, layout 6) and `thumbnail/make_thumbnail_b.py` (B, the drawn caricature)
- `research/`, `voice/`, `audits/`, `drafts/`, `visuals/backgrounds/`: empty until their gate
Opening test (gate 9): `python3 pipeline/render/engine/render_video.py content/<folder> WORK --opening`.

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
| `thumbnail/make_thumbnail.py`, `make_thumbnail_b.py` | rebuild `thumbnail.png` (A) and `thumbnail-b.png` (B) | thumbnail words change |
| `metadata.json`, `UPLOAD.md` | title, description, chapters, tags, upload settings | packaging changes; chapters after any re-time |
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

**The voice** (Chatterbox "voice D", about $1.40 for four takes a line, four one-take jobs on a rented T4 (R13); details `pipeline/voice/README.md`)
1. `python pipeline/voice/prep_lines.py content/<this folder>/script.md content/<this folder>/voice/lines.json`
2. Upload `lines.json` to the HF dataset `Greattests/cu-tts-test` under a new prefix and run `pipeline/voice/job_full.py`
   as an HF Job (env `VOICE_PREFIX=<prefix>`); download `<prefix>/wav.tar` and unpack.
3. `python pipeline/voice/assemble.py voice/lines.json <wav dir> <work dir>` -> copy `sentences.json` and `hook_durs.json`
   into `voice/`, upload `hook.wav` and `body.wav` to the media dataset (replace the old ones).
4. `python pipeline/qa/listen_check.py <work>/body.wav <body rows json>` (sentences that don't come back as written).

**A picture**
- Wrong background: change its prompt in `visuals/background_prompts.py` and run `python content/<this folder>/visuals/background_prompts.py NAME`
  (redraws it; no lettering anywhere, full-bleed frame). Look at it before using it.
- Card, stamp, chart or face: edit that paragraph's entry in `visuals/spec.py` (x/y are pixels on a 1920x1080 frame; keep cards
  clear of the headline strip at y 110-230 and the name card at bottom-left).

**Re-render**
1. `python pipeline/render/engine/render_video.py content/<this folder> /tmp/work --stills` and LOOK at the stills.
2. `python pipeline/qa/seam_stills.py /tmp/work` (gate 7b, ~9 min): hold map 0 HIGH; look at every seam sheet.
3. Copy `voice/hook_mix.wav` over `/tmp/work/voice/hook.wav` (the punches and effects), then
   `python pipeline/render/engine/render_video.py content/<this folder> /tmp/work --chunks` -> `master-1080p.mp4`,
   `upload-1080p.mp4` (under 400 MB), `phone-720p.mp4`, and `final_check.md`. A new version of an old video: seed the
   cache first (`chunks.py seed`, engine README) so only changed paragraphs are filmed (~80 min for all, minutes for a few).
4. `python pipeline/qa/listen_check.py` on hook and body, then `python pipeline/qa/qa_report.py audits/<date>_qa_report_<v>
   --final /tmp/work/final_check.json --listen hook.json@0 --listen body.json@<hook seconds>`: 0 CRITICAL, 0 HIGH.
5. Upload the files to the media dataset and update media.json. If timings changed: recompute chapter times (hook length
   + first sentence of each section; `/tmp/work/chapters.json` has them in seconds) in `metadata.json` and `UPLOAD.md`.

## Decisions for this video
- (date, who, what)

## Hook length: one number in three places
Choose N = the number of hook paragraphs (the pilot used 9). Set `HOOK_PARAGRAPHS = N` in `visuals/spec.py`, pass the
same N as the 4th argument to `pipeline/voice/assemble.py`, and give `visuals/hook_page.py` one scene per hook paragraph.
If these disagree, hook lines play over body pictures.
