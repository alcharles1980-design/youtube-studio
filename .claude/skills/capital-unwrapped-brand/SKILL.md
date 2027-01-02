---
name: capital-unwrapped-brand
description: The Capital Unwrapped channel identity (The Analyst character and 15 faces, Fenrir voice, colours, label logo, thumbnail template, banner, icon) with scripts to make each; also a reusable pattern for building another channel or project brand the same way.
version: 1.14.1
last_verified: 2026-12-13
---
> **Capital Unwrapped (local change, 14 Dec 2026, Albert):** before using this skill for the channel, read `channel/AGENT_STANDARDS.md`; our rules (`channel/RULES.md`), flaw list and benchmark win over anything this skill says.


# Capital Unwrapped brand (locked 12 Dec 2026) and how to reuse the pattern

Use this skill for anything that must look or sound like Capital Unwrapped: a thumbnail, a narration, a face
for a scene, the banner, icon, logo, or brand checks. Also use it as the template when Albert wants a brand kit
for another channel or project (section 5). Repo: `alcharles1980-design/youtube-studio` (the scripts here are the
canonical copies; `channel/brand/brand.py` and `channel/character/analyst.py` in the repo are wrappers around them).

## 0. The minimum quality standard (Albert, 13 Dec 2026): read before ANY content work
Everything learned on the pilot is the minimum standard for every video and every piece of content: Shorts,
thumbnails, titles, descriptions, posts. Read **`channel/QUALITY_STANDARD.md`** in the repo first. It gives the 11
non-negotiables and the gates in order: research, **story outline** (content/_template/outline.md), script, own pass,
**script cold review** (scorecard 85+ with facts PASS; `pipeline/qa/fact_diff.py` after every rewrite), lines, pictures,
**pictures cold review**, R13 voice (four takes picked together), **opening test for Albert**, full render, package,
store, watch-through. Rules are R1-R13 (`channel/RULES.md`); known flaws with real examples are in
`channel/SCRIPT_FLAWS.md`; each video's `status.md` is its checklist, with a date against every box. Never skip or
reorder a gate. After any script change, redo the own pass and both cold reviews. A change to the process itself
(new rule, checker, prompt, voice setting, tool) needs a blind before-and-after test (`pipeline/qa/benchmark_prompt.md`)
and Albert's yes; outside skill packs are read for ideas only, never installed without a security read and his yes. Every new flaw Albert or a reviewer
finds goes into SCRIPT_FLAWS (and RULES or the checklists if needed) in the same session.

(Correction, 15 Dec 2026: the list of gates above puts the opening test after the voice. The order is `channel/AGENT_STANDARDS.md` section 2a, the one source: the opening test comes straight after the script cold review, before lines, pictures and voice. [stage-order: 4 > 4b > 5 > 6 > 7 > 9])

**The benchmark (Albert, 13 Dec 2026): the Buffett pilot v6** for numbers; SpaceX v6 for story and quotes (29 Dec 2026). `channel/BENCHMARK.md` gives its numbers (17.5 visual
changes a minute, 0 holds into a chapter, 0 number misreads, -16 LUFS, QA report 0 CRITICAL / 0 HIGH...) and where it
is still not the ceiling (scorecard 80, hook question at 37 s). A new video's **first cut** must meet or beat it.
`channel/FIRST_CUT.md` is the playbook for passing every gate first time: bridge lines and last-line pictures planned in
the outline, KNOWN-WRONG empty, scorecard 85+ in round 1, `frac` steps on every chapter's last line and first cards, and
**gate 7b `pipeline/qa/seam_stills.py WORK` before the render** (the page filmed at 5 fps and measured like the file: 0
holds into a chapter; seam sheets at every break looked at). `channel/PILOT_LESSONS.md` lists all 58 mistakes from v1 to
v6 with the guard that now stops each; a new mistake gets a row there and in SCRIPT_FLAWS the same day.

## 1. The locked identity

