# Proof that a voice job runs from our copy of the engine weights (30 Dec 2026)

**Result: it works.** A test, not a take: nothing of it is in the film, its lines or its takes.

## Run
- Copy: `Greattests/voice-engine-chatterbox-copy` (private), revision `ffe8d751a260b0d708fcfa32d62683846cc1fbb7`.
- Job `6b34af17d7c8c7969f526951`, prefix `spxcopyproof`, t4-small, 2.42 min, $0.016, through the launcher's guard.
- Passage: v7 passage 79, take `079_01r13` (seed 3000, exaggeration 0.7, cfg 0.38), the same text.
- `launch_job.py` does not pass `CHATTERBOX_WEIGHTS` / `CHATTERBOX_REV` to the job. A wrapper added the two variables (and a cache listing after the run) to the job request; no repo code changed.
- Job log: `engine 0.1.7 Greattests/voice-engine-chatterbox-copy ffe8d751a260`.

## Compared with the take from the original weights
| | original | copy |
|---|---|---|
| Words (the job's Whisper small) | same | same |
| Length | 233,280 samples, 9.72 s | 233,280 samples, 9.72 s |
| Level (RMS) | -18.01 dBFS | -18.01 dBFS |
| Median pitch | 147.04 Hz | 147.04 Hz |

Not bit-identical: the samples differ by at most 0.0000017 of full scale (about a twentieth of one 16-bit step), which is GPU arithmetic noise, inaudible. The check of 13 Dec saw the same size of difference between two runs on the original weights.

## Files in the copy against the original revision `5bb1f6ee58e5`
The five engine files have the same size and hash. The copy also holds the 0.1.7 wheel and source, the licence and the original README.

## What the job still downloads from elsewhere
- **Weights from the maker: nothing.** The cache after the run held only our copy, plus `openai/whisper-small.en` (word times only, made after the takes).
- **The package from the maker: yes.** `job_full.py` runs `pip install chatterbox-tts==0.1.7` from PyPI. It does **not** install the wheel saved in the copy.
- **`resemble-perth==1.0.1`** (the maker's watermark package) comes from PyPI as a dependency and is **not** in the copy.
- torch, transformers, diffusers and the other libraries come from PyPI; the Docker image comes from its registry. None is in the copy.

**So the copy alone saves us if the weights go, not if the package goes.** To close that: (1) `job_full.py` falls back to the wheel in the copy when PyPI fails; (2) add the `resemble-perth` wheel to the copy; better, keep a saved image or a full wheel set. None of this is done or tested.

## Update, 30 Dec 2026: the package gap is closed (engine and perth from the copy)
- New full revision of the copy: `1625f89ea19608d2234b02c1c5a32efb063077f1`. Added: `package/resemble_perth-1.0.1-py3-none-any.whl` and its MIT licence. No earlier file changed, except that the hub added one LFS line for the wheel to `.gitattributes`. The repo is still private.
- New switch `launch_job.py --from-copy`, off by default, on branch `ops/voice-copy-dec30` (commit b0284365, not pushed), with tests on the fake hub.
- Proof job `6b34b3a4d7c8c7969f527247` from that branch, same passage and seed: 2.55 min, $0.017. The job's package list shows `chatterbox-tts` and `resemble-perth` installed from the copy's wheel files, not from PyPI; engine line `0.1.7 Greattests/voice-engine-chatterbox-copy 1625f89ea196`. Same length and level; samples within 0.0000014 of full scale of the original take.
- **Still from elsewhere:** the other Python packages (PyPI) and the job image; `openai/whisper-small.en` for word times. The small ones that could vanish and their versions are listed in `pipeline/voice/README.md` on that branch. The "this comes from PyPI" points above for the two maker packages no longer apply when the switch is on.
- The job's cost rows are on `ops/voice-copy-dec30`.
