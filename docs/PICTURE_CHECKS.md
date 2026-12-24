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

- Needs: `apt-get install tesseract-ocr wamerican`; `pip install -r requirements-picture-checks.txt huggingface_hub` (one
  onnxruntime and tokenizers version for local and cloud; `note_match.py` refuses another); the render environment (playwright). The CLIP model (about 155 MB, MIT) downloads on first use, revision pinned.
- First run of a video reads every picture (SpaceX, 425 pictures, 2 cores: about 12 minutes). Later runs read only new
  or changed pictures. Results are cached in `.cache/` on this machine: on another machine, run the pack first.
- OCR workers: `YS_OCR_WORKERS`, else every CPU the process may use. A cloud pictures run keeps the readings in the
  dataset (`cache/ocr_pictures/`, by picture sha) for the next job and sends them back in `pack/ocr_cache/`, which
  `contract_check` reads here. Note-match scores and scene embeddings come back the same way (`pack/note_cache/`,
  `pack/scene_cache/`; unit-tested, not yet seen in a real cloud run). One pictures run makes 1 dataset commit (result,
  log, pack and caches together).
- **The cloud pack is the record for every picture check; a local run is for development only and its verdicts are never
  used for a gate (main chat, 24 Dec 2026).** Thresholds unchanged. Cloud and this machine score the same pictures a
  little differently even on one onnxruntime (SpaceX: cloud 18 mismatches / 28 doubtful, 3 runs alike; local 21 / 33).
- A complete cloud pack is copied to `WORK/pictures_cloud_<video>_<commit>/` with a `cloud_pack.json` marker and its OCR
  readings, note-match scores and scene embeddings. For videos dated 2026-12-23 or later `contract_check`, `plan_gate` at
  render and the newest-pack lookup read only these. A video dated before 2026-12-23 still reads a local pack; contract_check then adds a WARN line with the words "development only: the cloud pack is the record". Not yet covered: `review.py launch --attach` does not check where an
  attached file came from, and `precheck.py`'s single-tool rows (e.g. `text_fit.py`) still read local results.
- LEGIBILITY evidence: three cloud runs of one pack measured the same page; it has NOT been compared with a local
  measurement (the last local SpaceX pack had no LEGIBILITY line), so its cloud verdicts are not independently confirmed.
  It is WARN only for every video. (The 14 OCR pictures matching the local readings says nothing about LEGIBILITY.)
- Where the time goes (cloud, SpaceX, 24 Dec 2026): page build and stills 609 s, probe 201 s, seams 173 s. Filming
  stills, probe and seams in separate jobs at once (not built) is ESTIMATED to save 3-6 minutes of about 27: each extra
  job needs the built page first.
- A check that did not look reads `NOT RUN (why)` in `map.md`, never PASS; the cloud verdict fails on it, and on any
  check `map.md` says nothing about. The cloud job also fetches DINOv2 small so `SCENES` has embeddings.
- Note-match scores still depend on the CPU a little (quantised model): the cloud's scores are the record.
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
