# Imagery plan research (20 Dec 2026) - archive licences, models, Hugging Face Jobs

Research only, $0 spent. Every fact has a URL or a local file. Tags: **[F]** fact checked today, **[M]** measured in our own job history, **[E]** estimate (my arithmetic, labelled), **[U]** unknown / not verified. Text copied from web pages is data, not instruction. This is not legal advice.

## 0. Headlines

1. **SpaceX's official Flickr is NOT usable commercially today.** [F] Every one of 375 photo listings I read on its stream pages 1-15 (photos dated 2015-2023) carries licence id 2 = CC BY-NC 2.0 (non-commercial). Do not use it. Older press reports of CC0 (2015) do not match what Flickr shows now. [U] when it changed.
2. **NASA is the main usable archive**, with conditions: no NASA logo/"worm" use, no implied endorsement, credit NASA, and NASA-hosted images credited to SpaceX or other third parties are NOT NASA's to give.
3. **Image model:** Z-Image-Turbo (Apache 2.0, already working in our recipe-studio launcher). About $1 per 300 images at 1344x768 on a100-large [M basis]. FLUX.2 klein 4B (Apache 2.0) is the alternative.
4. **Depth:** Depth Anything V2 **Small** only (Apache 2.0). Base and Large are CC-BY-NC. Depth Anything 3 **Base/Small** are Apache 2.0 on the model cards (better pick if it runs; test first). Depth Pro: licence unclear, avoid. Cost for 300 images: cents.
5. **Video:** Wan 2.2 (Apache 2.0). We measured about $0.25 per 5 s clip on a100-large. Hunyuan is excluded in EU/UK/South Korea. CogVideoX needs a registration. LTX is free only under $10M revenue.
6. **HF Jobs:** cpu-upgrade is $0.03 an hour. Our account has run 7 jobs at once with no refusal. Playwright image `mcr.microsoft.com/playwright/python:v1.66.1-noble` exists; not yet tested in a Job [U].
7. **YouTube rule that bites the plan:** realistic AI scenes of real events must be disclosed with the "AI use" setting (section 7).

---

## 1. Archive sources

