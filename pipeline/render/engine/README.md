# Render engine (long videos)

One command renders a video folder: `python pipeline/render/engine/render_video.py content/<video> /tmp/work [--stills]`.
No fixed paths: everything comes from the video folder (see `content/_template/README.md`).

| File | Job |
|---|---|
| `render_video.py` | the whole run: hook page, body page, check stills (`--stills`), film, join, add narration, final encodes |
| `build.py` | body page from `visuals/spec.py` + `voice/sentences.json` (one beat per sentence, a second change inside sentences over 4.6 s) |
| `page_tmpl.html` | the scene library: backgrounds with camera moves, cards, stamps, headline strip, quotes, name cards, Analyst faces, bars, pies, timeline, float chart, chapter band, end card |
| `shoot.py` | films any page that defines `render(t)` and `TOTAL` at 30 fps (`--part i n` to split, `--stills` for checks) |
| `paths.py` | repo-relative paths; upscales backgrounds to 2112 px and makes the paper-grain texture |

Each video keeps its own hook as `visuals/hook_page.py` (hand-made scenes), filmed by the same `shoot.py`.
Spec reference (overlay kinds): `kin` headline strip · `card` kick/big/x/y · `stamp` t/c/x/y/r/big · `quote` q/s · `name` n/r ·
`face` f · `src` source line · `note` · `bars` title/items · `pie` pct/a/b/title · `chap` n/t · `tag` · `split2` · `blocks` ·
`jar` · `formula` · `float` · `timeline` · `years` · `scale` · `ruler`/`rulerv` · `paper` · `endcard`. Paragraph keys: `bg`
(background name or 'paper'), `cam` (zoom from, zoom to, focus x, focus y), `rain`, `drip`, `chapter` (n, title).
Verified 12 Dec 2026: rebuilt the Buffett pilot's pages byte-for-byte (beats, paragraphs, hook) from its folder.

**PILOT-ONLY scene kinds (13 Dec 2026, cold-start test): their words and numbers are written into `page_tmpl.html`, not
taken from the spec, so on another topic they would put Buffett text on screen.** Do not use `timeline`, `float`,
`ruler`/`rulerv`, `years`, `formula`, `paper` (the paper card) or `endcard` on another video until they read their
text, data and sources from the spec (open item in projects/youtube-studio/ROADMAP.md, "Before video 2"). Every other
kind takes all its text from the spec.
