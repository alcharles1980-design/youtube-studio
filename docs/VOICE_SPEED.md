# Voice speed: the voice round (speed audit #7), 23 Dec 2026

## Verdict
- **The voice round is the default and its picks are the reference** (Albert, 23 Dec 2026 ~20:25 ET, question card: "Cloud picks (Recommended)").
  The listen-back check still gates every take.
- **Wall time goal met in trial: about 10 minutes** against about 28 (E for the full round; 2 jobs of the 12 were run).
- The picks are not those a run on this machine would make: **10 of 63 differ** on the same wavs (measured below). That was accepted with the decision.
- `launch_job.py PREFIX LINES.json` is the round (`--round` still accepted). `--single` is one unscored job, for test takes only.
  `pick_takes.py` here needs `--local "why"`, marks its rows `scored: here` and never writes over cloud picks (`scored: cloud`).
- Not yet run: a full 12-job round.

## How a round works
- `launch_job.py P LINES.json [--jobs-per-seed 3] [--go]`: 4 takes x 3 = 12 jobs. Jobs are split by line, not by seed: each makes all four
  takes of its lines, so it can apply the per-line rules (accuracy cut, spoken forms) itself. Same number of takes per job as splitting each seed in three.
- In the job: synthesis, upload `wav/`, then `pick_takes.py --score` in a Python 3.13 venv with the workspace's package versions, upload `scores.json`.
- `--collect PICK_DIR --wait`: ACTUAL rows, `pick_takes.choose()` over all scores, download of the picked wavs only.
- **A job is what it voices** (23 Dec 2026, after review): each line has an audio key (spoken text, row, take seeds, settings, clip, engine,
  `AUDIO_RULE`); takes are on the dataset under `cas/voice/<key>/`, scores beside them as `score_<scorer key>.json` (scoring code, pins, the line's
  written text and the dates and names it is listened for). What is finished is asked of the dataset, what is out of the hub's job list, money is
  booked from the hub's record. A split, prefix, folder name, clone, `--again` or a fix to `job_full.py` never pays for finished audio again; a
  scorer change runs a score-only t4-small job (the same CPU type as the voice jobs, so scores stay comparable; 252 takes: about 20 min, $0.12).
- Money: worst case 12 x 30 min x $0.40/h = $2.40 (run limit $3); the whole of what is to be launched is checked as each job is (open jobs at their
  worst case) before the first; one ESTIMATE and one ACTUAL a job. A download or hub error stops the step and changes nothing. Two machines asking
  at the same moment both launch, and the younger job cancels itself (a cancelled job with no running time is booked at its worst case, $0.20).
- Not covered: a job killed at its timeout during synthesis leaves no takes (about 8 of 30 minutes used in trial); after a change to the
  synthesis lines of `job_full.py`, raise `AUDIO_RULE` or old audio is served (a test watches those lines).

## Measured (t4-small, job timers)
| What | Value |
|---|---|
| Job with 6 passages x 4 takes (12 real v4 passages in 2 jobs) | 7.5 and 8.2 min running |
| Of which: model load / synthesis / scoring | 95 s / 262 s / 85-127 s |
| `--collect` | 10 s |
| Queue before start | 2 s to 340 s (the hub's, varies) |
| Today (19 Dec): 4 jobs | 12.9-13.3 min running, then local picking |
| Local picking, 63 passages, 2 CPUs (other load) | 1213 s and 1491 s |
| Full 252-take scoring on one t4-small host | 1021 s |
| 12 concurrent t4-small jobs | not tried (7 is the most seen) |
| Cost of a full round | about $0.60-0.65 (E: 12 x about $0.053) against $0.35 |

## Same picks? (real SpaceX v4 takes, `Greattests/cu-tts-test` spxb*)
| Comparison | Result |
|---|---|
| Today's script here, now, in v4's two halves, against v4's recorded picks | 0 of 63 differ |
| One run over 63 against v4's two halves | 1 differs (line 32, where the second half began) |
| Refactored `pick_takes.py` here against the old script | 221 kept takes: 0 fields differ, 0 picks differ |
| Same wavs scored on the job (t4-small, Xeon 8259CL) | **10 of 63 picks differ**; pitch measures equal, Whisper's numbers not |
| Synthesis in a round against v4 (48 takes) | same audio within 6e-6 |

### Cause (probes, 4 takes, layer by layer)
- Audio features: numpy's OpenBLAS picks kernels by CPU and thread count. `OPENBLAS_CORETYPE=Haswell` + 1 thread made them identical.
- Whisper's encoder and decoder (CTranslate2 with Intel MKL): still different with identical features, with `MKL_CBWR=AVX512` or `AVX2`, at 1 or 2 threads.
  `COMPATIBLE` and no-MKL were not measured on the job (the last probe timed out). No tested setting gave equality, so no setting is pinned.
- Job to job on the same settings gave identical values, so cloud scoring is repeatable on that hardware.

### How firm are picks anyway?
On the job, audio that differed by at most 6e-6 (two syntheses of the same seeds) gave **4 of 12 other picks**. Near-ties are decided by noise in
Whisper's word probability (`clar` moved by up to 0.42).

## The choice Albert made
Offered: (1) cloud picks as the standard (about 10 minutes a round, about +$0.30), (2) today's picks (about 30 minutes). He chose 1.

## Prosody measures (measure only)
Each take in `takes.json` / `scores.json` has `prosody`: per sentence (split where Whisper punctuates) median F0, range, loudness, rate, gap; per take
level SD, median pitch step, rate CV, loudness SD, pauses. F0 is pick_takes' pyin, not the yin of the v5 research baseline, and a passage has few
sentences, so these are not comparable with that baseline's whole-film figures. `own()` and `jump()` never read them.

## Trial spend (tooling)
$0.32 over 7 jobs (rows `tooling:` + `[tooling-voice-speed]` in `sessions/costs.csv`): **above the $0.30 asked for**, by the last probe running to its
timeout. No video budget was billed.
