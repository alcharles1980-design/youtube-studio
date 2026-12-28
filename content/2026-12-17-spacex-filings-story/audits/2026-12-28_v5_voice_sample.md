# v5 voice sample, paragraphs 6-9 (script words unchanged), 28 Dec 2026 UTC
Files (workspace): /home/claude/v5_handoff/voice_sample_v4.wav, voice_sample_A.wav, voice_sample_B.wav.
Engine: the channel's Chatterbox voice (pinned), 96 takes, job 6b31e8ec16600d2fc6ec429d, $0.156; takes: Greattests/cu-tts-test spxv5s/wav.tar.
Direction: voice/v5_sample_direction.json + voice/v5_sample/build.py. Settings other than R13's 0.65/0.35 are used: Albert's yes is needed to adopt them.

## Numbers (8 sentences; monotony_gate.py measures; limits are provisional, ours, not Albert's)
| Measure | limit | v4 | A | B |
|---|---|---|---|---|
| pitch spread between sentences, sd st | 1.8+ | 0.60 | 0.90 | 2.20 |
| pitch spread p10-p90, st | 4.5+ | 1.3 | 2.2 | 5.8 |
| pitch step neighbour, median st | 1.5+ | 0.66 | 1.15 | 3.76 |
| pitch range inside the whole clip (5-95%), st | - | 13.0 | 12.8 | 14.6 |
| pace variation (cv) | 0.13+ | 0.06 | 0.13 | 0.16 |
| loudness spread, sd dB | 0.8+ | 0.24 | 0.77 | 1.33 |
| pauses of 0.7 s+, share | 0.12+ | 0 | 0.71 | 0.86 |
| median pause s | - | 0.26 | 0.84 | 1.08 |
| flat runs | 0 | 1 | 0 | 0 |
| limits missed (of 10) | 0 | 8 | 4 | 0 |
| length s | - | 51.1 | 56.0 | 61.5 |
| frames 9+ st above the clip's middle (20 ms) | - | 7 | 2 | 4 |
Whole v4 body (157 sentences): misses 7 of 10 (pitch sd 1.35, pace cv 0.09, loudness sd 0.41, 3 flat stretches): the check does call v4 flat.
It cannot tell v4 from narrations Albert approved (its own note); his ear sets the limits.

## Listening proxies
- Words: medium.en hears every word of the script in A and B (A's trailing "Thanks for watching" is a Whisper invention on the silent tail, -59 dB).
- listen_check: 0 NUMBER?; close listen 5 of 5 date/name sentences OK for v4, A, B. Flags A: FAA sentence ENDS RISING +4%; B: 3 ENDS FLAT. Measured at the end of speech (not the end of the pause) all sentences fall or hold, except B "dollars" +0.14.
- join_check: A and B WARN "pasted-like" (long chosen pauses, loudness changes by section); v4 "joined-like". Sentences inside a passage come from one generation; the 3 passage seams sit in long pauses over unbroken room tone. NOT heard by a person.
- Master differs from assemble_joined.py: lighter compressor and one fixed gain (the body chain's loudnorm evens the sections out). A full narration needs that change in the pipeline.

## Wording that forces a flat reading (suggestions only, script not changed)
1. "SpaceX's story starts on 14 March 2002, the day ..., SpaceX's full name, was incorporated, with ..." : one 30-word sentence with two asides; two sentences would let the date land.
2. "In August 2002, SpaceX told the SEC, the US markets regulator, that it was raising money privately, from investors rather than the public." : asides and a trailing definition; end on the short surprise.
3. "that failed in March 2006. The FAA thought that first failure ..." : "failed / failure" twice in a row gives the same fall twice.
4. "This was meant to help ... From then on, NASA's money would help pay ..." : two "help" explanations after the big number; no turn to play.