| Item | Value |
|---|---|
| Channel | Capital Unwrapped, @CapitalUnwrapped, capitalunwrapped.com. Pillars (13 Dec 2026, `channel/CONTENT_GUIDE.md`): company stories, founders and investors, money disasters; markets explained and economy news as small extras. Long videos 11-17 min, 2-3 a week, plus Shorts (on hold). |
| Colours | Newsprint #F7F5F0 (background), Ink #121212 (text, outlines), Press red #C8322A (accent), Highlighter #FFD23F (key words), Chart blue #2F6FB3 (secondary), white #FFFFFF |
| Fonts | Anton (logo, thumbnail words, on-screen headlines, all caps); Inter (body, labels) |
| Logo | Label block: "CAPITAL" white on an ink bar, "UNWRAPPED" white and letter-spaced on a press-red bar, both Anton |
| Icon | Ink square/circle, "C" white and "U" press red, Anton (800 x 800) |
| Banner | Newsprint, full-width red band, logo left, "HOW MONEY REALLY WORKS" white caps on the band, the Analyst (thinking) right; all inside the 1546 x 423 safe area of 2560 x 1440 |
| Thumbnail (until 30 Dec 2026; now `channel/PACKAGING.md` section 2) | Layout 6, highlighter bar: white page, short lead line in Anton caps, key words large on a yellow bar, one Analyst face on the right, small label logo bottom-left. 1280 x 720. Lead ~3 words, key ~2-3 words |
| Character | **The Analyst, D1**: black curly hair, round glasses, red crew-neck sweater (#C8322A), white collar, no tie, skin #F0D2B4, ink outlines, flat colour, no shading |
| Faces (numbered) | 01 calm, 02 excited, 03 laughing, 04 wink, 05 smug, 06 money eyes, 07 thinking, 08 confused, 09 skeptical, 10 bored, 11 worried, 12 sad, 13 shocked, 14 terrified, 15 angry |
| Voice | **Chatterbox "voice D"** (from 12 Dec 2026, Albert): Chatterbox (MIT) conditioned on our own Kokoro am_fenrir clip, exaggeration 0.65, cfg 0.35 (was 0.45 / 0.4; the punchy-but-flowing rule in `channel/RULES.md`), four takes a line picked by pick_takes.py, run on a rented T4 (~$1.40 a video, four one-take jobs); repo `pipeline/voice/`. Fallback: Kokoro v1.0, voice **am_fenrir**, speed **0.9** (free, open source, CPU). ElevenLabs was priced (~$3-4 a long video, Pro $99/month at 2-3 a week) and not chosen |

Rules: the Analyst reacts, he never gives advice or says buy or sell; never draw him to look like a real person or
another channel's mascot; real people are drawn simply in our ink style and labelled, never shown in photos (R6;
on thumbnails: `channel/PACKAGING.md` section 2); every number on screen is sourced or labelled
"example"; no investment advice anywhere.

## 2. Make things (scripts in `scripts/`)

Setup once: `pip install --break-system-packages playwright kokoro-onnx soundfile && python -m playwright install chromium`;
ffmpeg must exist. Fonts load from Google Fonts at render time (network needed).

- **Video thumbnails since 30 Dec 2026: the film's own realistic look, `channel/PACKAGING.md` section 2.** The two makers below draw the old look and are history for videos.
- Old look, thumbnail A (layout 6): `python scripts/brand.py thumb "THE TRUTH ABOUT" "INDEX FUNDS" 7 out.png` (face number 1-15).
  Old look, thumbnail B (drawn scene, a caricature of the real person, never a photo): `pipeline/thumbnail/thumb_b.py` in the repo.
  Every video gets both for YouTube's A/B test; the whole packaging process is `channel/PACKAGING.md`.
  Look at the PNG before sending: long key words wrap to two lines and shrink; keep them short.
- Whole kit (icon-800, banner-2560x1440, watermark-150, three logo files): `python scripts/brand.py kit OUTDIR`.
- Faces as SVGs (600 px): `python scripts/analyst.py OUTDIR`. In Python: `from analyst import analyst, LOCKED, FACES;
  analyst('shocked', s=400, **LOCKED)` returns an SVG string to drop into any HTML scene or chart.
- Narration: `python scripts/voice.py script.txt out.mp3` (am_fenrir, 0.9). The plain `kokoro` package fails on
  Python 3.13 (spacy build); use kokoro-onnx as the script does. Model files (~350 MB) download once from GitHub.
- **Say it like a narrator** (`scripts/say.py`, built into voice.py; call `normalize(text)` yourself if you synthesize
  with Kokoro directly): years "nineteen eighty-six" / "two thousand eight" / "twenty twenty-five" (Albert, 12 Dec
  2026), decades "nineteen sixties", 0.79 "point seven nine", and the pronunciation list PRON (AAA, AQR, Ajit, GEICO's,
  Byrne...). Add any new name to PRON, never respell it in a script.
- **Before every voicing: review the script (rules R10, R11).** Follow `channel/SCRIPT_FLAWS.md`, "How to review a
  script", steps 1-7: outline reviewed first; `python pipeline/qa/ai_tells.py script.md` (R10 FRAGMENTS, FILLER,
  CHANNEL-CONTEXT, TIME RUNS BACKWARDS and KNOWN-WRONG must be empty); every number, date, name and quote beside a
  Sources line that names the document, date and figure or words; `pipeline/qa/fact_diff.py` after every rewrite;
  a fresh-agent scorecard review (`pipeline/qa/cold_review_prompt.md`) to 85+ with facts PASS, at most 3 rounds.
  A rewrite that fixes one finding can bring back an old flaw (N16): re-read SCRIPT_FLAWS' Wrong examples, and add the
  wrong wording of every new flaw to `pipeline/qa/known_wrong.tsv`. Reviewers can be wrong: re-check the source before
  changing a fact. After edits, rebuild voice/lines.json and check the on-screen words (spec.py, hook_page.py).
