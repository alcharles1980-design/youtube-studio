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
- Money: worst case 12 x 30 min x $0.40/h = $2.40 (run limit $3); one ESTIMATE and one ACTUAL a job; restart adopts; a failed job alone is relaunched. A done job is never paid again, with `--again` or after a fix to `job_full.py`: another prefix voices anew.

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

# The listen-back as a cloud job (plan item P14), 23 Dec 2026

`python3 pipeline/voice/listen_cloud.py content/<video> [--audio OUT] [--parts hook,body] --go`, after the takes are collected and assembled; the
same command again collects. One `cpu-upgrade` job runs `pipeline/qa/listen_check.py`, unchanged, on the assembled narration (uploaded to the
media dataset): full pass and close listen of each part, two at a time. **The cloud reports are the record.** A failed job is fixed and run again
in the cloud. It listens to the exact audio the render uses; it does not re-assemble in the cloud (the cut points come from Whisper and could move).

## Measured (SpaceX full video narration of 19 Dec: 5 hook + 158 body sentences, about 14 minutes of audio)
| What | Value |
|---|---|
| Cloud, first try | 812.9 s in the job, 15.47 min billed, $0.0077 |
| Cloud with `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=4` (kept) | 488.2 s in the job (hook 11 + 24 s, body 171 + 455 s), 9.73 min billed, $0.0049 |
| Local, same files (box busy, load 4-14: upper bound) | 1442 s: hook 110 + 33 s, body 432 + 867 s |
| Local `assemble_joined.py body`, 60 passages (load about 6: upper bound) | 446 s (timing only: the clips were another draft's pick) |

## Same flags? Cloud (kept settings) against this machine
| Report | Lines flagged cloud / here | Lines that differ |
|---|---|---|
| Hook full, hook close | 1 / 1, 0 / 0 | none |
| Body full | 37 / 36 | 13 |
| Body close | 6 / 5 | 1 (494.1 s `FORM? name: Anthropic`, cloud only) |

- This machine's run today gave the same flag lines as the committed 19 Dec reports: the differences are the other CPU.
- **One `NUMBER?` in every route**, the same line (600.8 s): the script says "29 cents", Whisper writes "$0.29". The words are right; the number
  check does not read "N cents" as $0.N. The 19 Dec report has it too. The check was not changed here.
- Body full, flag only in the cloud (seconds): 302.67 UNCLEAR? internet; 365.97 RUSHED END? business; 384.41 UNCLEAR? losing; 423.62 UNCLEAR? shares, sale.
- Only here: 389.21 UNCLEAR? When; 488.03 RUSHED END? August; 705.49 RUSHED END? power.
- Both, worded differently: 0.0 (UNCLEAR? Service / internet); 432.22 (cloud adds UNCLEAR? taken); RUSHED END? seconds differ by 0.02 at 443.1, 538.19, 864.88, 904.61.
- The cloud can therefore miss a line this machine would flag, and the reverse. Accepted as for the picks: flags are "listen to this".

