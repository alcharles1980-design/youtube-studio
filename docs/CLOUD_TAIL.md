# The cloud tail: what you see while it runs (23 Dec 2026, plan items P1, P2, H6, H7)

The full render's last job (`pipeline/render/cloud_tail.py`; the overview is in `docs/PIPELINE.md`).

- **Three jobs at once.** a: master + `final_check` + number holds. b: the upload copy (needed at publish time). c: the phone copy + pace. Each has its own paid record and log (`tail/<key>/<part>/`). A part that fails leaves the others' results; the next run launches only what is missing. The three masters must be the same bytes or nothing is taken. The worst case of all three is checked before the first launch.
- **First version first.** As soon as a and c are done the waiting client fetches the phone copy, the reports and the phone copy's record and prints `FIRST VERSION READY at <time>` with the verdict, then waits for the upload copy. If the upload copy fails, the first version stays in the work folder.
- **Never silent.** The client prints one status line a minute; the job prints at least one line every 30 s, in the long encodes and uploads too.
- **Narration.** `voice/hook.wav`, `hook_mix.wav`, `body.wav` are on the dataset and listed with sha256 in the video's `media.json`, so a machine with no run folder gets them. A cloud render does this; after voice assembly run `python3 pipeline/render/cloud_tail.py narration content/<folder> [WORK]` and commit `media.json`.
- **Lookups.** The client looks up only the inputs' own `cas/` names and the film folders this work folder knows, not all of `cloud/` and `cas/`.

## Parity run of the new order (23 Dec 2026, 22:37 to 23:03 ET; job 6b2c93841ba84414f28db17a, $0.0129)
SpaceX v4, the stage-6 chunks, against stage 6 (job key d1ecda71): master sha256 equal, phone copy sha256 equal, `final_check.json` / `.md` and `chapters.json` equal, the 24 pace lines equal (714 changes, FAIL, the known state of that cut), exit 1 both, 30,285 frames in all three films. The upload copy differs in bytes (it is not byte-stable between machines). **First version ready at job second 528 (8.8 min; 9.2 min after the launch); before, nothing came back until 29.8 min.** Upload copy at job second 1472 (24.5 min).

## Parity runs of the three jobs (24 Dec 2026, SpaceX v4, stage-6 chunks)
Both runs: the three master sha256 equal each other and stage 6's; phone copy sha256, `final_check`, chapters and pace lines equal; 30,285 frames; exit 1.

| Run | First version (job second) | Upload copy (job second) | Cost | Note |
|---|---|---|---|---|
| one job (ship 1) | 528 | 1472 | $0.0129 | |
| three jobs, run 1 | 966 | 769 | $0.0195 | chunks not stamped by the test setup, so every job decoded all 58 again: not comparable |
| three jobs, run 2 | 504 | 1072 | $0.0187 | launches are about 30 s apart, so add about 1 min of wall time |

So three jobs have NOT been shown to bring the first version sooner; they bring the upload copy sooner. Cloud hosts differ by up to 2x (phone encode 198 to 433 s). Not tried: job b (not a) puts the master on the dataset, which takes about 2 to 3 min off job a.
