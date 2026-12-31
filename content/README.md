# Videos: one folder per video, named `yyyy-mm-dd-slug`

**Every video meets `channel/QUALITY_STANDARD.md` (the minimum standard and the order of work). Its gates are the boxes in the video's `status.md`.**

Every step, who does it and the tool: `channel/PRODUCTION_PROCESS.md`. Start a new video with the research gate (`yt-video-research` skill; it writes `<folder>/research/`), then copy `_template/`.
The bar is the pilot v6 for numbers and SpaceX v7 for style in every aspect (`channel/BENCHMARK.md`); how to reach it first time: `channel/FIRST_CUT.md`. Each folder holds everything a person or any AI needs to understand, change and
rebuild that video: `README.md` (file map + how to change things), `status.md` (checklist and current state), `brief.md`,
`script.md`, `voice/`, `visuals/`, `thumbnail/`, `metadata.json`, `UPLOAD.md`, `audits/`, `drafts/`.
Text and small images live here in git. Big media (narration audio, renders, final videos) does not: it goes to the private
Hugging Face dataset `Greattests/youtube-studio-media` under `videos/<folder name>/`, listed in the folder's `media.json`.
Worked example and benchmark: `2026-12-12-buffett-real-engine/`. Topics and launch order: `topics/`, `channel/CONTENT_GUIDE.md` section 6. Stages and tools: `pipeline/PIPELINE.md`.

## A video folder (the standard, 13 Dec 2026)
One folder per video, `yyyy-mm-dd-slug`, holding everything about that video. Big files are not in git; `media.json` says
where each one is on Hugging Face. `content/INDEX.md` lists every video, its state and anything missing from this list. `content/BOARD.md` (from
`python3 scripts/engine.py board --write`; clearing old versions from Hugging Face: `python3 scripts/media_prune.py plan content/<folder>`, process step 18c) shows each video's next step, what is waiting on Albert and the next topics.

| Path | What | Made at gate |
|---|---|---|
| `research/` | research.md, winners.csv, thumbnails.jpg (yt-video-research) | 1 |
| `brief.md`, `outline.md` | the angle and the story plan | 1, 1b |
| `research/data/` | our own pulls of data from primary sources, each with a manifest (`pipeline/facts/facts.py`; never edited) | 1 |
| `claims.yaml` | the claims ledger (on trial): a row for every number, date and quote, with its dated source; checked by `pipeline/qa/contract_check.py` | 1, kept to 4 |
| `handoff/` | one short note each time a stage hands over (on trial; `channel/TEAM.md` section 4) | all |
| `script.md`, `drafts/` | the script with Sources lines; old drafts | 2-4 |
| `voice/` | lines.json, sentences.json, hook timings and punches (the .wav files go to Hugging Face) | 5, 8 |
| `visuals/` | spec.py, hook_page.py, background_prompts.py, backgrounds/ | 6-7b |
| `thumbnail/` | make_thumbnail.py (old look, see PACKAGING section 2), thumbnail.png (A) and thumbnail-b.png (B, the A/B test) | 11 |
| `packaging.md` | the packaging log: title candidates, thumbnails A/B, the A/B result | 1, 11, 7-day |
| `metadata.json`, `UPLOAD.md` | title, description, tags, chapters; the publishing instructions (with the upload-day extras) | 11 |
| `captions.srt` | the captions file for YouTube, from the voice timings (`pipeline/publish/publish_prep.py`) | 11b |
| `audits/` | every review and check (scorecards, listen-backs, seam check, final check, QA report) | 4-10d |
| `status.md`, `README.md` | the checklist and current state; the file map | all |
| `media.json` | where the big files are: final/upload-1080p.mp4, final/master-1080p.mp4, previews/, voice/*.wav, render/ | 12 |

Tools read these exact paths, so keep them. For people and other storage there is a second, human layout made from them:

## Copying videos to another storage (Google Drive, Dropbox, a disk)
`python3 scripts/export_video.py video <folder> OUT [--media light|full|none] [--zip]` builds one self-contained folder;
`python3 scripts/export_video.py library OUT` builds the whole **Capital Unwrapped - Master Library**: `01 Brand Assets`,
`02 Videos/<yyyy-mm Month>/<date title>/` (each with `01 Final` (the video, Thumbnail png + jpg, Title_Slide.png, Supporting_Graphics with a still of
every chapter), `02 Publish` (YouTube_Title_Description.txt, Tags_and_Hashtags.txt, Chapters.txt, Pinned_Comment.txt,
Publishing_Instructions.pdf), `03 Script`, `04 Voice`, `05 Visuals`, `06 Research`, `07 Quality`, `08 Media Extras`, a README
and a MANIFEST.csv with every file's SHA-256), and `03 Channel Guides`. `01 Brand Assets` holds logos and channel art, fonts, templates (thumbnail, title slide; no
intro/outro on purpose: videos open on the hook and close on the end-card scene), the Analyst's faces and the style guide. `--media light` (default) adds the upload file and
thumbnail from Hugging Face (~400 MB a video); `full` adds masters, previews and narration. Rebuild the export after any change;
never edit the copy and expect it back in the repo. Tests and experiments live in `_archive/`.
