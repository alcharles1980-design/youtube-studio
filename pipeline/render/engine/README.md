# Render engine (long videos)

One command renders a video folder: `python pipeline/render/engine/render_video.py content/<video> /tmp/work [--stills | --chunks]`.
It ends by running the final-file check (`pipeline/qa/final_check.py`) on the master: read `/tmp/work/final_check.md`.
No fixed paths: everything comes from the video folder (see `content/_template/README.md`).

| File | Job |
|---|---|
| `render_video.py` | the whole run: hook page, body page, check stills (`--stills`), film, join, add narration, final encodes |
| `build.py` | body page from `visuals/spec.py` + `voice/sentences.json` (one beat per sentence, a second change inside sentences over 4.6 s) |
| `page_tmpl.html` | the scene library: backgrounds with camera moves, cards, stamps, headline strip, quotes, name cards, Analyst faces, bars, pies, timeline, float chart, chapter band, end card |
| `shoot.py` | films any page that defines `render(t)` and `TOTAL` at 30 fps (`--part i n` to split, `--stills` for checks) |
| `chunks.py` | partial re-render (`--chunks`): the body filmed one paragraph at a time; a paragraph is reused from `WORK/chunks/` when everything its frames draw is unchanged (times relative to its start), the files they load and the page's code. What goes into the key: "Partial re-render" below |
| `paths.py` | repo-relative paths; upscales backgrounds to 2112 px and makes the paper-grain texture |

Each video keeps its own hook as `visuals/hook_page.py` (hand-made scenes), filmed by the same `shoot.py`.
Spec reference (overlay kinds): `kin` headline strip · `card` kick/big/x/y · `stamp` t/c/x/y/r/big · `quote` q/s · `name` n/r ·
`face` f · `src` source line · `note` · `bars` title/items · `pie` pct/a/b/title · `chap` n/t · `tag` · `split2` · `blocks` ·
`jar` · `formula` · `float` · `timeline` · `years` · `scale` · `ruler`/`rulerv` · `paper` · `endcard`. Paragraph keys: `bg`
(background name or 'paper'), `cam` (zoom from, zoom to, focus x, focus y), `rain`, `drip`, `chapter` (n, title).
Verified 12 Dec 2026: rebuilt the Buffett pilot's pages byte-for-byte (beats, paragraphs, hook) from its folder.

**Partial re-render (13 Dec 2026).** For a new version of a video: `python pipeline/render/engine/chunks.py seed content/<video>
OLD_WORK OLD_BODY.mp4 NEW_WORK/chunks` once (OLD_BODY = the old part0 + part1 joined with `-c copy`; about 25 minutes on 2 CPUs),
then `render_video.py content/<video> NEW_WORK --chunks`; `chunks.py plan content/<video> NEW_WORK` (after `--stills` has built
the page) says which paragraphs will be filmed. Checked on v5: all 70 paragraphs cut from the v5 body plus one paragraph
filmed fresh, joined, give the same 28,452 frames as the full render (PSNR 44.7 dB average, 40.8 dB worst frame: visually the
same). The cut seeks half a frame early (at exactly a/30 s the cut started one frame late). The paper grain moves with the
video clock, so a reused paragraph's grain differs from a fresh one's: not visible. Any change to `page_tmpl.html` re-films
everything.

**What a part's key holds (30 Dec 2026, P113; `chunks.chunk_plan`).** Scene pages (`page2.html`): every picture and element
drawn in the part's frames, the picture before its first one while the transition runs (framing, shift, screen text, start),
the start of the picture after each (it sets the camera's speed) and each picture's number mod 4 (`paint()` takes the zoom
and drift direction from it, so ONE ADDED OR REMOVED PICTURE RE-FILMS EVERY LATER PART). `page_tmpl.html` pages: the part's
own entry and beats, and of the paragraph before: its length and its last documentary picture's framing (the whole scene at a
chapter start). Both: the bytes of the pictures and of files the page code names, noise, fonts, `shoot.py`, Playwright,
Chromium, encoder, draft mode. A scene page is read this way only while its draw rule (from `const ALLI=` to `</script>`)
is one listed in `chunks.SCENE_DRAW`; after editing that section, teach `scene_drawn()` anything new it reads and add the
hash (`tests/test_chunks_key.py` says so). Any other page is keyed whole: every change re-films all of it. The first render
after this change films every part once (new key version).

