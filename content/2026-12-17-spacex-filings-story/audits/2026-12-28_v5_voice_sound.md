# v5 voice: "distant" and "a breath before speaking" (Albert, 28 Dec 2026 00:46 ET), sample A3
Files: /home/claude/v5_handoff/voice_sample_A3.wav, listen/4 voice A clean and close.mp3, listen/5 voice A raw take.mp3. Cost $0; no new takes.

## Where the distance came from (A's own four takes, one step at a time)
| Step | clarity (harmonics-to-noise, higher is closer) | early fade ms (20 dB) |
|---|---|---|
| 1 raw engine takes | 8.74 | 42 |
| 2 + EQ, compressor | 8.65 | 52 |
| 3 + tempo change (rubberband) | 8.01 | 65 |
| 4 + echo aecho 18 ms (copy at -26 dB) | 7.98 | 65 |
| 5 + brown noise (-48 dB) | 7.98 | 65 |
| 6 + gain, limiter | 7.98 | 60 |
Sample A as heard: 7.69 (B 8.13). Compare: Buffett v6 narration 8.75, v4 8.5, the reference clip 9.88, A3 8.51.
The time stretch is the one large loss. The echo measures as next to nothing; it is removed anyway. The raw takes measure like the approved Buffett narration, so no new batch.
The band 5-12 kHz of A was 1-2 dB under v4 (no dynamic loudnorm, plus the stretch); A3 adds a gentle 2 dB treble and 3.5 kHz presence. s level: raw -12.6, v4 -6.8, A -7.7, A3 -9.8 dB.

## A3
Same four takes as A. No stretch, no pitch change, no echo, no added noise, pauses are silence. 11 breaths and mouth noises muted (found by level, spectrum, voicing); medium.en hears every word; listen_check 0 flags; close listen 5 of 5.
Pauses 0.16 to 0.67 s measured, one 0.87 (before NASA's deal). Length 52.3 s (v4 51.1, A 56.0). -16.2 LUFS, peak -1.9.
Pitch movement is A's (no other take was swapped in). join_check still says "pasted-like" (WARN): it reads long pauses and pitch level changes between sentences; nothing was flattened to silence it.

## The check
pipeline/qa/sound_check.py. Breath-like sounds: A 9, B 13, A3 0; its times match the ones measured by hand. But v4 has 16 and the Buffett narration he approved has about 397 in 16 minutes, so removing them all is a change from what he approved.
Clarity limit 8.3 separates A (7.69) and B (8.13) from v4, Buffett and A3; the margin for B is small. Fade does not separate the faulted samples.

## Only his ear can settle
1. Whether "distant" is now gone, or is partly the engine's own voice (file 5 is the raw engine: the same complaint there means a new reference or engine, a blind test and his yes).
2. Whether silence in the pauses sounds natural or "gated".
3. Whether the s sounds are comfortable.

## Full narration (not launched)
`pipeline/voice/directed.py` prepare / launch / fetch / assemble, version A: 81 passages, 6 takes each, 8 jobs, timeout 1500 s: worst $1.33 (+$0.17 for one retake job = $1.50). Expected about $1.05 and 20 minutes. Estimated video length about 16.0 min. Word times are made in the job on the GPU (new, never yet run; if it fails, assemble transcribes here, about 45 minutes).
After assembly: listen_check (full, close), sound_check, monotony_gate, join_check, then anchor_punches.py for the hook ("paid" replaced by "somewhere" in hook_words.json).
