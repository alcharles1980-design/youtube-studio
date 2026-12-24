# The cloud tail: what you see while it runs (23 Dec 2026, plan items P1, P2, H6, H7)

The full render's last job (`pipeline/render/cloud_tail.py`; the overview is in `docs/PIPELINE.md`).

- **First version first.** The job makes the master, the phone copy, then every check (`final_check`, number holds, pace), puts `tail/<key>/first.json` on the dataset, and only then encodes the upload copy (needed at publish time). The waiting client fetches the phone copy, the reports and the phone copy's record and prints `FIRST VERSION READY at <time>` with the verdict, then waits for the upload copy. If the upload copy fails, the first version stays in the work folder.
- **Never silent.** The client prints one status line a minute; the job prints at least one line every 30 s, in the long encodes and uploads too.
- **Narration.** `voice/hook.wav`, `hook_mix.wav`, `body.wav` are on the dataset and listed with sha256 in the video's `media.json`, so a machine with no run folder gets them. A cloud render does this; after voice assembly run `python3 pipeline/render/cloud_tail.py narration content/<folder> [WORK]` and commit `media.json`.
- **Lookups.** The client looks up only the inputs' own `cas/` names and the film folders this work folder knows, not all of `cloud/` and `cas/`.
