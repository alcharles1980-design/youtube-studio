# Redesign: the shared picture cache (area picture-cache, frozen 23 Dec 2026)

Why frozen: three reviews in a row found one REAL fault each (docs/reviews/pcache_review1.md to 3). All three were the same class: the cache
trusted something it did not control (the file set of an entry; the library's exception classes; the library's time limits).

## Goal
Make each derived picture once. The cache is an optimisation only: with it, without it, or with any part of it broken, `build.py` produces the same files.

## Non-goals
Pruning, parallel building of pictures, cloud render jobs, resuming a cut-off transfer, ending a waiting thread (Python cannot).

## Invariants
1. A file placed in the work folder comes from an entry whose file set is exactly what its kind needs, each matching its sha256. An entry from the Hub also decodes at the expected width.
2. No Hub call is waited on without a wall-clock limit owned by `media_cache.py`; no limit depends on `huggingface_hub` settings or exception text.
3. Only a 404 means "not there". Any other error or a passed limit: the mirror is not asked again in that build.
4. After a failed read, nothing is uploaded except entries fetched whole and proven broken.
5. A fault in the cache or mirror never raises into the build, and prints a `media cache:` line saying what was skipped.
6. A thread left behind is a daemon, writes only into its own temporary folder or the Hub, and what it brings late is not used.

## States of the mirror in one build
`up` -> (error or limit on lookup, pull or upload) -> `down`. There is no way back within the build.
Exception: a non-stall upload error (a read-only token) leaves it `up`; it returns at once and costs one more try.

## Failure cases
| Case | Result |
|---|---|
| Hub refuses, errors, is offline or rate-limits | read fails at once or after the library's retries; build locally |
| lookup never answers | 60 s per 500 paths, then local |
| no further file for 90 s, or one pull over 600 s | keep the entries that arrived whole, build the rest |
| upload commit never answers | 300 s, then local cache only; it may or may not have arrived |
| damaged or partial entry, local or Hub | rebuilt; a broken Hub entry is uploaded again |
| local cache folder unusable | both old build functions do the work |

## Known costs and open points
- The limits are per call. A Hub that answers each lookup just under 60 s is not cut off by any total.
- A rate-limit wait over 90 s now ends a pull that would have completed.
- A stalled hf_xet transfer was not simulated; the same limits wrap it.
- A left-behind thread may still write into its temporary folder after it is removed; `_sweep` deletes leftovers after a day.
- Two machines can upload the same key; either copy is valid.

## What is removed
The `ThreadPoolExecutor` in `Hub.pull` (its threads are joined at exit, so a stalled download held the process); reliance on the library for time limits.

## Where it is tested
`tests/test_media_cache.py`: a local server that accepts and never answers (lookup, download, upload), with the real client, in its own process.
