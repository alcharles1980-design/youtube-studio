# v5 full narration, draft 5d, raw takes (Albert 28 Dec 01:04 ET: "Much better i prefer 5 voice A raw take.mp3")
Files: /home/claude/v5_handoff/listen/6 full voiceover V5.mp3, voiceover_v5.wav; voice/{hook,body,hook_mix}.wav (copies on Greattests/youtube-studio-media videos/<folder>/voice/v5/);
timings voice/sentences.json + hook_/body_sentences.json (sentences) and narration_words.json (words, video time). Length 15:37 (hook 38.4 s).
Chain: takes joined whole, one constant gain +1.60 dB (limiter on 0.17% of samples), pauses filled with the engine's own quiet. No EQ, compression, stretch, echo, noise or muting. -16.6 LUFS, peak -1.5 dBTP; hook_mix -16.0.

| Measure | file 5 (p6-9) | v4 whole body | v5 whole |
|---|---|---|---|
| voice clarity dB | 8.69 | 8.5 (p6-9) | 8.74 |
| pitch spread between sentences, st | - | 1.35 | 1.37 |
| neighbour pitch step, st | - | 1.19 | 1.14 |
| pace variation | - | 0.09 | 0.12 |
| loudness spread dB | - | 0.41 | 0.70 |
| pauses of 0.7 s+ | - | 8% | 16% |
| flat stretches | - | 3 | 2 |
| monotony limits missed of 10 (ours, provisional) | - | 7 | 6 |

V15: pitch spread between sentences is NOT better than v4. Pace, loudness and pauses are.
Takes: 486 in 8 jobs; 1 retake round (10 passages, 80 takes); round 2 refused by the guard: "REFUSED: $11.31 already logged for this video plus $0.17 would pass the $11.00 video budget, and there is no recorded approval (no approval named)." Voice spend $0.93.
Listen-back: one NUMBER? line, a writing difference ("$0.91" for "91 cents", video 10:22), no wrong number; hook close listen 3/3; body close listen 71/75. Passage joins: level step median 0.6 dB, max 1.7.
Not heard by a person. For his ear (video time): breaths 2:39 and 7:50; least clear passages 0:16, 10:42, 13:06, 13:11; names/dates 8:47 (Anthropic), 12:01 (SpaceX), 13:44 (20 October), 13:54 (7 December).

## Lessons (for SCRIPT_FLAWS, CHECKLIST, voice instructions)
1. A retake must never share a key with the original take (it silently hid the originals; fixed in directed.py).
2. A word check against a transcript needs years in pairs and British/American spellings normalised, or it flags right takes and hides wrong ones.
3. Take the whole video's spend (other work copies and open jobs) before planning retakes: the retake budget vanished while the voice ran.
4. Picking from 6 takes cannot widen pitch between sentences: variety has to come from the settings per section or the script's sentence shapes.
5. Raw takes carry breaths in most takes; "no breath at all" is not reachable by choosing.
