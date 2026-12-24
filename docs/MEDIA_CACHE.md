# The shared picture cache (speed audit item 6, 23 Dec 2026)

`build.py` upscales every picture it uses and cuts depth layers for the moving ones. The result is the same in every work folder, so it is now made once
and reused. Code: `pipeline/render/engine/media_cache.py`. Test: `python3 tests/test_media_cache.py`
(add `YS_MEDIA_TEST_VIDEO=content/<folder>` to run it on that video's real pictures).

Fix area (`ops/fix_areas.yaml`): `picture-cache` is `media_cache.py`, its test and this page. The cache's part of `pipeline/render/engine/build.py`
(where it calls `mirror_for`, `backgrounds` and `layers`) belongs to area `local-render`, as the rest of that file does: a fix there is counted there.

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

If any call to the mirror fails (network, timeout, rate limit, token, a crash of the library; anything but a 404 on a download), the mirror is not
asked again in that build: nothing more is fetched or uploaded. Entries already fetched whole are kept. An entry proven broken, and entries new to the
hub, are sent by a later build whose reads all work.

### A Hub that never answers
`huggingface_hub` 2.7.0 sets no time limit on its client, and some of its work runs in thread pools that Python waits for at exit. So every Hub call
(lookup, download, upload) runs in a short-lived process of its own (`python3 media_cache.py --hub`), which the build kills and reaps at a wall-clock
limit. Nothing of it can arrive late or keep the build alive. A Hub process whose build was itself killed ends 30 s after its limit. It gets no
stdout or stderr (its report has a pipe of its own), so a program that captures a build's output does not wait for it.

| Limit (constants at the top of `media_cache.py`) | Value |
|---|---|
| lookup, per 500 paths | 60 s |
| download: no further file arrives | 90 s |
| download: one whole pull | 600 s |
| upload, per commit of 100 entries | 300 s |
| all the waiting on the Hub in one build | 900 s |

Silent Hub, real limits, a small build from start to process exit (23 Dec 2026, three runs side by side): lookup 62 s, download 93 s, the file upload itself 302 s.
Before: lookup and upload waited for ever, a download 393 s.

On a limit or a fault the build prints a `media cache:` line with what it skipped and makes the files itself. An upload that was cut off may or may
not have arrived. A long Hub rate-limit wait (up to 300 s) ends a pull at 90 s. A stalled hf_xet transfer is not in the tests; the same process
limit covers it.

## Limits
- Cloud render jobs do not run `build.py`, so they gain nothing directly today. Fresh workspaces do.
- Layers use floating point maths, which can differ slightly between CPU models. An entry pulled from the hub carries the bytes of the machine that
  made it. Upscales are integer maths.
- Nothing removes old entries. To clear the local cache: `rm -rf ~/.cache/ys-media`.
- Hugging Face advises under 10,000 items in one folder, so hub entries are split over 256 folders (`cache/<2 hex>/`).
- The first 16 entries on the hub are in the old flat `cache/<key>/`. Their keys predate the layout version, so nothing reads them. They were
  not moved or deleted.
- Pictures are still built one at a time; building several at once would shorten a cold build and is not done here.
