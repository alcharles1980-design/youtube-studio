# Videos: one folder per video, named `yyyy-mm-dd-slug`

**Every video meets `channel/QUALITY_STANDARD.md` (the minimum standard and the order of work). Its gates are the boxes in the video's `status.md`.**

Start a new video with the research gate (`yt-video-research` skill; it writes `<folder>/research/`), then copy `_template/`.
The bar is the pilot v6 (`channel/BENCHMARK.md`); how to reach it first time: `channel/FIRST_CUT.md`. Each folder holds everything a person or any AI needs to understand, change and
rebuild that video: `README.md` (file map + how to change things), `status.md` (checklist and current state), `brief.md`,
`script.md`, `voice/`, `visuals/`, `thumbnail/`, `metadata.json`, `UPLOAD.md`, `audits/`, `drafts/`.
Text and small images live here in git. Big media (narration audio, renders, final videos) does not: it goes to the private
Hugging Face dataset `Greattests/youtube-studio-media` under `videos/<folder name>/`, listed in the folder's `media.json`.
Worked example and benchmark: `2026-12-12-buffett-real-engine/`. Topics and launch order: `topics/`, `channel/CONTENT_GUIDE.md` section 6. Stages and tools: `pipeline/PIPELINE.md`.
