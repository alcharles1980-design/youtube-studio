# Video: How Warren Buffett Turned Insurance Into $176 Billion (title A; title B: "The Real Engine Behind Warren Buffett's Fortune")

Channel pilot and benchmark (v6 final, 16:44, 16:9; channel/BENCHMARK.md). **Read status.md first** (what is done, what is open, checklist).

Everything needed to change and rebuild this video is in this folder or in `pipeline/`. Big media files are on Hugging Face
(private dataset `Greattests/youtube-studio-media`, folder `videos/2026-12-12-buffett-real-engine/`, listed in `media.json`).
Rules that apply to every video: `channel/QUALITY_STANDARD.md` first, then `channel/RULES.md` (R1-R13), `channel/STYLE.md`, the brand skill
`.claude/skills/capital-unwrapped-brand/`.

## Files
| Path | What it is | Edit it when |
|---|---|---|
| `status.md` | checklist and current state | after every change |
| `brief.md` | why this video, angle, budget | the angle changes |
| `script.md` | the script: `## section` headings, one paragraph per line as `[visual note] spoken words`, sources at the end | wording changes |
| `voice/lines.json` | the script split into sentences, with the exact spoken form (`say`) | rebuilt from script.md |
| `voice/sentences.json`, `voice/hook_durs.json` | timing of every sentence in the finished narration | rebuilt by the voice step (hook 9 paragraphs, 45.2 s) |
| `visuals/spec.py` | the picture plan for everything after the hook: one entry per script paragraph, one step per sentence (background, camera, cards, stamps, charts, Analyst face) | pictures or on-screen text change |
| `visuals/hook_page.py` | the hook's scenes, one per hook paragraph (the opening ~30-45 s) | the hook changes |
| `research/` | the research gate's notes: research.md, winners.csv, thumbnails.jpg, watchlist.json | never after the outline |
| `outline.md`, `packaging.md` | the story plan (before the script); title, thumbnail and description work | the story or packaging changes |
| `visuals/backgrounds/*.jpg` | the drawn backgrounds ; prompts and the maker in `visuals/background_prompts.py` | a picture is wrong |
| `thumbnail/make_thumbnail.py`, `make_thumbnail_b.py` | rebuild `thumbnail.png` (A) and `thumbnail-b.png` (B) | thumbnail words change |
| `metadata.json`, `UPLOAD.md` | title, description, chapters, tags, upload settings | packaging changes; chapters after any re-time |
| `thumbnail/thumbnail.png`, `thumbnail-b.png` | thumbnail A ("BUFFETT'S / MONEY MACHINE") and B ("BUFFETT'S / OTHER PEOPLE'S MONEY"), both remade 31 Dec 2026 from the film's drawings (`film_kit.py`); why: packaging.md section 6 | rebuilt by the scripts |
| `voice/hook_gaps.json`, `hook_punch.json`, `hook_sfx.json` | the hook's gaps, punches and effects | the hook's timing or effects change |
| `voice/hook_sentences.json`, `body_sentences.json`, `takes_v5.json` | per-part timings (listen-back input); the v5 take picks for lines 091-173 (v6's 8 re-voiced lines are not in it; the mastered audio is on Hugging Face) | rebuilt by the voice step |
| `drafts/opening_test2_superseded/` | an earlier opening-test timing set (superseded; history only) | never |
| `media.json` | where the 13 big files are on Hugging Face | after an upload |
| `audits/` | every review and check: scorecards, fact diffs, listen-backs, seam check, final check, QA report, the review pack's clip list | record of checks |
| `research/data/` | Berkshire's own filed yearly figures, pulled from SEC EDGAR on 14 Dec 2026 with `pipeline/facts/facts.py` (a worked example of a kept pull; the video itself was made before the tool existed) | pull again, never edit: `python3 pipeline/facts/facts.py check content/2026-12-12-buffett-real-engine` |
| `claims.yaml` | the claims ledger, **for the hook only**: a worked example of the format added on 13 Dec 2026 (on trial; the pilot was made before the ledger existed) | check it: `python3 pipeline/qa/contract_check.py content/2026-12-12-buffett-real-engine --stage script` |
| `drafts/` | earlier script drafts and beat lists | never (history) |

## How to change things (commands run from the repo root)

**A word or sentence in the script**
1. Edit `script.md`. Keep `[visual note] spoken text` on one line per paragraph. Adding or removing a sentence or paragraph
   changes the picture plan: update `visuals/spec.py` (one entry per paragraph after the hook, one step per sentence; the
   build stops with a clear message if the counts don't match).
2. `python pipeline/qa/ai_tells.py content/2026-12-12-buffett-real-engine/script.md` and
   `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check content/2026-12-12-buffett-real-engine/script.md`
3. Re-voice (next section), then re-render.

**The voice** (Chatterbox "voice D" at the R13 settings, four takes a line, ~$1.40; the full steps are `pipeline/voice/README.md`)
1. `python pipeline/voice/prep_lines.py content/2026-12-12-buffett-real-engine/script.md content/2026-12-12-buffett-real-engine/voice/lines.json`
2. `python pipeline/voice/launch_job.py <prefix> content/2026-12-12-buffett-real-engine/voice/lines.json` (dry run prints the cost), then `--go`;
   four jobs, one take each: `<prefix>`, `<prefix>s2000 --seeds 2000`, `<prefix>s3000 --seeds 3000`, `<prefix>s4000 --seeds 4000`.
   A new version re-voices only the changed lines in one job (`launch_job.py PREFIX changed.json --seeds 2000,3000,4000,5000`).
3. `python pipeline/voice/pick_takes.py content/2026-12-12-buffett-real-engine/voice/lines.json PICK_DIR TAKE_DIR1 TAKE_DIR2 TAKE_DIR3 TAKE_DIR4`
   (takes picked together), write `voice/hook_gaps.json`, then
   `python pipeline/voice/assemble.py content/2026-12-12-buffett-real-engine/voice/lines.json PICK_DIR/wav OUT N` (N = hook paragraphs) -> copy `sentences.json`,
   `hook_sentences.json`, `body_sentences.json`, `hook_durs.json` into `voice/`; upload `hook.wav`, `body.wav` to the media dataset.
4. `python pipeline/qa/listen_check.py OUT/hook.wav OUT/hook_sentences.json content/2026-12-12-buffett-real-engine/audits/<date>_listen_hook.md` and the same
   for body (each also writes a .json; 0 NUMBER? lines); then `voice/hook_punch.json` and
   `python pipeline/audio/sfx.py content/2026-12-12-buffett-real-engine/voice/hook_sfx.json OUT/hook.wav content/2026-12-12-buffett-real-engine/voice/hook_mix.wav` for the hook's punches and effects.

**A picture**
- Wrong background: change its prompt in `visuals/background_prompts.py` and run `python content/2026-12-12-buffett-real-engine/visuals/background_prompts.py NAME`
  (redraws it; no lettering anywhere, full-bleed frame). Look at it before using it.
- Card, stamp, chart or face: edit that paragraph's entry in `visuals/spec.py` (x/y are pixels on a 1920x1080 frame; keep cards
  clear of the headline strip at y 110-230 and the name card at bottom-left).

**Re-render**
1. `python pipeline/render/engine/render_video.py content/2026-12-12-buffett-real-engine /tmp/work --stills` and LOOK at the stills.
2. `python pipeline/qa/seam_stills.py /tmp/work` (gate 7b, ~9 min): hold map 0 HIGH; look at every seam sheet.
3. (No copying: the render picks the narration itself, `voice/hook_mix.wav` first.) Then
   `python pipeline/render/engine/render_video.py content/2026-12-12-buffett-real-engine /tmp/work --chunks` -> `master-1080p.mp4`,
   `upload-1080p.mp4` (under 400 MB), `phone-720p.mp4`, and `final_check.md`. A new version of an old video: seed the
   cache first (`chunks.py seed`, engine README) so only changed paragraphs are filmed (~80 min for all, minutes for a few).
4. Copy `/tmp/work/final_check.md` and `.json` into `audits/<date>_final_check_<v>.*`; then
   `python pipeline/qa/qa_report.py content/2026-12-12-buffett-real-engine/audits/<date>_qa_report_<v> --final /tmp/work/final_check.json
   --listen content/2026-12-12-buffett-real-engine/audits/<date>_listen_hook.json@0 --listen content/2026-12-12-buffett-real-engine/audits/<date>_listen_body.json@<hook seconds>`:
   0 CRITICAL, 0 HIGH; answer every MEDIUM in status.md.
5. Upload the files to the media dataset and update media.json. If timings changed: recompute chapter times (hook length
   + first sentence of each section; `/tmp/work/chapters.json` has them in seconds) in `metadata.json` and `UPLOAD.md`.

## Decisions for this video
- Voice D (Albert, 12 Dec 2026); years spoken "nineteen eighty-six" / "twenty twenty-five". R13 settings and four takes from v5.
- Hook opens on $176 billion (rule R2); the question lands at 0:42, an exception Albert accepted for this video only (13 Dec 2026, 02:42 ET).
- Research lines say "no magic: a simple style... powered by that pile of money" (fair to the paper).
- Title A "How Warren Buffett Turned Insurance Into $176 Billion", title B "The Real Engine Behind Warren Buffett's Fortune" (Albert, 13 Dec 2026).
- Thumbnails (Albert, 13 Dec 2026): his name on both; A "BUFFETT'S SECRET / $176 BILLION" paired with title B; B drawn caricature
  "BUFFETT'S / OTHER PEOPLE'S MONEY" paired with title A. (Was, 12 Dec: "IT WASN'T LUCK... THIS WAS THE REAL ENGINE".)
- v6 is the benchmark (Albert, 13 Dec 2026, "really good"). A fresh fact review of draft 7 failed on three word claims; Albert kept v6 as is (13 Dec 2026, no v7).
- The local voice/hook.wav and body.wav (git-ignored) are older copies; use the Hugging Face ones. The Hugging Face voice/hook.wav
  already has the punches and effects mixed in, so for this video it plays the part of hook_mix.wav (the render finds it through media.json).

## Hook length
N = 9 hook paragraphs: `HOOK_PARAGRAPHS = 9` in visuals/spec.py, 9 scenes in visuals/hook_page.py, 9 as assemble.py's 4th argument.