- **Where the listen-back runs (30 Dec 2026):** the main chat runs `python3 pipeline/cloud_checks.py listen content/<folder>` on the pushed commit, never this machine (a local run holds the heavy lock the film needs); `listen_check.py` below means its reports in `audits/`.
- **Voice it punchy but flowing (rule R13, from 13 Dec 2026).** Chatterbox at exaggeration 0.65, cfg 0.35, four takes
  of every line; `pipeline/voice/pick_takes.py` picks the takes together (Whisper accuracy incl. numbers, small pitch
  jumps between lines, statements ending falling); hook gaps by meaning (`voice/hook_gaps.json`: ~0.18 s when the
  next line continues, 0.30-0.45 s at a turn); speed-up 4% at most. Then `listen_check.py` (no NUMBER? lines). The
  hook gets key-word punches (`voice/hook_punch.json`, read by hook_page.py) and sparse code-made effects
  (`pipeline/audio/sfx.py`). Make a 45-second test of the opening for Albert before the full render (`render_video.py VIDEO WORK --opening`; a new
  video's hook starts from `content/_template/visuals/hook_page.py`, scene types listed in its header). Launch the
  voice with `pipeline/voice/launch_job.py PREFIX voice/lines.json` (dry run prints the cost; `--go` runs it; four jobs, one take each, each on its own prefix: plain, s2000, s3000, s4000; ~$1.40 in all). Steps: `pipeline/voice/README.md`.
  R13 -> no sound effects for now: `sfx.py` gets a file holding `[]` (Albert, 1 Jan 2027); an opening he approved is never re-mixed
- **Listen like a viewer (Albert's v5 notes, 13 Dec 2026):** `listen_check.py` now also flags UNCLEAR? words (a slurred
  word can still transcribe right), RUSHED END? and ENDS RISING/FLAT?; listen to every flag and swap the take.
  `pick_takes.py` now avoids takes with an unclear word or a squeezed last word. Every chapter opens with a bridge line;
  check the seam sheets at each chapter break (`seam_stills.py`: a clean cut, the chapter title alone, no hold into
  the cut). Read every list aloud; one name per company in a sentence; give actions to who does them (SCRIPT_FLAWS
  F26, M15-M19, V11-V12, P20-P21).
- **Before the render (gate 7b):** `python pipeline/qa/seam_stills.py WORK` after `render_video.py VIDEO WORK --stills`
  (~9 min): hold map 0 HIGH, MEDIUMs answered, every seam sheet looked at. On v5 it found both chapter holds before render.
- **After every render (gates 10b-10d, 13 Dec 2026):** render with `render_video.py VIDEO WORK --chunks` (a new version
  re-films only changed paragraphs; seed the cache from the last render with `chunks.py seed`). The render ends with
  `final_check.py` on the master (held picture into a chapter = HIGH; frozen picture, black, dead air, loudness, sync).
  Then `qa_report.py` (file check + listen-back -> one report in `audits/`). `gemini_review.py` is on trial only: on
  v5 it missed Albert's notes and invented three slips, so it is not a gate.
  No open CRITICAL or HIGH before Albert watches; the report goes with the video.
- **New topic, cold start:** copy `content/_template/` (its README lists what to copy from the pilot and the one hook
  number N to set in three places). Before video 2, check `projects/youtube-studio/ROADMAP.md` "Before video 2":
  the render engine's pilot-only scene kinds would put Buffett text on screen, and Shorts are blocked until a 9:16
  tool exists. Tell Albert about any gap rather than improvising around it.
- **After every script change, before every render: check the pictures (rule R12).** Make sure every caption, card,
  chart label and source line still matches its sentence. Render check stills of every scene with estimated timings
  (steps in `channel/SCRIPT_FLAWS.md`, "How to review the pictures"). Look at them against section E, then have a
  fresh-context reviewer agent review them with `pipeline/qa/visual_review_prompt.md`. Every person the narration
  names is drawn and labelled beside the right figure, in the right era and at the right age. AI backgrounds often
  come with a drawn border: crop it before saving.
- **Before every render:** `python scripts/say.py --check script.md` (read-back list of every number, year,
  abbreviation and name) and, after voicing, the repo's `pipeline/qa/listen_check.py voice.wav sentences.json`
  (Whisper listen-back; flags sentences that don't come back as written).

## Gotchas
- Scripts drift into headline fragments and stacked statements that sound robotic when voiced. A writer re-reading
  their own script misses meaning slips (the wrong "it", a claim that contradicts an earlier line); a cold reviewer
  caught 12 of these in the pilot. Never skip R11. For the voice (R13): best-take-per-line picking sounded like pasted readings, one fixed
  tiny gap made lines run together, and a 7% speed-up sounded rushed; pick takes together and space by meaning.
  The same holds for pictures (R12): a cold visual review of the pilot found the wrong man
  labelled as Buffett, and pie charts stating different numbers from the voice.
- `pip install kokoro` fails on Python 3.13 (spacy build): use kokoro-onnx (scripts/voice.py does).
- Kokoro at speed 1.0 reads fast (~220 words a minute); the channel uses 0.9, which with sentence pauses comes to
  about 150 words a minute: a 2,400-word script is about 16 minutes.
- Kokoro reads any 4-digit number as a plain number ("1986" -> "nineteen hundred eighty-six") and drops the 's in
  "GEICO's": always voice through say.normalize.
- Anton comes from Google Fonts at render time; with no network the PNGs fall back to a system font: check the output.
- Curly hair hides eyebrows if the curls sit low; the locked curl positions keep brows visible. Don't move them.
- A canvas page can be edited by Albert in the browser: re-read a canvas file before republishing it.

## 3. Where everything lives

- Video rules R1-R13 (pace every 2-4 s, hook by 0:10/0:30, dated sourced numbers, mechanism, both sides, people
  named and drawn, nothing copied, R10 natural speech, R11 script cold review, R12 picture check and cold review, R13 punchy but flowing): `channel/RULES.md`. Read it before any
  script, beat list or edit. Known flaws to check for: `channel/SCRIPT_FLAWS.md`.
- Repo docs: `channel/CHANNEL.md` (bible), `channel/STYLE.md` (look and voice), `channel/STRUCTURE.md` and
  `channel/blueprints/` (video structure per category), `channel/CHECKLIST.md`, `channel/POLICY.md`,
  `memory/DECISIONS.md` (every pick, dated), `projects/youtube-studio/STATE.md` (current state and next step).
- Files: `channel/brand/kit/` (upload-ready PNGs), `channel/character/faces/` (15 SVGs), `research/voice-test/`.
- Claude docs: study and research https://claude.ai/artifact/AAjTiBRz7xBHWovSEMACUU ; video blueprints
  https://claude.ai/artifact/BANREX79E34ZSUUeqami4U ; design options (picks marked)
  https://claude.ai/artifact/3xXX3sYsouAYKY4waFFpw8 ; character sheet https://claude.ai/artifact/Mb9686tg2esPYAdgE9cL8M

## 4. Continuing in a new chat

1. Attach the repo (`add_repo` alcharles1980-design/youtube-studio, push), clone, read `AGENTS.md`, then
   `channel/QUALITY_STANDARD.md`, `channel/BENCHMARK.md`, `channel/FIRST_CUT.md` and `channel/PILOT_LESSONS.md`
   (before any content work), then `projects/youtube-studio/STATE.md` ("Next step") and the newest file in `sessions/active/`.
   No repo access? Ask Albert for `HANDOFF_BUNDLE.md` (`bash scripts/handoff.sh youtube-studio`).
2. Start every reply with `Objective: ... | Task: ...`. Work on a branch; in this repo Claude merges its own PRs.
3. Never paste or commit keys; keys belong in Supabase `app_config`. Spend over $3 a run needs Albert's yes ($1 until 19 Dec 2026).
4. Record each new decision in `memory/DECISIONS.md` and STATE.md; change the identity only when Albert asks,
   then update this skill's table and scripts in the same PR.

## 5. Reusing the pattern for another channel or project

The order that worked (11-12 Dec 2026), each step a pick by the owner from options shown side by side on a design canvas:
1. Niche and format from data (top channels by revenue, demand vs pay) before any design.
2. Name: many candidates, checked for handle, .com and same-name channels.
3. Look directions (3), then a style survey of the top channels, then the pick.
4. Character: 3 concepts -> 6 versions -> 8 variations of the pick -> 15 numbered faces -> locked sheet.
5. Thumbnail lettering and layouts, logo lockups, icon, banner with taglines.
6. Voice: one script in several free voices, cost check of a paid voice, pick voice then speed.
7. Build the kit with code (so thumbnails are one command), save to the repo, then lock it in a skill like this.
To start one: copy `scripts/`, change the colours, fonts and `analyst()` drawing (or write a new character
function with the same `(expr, s, **look)` signature), and keep the numbered-face list.

## Chart and number designs on screen (added 29 Dec 2026)
Use the ready-made v6 designs, filled from claims rows, never typed figures: in a scene film write `graphic: {design: number, id: c51, label: Sales, on: ...}` on the picture in `content/<folder>/visuals/SCENES.yaml`; the builder and every scene check fill it from the row (`pipeline/render/graphics/graphics.py` (number, compare, share, timeline, ranked, flow, quote; `places:` only rounds). Picture versions and picking: the art-director card.
