# Redesign: the shared picture cache (area picture-cache, frozen 23 Dec 2026)

Why frozen: every review with a REAL fault (docs/reviews/pcache_review1.md to 4) found the cache trusting something it did not control: the file
set of an entry, the library's exception classes, its time limits, and last its own threads ending (a pool inside `create_commit` held the process).

## Goal
Make each derived picture once. The cache is an optimisation only: with it, without it, or with any part of it broken, `build.py` produces the same files and ends.

## Non-goals
Pruning, parallel building of pictures, cloud render jobs, resuming a cut-off transfer, finishing an upload after the build.

## Invariants (they hold up to and including process exit, for every kind of fault)
1. A file placed in the work folder comes from an entry whose file set is exactly what its kind needs, each matching its sha256. An entry from the Hub also decodes at the expected width.
2. No `huggingface_hub` or hf_xet code that talks to the Hub runs in the build process. Each call runs in its own process, killed and reaped at a wall-clock limit that `media_cache.py` owns (`Hub._job`). So nothing of a call is waited on at exit, and nothing of it arrives later.
3. After any failed call (error, limit, death of the Hub process), nothing more is asked of the Hub in that build: no lookup, no download, no upload. The one thing that is not a failure is a 404 on a download.
4. The total waiting on the Hub in one build is bounded (`BUDGET_S`).
5. A fault of any kind, `Exception` or not, never stops the build, and prints a `media cache:` line saying what was skipped.
6. A Hub process whose build was killed ends by its own alarm.

## States of the mirror in one build
`up` -> (any failed call) -> `down`. There is no way back within the build. A later build sends what this one did not.

## Failure cases
| Case | Result |
|---|---|
| Hub refuses, errors, is offline or rate-limits | the call fails at once or after the library's retries; build locally |
| lookup never answers | killed at 60 s, then local |
| no further file for 90 s, or one pull over 600 s | killed; keep the entries that arrived whole, build the rest |
| upload never answers, on any of its requests | killed at 300 s; it may or may not have arrived |
| the Hub process panics, is killed or dies | reported as HubProcessDied or by the fault's name; build locally |
| every call just inside its limit | the build's total (900 s) ends it |
| damaged or partial entry, local or Hub | rebuilt; a broken Hub entry is uploaded again by a build whose reads all worked |
| local cache folder unusable | both old build functions do the work |

## Known costs and open points
- One new Python interpreter per Hub call (about 2 lookups, 2 pulls and one per 100 entries uploaded in a build).
- A rate-limit wait over 90 s ends a pull that would have completed.
- A stalled hf_xet transfer is not in the tests; the process limit does not depend on it.
- Two machines can upload the same key; either copy is valid.
- A test's fake Hub is run by `os.fork` instead of a new interpreter (`Hub._start`); everything else is the same code. The silent-server tests run the real path.
- Linux only (`fcntl`, `os.fork`, `SIGALRM`), as before.

## What is removed
The `ThreadPoolExecutor` in `Hub.pull`, `_bounded` and every Hub call on a thread of the build process; reliance on the library for time limits, thread ends or exception classes outside its own process.

## Where it is tested
`tests/test_media_cache.py`: a local server that accepts and never answers (lookup, download, upload commit, the file upload itself), with the real
client in its own process; a panic and a killed Hub process at each of the three stages; a download that writes after its limit; the build total;
a build killed while its Hub process waits.
