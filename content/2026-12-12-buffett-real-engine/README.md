# Video: How Warren Buffett Turned Insurance Into $176 Billion (title A; title B: "The Real Engine Behind Warren Buffett's Fortune")

Channel pilot for Capital Unwrapped. 15:40, 16:9. **Read status.md first** (what is done, what is open, checklist).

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
| `voice/sentences.json`, `voice/hook_durs.json` | timing of every sentence in the finished narration | rebuilt by the voice step |
| `visuals/spec.py` | the picture plan for everything after the hook: one entry per script paragraph, one step per sentence (background, camera, cards, stamps, charts, Analyst face) | pictures or on-screen text change |
| `visuals/hook_page.py` | the hook's 9 hand-made scenes (first ~36 s) | the hook changes |
| `visuals/backgrounds/*.jpg` | the 48 drawn backgrounds; prompts in `visuals/background_prompts.py` | a picture is wrong |
| `thumbnail/make_thumbnail.py` | rebuilds `thumbnail/thumbnail.png` | thumbnail words change |
| `metadata.json`, `UPLOAD.md` | title, description, chapters, tags, upload settings | packaging changes; chapters after any re-time |
| `audits/` | AI-sound audit, voice/script audit, listen-back reports | record of checks |
| `drafts/` | earlier script drafts and beat lists | never (history) |

## How to change things (commands run from the repo root)

**A word or sentence in the script**
1. Edit `script.md`. Keep `[visual note] spoken text` on one line per paragraph. Adding or removing a sentence or paragraph
   changes the picture plan: update `visuals/spec.py` (one entry per paragraph after the hook, one step per sentence; the
   build stops with a clear message if the counts don't match).
2. `python pipeline/qa/ai_tells.py content/2026-12-12-buffett-real-engine/script.md` and
   `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check content/2026-12-12-buffett-real-engine/script.md`
3. Re-voice (next section), then re-render.

**The voice** (Chatterbox "voice D", ~$0.20 on a rented T4; details `pipeline/voice/README.md`)
1. `python pipeline/voice/prep_lines.py content/2026-12-12-buffett-real-engine/script.md content/2026-12-12-buffett-real-engine/voice/lines.json`
2. Upload `lines.json` to the HF dataset `Greattests/cu-tts-test` under a new prefix and run `pipeline/voice/job_full.py`
   as an HF Job (env `VOICE_PREFIX=<prefix>`); download `<prefix>/wav.tar` and unpack.
3. `python pipeline/voice/assemble.py voice/lines.json <wav dir> <work dir>` -> copy `sentences.json` and `hook_durs.json`
   into `voice/`, upload `hook.wav` and `body.wav` to the media dataset (replace the old ones).
4. `python pipeline/qa/listen_check.py <work>/body.wav <body rows json>` (sentences that don't come back as written).

**A picture**
- Wrong background: regenerate it with `python pipeline/cf_image.py klein4 out.png "<style + scene>" --ref visuals/backgrounds/omaha_street.jpg`
  (prompt style in `visuals/background_prompts.py`; no lettering anywhere, full-bleed frame), save over `visuals/backgrounds/<name>.jpg`.
- Card, stamp, chart or face: edit that paragraph's entry in `visuals/spec.py` (x/y are pixels on a 1920x1080 frame; keep cards
  clear of the headline strip at y 110-230 and the name card at bottom-left).

**Re-render**
1. `python pipeline/render/engine/render_video.py content/2026-12-12-buffett-real-engine /tmp/work --stills` and LOOK at the stills.
2. `python pipeline/render/engine/render_video.py content/2026-12-12-buffett-real-engine /tmp/work` (~80 min on 2 CPUs) ->
   `master-1080p.mp4`, `upload-1080p.mp4` (under 400 MB), `phone-720p.mp4`. Upload them to the media dataset, update media.json.
3. If timings changed: recompute chapter times (hook length + first sentence of each section in `voice/sentences.json`) in
   `metadata.json` and `UPLOAD.md`.

## Decisions for this video
- Voice D (Albert, 12 Dec 2026); years spoken "nineteen eighty-six" / "twenty twenty-five".
- Thumbnail wording "IT WASN'T LUCK... THIS WAS THE REAL ENGINE" (Albert, 12 Dec 2026).
- Hook opens on $176 billion (rule R2); research lines say "no magic: a simple style... powered by that pile of money" (fair to the paper).
