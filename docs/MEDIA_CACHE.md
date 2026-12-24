# The shared picture cache (speed audit item 6, 23 Dec 2026)

`build.py` upscales every picture it uses and cuts depth layers for the moving ones. The result is the same in every work folder, so it is now made once
and reused. Code: `pipeline/render/engine/media_cache.py`. Test: `python3 tests/test_media_cache.py`
(add `YS_MEDIA_TEST_VIDEO=content/<folder>` to run it on that video's real pictures).

## What is where
- Local: `~/.cache/ys-media/<key>/` (or `$YS_MEDIA_CACHE`). Shared by every work folder and worktree on the machine.
- Hugging Face: private dataset `Greattests/youtube-studio-media`, `cache/<first 2 of key>/<key>/`. A new workspace pulls from here. Never in git.
  A build asks for its own keys by path; it never lists the dataset.
- `<key>` = sha256 of: the source picture's bytes, the depth map's bytes (layers), the source code of the functions that make the files, the versions
  of Pillow, libjpeg, libwebp (and numpy, scipy for layers), the CPU family, and the entry's layout (its file names and the code in
  `media_cache.py` that fills it). Change any of them and the entry is made again.
- No model runs in `build.py`. The depth model's output is the depth map, and its bytes are in the key, so another model or revision gives another key.
- An entry is its files plus `meta.json` with the sha256 of each. It must hold exactly the files its kind needs. A damaged or half-made entry is rebuilt.
- An entry pulled from the hub is used only if every image also decodes and has the expected width; otherwise it is built here and sent again.

## Measured (full SpaceX `build.py`, 23 Dec 2026, 2 shared CPUs)
| Run | Time | Recorded in |
|---|---|---|
| without the cache | 538 s | `memory/MEMORY.md` |
| cold (cache being filled) | 670 s | commit d88ecc1c message |
| warm (everything cached) | 9.2 s | commit d88ecc1c message |

Taken by the author on the first version of the cache, before the checks above were added; not re-measured since.

## Switches
| Setting | Effect |
|---|---|
| `YS_MEDIA_CACHE=<folder>` | another local cache folder |
| `YS_MEDIA_CACHE_HF=0` | no Hugging Face reading or writing |

The mirror is used only for a video that has `visuals/media_manifest.json` (its media already live on Hugging Face) and when a token is present.
Any fault of the mirror or of the cache prints a `media cache:` line and the build makes the files itself, as before. No build stops for it.

If reading the mirror fails (network, timeout, rate limit, token; anything but a 404), downloads not yet started are dropped, entries already
fetched whole are kept, and the mirror is not asked again in that build. Entries that only failed to download are not uploaded again; an entry is
re-uploaded only when it was fetched and failed the check. Entries new to the hub are then sent by a later build.

### A Hub that never answers
`huggingface_hub` 2.7.0 sets no timeout on its client, and `HF_HUB_ETAG_TIMEOUT` / `HF_HUB_DOWNLOAD_TIMEOUT` do not cover the lookup or the upload.
So the cache puts a wall-clock limit of its own on every Hub call (constants at the top of `media_cache.py`):

| Call | Limit | Silent Hub, measured 23 Dec 2026 (whole small build, process exit included) |
|---|---|---|
| lookup, per 500 paths | 60 s | 63 s |
| download: no further file arrives | 90 s | 93 s (393 s before, review 3) |
| download: one whole pull | 600 s | not run at full length; tested with a shortened limit |
| upload, per commit of 100 entries | 300 s | 305 s |

On a limit the build prints a `media cache:` line with what it skipped, does not ask the mirror again, and makes the files itself. An upload that
passed its limit may or may not have arrived. The waiting thread is left behind and ends with the process. A long Hub rate-limit wait (up to 300 s)
now ends at 90 s too. The download test ran with hf_xet off (`HF_HUB_DISABLE_XET=1`); a stalled xet transfer was not simulated, though the same
limit wraps it.

## Limits
- Cloud render jobs do not run `build.py`, so they gain nothing directly today. Fresh workspaces do.
- Layers use floating point maths, which can differ slightly between CPU models. An entry pulled from the hub carries the bytes of the machine that
  made it. Upscales are integer maths.
- Nothing removes old entries. To clear the local cache: `rm -rf ~/.cache/ys-media`.
- Hugging Face advises under 10,000 items in one folder, so hub entries are split over 256 folders (`cache/<2 hex>/`).
- The first 16 entries on the hub are in the old flat `cache/<key>/`. Their keys predate the layout version, so nothing reads them. They were
  not moved or deleted.
- Pictures are still built one at a time; building several at once would shorten a cold build and is not done here.