**Scene kinds that draw words or numbers take them from the spec (13 Dec 2026)**; `build.py` stops and lists any missing field.
A later step of the same kind may leave them out (carried forward). Fields:
- `timeline`: title, items [[year, label], ...] (up to 6)
- `float`: title, items [[label, value, value text, delay s], ...], max, src; optional note (under the first bar); last bar red
- `ruler`: label, lo, hi, mid, good, bad; then `rulerv`: v (reads the ruler's fields)
- `years`: n, good, label
- `formula`: src, a, b
- `paper`: journal, title, authors
- `endcard`: next; optional f (the Analyst's face)
The only fixed words left in `page_tmpl.html` are the end card's 'NEXT VIDEO' and 'Educational only. Not investment advice.'
The starter `content/_template/visuals/spec.py` shows every kind.

- 19 Dec 2026 (pictures review round 7, finding 2): a `note` whose text is empty or only spaces draws nothing, but it still replaces the earlier note, so `note(' ', big=False)` clears a note without leaving an empty white chip. The template changed, so every chunk key changed (re-run the pre-film). Test: `tests/test_page_tmpl_blank_note.py`.

- 19 Dec 2026 (render-engineer): disk preflight. `render_video.py` (before the lock) and `pictures_pack.py` refuse to start under 6 GB free and list the largest folders in WORK/ and /tmp (`diskcheck.py`; also `python3 pipeline/render/engine/diskcheck.py WORK`). The SpaceX render died at 15:19 with the disk full. Nothing is deleted by it.

- 20 Dec 2026 (render-engineer, R18 trial, script paragraphs 45-53): **unique moving pictures and new layouts.** `page_tmpl.html` has a new background mode `bgm` (spec `{'k':'bgm','img','mv':'lr|rl|up|dn|zm|zo','fx':'dust|sweep'}`; a picture that replaces the background from its beat on, cross-faded; with a depth map (`pipeline/imagery/depth_motion.py`) it is cut into far / middle / near layers that slide at different speeds = parallax; `fx` adds moving dust or a light sweep) and `clear` (removes every overlay except the picture). New layout overlays: `chart2` (bars or pie on a panel), `tl` (timeline), `docz` (document that zooms to one phrase; lines are grey bars, no invented text), `split` (two pictures, a figure each), `wall` (photo wall of 6), `map` (illustrated map, pins, route). Every text box of these is `data-fit`: `fitAll()` shrinks its font until it sits in its own box, and `text_fit.py` measures the built page. An entry marked `v4=True` in `spec.py` is read by `imagery_plan.v4_entry` (pictures, motion, layout per sentence). `build.py` prepares only the pictures a page names (`paths.prep_backgrounds(only=)`; archive pictures from `visuals/archive/` too). The page preloads the new pictures; `shoot.py` waits for them. Tools: `pipeline/imagery/` (`archive_pull.py`, `gpu_images.py`, `depth_motion.py`), `pipeline/render/cloud_render.py`. Existing modes are unchanged except: the card gap under its kicker (36 px), the tag's smaller tilt and gap, and src / note hidden during a chapter band's first 3 s.
- 29 Dec 2026: **ready-made graphics** (`pipeline/render/graphics/`): the v6 designs (number, two bars, ring share, timeline, ranked list, flow of money, quote card), each filled from a `claims.yaml` row id: `python3 pipeline/render/graphics/graphics.py check|build content/<folder> visuals/graphics_ledger.yaml`. `graphics.js` holds the v6 drawing functions unchanged; `graphics.json` holds the overlay dicts (`k`, `box`, ...) that go into a scene builder's beats (add `t0`/`t1`). In a scene film (30 Dec 2026): a picture's `graphic: {design: ..., id: ...}` in `content/<folder>/visuals/SCENES.yaml` is filled from the rows by `graphics.expand`, which `scene_check.load_scenes` (so every scene check) and the scene builder (`pipeline/render/scene/build_scenes.py`) both call; a refused row fails the scene check and names the picture.

- 30 Dec 2026: **the scene film builder is shared** (`pipeline/render/scene/`); a new video copies no code. In order: `python3 pipeline/render/scene/new_video.py content/<folder> --hook-paragraphs N --prefix ab --hook-title "..."` (settings `content/<folder>/visuals/scene.yaml` and stubs); write `visuals/parts/*.yaml`; `join_scenes.py content/<folder>`; after the voice `build_page.py content/<folder> WORK/<name>`, then `holds.py content/<folder> WORK/<name>`, `chapters.py content/<folder>`, `push_voice.py content/<folder>` (same folder for all). The video keeps its own `content/<folder>/visuals/v5/graphics.yaml`. A change to the shared page or builder makes every such video's screen reviews stale. A document graphic is measured in a browser at build (too long: the build stops). The shared map covers only the Pacific and the Americas; a film with a place elsewhere keeps its own `content/<folder>/visuals/v5/worldmap.json`. SpaceX and Anthropic still film from their own copies.
