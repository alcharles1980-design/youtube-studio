Area: cloud-render
REAL findings: 0
Reviewed: commit 85c97e70 against e4c1cdf3, ops/film-fast, round 2 (fresh confirmation), 24 Dec 2026

Commands ran in a detached worktree of 85c97e70 through slot.sh, on the tests' fake hub. "Probe" = my own script (deleted with the scratch); its result line is quoted.

| id | label | kind | file:line | exact command and what was seen |
|---|---|---|---|---|
| F1 | CLOSED | logic (record's frames against the page sent) | cloud_render.py:602-632 (`_as_now`, `_continue_launch`) | Probe: 6 kill points (at the upload, after the upload, before and after job 0's launch, before and after job 1's) x 7 page changes (none, longer, shorter, paragraph removed, added in the middle, split, camera move), then `launch_step` + `render_step`. The fake job read the bundle and jobspec actually SENT and wrote down which paragraph of that page owned its frames. 28 of 42 finished: `wrong []`, `twice 0`, labels unique, in every one. Example: `upload split jobs 4 chunks paid 5 twice 0 wrong [] ok`. The other 14 (killed before a `run_job` reply, no job with that label listed) stopped on the "it may exist" mark: nothing new launched, nothing wrong cached; this is the older design. A chunk that left the page can stay in the cache folder when its job was already launched (`cached-not-in-page 1` or `2`), but cloud_tail.py:91-99 joins only the current plan's keys, so it never enters the film (by reading). |
| F2 | CLOSED | guard dodged (second paid launch) | cloud_render.py:976 | Round-1 case in 4 spellings (busy once, busy 3 times, busy twice + camera change, busy once + later paragraphs moved): `flags [False, ...] jobs 4 -> 4 STOP` in all. Real cloud_runs.lock held by another client that closes the run as failed while the render sleeps: `jobs 4 -> 4 STOP`. Two renders on one folder: `jobs 4 -> 4 ['STOP', 'STOP']`. Killed after the hub accepted, before the record: adopted, no chunk paid twice (the after0 and after1 rows of F1). A stale HEAVY lock was not probed. |
| F3 | CLOSED | stale view shown as live | cloud_render.py:109, 214-219 | Both films fail: exit 1, `0/2 chunks, 0/12 frames; 2 FAILED` and `chunk 1 FAILED: exit status 9 ; frames 100 to 106`. One fails: `1/2 chunks, 6/12 frames; 1 FAILED`. |
| F4 | CLOSED | tests that cannot fail | tests/test_cloud_fast.py | `if relaunched` -> `if False`: test_chunks_still_missing... RED. Parity branch removed: test_a_continued_parity_run... RED. |
| F5 | CLOSED | failure path | cloud_render.py:959-968; render_video.py:168-170 | The named test passes: the error names the run, says "are OUT" and gives the retry command; with nothing launched the original error is raised. Text -> plain raise: RED. Call site removed: RED (that half is a source-text match; no real render was run). |
| F9 | CLOSED | two parts disagree | docs/PIPELINE.md:74 | `timeouts()` x price x 2 for 60,000 frames: 4 jobs $0.192, one chunk $0.737. The doc says $0.19 and $0.74, and now says that `est_usd` holds the expected cost. See N2 for 8 jobs. The `plan --jobs 12` half of F9 is older and not claimed as fixed. |
| N1 | safe-but-noted | tests that cannot fail | cloud_render.py:626-628 | Three lines of the added timeout code have no test: `new >` -> `new !=` (never lowered), the `--timeout` cap on the raise, and the `rec['worst']` update. Each broken in turn leaves the four continued-launch tests and the older half-launched test GREEN. Behaviour is right today: saved 5000 stays 5000; continued with `--timeout 600` stays 600; `rec worst 0.06` after the raise. |
| N2 | cosmetic | two parts disagree | docs/PIPELINE.md:74 | "Split over 4 to 8 jobs would be about $0.19": 4 jobs is $0.192, 8 jobs is $0.240 (the 30 min floor). Far under every limit. |
| N3 | safe-but-noted | two parts disagree | cloud_render.py:626-628 | A run started with a lower `--timeout` (saved [600, 600]) and continued without it goes to [1800, 1800]: the record does not remember that a person set the cap. It is printed and re-checked by the guard; $0.01 -> $0.03 a job. |
| N4 | safe-but-noted | guard scope | cloud_render.py:637-640 | On a continued launch the guard's worst case covers only the jobs launched now; a job already out counts by its ESTIMATE row, not its worst case. Older than this change; cents. By reading. |

Scanner ignore line: confirmed. Line 235 of tests/test_cloud_fast.py in 08d33fd0 is `c = dict(plan[2], key='parity2x10s3', ...)`: the literal is the sample-chunk name that `parity()` builds (paragraph 2, 10 frames, start 3), a test label and not a credential. The entry is `08d33fd0b4a32326f671bbc1c50295d438e67cfa:tests/test_cloud_fast.py:generic-api-key:235`: one full commit id, one file, one rule, one line, nothing wider; the only other line added is its comment. 118f8b39 later replaced the literal with a built string. A pattern search of the diff's added lines (key/token/secret/password assignments, hf_, sk-, AKIA, strings of 32+ characters) found only the ignore line's own commit id. gitleaks itself is not installed here and was not run.

## The addition: a saved timeout is raised, never lowered
It cannot pass the spend guard silently. The raise comes BEFORE the guard, and the guard gets the new figure: saved [600, 600] -> `guard worst [0.06]`, launched [1800, 1800], and it prints `timeout raised from 600 s to 1800 s (... its ESTIMATE row names the old one)`. With the video budget forced to $0.03: `REFUSED ... worst case $0.06 would pass its $0.03 video budget`, rc 2, launched []. The ESTIMATE row's text keeps the old worst case, as the message says; a grep found no code that parses that text for money.

## Fix lines removed one at a time
14 mutations of the F1 to F5 fixes and the timeout raise: every named test went RED (frames, bundle re-send, jobspec re-send, parity place, parity kept, F2 `held`, F2 first call, F3 count, F3 status, F3 FAILED number, F4 bound, F5 text, F5 call site, timeout raise). 3 more on the addition stayed GREEN: N1.

## Also checked
- `python3 tests/test_cloud_fast.py`: 23 of 23 ok. test_cloud_render.py: all good. test_cloud_regressions.py: all good (61 tests).
- Ordinary flow, with real ffmpeg chunks and the real fetch and decode check: `launched True left 0 jobs 4 state closed`, nothing refused; the same command again: 4 jobs still, nothing launched.
- The whole fix diff was read once; nothing new that is REAL.

## Not checked
A real hub, job or render; a stale heavy lock; a page edited in the moment between reading the plan and packing the bundle; test_cloud_tail.py and test_cloud_harden.py as whole files; the main merges; gitleaks itself.

Patch: none required. For N1, one extra test (saved 5000 stays 5000, `timeout=600` caps the raise, `rec['worst']` follows) would close it.

Scratch /tmp/rev-film2 (worktree) and /tmp/rev-film2-probe removed. No Hugging Face job, no paid call, no push, no edit of a work copy.

Verdict: PASS
