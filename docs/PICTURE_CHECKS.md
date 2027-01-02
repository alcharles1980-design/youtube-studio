# Picture checks (MASTER_PLAN phase 3, built 22 Dec 2026)

Three checks on a video's pictures.

- **OCR and picture-against-note:** WARN for videos dated before 23 Dec 2026, **FAIL** from 23 Dec 2026.
- **Legibility: WARN only, for every video**, until its thresholds are calibrated on Albert's phone and the page
  template (`pipeline/render/engine/page_tmpl.html`: 26 px tag and name-card labels, 28 px panel titles) meets them.
  Making it a FAIL gate would be a new rule, which is Albert's to set (`memory/DECISIONS.md`, 22 Dec 2026).

`contract_check` (render and upload) reads their results; the pictures pack produces them and adds `OCR`, `NOTEMATCH`
and `LEGIBILITY` lines to `map.md`. They apply to videos with `visuals/image_notes.yaml`.

| check | what it does | run alone | report |
|---|---|---|---|
| `ocr_check.py` | Tesseract reads every AI picture for lettering nobody asked for | `python3 pipeline/qa/ocr_check.py content/<folder> --out DIR` | `ocr_report.md`, `ocr_crops/` |
| `note_match.py` | CLIP scores each picture against its note | `python3 pipeline/qa/note_match.py content/<folder> --out DIR` | `note_match.md` (every pair), sheets of the flagged ones |
| `legibility.py` | text size at 720p; new words against seconds on screen | `python3 pipeline/qa/legibility.py content/<folder> --page WORK/page.html --out DIR` | `legibility.md` |

- Needs: `apt-get install tesseract-ocr wamerican`; `pip install onnxruntime tokenizers huggingface_hub`; the render
  environment (playwright). The CLIP model (about 155 MB, MIT) downloads on first use, revision pinned.
- First run of a video reads every picture (SpaceX, 425 pictures, 2 cores: about 12 minutes). Later runs read only new
  or changed pictures. Results are cached in `.cache/` on this machine: on another machine, run the pack first.
- A false alarm: look, then write it in `<video>/visuals/picture_checks_ok.yaml` with a reason of 15+ characters
  (format: top of `pipeline/qa/pic_common.py`; every legibility finding, including "no headline" and "not measured",
  has a key there). Lettering a picture should have: quote it in the note.
- `legibility.py --page` writes to `WORK/pictures_legibility_<folder>/`, where `contract_check` reads it. A measurement
  stops counting when `script.md`, `voice/*.json` or the drawing code and data in `visuals/` change (not the exception
  file, `jobs.yaml` or `media_manifest.json`). `--page` cannot tell an old page from a current one: give it the page of
  the latest build.
