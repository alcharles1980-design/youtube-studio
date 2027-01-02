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

## The approved opening (1 Jan 2027; ours, from the main chat's brief)

Three other checks treat an opening Albert approved differently: the push-in of MOTION, UNIQUE, and the v5 rules of
SHOTS (scene films only; their numbers are in `channel/imagery_targets.json` and are unchanged). The opening has its
own gate: its checks, its fresh review and his word. So a finding about hook pictures alone prints as
`NOTE opening approved by Albert <date>, film <sha>: ...` and does not FAIL. Code: `pipeline/qa/opening_ok.py`.

All of these must hold, else the finding is a FAIL as before:
- His yes on the box "Albert approved the opening" was recorded with `scripts/approve.py record` and still stands (no
  later no or not yet). A topic-message yes does not count: there was no film then.
- The ledger (`memory/APPROVALS.md`) has the film row beside it (yes/no column `opening`: the film's sha256 and a hash
  of the opening). `record` writes it. For a yes recorded before this, run
  `python3 scripts/approve.py opening-version content/<folder>`. Both take the film from the video's
  `audits/*_pre_albert_opening.md` of before his answer, and refuse if the hook is no longer the one in that film.
- The opening is unchanged: hook scenes of `visuals/SCENES.yaml`, their picture files, the hook's voice timings,
  `visuals/hook_page.py` and the video's hook layout files.
- The finding names hook pictures or hook paragraphs only. One that reaches into the body stays a FAIL, and so does a
  last hook picture that stays on screen past the end of the hook.

Flashing, 3D, text overlap, facts and every other check are unchanged. Not covered by the hash: builder code
(`hook_build.py`, `build_scenes.py`) and `visuals/scene.yaml`, which body work changes; a builder change that alters
how the opening looks does not end the exception.
