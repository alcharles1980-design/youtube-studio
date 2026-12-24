# The cloud tail: what you see while it runs (23 Dec 2026, plan items P1, P2, H6, H7)

The full render's last job (`pipeline/render/cloud_tail.py`; the overview is in `docs/PIPELINE.md`).

- **First version first.** The job makes the master, the phone copy, then every check (`final_check`, number holds, pace), puts `tail/<key>/first.json` on the dataset, and only then encodes the upload copy (needed at publish time). The waiting client fetches the phone copy, the reports and the phone copy's record and prints `FIRST VERSION READY at <time>` with the verdict, then waits for the upload copy. If the upload copy fails, the first version stays in the work folder.
- **Never silent.** The client prints one status line a minute; the job prints at least one line every 30 s, in the long encodes and uploads too.
- **Narration.** `voice/hook.wav`, `hook_mix.wav`, `body.wav` are on the dataset and listed with sha256 in the video's `media.json`, so a machine with no run folder gets them. A cloud render does this; after voice assembly run `python3 pipeline/render/cloud_tail.py narration content/<folder> [WORK]` and commit `media.json`.
- **Few dataset commits** (the hub allows 128 an hour for the whole dataset). One run makes 5 to 7: the job's spec; the inputs the dataset lacks and the narration (each only when needed); the master; the first version (phone copy, reports, `first.json` in ONE); the upload copy; the log and result in one. A commit refused with 429 is waited out inside the job (up to 32 min).
- **Waiting is said.** A wait for this machine's heavy lock prints a line a minute.
- **Lookups.** The client looks up only the inputs' own `cas/` names and the film folders this work folder knows, not all of `cloud/` and `cas/`.

## Parity run of the new order (23 Dec 2026, 22:37 to 23:03 ET; job 6b2c93841ba84414f28db17a, $0.0129)
SpaceX v4, the stage-6 chunks, against stage 6 (job key d1ecda71): master sha256 equal, phone copy sha256 equal, `final_check.json` / `.md` and `chapters.json` equal, the 24 pace lines equal (714 changes, FAIL, the known state of that cut), exit 1 both, 30,285 frames in all three films. The upload copy differs in bytes (it is not byte-stable between machines). **First version ready at job second 528 (8.8 min; 9.2 min after the launch); before, nothing came back until 29.8 min.** Upload copy at job second 1472 (24.5 min).