- Numbers: `pipeline/qa/picture_targets.json` (sizes and reading times are proposals, to calibrate on
  Albert's phone).

## Why CLIP and not a captioner
The plan asked for a cheap local captioner under 1 GB, else a stub. CLIP (quantised ONNX) is about 155 MB, needs no
PyTorch and runs 337 pictures in under a minute on CPU. It does not write captions: it ranks how well each picture fits
its own note among all the video's notes. No captioner was tried. It catches a picture dominated by something else
(rockets where the note asked for a bowl of coins), not a small extra object. The art-director still reads the pairs.

## Limits (measured on SpaceX v4's pictures)
- OCR: finds BONIK, CONRT, I-LET and HAREK (read as WAREK). On the last run 4 of 14 flagged pictures were not lettering (grass, windows);
  a word only one pass can read is missed; very small, curved or outlined lettering is missed. Its recall beyond the
  four known words is not measured.
- Legibility reads the body page, not the hook page, and the words the drawing code writes; `ch_`/`cv_` pictures made by
  other code are reported as unmeasured.

## The approved opening is pinned (1 Jan 2027; ours, from the main chat's brief)

The opening has its own gate: its checks, its fresh review and Albert's word. Once he says yes to an opening film, that
film's own parts are pinned for the video in `visuals/opening_pin/`: `hook.html` and `hook_meta.json` (committed) and
`hook_v.mp4`, the frames he watched (on Hugging Face, not in git), with `pin.json`. Code: `pipeline/qa/opening_pin.py`.

- Pin (after `approve.py record`): `python3 pipeline/qa/opening_pin.py pin content/<folder> --film <sha256> --from <dir>`.
  `<sha256>` is the film he was sent, as its PASS record of `pre_albert.py --opening` in `audits/` names it. `<dir>` is
  the WORK folder that made it (the film, `hook_v.mp4`, `hook_v.html.last`, `hook.html`, `hook_meta.json`).
- `hook_v.mp4` must be in that film frame for frame. For a phone copy the full-size `opening-test.mp4` must be beside it,
  hold those frames and give the phone copy back byte for byte. The record must be from before his answer; if his row
  names no "HH:MM ET" and the film is of that day, add `--answered "HH:MM"`.
- The render uses the pinned `hook_v.mp4` and never films the hook again: `--opening` the whole file, the full film only up
  to the end of the hook's narration (an opening test can hold on after it). The frames are copied, none changed; the cut
  falls on the first frame where a copy can stop, so at most 0.1 s after that end. A fresh clone gets it with
  `python3 pipeline/qa/opening_pin.py fetch content/<folder>`.
- The checks and the pictures pack judge the pinned `hook.html`, not a hook built today. So the push-in of MOTION,
  UNIQUE and the v5 rules of SHOTS (scene films only; no number is changed) print a finding about hook pictures alone as
  `NOTE opening approved by Albert <date>, film <sha>: ...`, also in the pack's `map.md`, not as a FAIL.
- A finding that names a body picture or paragraph stays a FAIL, and so does a last hook picture that stays on screen
  past the end of the hook. Flashing, 3D, text overlap, facts and every other check run on the pinned page as before.

A pin stands only while all of this holds; else the checks are strict and the render refuses and says why:
- the very row of his yes the pin was made from still stands (a later no or not yet ends it; a topic-message yes never
  counts), and the film is still named by a PASS record in `audits/`;
- the pinned files are unchanged, and for the render `hook_v.mp4`, the hook's narration and the finished-sound setting
  of `voice_sound.py` are the pinned ones;
- `visuals/SCENES.yaml` names the same hook pictures as the pinned page, and `voice/hook_durs.json` has the same length,
  so the body starts where the hook ends.

To change the opening: `python3 pipeline/qa/opening_pin.py unpin content/<folder>`. Everything is then as strict as for
any film, and it needs a new film and a new yes.

Not covered: stills of the pinned page use today's picture files, so a hook picture replaced under the same name shows
in the stills and not in the film. A cloud pictures pack built before the pin was committed counts as old: make a new
one.

## The self-check before a pictures review (2 Jan 2027; ours, from the first reviews of three films)

`python3 pipeline/qa/screen_selfcheck.py content/<folder> [--work WORK]` finds what a machine can find, before a review
is asked for: source lines against `claims.yaml`, highlighted words against the row's quote, labels up under 1 s,
mirrored copies (also in `near_copy.py`), a figure on screen against the figure the voice says, word cards in a row and
labels in the player bar fail; bare months, pronoun labels, a person beside a real name and the smaller cases warn.
`precheck.py --stage pictures` runs it (scene films dated 30 Dec 2026 or later) and lists every line. Build the pictures
pack first: timing and edge read its page and `textfit.json`. A finding read and found fine goes in
`visuals/screen_selfcheck_ok.yaml` (`- {check, where, text, reason}`: `text` is the message as printed, so changed words
or another picture bring the FAIL back; never for "not measured"). A mirrored pair inside a pinned opening is a NOTE.
A source line fails only when it contradicts the rows of its screen; what cannot be matched is a WARN. A release named with a date
fails when the only row of that date on its screen is a list of releases. It does not look at what a picture
shows (hands, lettering, wrong object, the year), or judge whether a label says something untrue.