### 1.1 NASA images and video
- **Licence text.** [F] NASA's page says NASA content "generally are not subject to copyright in the United States", may be used for educational or informational purposes, and "NASA should be acknowledged as the source". https://www.nasa.gov/nasa-brand-center/images-and-media/
- **Commercial use.** [F] Same page: "clearances may be necessary for images that include any NASA logos or NASA employees to be used as cover art or in promotional content. Otherwise, NASA imagery can be generally used editorially within published works that are not promotional in nature." Commercial use "must not explicitly or implicitly convey NASA's endorsement of commercial goods or services." Commercials and promotional content cannot be filmed on NASA property. Same URL.
- **Insignia and logos.** [F] "The NASA Insignia, Logotype, identifiers, and imagery are not in the public domain." Their use is "protected by law." Same URL.
- **People.** [F] Identifiable persons: commercial use may infringe privacy or publicity rights; get permission. Astronauts or employees **currently employed** by NASA cannot have names or likenesses used on commercial products, advertisements or promotional material. Retired astronauts may grant permission themselves; "their former affiliation with NASA may not be used to promote any product, service or activity." Estates of deceased people may keep rights. Same URL.
- **Third-party material.** [F] NASA marks images that are copyright-protected third-party material with the holder's name; "NASA's use does not convey any rights to others." Same URL. **For a SpaceX video this matters: any picture on nasa.gov credited to SpaceX is SpaceX's, not NASA's.**
- **Search/download by API.** [F] `https://images-api.nasa.gov/search?q=<text>&media_type=image|video|audio&page_size=N` works with no key (tested today, `q=starship launch` gave 37 hits). Each item has `data[]` (nasa_id, title, description, `photographer`, `center`, `date_created`) and a `collection.json` link listing the files (`~orig`, `~medium`, `~small`). Use the `photographer`/credit field to filter out SpaceX or other third-party credits. Docs PDF: https://images.nasa.gov/docs/images.nasa.gov_api_docs.pdf (HTTP 200). Rate limits [U] (none seen).
- **Where the credit goes.** [F] The page requires acknowledgement but names no place. [Our rule, not NASA's] put "Credit: NASA/<photographer>" in the description's credits block and as a small on-screen line when the image is held for more than a beat.
- **Endorsement consequence for us.** [F then my reading] Use NASA imagery editorially in a documentary: fine. Do not put NASA logos or the worm in thumbnails, intro cards or channel art; do not write titles or voice-over implying NASA backs the channel or the video; do not feature serving NASA employees' faces in thumbnails or promos.

### 1.2 SpaceX's official Flickr
- **What it is now.** [F] Photo page https://www.flickr.com/photos/spacex/52822391709/ ("Starship Test Flight Mission", posted 2023-04-16) shows "Some rights reserved" and `https://creativecommons.org/licenses/by-nc/2.0/` = **CC BY-NC 2.0**.
- **Whole stream.** [F] I fetched https://www.flickr.com/photos/spacex/page1/ to page15/ and counted `"license":N` values: 375 hits, all `2`. Flickr's own licence table on that page maps id 2 to "CC BY-NC 2.0" (id 9 is CC0, id 10 Public Domain Mark). Newest photo April 2023; oldest on the pages 2015-2017. Raw counts are in my session only; re-run with `curl -sL -A "Mozilla/5.0" https://www.flickr.com/photos/spacex/page<N>/ | grep -o '"license":[0-9]*'`.
- **History.** [F] Vice, 31 Mar 2015: SpaceX had used the least restrictive Flickr licence then offered (credit required, commercial allowed), and SpaceX was "one of the first accounts" to switch to the new CC0 option. https://www.vice.com/en/article/the-spacex-photos-copyright-saga-is-over-and-the-public-wins . [U] When and why the licence went back to CC BY-NC; today's Flickr data is what counts.
- **Consequence.** NC means no commercial use. A monetised channel is commercial. **Do not use SpaceX Flickr images. Ask SpaceX in writing or use NASA, Commons PD, or our own AI/rendered pictures.** SpaceX's own website and YouTube footage: no open licence found; spacex.com/legal could not be read (JavaScript shell, 3,134 bytes) [U]. Treat as all rights reserved.

### 1.3 Wikimedia Commons
- **What it accepts.** [F] Only freely licensed or public-domain media; "Media licensed exclusively under non-commercial only licenses (like CC BY-NC-SA) are not accepted." Reusers must still check the file page: "it is the responsibility of reusers to ensure that the use of the media is according to the license". https://commons.wikimedia.org/wiki/Commons:Licensing
- **Non-copyright limits.** [F] Personality rights: "commercial use of images of people may require the explicit agreement of the subject." https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia
- **Credit.** [F] If the licence requires attribution, credit the **original author** (not the uploader), name the licence, link the licence if it requires. Minimal credit line example: `Author / CC-BY-SA-3.0`. CC0 and PD need no credit; a courtesy line is suggested. https://commons.wikimedia.org/wiki/Commons:Credit_line . Put it in the description credits block (on-screen credit is our choice, not required by the page).
- **Filtering (API).** [U - not re-verified: Wikimedia returned HTTP 429 to our shared proxy for every API call today] From the API docs as I know them: `action=query&generator=search&gsrnamespace=6` with `prop=imageinfo&iiprop=url|extmetadata` returns `extmetadata` fields `LicenseShortName`, `AttributionRequired`, `Artist`, `Credit`, `Copyrighted`, `UsageTerms`. Keep a file only if `LicenseShortName` starts with `CC0`, `PD`, `Public domain`, `CC BY` or `CC BY-SA`; store Artist + LicenseShortName + file URL in the sources file. Docs: https://www.mediawiki.org/wiki/API:Imageinfo . Send a descriptive User-Agent and a few requests a minute. CC BY-SA needs share-alike on the *image adaptation*; prefer PD/CC0/CC BY.
- **NASA on Commons.** NASA images there carry a PD-USGov-NASA tag [U - template page not readable today]; the NASA library is the primary source anyway.

### 1.4 US government sources in general
- **Rule.** [F] 17 U.S.C. 105: "Copyright protection under this title is not available for any work of the United States Government". https://www.copyright.gov/title17/92chap1.html
- **Limits.** [F] USA.gov: the designation does not cover state or local government works; "U.S. copyright laws may not protect U.S. government works outside the country" and the government "may assert copyright outside of the United States"; agencies sometimes ask for specific credit wording or release under CC BY. https://www.usa.gov/government-copyright (updated 30 Apr 2026)
- **Consequence.** Government-made files only. Pictures made by contractors (SpaceX, Boeing) are not government works. Seals and logos have their own rules. Where an agency states a credit or no-endorsement rule, follow it, as with NASA. Not checked today: SEC/EDGAR copyright and logo policy (needs the SEC User-Agent from `data/sources.yaml`; I did not send it to an outside site) [U].

---

## 2. Image models on Hugging Face Jobs

### 2.1 Licences read from the model cards today (HF API `cardData.license`)
| Model | Licence field | Commercial? | Source |
|---|---|---|---|
| Z-Image-Turbo | apache-2.0 | yes | https://huggingface.co/Tongyi-MAI/Z-Image-Turbo |
| FLUX.2 klein 4B | apache-2.0 | yes ("commercial use under Apache 2.0", ~13 GB VRAM) | https://huggingface.co/black-forest-labs/FLUX.2-klein-4B |
| FLUX.2 klein 9B, FLUX.2 dev | `flux-non-commercial-license` | **no** | https://huggingface.co/black-forest-labs/FLUX.2-klein-9B |
| FLUX.1-schnell | apache-2.0 (gated "auto": accept the terms with the token) | yes | https://huggingface.co/black-forest-labs/FLUX.1-schnell |
| Qwen-Image / Qwen-Image-2512 | apache-2.0 | yes (20B-class, heavy) | https://huggingface.co/Qwen/Qwen-Image |
| SD 3.5 Large/Medium | `stabilityai-ai-community` | yes **only** under US$1,000,000 yearly revenue and registration; the licence ends if you pass it | https://stability.ai/community-license-agreement |
| HiDream-I1-Fast | mit | yes (17B, heavy) | https://huggingface.co/HiDream-ai/HiDream-I1-Fast |

Our own earlier check (14 Dec) agrees: klein 4B Apache, 9B not. `research/licences/2026-12-14_lookups.md`, `research/image-models/2026-12-12_cheap-image-generation.md`.

### 2.2 What we already run (recipe-studio)
- Launcher: `/home/claude/recipe-studio/jobs/launch.py` (HfApi.run_job, image `pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime`, pip-installs `diffusers==0.43.0`, inputs uploaded to dataset `Greattests/qrl-exp0070-job`, token passed as job secret). Generation code: `/home/claude/recipe-studio/jobs/studio_job.py` (`ZImagePipeline`, bf16, 9 steps = 8 forwards, guidance 0). Pin note: brotli upgrade needed (launch.py comment).
- **Measured** [M], job records via `HfApi().list_jobs()` today: `biryani_v1` = 40 Z-Image images at 1792x896 (1.6 MP) in **340 s running time on a100-large**, setup and upload included, so at most 8.5 s per image all-in (about $0.24 job). `mousse_v1`: 7 images in 147 s. `omelette_v1` 118 s.
- Model speed elsewhere: [F] model card says sub-second on H800 (https://huggingface.co/Tongyi-MAI/Z-Image-Turbo); a third-party summary gives about 2.3 s per 1024x1024 image on an RTX 4090 in bf16, and 16 GB VRAM for bf16 (https://runaihome.com/blog/z-image-turbo-16gb-vram-home-lab-image-gen-2026/).

### 2.3 Estimate for 300 images (A100 line from our measurement, others scaled by me)
All [E] unless marked. Prices from section 5.
| Flavour | $/h | est. s/image at 1344x768 (1.03 MP) | 300 images, one job | note |
|---|---|---|---|---|
| a100-large | 2.50 | about 4 (from [M]: about 6 s at 1.6 MP) | about 22 min, **about $0.90** | queue wait median 5 s [M] |
| h200 | 5.00 | about 2-3 | about 12 min, about $1.0 | |
| l40sx1 | 1.80 | about 5-7 | about 30 min, about $0.9-1.1 | not measured |
| a10g-small | 1.00 | about 10-12 | about 55 min, about $0.9-1.0 | not measured; 24 GB is tight with the text encoder |
| l4x1 | 0.80 | about 12-15 | about 65 min, about $0.9 | **scheduling wait up to 1,359 s [M]**; avoid |
| t4 | 0.40-0.60 | n/a | n/a | no native bf16, 16 GB too small for Z-Image [E]; do not use |
- At 1920x1080 (2.07 MP) double the time and cost: about $1.8 on a100-large.
- **Split in 4 parallel jobs of 75 images**: wall about 8 min, cost about $1.1 (each job pays about 1.5 min of setup). Same cost class on every GPU; cost is flat, speed is what you buy.
- Recommendation: **Z-Image-Turbo, 1344x768 or 1536x864, 4 parallel a100-large jobs.** 1536x864 at 1.33 MP is about $1.2; upscale 1.25x in render. Keep FLUX.2 klein 4B as the second model for variety (it is also the repo's existing Cloudflare route at about $0.0017 an image, about $0.51 per 300; `research/image-models/...cheap-image-generation.md`). Using two models raises background variety, which was Albert's complaint.
- Unverified: photoreal documentary quality of Z-Image on rockets, launch pads and filings pages. Run a 12-image test first.

---

## 3. Depth for parallax
| Model | Licence | Source |
|---|---|---|
| Depth Anything V2 **Small** (25M) | apache-2.0 | https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf ; repo README: "Small model is under the Apache-2.0 license" https://github.com/DepthAnything/Depth-Anything-V2 |
| Depth Anything V2 Base, Large | **cc-by-nc-4.0 (no)** | https://huggingface.co/depth-anything/Depth-Anything-V2-Large-hf |
| Depth Anything 3 Base (0.12B), Small | apache-2.0 on the card; Large and Giant cc-by-nc | https://huggingface.co/depth-anything/DA3-BASE |
| Depth Pro (Apple) | HF tag `apple-amlr`, but the repo LICENSE reads as Apple's sample-code licence and the model card says "Apple-ASCL": **conflicting, so avoid** | https://huggingface.co/apple/DepthPro-hf , https://github.com/apple/ml-depth-pro |
| Marigold depth v1-1 | openrail++ (commercial allowed with use restrictions); `marigold-depth-hr-v1-1` apache-2.0 | https://huggingface.co/prs-eth/marigold-depth-v1-1 |
| MiDaS / DPT | Intel/dpt-large apache-2.0; MiDaS repo MIT | https://huggingface.co/Intel/dpt-large , https://github.com/isl-org/MiDaS |

- **Recommend: Depth Anything V2 Small** (transformers pipeline `depth-estimation`, simplest path, Apache). Try **DA3-Base** in the same job and compare on 10 images; keep whichever has cleaner edges. Marigold is a diffusion model ("10x slower" than Depth Anything V2 per the V2 card), so no.
- Time/cost [E]: V2-Small is a 25M-parameter model; I expect under 0.3 s an image on any GPU and about 1 s on 8 vCPU. 300 images: 1-5 minutes. Run it in the **same GPU job as generation** (cost about $0.01) or on cpu-upgrade (about $0.003). Not measured.
- Practical: save depth as 16-bit PNG next to each image; smooth/dilate edges before the parallax warp to avoid tearing.

---

## 4. Image-to-video models
| Model | Licence | Region / commercial limits | GPU and speed |
|---|---|---|---|
| **Wan 2.2** TI2V-5B, I2V-A14B | apache-2.0; "We claim no rights over your generated contents" | none stated | 5B: 720p 24 fps, 24 GB VRAM minimum (4090 class), "5-second 720P video in under 9 minutes on a single consumer-grade GPU" [F]. 14B: 80 GB. https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B ; https://github.com/Wan-Video/Wan2.2 |
| **LTX-Video** (0.9.6+ and 13B) and **LTX-2** | `other`: free for entities with **under US$10,000,000** yearly revenue; larger ones need a paid licence; Attachment A use restrictions | none stated | very fast (distilled 2B "15x faster, real-time capable"). https://huggingface.co/Lightricks/LTX-Video/blob/main/LTX-Video-Open-Weights-License-0.X.txt ; https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2 |
| **HunyuanVideo-I2V** | Tencent community licence | **Excludes the EU, UK and South Korea**: use or output outside the "Territory" is "unlicensed"; special licence over 100M monthly users. https://huggingface.co/tencent/HunyuanVideo-I2V/blob/main/LICENSE | 60 GB peak for 720p |
| **CogVideoX-5B-I2V** | custom CogVideoX licence | Commercial use needs **registration and a basic commercial licence**; under 1M visits a month; governed by PRC law, bars uses harming "China's national security". https://huggingface.co/zai-org/CogVideoX-5b-I2V/blob/main/LICENSE | 720x480 only, 6 s (8 fps); A100 about 180 s, H100 about 90 s per clip (model card) |

- **Measured for Wan [M]:** `sessions/costs.csv` row of 10 Dec 2026 and `research/2026-12-11_tools-and-costs.md`: "Wan 2.2 5B 3-clip test (A100)", 3 clips in 17 min 42 s, **$0.74** (about $0.25 and about 6 min a clip, setup included; 1280x704, 121 frames, 40 steps per `pipeline/hf_wan_job.py`). Quality note from that file: "pours good, physics weak".
- **10 clips: about $2.5 and about 60 GPU-minutes** [E from M]; with 10 parallel jobs the wall time is about 8-10 min (each job pays model load). Over Albert's $3 compute run limit only if re-takes are added. Albert's coordinator plan limits video to key moments: 3-5 clips = $0.75-1.25.
- Fewer steps (20 instead of 40) would roughly halve time; untested, so quality unknown [U].
- **Recommend Wan 2.2 TI2V-5B** on a100-large; I2V from our own AI stills so motion stays consistent. LTX is the fast fallback (our revenue is under $10M, so free today; re-check if the channel grows).
- **vidIQ note only:** vidIQ's MCP credit table lists "AI video generation: per video, varies by model, length, and resolution; exact price is quoted before the job starts" and "Video composition / motion graphics: per 4 seconds of output (minimum 2): 1 credit". https://support.vidiq.com/en/articles/13928456-features-credits-by-plan . Our vidIQ allowance is 100 credits a month and mostly used for research (`research/2026-12-14_gap-audit.md`), so not a main route.

---

## 5. Hugging Face Jobs
- **Live prices** [F] from `HfApi().list_jobs_hardware()` on 20 Dec 2026 (per minute x 60 = per hour; agrees with https://huggingface.co/docs/hub/jobs-pricing and the lab's 5 Dec table):
  | flavour | hardware | $/h | availability |
  |---|---|---|---|
  | cpu-basic | 2 vCPU, 16 GB | 0.01 | available |
  | **cpu-upgrade** | **8 vCPU, 32 GB** | **0.03** | available |
  | cpu-xl / cpu-performance | 16 vCPU 124 GB / 32 vCPU 256 GB | 1.00 / 1.90 | available |
  | t4-small / t4-medium | T4 16 GB (4 / 8 vCPU) | 0.40 / 0.60 | available |
  | l4x1 | L4 24 GB | 0.80 | available |
  | a10g-small / a10g-large | A10G 24 GB (4 / 12 vCPU) | 1.00 / 1.50 | available |
  | l40sx1 | L40S 48 GB | 1.80 | available |
  | a100-large | A100 80 GB, 12 vCPU, 142 GB RAM | 2.50 | available |
  | rtx-pro-6000 | 96 GB | 2.75 | available |
  | h200 | H200 141 GB | 5.00 | available |
  Multi-GPU flavours exist (a100x4 and l4x4 show `low` availability).
- **Billing.** [F] Per minute while the job runs; need a positive credit balance; "set a timeout" to cap spend. https://huggingface.co/docs/hub/jobs-pricing . **Default timeout 30 minutes**, then the job stops. https://huggingface.co/docs/huggingface_hub/guides/jobs . Max timeout [U]; our history has a 5,677 s cpu job.
- **Parallel jobs.** [F] The docs show launching many jobs and waiting on them (`wait_for_job([ids])`) but state **no concurrency cap** [U]. [M] Our account history (173 jobs from `list_jobs()`): at most **7 jobs overlapping** at once, no refusals; 12 ERROR and 4 CANCELED jobs in total (not analysed). The lab's voice step already runs 4 jobs at once (`sessions/costs.csv`, "voice job ..s2000/s3000/s4000"). Scheduling wait [M] (seconds, median / max): cpu-upgrade 3 / 11; a100-large 5 / 391; h200 5.5 / 60; t4-small 86 / 425; l4x1 54 / 1,359.
- **Inputs and outputs.** [F] (a) Mount a dataset, model repo or Storage Bucket as a volume: `-v hf://datasets/<user>/<repo>:/data[:ro]`, `-v hf://buckets/<user>/<bucket>:/out` (write: no `:ro`); `Volume(type=..., source=..., mount_path=...)` in Python. https://huggingface.co/docs/hub/jobs-configuration . (b) Our existing pattern: upload inputs to the private dataset `Greattests/qrl-exp0070-job`, `hf download` inside the job, upload a tar.gz of outputs at the end (`recipe-studio/jobs/launch.py`, `studio_job.py`). Use (a) for 300 images and clips; (b) works today. Pass the token as a secret only; never print it. Ephemeral disk: 50 GB on cpu-upgrade, 1,000 GB on a100-large [F].
- **Images.** [F] "Any public or private image from Hugging Face Container Repos, or any public image from Docker Hub or another registry, works." https://huggingface.co/docs/hub/jobs-images . Lab history: cpu jobs on `python:3.13`, GPU jobs on `pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime` [M].

---

## 6. Chromium + Playwright + FFmpeg inside a Job
- **Image exists.** [F] Playwright publishes `mcr.microsoft.com/playwright/python:v1.66.1-noble` (tags list read from mcr.microsoft.com today; also `v1.66.0-noble`, jammy and resolute variants). Pin the tag to the installed Playwright version "or Playwright will be unable to locate browser executables". https://playwright.dev/python/docs/docker
- **Container flags.** [F] Playwright recommends `--init` and `--ipc=host` for Chromium, or it "can run out of memory and crash". Jobs do not expose docker flags [U]. Mitigation: launch Chromium with `--disable-dev-shm-usage` (a standard Chromium flag, my knowledge) and use `--no-sandbox` if running as root.
- **Fallback image.** [F] Playwright's own Dockerfile: `FROM python:3.12-bookworm` then `pip install playwright==1.66.0 && playwright install --with-deps` (same page). Our repo already uses `python -m playwright install --with-deps chromium` (`projects/youtube-studio/RUNBOOK.md`) and cpu jobs already run on `python:3.13`.
- **FFmpeg.** [U] The Playwright image carries only Playwright's own small ffmpeg for video recording. Our render uses libx264 (`pipeline/PIPELINE.md`), so `apt-get install -y ffmpeg` (or `pip install imageio-ffmpeg`, a static binary; the Wan job already does this) at job start. Needs root; unknown in Jobs [U].
- **Not tested in a Job.** A smoke test is about 2 minutes on cpu-basic ($0.01 an hour = under $0.001). I did not run it (spend limit $0 for this task). Do it first: launch Chromium, screenshot one page, ffmpeg `-version`, write to the bucket.
- **Splitting by paragraph chunk.** Our engine already films per paragraph and caches chunks: `shoot.py --part i n`, `render_video.py --chunks`, `prefilm.py` (`pipeline/render/engine/README.md`, `channel/ENGINE.md` line 210, `channel/PILOT_LESSONS.md` row 43). Plan: N jobs, each gets the page bundle (HTML, stills, depth maps, voice) from the dataset/bucket, films its paragraph range to one mp4 per paragraph, uploads; the main chat concatenates and does the final mux and checks. Chunk files must be byte-compatible with the local cache key.
- **Time/cost [E from M].** Local reference: 59 paragraphs in about 50 minutes on 2 CPUs (`research/process/2026-12-19_spacex_parallel_process_test.md`) = about 100 CPU-minutes. cpu-upgrade has 8 vCPU, so about 13 job-minutes, cost about $0.007. Depth-parallax pages (WebGL or heavy canvas on software GL) may cost 2-4x: budget **$0.05-0.20 per video**, 4-6 jobs, wall time about 5-10 minutes. Untested.

---

## 7. Rules that affect the plan (not asked, but they bite)
- **YouTube AI disclosure.** [F] Creators must disclose AI content that "Alters footage of a real event or place" or "Generates a realistic scene that didn't actually occur"; the "AI use" setting is used at upload. Non-realistic content does not need it. https://support.google.com/youtube/answer/14328491 . Realistic AI launch pad or Starship pictures would need the label; plainly illustrated or abstract pictures would not. Decide per image class and record it in the sources file.
- **Monetisation.** [F] The monetisation policy page lists, among examples of what is not allowed, content that "stitch together unrelated or inconsistent AI clips" and "realistic visuals tricking viewers into believing a fake celebrity death or natural disaster has occurred". https://support.google.com/youtube/answer/1311392 . Keep AI images tied to the script and never fake a real event.
- **Trademarks.** AI images of the SpaceX or NASA logos, real people's faces, or lookalike filings: avoid; generated logos are still trademarks [my reading, not researched].

---

## 8. Recommended stack and cost per video (one page)
| Layer | Choice | Licence | Cost per video [E unless M] |
|---|---|---|---|
| Archive stills and clips | NASA Image and Video Library API; Commons PD/CC0/CC BY; US-government works; **not** SpaceX Flickr | see section 1 | $0 |
| AI stills, about 300 | Z-Image-Turbo 1344x768 to 1536x864; FLUX.2 klein 4B for variety; 4 parallel a100-large jobs, 75 images each | Apache 2.0 | **$1.0-1.3** (basis [M]) |
| Depth maps | Depth Anything V2 Small (test DA3-Base); run in the same GPU jobs | Apache 2.0 | **$0.01-0.03** |
| AI video, key moments | Wan 2.2 TI2V-5B image-to-video, 3-5 clips (10 = $2.5) | Apache 2.0 | **$0.75-1.25** [M basis] |
| Render | cpu-upgrade jobs, 4-6 in parallel, Playwright image, split by paragraph chunk | MIT/Apache tools | **$0.05-0.20** |
| **Total** | | | **about $1.9-2.8** (with 10 clips about $4.3); inside the $5 video budget; a single GPU run stays under the $3 run limit |

Order of work for the next agent:
1. 2-minute cpu-basic smoke test of the Playwright image (section 6).
2. 12-image Z-Image + klein test with 3 prompts of each background type; Albert looks at a contact sheet.
3. DA V2-Small vs DA3-Base on 10 stills; pick one; check parallax at 1080p.
4. One Wan clip test at 20 vs 40 steps.
5. Then the full batch, with a timeout on every job (worst cost = price x timeout) and a `sessions/costs.csv` row per job.

## 9. Open questions
- When and why SpaceX's Flickr licence moved from CC0 (2015) to CC BY-NC 2.0 [U]; whether SpaceX would grant written permission.
- HF Jobs concurrency cap, maximum timeout, whether root and apt work in the Playwright image [U].
- Commons API filter fields and the NASA PD template, because Wikimedia rate-limited this proxy [U].
- Real per-image speed on L40S/A10G/L4 for Z-Image: only A100 is measured.
- Depth Pro's true licence (conflicting tags); DA3 Base licence in practice (card says Apache 2.0; read the repo LICENSE before use).
- SEC/EDGAR content and logo use.

## 10. Raw material
Model card JSON, licence texts and the Flickr pages were fetched to `/tmp/r1/` (scratch, not in the repo). Job statistics came from `HfApi().list_jobs()` and `list_jobs_hardware()` (read-only calls, no spend).
