# Voice report, video 2 (NVIDIA / Jensen Huang), gate 8, 14 Dec 2026

**Status:** takes picked and assembled; opening test render NOT made. Nobody has listened to this audio yet: every check
below is Whisper plus pitch measures. Albert's ear (and qc-inspector's listen-back) is still needed.

## Jobs and takes
Four R13 jobs (v2nv plain, v2nvs2000, v2nvs3000, v2nvs4000), 139 wavs each, from voice/lines.json (139 lines). Seed jobs
are in HF as `wav_seeds.tar`, the plain job as `wav.tar`. Take folders: /tmp/v2voice/takes_* (outside git).
`pick_takes.py` ran unchanged (it already decodes with soundfile arrays; the PyAV error did not occur). Candidates that
survived the accuracy filter: 3.4 per line on average; 15 lines had a single surviving take.
Picks (after 2 swaps): v2nv 37, s2000 31, s3000 37, s4000 34. Full per-take scores: voice/takes_v2.json.

## Assembly
hook_gaps.json = [0.20, 0.40, 0.30, 0.42, 0.0] (31x continues the sum; turn at "Yet"; quote; turn to the question).
assemble.py with N=5 hook paragraphs, -16 LUFS, no speed-up applied (0%).
**Hook 29.56 s (5 lines). Body 863.5 s = 14.39 min (134 lines).** Total 14.9 min.

## Listen check (audits/2026-12-14_listen_check_hook.txt / _body.txt)
- Hook: 0 of 5 flagged.
- Body: 47 of 134 listed; 1 NUMBER? = line 91 "...the DGX-1 in 2016...": false positive. pick_takes' Whisper
  heard the picked take as "DGX 1" (digit); listen_check heard "DGX one" (word) and cannot match a digit. All four
  takes say the prepared "D-G-X one". Needs one listen. Every other number matched.
- The remaining flags are mostly UNCLEAR? (names/words Whisper is unsure of: data, upfront, though, Kress) and ENDS RISING?/
  FLAT?/RUSHED END?. The pitch flags are largely a measuring effect: listen_check measures the last 0.9 s INCLUDING the
  pause after the line; measured on the bare take, most flagged picks fall (e.g. line 8 -29%, 13, 87 -42%). Not
  treated as faults but NOT confirmed by ear either.
- Swaps (re-assembled): line 38 "NVIDIA calls that parallel processing." s3000 (rose +26% on the bare take) -> plain take
  (fell -52%); line 115 "It says those rules..." plain -> s2000 (clarity 0.66 -> 0.98). Both no longer flagged. Other
  rising/flat/unclear candidates had no alternative that was better on every measure (the measures disagree between pyin
  runs), so they were left; they are for Albert's ear: lines 8, 16, 17, 32, 54, 71, 78, 79, 83, 107, 117, 121, 126.

## Hard names (as Whisper hears the chosen takes; all four takes agree each time)
- "first chip" (not "first ship") in lines 2, 4, 18: heard "chip". Good.
- NV1 "NV-1"/"NV1" (18, 22), Direct3D, SGI's OpenGL (22), GeForce 256 (31), GeForce 8 (40), DGX-1 (60, 91), Mellanox (63, 64, 72, 91), H100 (85), CUDA (91; "Kuda" in the heard text, its normal spelling), cuda-convnet ("KudaKonvNet", 52), Kress ("Colette Kress", 121), 10-Q ("10Q", 119, 123), Hinton, Sutskever: heard right.
- Unsure, listen first: **RIVA 128 heard "Reva 128"** (27; RIVA is said "REE-vuh", so likely fine); **Malachowsky "Malachowski", Priem "Priam"** (10; the respellings in prep_lines gave a close sound but not exact); **Krizhevsky heard "Krzyzewski", Geoffrey "Jeffrey"** (50; same sound for Geoffrey; Krizhevsky needs an ear). No name added to known_names.txt: that is only after a human hears it right.
- Line 119 (10-Q) has accuracy 0.76 on every take only because Whisper writes "10Q"; same for 123.

## Hook punches and effects
voice/hook_words.json -> hook_punch.json (3 entries: hit on "billion" 3.02 s; slammed "31 TIMES" at 9.30 s, 1.4 s hold;
slammed "MANY NEARLY DOOMED US" at 20.36 s, 1.8 s hold, gone before the cut at 22.57 s) and hook_sfx.json (hit 3.02 s,
pop 9.30 s, whoosh 13.16 s at the turn "Yet it nearly went under"). Nothing over the quote line. hook_mix.wav made
(29.56 s). hook.wav stays the plain hook; step 8 (copy hook_mix over WORK/voice/hook.wav) is for the render.

## Re-voice candidates
None required. Watch list if Albert hears a fault: line 50 (Krizhevsky), line 10 (Malachowsky / Priem), line 27 (RIVA).
Re-voice rate so far 0 of 139.

## Kept in git (as the pilot)
JSON only: lines.json, hook_gaps.json, hook_words.json, hook_punch.json, hook_sfx.json, hook_durs.json, sentences.json,
hook_sentences.json, body_sentences.json, takes_v2.json (186 KB). The wavs (hook, hook_mix, body) are in voice/ but
git-ignored (`*.wav`, `content/*/voice/*`).

## Gates
contract_check: `0 FAIL, 2 WARN (stage: voice)`; full run `0 FAIL, 2 WARN (stage: render)`, TIMINGS passes (139 sentences).
Cost of the four jobs: not logged by me (about $1.40 per README; the launching session should add it to sessions/costs.csv with this folder name).
