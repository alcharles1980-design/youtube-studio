# visuals/sources.yaml and the other R18 video files (schema; added 20 Dec 2026, Albert 16:10 ET; rule R18, `channel/RULES.md`)

Every R18 number is in `channel/imagery_targets.json`; the allowed licences are `channel/licences_allowed.yaml`; the allowed models `channel/models_allowed.yaml`.
**Status: the schema and the checks are live; the tools that fill these files are partly STUBS (end of this page).**

## visuals/sources.yaml (R18b: one row per archive picture or clip; checked by `pipeline/qa/archive_sources.py`)
```yaml
items:
  - id: nasa_ksc_123            # = the file name in visuals/archive/ (nasa_ksc_123.jpg); a file with no row FAILs
    url: https://images.nasa.gov/details/KSC-123
    title: Falcon 9 launch      # a title with logo / insignia / meatball / worm / emblem / seal FAILs (no NASA logo as a picture)
    author: NASA/Joel Kowsky
    licence: NASA public domain # must be in licences_allowed.yaml (id or a name there); anything else FAILs until it is added there WITH a source
    credit_line: "Image: NASA / Joel Kowsky"   # must appear in the package description (metadata.json "description"); never wording that implies endorsement
    date_fetched: 2026-12-20
    chapter: 2                  # the chapter it is used in (a number = "Chapter N", or the chapter's heading)
    kind: photo                 # photo | video | document (logo / insignia is forbidden)
```
Every chapter whose scenes carry `real_subject` (scenes.py `SCENE_TAGS`: `{'kind': 'event', ..., 'real_subject': 'rocket'}`; subjects listed in the targets file) needs at least one row with that `chapter`.

## visuals/imagery_plan.json (the plan in one shape; written by the image pipeline, STUB until it exists; spec.py videos derive it, `imagery_plan.py`)
`{"steps": [{"p": paragraph, "j": step, "t0": s, "dur": s, "chapter": "Chapter 1: ...", "images": [names], "motion": "parallax|camera|elements|static", "static_ok": false, "real_subjects": [], "layout": "card"}], "layouts": [{"p", "t0", "dur", "type"}]}`
Used by `unique_images.py` (R18a), `motion_check.py` (R18c), `layout_variety.py` (R18d).

## visuals/clips.yaml (R18f; `clips_check.py`)
`clips: [{id, scene, model, licence, cost_usd}]`: at most 10, each on a scene tagged `key_moment`, model from `models_allowed.yaml`, licence equal to that model's.

## visuals/jobs.yaml (R18g, R18h; `spend_check.py`)
`jobs: [{id, kind: image|depth|clip|cloud-render, model, hardware, est_usd, actual_usd, final_check}]`. Every job id must appear in the `what` of a row of `sessions/costs.csv` for this video;
a `cloud-render` runs on Hugging Face CPU Jobs (`cloud.allowed_hardware`) and records `final_check: PASS` (the same `final_check.py` as a local render).

## Opting a video in (scope)
Strict means FAIL; otherwise WARN. Strict: folder dated 2026-12-21 or later; the videos in `scope.opt_in_videos` (SpaceX: every render after v3); a video whose status.md has the line "Rule 18: strict" spelled as in `imagery_plan.py`, or whose `content/<folder>/visuals/imagery.json` says so.

## STUBS (what is not built yet)
- `scripts/archive_fetch.py`: searches NASA's API and writes candidates with draft licence rows; downloads nothing; no logo detection; no Hugging Face storage of originals.
- The GPU image batch, the depth/parallax pass and the AI-clip jobs: the rules, the allow-lists and `jobs.yaml` exist; the jobs that fill them are the next build.
- `text_fit.py measure` is real (a browser pass); it is run by the pictures pack. The pixel motion pass reads the pack's probe film; the cloud-render equality is the recorded `final_check` only.

## visuals disclosure (R18i; `ai_disclosure.py`)
A video with any AI clip, any scene tagged `realistic: true` or any job marked `realistic: true` needs `"ai_disclosure": true` in metadata.json and, in UPLOAD.md, the line telling Albert to tick YouTube's "altered or synthetic content" box (the exact line is in `imagery_targets.json` "disclosure").

## visuals/imagery_plan.json "shots" (R19d; `shot_kind.py`; added 20 Dec 2026)
The art-director writes one label set for every picture the plan uses: `"shots": {"<picture name>": {"framing": "wide|medium|close", "place": "inside|outside", "angle": "aerial|ground", "kind": "photo|illustration|map|document|chart", "tone": "warm|cool"}}`.
The same map may sit in `content/<folder>/visuals/shots.json`, and a step may carry its own `"shots"`. A chapter is the step's `"chapter"`. Missing or out-of-list labels FAIL in strict scope. The allowed lists are in `channel/imagery_targets.json` "r19"."shot".
From v5 (`content/<folder>/visuals/imagery.json` `"version": "v5"`; added 27 Dec 2026) every label set also has `"setting": "<the place, e.g. coral coast road>"` (one passage only, never again; at most two office or boardroom passages), every plan step says `"number": true|false`, and a number step has `"number_style"` (a letter of `imagery_targets.json` r19.v5; on a spec.py video, a key of the overlay), at least six used, no two neighbours alike, no white card; neighbouring passages differ in framing or light at the cut.
Also in the plan: `content/<folder>/visuals/imagery.json` may say `"version": "v5"` (SpaceX: strict from v5), and the pictures live in `visuals/backgrounds/<name>.jpg|png|webp` (or `visuals/images/`), fetched from the media manifest before the checks run.
