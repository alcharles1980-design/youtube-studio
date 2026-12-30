# Scene plan in parts (lead art-director, 30 Dec 2026)

`NN_name.yaml`, one a chapter. Join: `python3 content/2026-12-30-anthropic/visuals/join_scenes.py` -> `../SCENES.yaml`, `../image_notes.yaml`, `../shots.json` (generated; never edit). Read `../STYLE_SHEET.md` first.

- 00 to 02 are written in full (`scenes:`). 03 to 08 are `outline:` (paragraph, count, settings): replace a part's `outline:` with `scenes:` in the same format, keeping its settings and count. Edit only your own file.
- One picture: `{f: first words it covers, on: word the text lands on, t: screen text, k: label|key phrase|figure|date|name|quote|sum, at: TL|TR|BL|BR|R|L|LB, rows: [ledger ids], sh: "framing place angle kind tone", set: setting name (once in the film), s: what is seen, people: true, portrait: true, q: {who, when, where}, arch: archive search words, g: graphic}`.
- sh letters: w/m/c, i/o, a/g, p/i/m/d/c (photo, illustration, map, document, chart), w/c. Same framing+kind at most 2 in a row.
- Spoken words and times are cut from script.md by the join; paragraph numbers count from 0 (hook 0-5). Times are estimates at 2.7 words a second.
- Photo at most 6 s, graphic 12 s. Hook: about 3 s a picture.
- `arch:` pictures need a sources.yaml row from the source-researcher (public domain only) and the real credit line; if none is found, drop `arch` and it is ordered as made.

## Before ordering
1. All parts in `scenes:` form, join clean, `scene_check.py plan`, `scene_facts.py`, facts check of the screen words.
2. `gpu_images.py plan`, then `run ... --sample 16` (include a portrait and two quote scenes), look at all, then the rest; `--versions 3` for hard pictures.

## Not built yet
The builder: port SpaceX `visuals/v5/{build_scenes.py,page2.html,stops.py}` (branch video/spacex-v7-prep) and add `spec.py` naming it as `BUILDER`; it needs chapter names, `HOOK_PARAGRAPHS = 6`, and the `q:` fields as quote text (`who`, `when`, `where`, `design: side`). Ledger rows have no `said_on`/`happened_on`, so the ready-made `quote` and `timeline` designs would refuse; quotes are planned as text over scenes.
